#!/usr/bin/env bash
# Regenerate the archived automatic analyses from the released system outputs.
# Usage:  ./setup_data.sh   (once: downloads PADT, CATT/Farasa/Sadeed repositories and CAMeL Tools data)
#         ./reproduce.sh    (about 5-10 minutes on a laptop CPU; no GPU, no model weights needed)
# Every step writes its full console output to results/<step>.txt.  NUMBERS.md maps the tracked historical results
# to the file and line that produces it; check_numbers.py checks those results.
set -euo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
export REPRO_SRC="$HERE/src"
export CAMELTOOLS_DATA="${CAMELTOOLS_DATA:-$REPRO_SRC/camel_data}"
export PYTHONHASHSEED=0 PYTHONWARNINGS=ignore
PY="${PYTHON:-python}"
OUT="$HERE/results"; mkdir -p "$OUT"
step(){ echo ">> $1"; }
S=$REPRO_SRC; L=$S/llm_eval; PT=$L/partial
F=$PT/results_QCRI_Fanar-1-9B-Instruct_bf16mps.jsonl
G=$PT/results_unsloth_gemma-4-E4B-it_fp32cpu.jsonl
GA=$PT/results_noman-asif_Gemma-4-E4B-Arabic-It_fp32cpu.jsonl
G2=$PT/results_unsloth_gemma-2-9b-it_fp32mps.jsonl
SI=$PT/results_silma-ai_SILMA-9B-Instruct-v1.0_bf16mps.jsonl
LL=$PT/results_unsloth_llama-3-8b-Instruct_bf16mps.jsonl
Q=$PT/results_Qwen_Qwen2.5-32B-Instruct_bf16mps.jsonl
AL=$PT/results_ALLaM-AI_ALLaM-7B-Instruct-preview.jsonl

# ---------------------------------------------------------------- 0. corpus preprocessing and stimuli
step "00 PADT preprocessing";      (cd $S/pilot && $PY padt.py > "$OUT/00_padt.txt")
step "01 stimulus regeneration";   (cd $S/pilot3 && $PY lex.py > "$OUT/01_lexicon.txt" && $PY gen.py > "$OUT/01_generate.txt" && $PY export_stimuli.py > "$OUT/01_stimuli_check.txt")

# ---------------------------------------------------------------- 1. specialized diacritizers (Section 5)
step "10 diacritizers, full controlled set";  (cd $S/pilot3 && $PY ana.py > "$OUT/10_diacritizers_full.txt" && $PY errshare.py >> "$OUT/10_diacritizers_full.txt")
step "11 diacritizers, 149 natural adjectives"; (cd $S/pilot2 && $PY targets.py > "$OUT/11_targets_log.txt" && $PY attach149.py > "$OUT/11_natural149.txt")

# ---------------------------------------------------------------- 2. LLMs: score the raw outputs (task codes in README)
step "20 scoring LLM outputs"
cd $L
score(){ f=$1; shift; for t in "$@"; do TASK=$t $PY compare.py "$f" > /dev/null; mv -f "$(basename "$f").$t.pkl" partial/; done; }
score $F A A2 Arep Av1 Av2 H1 H2 H3 H4 H5 H6 H2b H5b H6b H3b
score $G A Arep Av1 Av2 H2 H3 H4 H5 H6 H2b H6b H3b
score $GA A; score $G2 A A2; score $SI A A2; score $LL A A2; score $Q A; score $AL A
step "21 unfiltered accounting (Table 5; Sections 4, 8)"
: > "$OUT/21_fullsample.txt"
for p in $F.A.pkl $GA.A.pkl $G.A.pkl $G2.A2.pkl $LL.A2.pkl $SI.A2.pkl $Q.A.pkl $F.A2.pkl $AL.A.pkl; do $PY fullsample.py "$p" >> "$OUT/21_fullsample.txt"; done
$PY $S/analysis/llm_error_share.py $F.A.pkl $GA.A.pkl $G.A.pkl $G2.A2.pkl $LL.A2.pkl $SI.A2.pkl $Q.A.pkl $AL.A.pkl > "$OUT/22_error_share.txt"
step "23 conditional drops (Figure 1)"
$PY pairdiff.py $F.A.pkl $F.A2.pkl $GA.A.pkl $G.A.pkl $G2.A2.pkl $SI.A2.pkl $LL.A2.pkl > "$OUT/23_drops_figure1.txt"
$PY $S/analysis/figure1_data.py "$OUT/23_drops_figure1.txt" "$OUT/fig_drop.tsv" > /dev/null
$PY $S/analysis/fig_drop.py "$OUT/fig_drop.tsv" "$OUT/fig_drop.pdf"
$PY pairdiff.py $AL.A.pkl > "$OUT/23_drops_allam.txt"
step "24 Arabic adaptation (Sec. 5)"
{ $PY pairdiff.py $G.A.pkl $GA.A.pkl; $PY pairdiff.py $G2.A2.pkl $SI.A2.pkl $F.A2.pkl; } > "$OUT/24_adaptation.txt"

