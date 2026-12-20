"""Recompute post-submission sensitivity analyses from released outputs.

The submitted data and original analysis remain intact. The natural-text audit
executes the original morphology-independent scoring functions from extract.py.
It does not run morphological analysis, re-extract items, or call models.
Run from this directory with Python 3, numpy and pandas installed.
"""
import ast
import collections
import csv
import importlib.util
import json
import os
from pathlib import Path
import re
import sys
import types

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE / "ESM_1_Reproduction" / "src"
OUT = HERE / "audit_results"
OUT.mkdir(exist_ok=True)
os.environ["REPRO_SRC"] = str(ROOT)
sys.path.insert(0, str(ROOT / "nat" / "code"))

# These exact original functions have no morphological-analyzer dependency.
source = ROOT / "nat" / "code" / "extract.py"
tree = ast.parse(source.read_text())
wanted = {"bare", "gold_case", "tokens"}
functions = [node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name in wanted]
assert {node.name for node in functions} == wanted
extract = types.ModuleType("extract")
extract.re = re
extract.DIAC = "ًٌٍَُِّْٰ"
extract.DRE = re.compile("[" + extract.DIAC + "ـ]")
extract.LET = re.compile("[ء-ي]")
exec(compile(ast.Module(body=functions, type_ignores=[]), str(source), "exec"), extract.__dict__)
sys.modules["extract"] = extract
import score
import natstats

models = {
    "Fanar": "QCRI_Fanar-1-9B-Instruct_bf16mps",
    "Gemma-4": "unsloth_gemma-4-E4B-it_fp32cpu",
    "Gemma-4-Arabic": "noman-asif_Gemma-4-E4B-Arabic-It_fp32cpu",
    "Qwen2.5-32B": "Qwen_Qwen2.5-32B-Instruct_bf16mps",
}
natural = json.loads((ROOT / "nat" / "natural_items.json").read_text())
stimuli = list(csv.DictReader((ROOT / "llm_eval" / "llm_stimuli.tsv").open(), delimiter="\t"))

natural_results = {}
for label in ("Fanar", "Gemma-4", "Qwen2.5-32B"):
    path = ROOT / "llm_eval" / "partial" / ("results_" + models[label] + ".jsonl")
    records = [json.loads(line) for line in path.read_text().splitlines()]
    responses = {str(row["id"]): row["response"] for row in records if row["task"] == "NA"}
    assert len(responses) == len(natural)
    scored = []
    for row in natural:
        words = [word if extract.LET.search(word or "") else None for word in row["gold"]]
        mapping = score.align(words, responses[row["id"]])
        for item in row["items"]:
            scored.append(dict(
                doc=row["doc"], kind=item["kind"], case=item["case"], cue=item["cue"],
                o=score.outcome(mapping.get(item["a"]), item["case"]),
                ho=score.outcome(mapping.get(item["h"]), item["case"]),
            ))
    original = natstats.contrast(scored, cond=True)
    strict = natstats.contrast([row for row in scored if row["o"] != "unscorable"], cond=True)
    natural_results[label] = {"head_correct": original, "head_correct_adjective_scorable": strict}
    expected = {"Fanar": 17.8, "Gemma-4": 22.8, "Qwen2.5-32B": 31.0}[label]
    assert original[2] == expected, (label, original)

full = list(csv.DictReader((ROOT / "round3_stimuli.tsv").open(), delimiter="\t"))
families = {int(row["fam"]): row for row in full}
sample_families = {int(row["fam"]) for row in stimuli}
# Broad conservative sensitivity policy, not a linguistic gold annotation.
places = {"قدس", "كويت", "يابان", "سودان", "عراق", "خرطوم", "موصل", "قاهرة"}
known = {216, 275, 286}
place_families = {fam for fam, row in families.items() if row["n2"] in places}
quantifier_families = {fam for fam, row in families.items() if row["n1"] in {"غير", "بعض", "شبه"}}
with (OUT / "family_review_inventory.csv").open("w") as stream:
    writer = csv.writer(stream)
    writer.writerow(["family", "in_llm_sample", "head", "intervener", "adjective", "review_flag"])
    for fam, row in sorted(families.items()):
        flags = []
        if fam in known:
            flags.append("known_gender_ambiguity")
        if fam in place_families:
            flags.append("geographic_name_conservative_sensitivity")
        if fam in quantifier_families:
            flags.append("quantificational_head_review")
        writer.writerow([fam, fam in sample_families, row["n1"], row["n2"], row["adj"], "|".join(flags) or "not_flagged_by_screen"])
