"""Post-review family exclusions for the attachment probe and paired interventions.
Uses the submitted scorers' pure functions without model calls. Comparisons are
exploratory. Output includes all-item and paired scorable/head-correct estimates.
"""
import ast
import collections
import csv
import json
from pathlib import Path
import re
import types

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE / "ESM_1_Reproduction" / "src"
stimuli = {r["id"]: r for r in csv.DictReader((ROOT / "llm_eval/llm_stimuli.tsv").open(), delimiter="\t")}
audit = json.loads((HERE / "audit_results/results.json").read_text())
exclusions = {
    "original": set(),
    "exclude_known_three": set(audit["known_excluded"]),
    "exclude_geographic_and_quantificational_heads": set(audit["geographic_excluded_llm"]) | set(audit["quantificational_head_flags_llm"]),
}
source = ROOT / "llm_eval/compare.py"
namespace = {"re": re, "DIAC": "ًٌٍَُِّْٰ"}
namespace["strip"] = lambda word: re.sub("[" + namespace["DIAC"] + "ـ]", "", word)
functions = [n for n in ast.parse(source.read_text()).body if isinstance(n, ast.FunctionDef) and n.name in {"clean", "norm", "ending"}]
exec(compile(ast.Module(body=functions, type_ignores=[]), str(source), "exec"), namespace)
probe_namespace = {"re": re, "DIAC": namespace["DIAC"]}
source = ROOT / "llm_eval/score_attach.py"
functions = [n for n in ast.parse(source.read_text()).body if isinstance(n, ast.FunctionDef) and n.name in {"norm", "bare", "classify"}]
exec(compile(ast.Module(body=functions, type_ignores=[]), str(source), "exec"), probe_namespace)
subset = set((ROOT / "llm_eval/subset_head.txt").read_text().split())

def score_output(row, response):
    words = row["sent"].split()
    output = namespace["clean"](response)
    exact = len(words) == len(output) and all(namespace["strip"](x) == y for x, y in zip(output, words))
    def locate(word, index):
        if exact:
            return output[index]
        candidates = [x for x in output if namespace["norm"](x) == namespace["norm"](word)]
        return candidates[0] if len(candidates) == 1 else None
    adjective = locate(row["adj_word"], int(row["i_adj"]))
    head = locate(row["n1_word"], int(row["i_n1"]))
    return {
        "gen": int(adjective is not None and namespace["ending"](adjective) == "i"),
        "valid": adjective is not None and head is not None and namespace["ending"](head) == row["gold_n1"],
    }

def estimate(values):
    if not values:
        return None
    groups = collections.defaultdict(list)
    for fam, difference in values:
        groups[fam].append(difference)
    array = np.array([(sum(v), len(v)) for _, v in sorted(groups.items())])
    idx = np.random.default_rng(0).integers(0, len(array), (4000, len(array)))
    sums = array[idx].sum(1)
    samples = 100 * sums[:, 0] / sums[:, 1]
    return {"items": len(values), "families": len(array), "difference_pp": round(100 * array[:, 0].sum() / array[:, 1].sum(), 2),
            "ci95": np.percentile(samples, [2.5, 97.5]).round(2).tolist()}

identifiers = {
    "Fanar": "QCRI_Fanar-1-9B-Instruct_bf16mps",
    "Gemma-4": "unsloth_gemma-4-E4B-it_fp32cpu",
}
scores = {}
probes = {}
for label, identifier in identifiers.items():
    records = [json.loads(line) for line in (ROOT / ("llm_eval/partial/results_" + identifier + ".jsonl")).read_text().splitlines()]
    scores[label] = {}
    for record in records:
        if record["task"] not in {"A", "H2", "H3", "H5", "H6", "H2b", "H3b", "H6b", "T"}:
            continue
        row = stimuli[str(record["id"])]
        if record["task"] in {"A", "H2", "H3", "H5", "H6", "H2b", "H3b", "H6b"}:
            scores[label][record["task"], row["id"]] = score_output(row, record["response"])
        if record["task"] == "T":
            probes[label, row["id"]] = probe_namespace["classify"](record["response"], types.SimpleNamespace(**row))
contrasts = [("H2", "A"), ("H2", "H6"), ("H2b", "H6b"), ("H3", "H2"), ("H3b", "H2b")]
report = {"status": "exploratory, after review", "models": {}, "between_model_relation_contrast": {}}
for policy, excluded in exclusions.items():
    for label in identifiers:
        result = {}
        for first, second in contrasts:
            all_values, paired_values = [], []
            for item_id in sorted(subset, key=int):
                row = stimuli[item_id]
                fam = int(row["fam"])
                if fam in excluded or row["fid"] not in {"a1", "a5", "a8", "n1"} or row["cond"] not in {"P1", "P2"}:
                    continue
                a, b = scores[label].get((first, item_id)), scores[label].get((second, item_id))
                if a is None or b is None:
                    continue
                value = (fam, a["gen"] - b["gen"])
                all_values.append(value)
                if a["valid"] and b["valid"]:
                    paired_values.append(value)
            result[first + "_minus_" + second] = {"all_items": estimate(all_values), "valid_both": estimate(paired_values)}
        probe_counts = collections.Counter()
        for item_id, row in stimuli.items():
            if int(row["fam"]) in excluded or row["fid"] not in {"a1", "a5", "a8", "n1"} or row["cond"] not in {"P1", "P2"}:
                continue
            answer, scored = probes.get((label, item_id)), scores[label].get(("A", item_id))
            if answer is None or scored is None or not scored["valid"]:
                continue
            probe_counts[answer + "_n"] += 1
            probe_counts[answer + "_wrong_genitive"] += scored["gen"]
        result["probe_case_counts"] = dict(probe_counts)
        report["models"].setdefault(label, {})[policy] = result
    report["between_model_relation_contrast"][policy] = {}
    for first, second in [("H2", "H6"), ("H2b", "H6b")]:
        values = []
        for item_id in sorted(subset, key=int):
            row = stimuli[item_id]
            if int(row["fam"]) in excluded or row["fid"] not in {"a1", "a5", "a8", "n1"} or row["cond"] not in {"P1", "P2"}:
                continue
            items = [scores[label].get((task, item_id)) for label in identifiers for task in (first, second)]
            if any(x is None for x in items):
                continue
            values.append((int(row["fam"]), items[0]["gen"] - items[1]["gen"] - items[2]["gen"] + items[3]["gen"]))
        report["between_model_relation_contrast"][policy][first + "_minus_" + second] = estimate(values)
(HERE / "audit_results/interventions_probe.json").write_text(json.dumps(report, ensure_ascii=False, indent=2))
print(json.dumps(report["between_model_relation_contrast"], indent=2))