# ---------------------------------------------------------------- 3. attachment probe (Section 6)
step "30 attachment probe"
$PY score_attach.py $G $GA $F $LL $G2 $SI $Q > "$OUT/30_probe.txt"
$PY $S/analysis/probe_summary.py $G $GA $F $LL $G2 $SI $Q > "$OUT/31_probe_summary.txt"
{ for f in $G $GA $F; do echo "######## $(basename $f)"; $PY within_np.py $f; done; } > "$OUT/32_within_np.txt"
$PY pair_attach.py $F $G $GA > "$OUT/33_head_bias.txt"
T=$(mktemp -d); cp $LL $T/llama3_fewshot.jsonl; cp $LL.A2.pkl $T/llama3_fewshot.jsonl.A.pkl   # Llama-3 is interpreted in the few-shot task
$PY pair_attach.py $T/llama3_fewshot.jsonl > "$OUT/33_head_bias_llama3_fewshot.txt"; rm -rf $T

# ---------------------------------------------------------------- 4. interventions (Section 7)
step "40 interventions"
$PY intervention.py $F > "$OUT/40_interventions_fanar.txt"
$PY intervention.py $G > "$OUT/41_interventions_gemma4.txt"
SUBSET=subset_head_half.txt $PY intervention.py $F > "$OUT/42_interventions_fanar_prespecified_half.txt"
$PY $S/analysis/modeldiff_all.py > "$OUT/43_model_differences.txt"
$PY $S/analysis/pooled_wordings.py > "$OUT/44_pooled_wordings.txt"

# ---------------------------------------------------------------- 5. robustness, coverage, plausibility (Sections 3 and 8, Secs. 3.1, 8)
step "50 robustness"
$PY $S/analysis/robustness.py $F $G > "$OUT/50_robustness.txt"
for f in $F $G; do for t in Arep Av1 Av2; do echo "######## $(basename $f) $t"; $PY pairdiff.py $f.$t.pkl | grep -E "drop P0->P2"; $PY fullsample.py $f.$t.pkl | grep -E "P0->P2"; done; done >> "$OUT/50_robustness.txt"
$PY $S/analysis/qwen_preserved.py $Q > "$OUT/51_qwen_preserved.txt"
$PY $S/analysis/plausibility.py $Q $F $G $GA > "$OUT/52_plausibility.txt"
$PY $S/analysis/duplicates.py $F $G > "$OUT/53_duplicates.txt"
cd $S

# ---------------------------------------------------------------- 6. natural text (Section 9)
step "60 natural text"
cd $S/nat/code
$PY validate_padt.py > "$OUT/60_rule_validation.txt"
$PY build_padt_items.py > "$OUT/61_natural_set.txt" && $PY make_stim.py >> "$OUT/61_natural_set.txt"
$PY inventory.py > "$OUT/62_benchmarks.txt" && $PY $S/analysis/benchmarks_extra.py >> "$OUT/62_benchmarks.txt"
$PY $S/analysis/check_md5.py > "$OUT/61_data_identity.txt"
$PY $S/analysis/lexicon_overlap.py > "$OUT/63_lexicon_overlap.txt"
$PY nat_llm.py $F $G $Q > "$OUT/64_natural_llms.txt"
$PY nat_diacritizers.py > "$OUT/65_natural_diacritizers.txt"
$PY phrase_check.py $F $G $Q > "$OUT/66_phrase_preservation_and_case_gap.txt"
$PY $S/analysis/within_sentence.py $F $G $Q > "$OUT/68_within_sentence.txt"   # exploratory
$PY secondary.py > "$OUT/67_published_outputs.txt" && $PY secondary_ci.py >> "$OUT/67_published_outputs.txt"
cd $HERE

cp "$OUT/fig_drop.pdf" "$HERE/paper/fig_drop.pdf" 2>/dev/null || true
sed -i.bak -e "s#$HERE/##g" -e "s#/tmp/tmp\.[A-Za-z0-9]*/##g" "$OUT"/*.txt && rm -f "$OUT"/*.bak   # machine-independent paths in the logs
step "done: results/ written.  Verify the archived numerical checks with:  $PY check_numbers.py"