# Original controlled-output normalization and case reader, extracted verbatim.
path = ROOT / "llm_eval" / "compare.py"
tree = ast.parse(path.read_text())
wanted = {"ending", "norm", "clean"}
functions = [node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name in wanted]
namespace = {"re": re, "DIAC": "ًٌٍَُِّْٰ"}
namespace["strip"] = lambda word: re.sub("[" + namespace["DIAC"] + "ـ]", "", word)
exec(compile(ast.Module(body=functions, type_ignores=[]), str(path), "exec"), namespace)
lookup = {row["id"]: row for row in stimuli}
controlled_results = {}
for label, identifier in models.items():
    path = ROOT / "llm_eval" / "partial" / ("results_" + identifier + ".jsonl")
    responses = {str(row["id"]): row["response"] for row in map(json.loads, path.read_text().splitlines()) if row["task"] == "A"}
    rows = []
    for item_id, response in responses.items():
        row = lookup[item_id]
        if row["fid"] not in {"a1", "a5", "a8", "n1"} or row["cond"] not in {"P0", "P2"}:
            continue
        words = row["sent"].split()
        output = namespace["clean"](response)
        exact = len(words) == len(output) and all(namespace["strip"](x) == y for x, y in zip(output, words))
        candidates = [word for word in output if namespace["norm"](word) == namespace["norm"](row["adj_word"])]
        adjective = output[int(row["i_adj"])] if exact else candidates[0] if len(candidates) == 1 else None
        wrong_genitive = adjective is not None and namespace["ending"](adjective) == "i"
        rows.append((int(row["fam"]), row["cond"], int(wrong_genitive)))
    controlled_results[label] = {}
    for policy, excluded in {
        "original": set(), "exclude_known_three": known,
        "exclude_geographic_interveners": place_families,
        "exclude_geographic_and_quantificational_heads": place_families | quantifier_families,
    }.items():
        kept = [row for row in rows if row[0] not in excluded]
        grouped = collections.defaultdict(lambda: {"P0": [0, 0], "P2": [0, 0]})
        for fam, condition, gen in kept:
            grouped[fam][condition][0] += gen
            grouped[fam][condition][1] += 1
        array = np.array([[*value["P0"], *value["P2"]] for _, value in sorted(grouped.items())])
        assert np.all(array[:, [1, 3]] > 0)
        idx = np.random.default_rng(0).integers(0, len(array), (4000, len(array)))
        summed = array[idx].sum(axis=1)
        bootstrap = 100 * (summed[:, 2] / summed[:, 3] - summed[:, 0] / summed[:, 1])
        total = array.sum(axis=0)
        point = 100 * (total[2] / total[3] - total[0] / total[1])
        controlled_results[label][policy] = {
            "families": len(array), "items": len(kept), "genitive_rise_pp": round(point, 2),
            "ci95": np.percentile(bootstrap, [2.5, 97.5]).round(2).tolist(),
        }

result = {
    "status": "exploratory post-submission audit, not preregistered",
    "natural_tuple_order": ["distant_percent", "adjacent_case_weighted_percent", "difference_pp", "ci_low", "ci_high", "n_distant", "n_adjacent"],
    "natural": natural_results, "controlled": controlled_results,
    "known_excluded": sorted(known),
    "geographic_excluded_full": sorted(place_families),
    "geographic_excluded_llm": sorted(place_families & sample_families),
    "quantificational_head_flags_llm": sorted(quantifier_families & sample_families),
    "limits": "Screening flags are not a validated linguistic annotation. No morphology or model reruns. Intervention and probe contrasts are not recomputed here.",
}
(OUT / "results.json").write_text(json.dumps(result, ensure_ascii=False, indent=2))
print(json.dumps(result, ensure_ascii=False, indent=2))
