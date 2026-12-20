# Where each number in the paper comes from

Run `./reproduce.sh`, then `python check_numbers.py`. Every row below is checked automatically: the evidence string must appear in the listed file under `results/` (the exact strings are in `check_numbers.py`).

| Paper location | Number(s) as reported | Produced in | Check |
|---|---|---|---|
| Abstract, Sec. 1 | wrong genitives rise by 33-48 points over all items (main LLMs) | `results/21_fullsample.txt` | PASS |
| Abstract, Sec. 1 | ... upper end of 33-48 (Fanar) | `results/21_fullsample.txt` | PASS |
| Abstract, Sec. 9.2 | Fanar: erroneous genitive on 18% of distant adjectives, none of the adjacent ones | `results/64_natural_llms.txt` | PASS |
| Abstract, Sec. 9.2 | Gemma-4: 23% of distant adjectives, none of the adjacent ones | `results/64_natural_llms.txt` | PASS |
| Sec. 1, 9 | 266 distant and 344 adjacent adjectives | `results/64_natural_llms.txt` | PASS |
| Sec. 1, 9.1 | three public test sets contain only 42 distant adjectives in about 49k words | `results/62_benchmarks.txt` | PASS |
| Sec. 3 | 300 families, 19 frames, 20,700 sentences | `results/01_stimuli_check.txt` | PASS |
| Sec. 3 | LLM set: 80 families, five frames, 1,440 sentences; LOW in a1, n1, g1 | `results/01_stimuli_check.txt` | PASS |
| Sec. 3 | natural set of 149 PADT adjectives | `results/11_natural149.txt` | PASS |
| Secs. 3, 3.1 | most plausible third: Fanar +51.9 [38.0, 65.7] | `results/52_plausibility.txt` | PASS |
| Secs. 3, 3.1 | most plausible third: Gemma-4-E4B +22.2 [11.1, 34.3] | `results/52_plausibility.txt` | PASS |
| Secs. 3, 3.1 | most plausible third: Gemma-4-E4B-Arabic +36.1 [22.2, 50.9] | `results/52_plausibility.txt` | PASS |
| Sec. 4 | ALLaM: 16-54% of P0 items unscorable (per frame) | `results/21_fullsample.txt` | PASS |
| Sec. 4 | ALLaM: 16-54% (lower end, frame a8) | `results/21_fullsample.txt` | PASS |
| Sec. 4 | ALLaM: conditional P0 accuracy 94.9-100% per frame | `results/22_error_share.txt` | PASS |
| Sec. 4 | ALLaM: conditional P0->P2 drop +20.2 [12.4, 28.8] on 109 paired units | `results/23_drops_allam.txt` | PASS |
| Sec. 4 | ALLaM: wrong genitives over all items +12.8 [8.4, 17.5]; exact reproduction 31% | `results/21_fullsample.txt` | PASS |
| Sec. 4 | ALLaM exact reproduction 31% | `results/21_fullsample.txt` | PASS |
| Secs. 4, 8 | exact rerun of 600 Fanar items reproduced all 600 outputs | `results/50_robustness.txt` | PASS |
| Table 4 | CAMeL BERT accusative 98.3 / 51.4 / 52.3; wrong gen. 47.0 / 45.3 | `results/10_diacritizers_full.txt` | PASS |
| Table 4 | CAMeL BERT accusative wrong genitive 47.0 / 45.3 | `results/10_diacritizers_full.txt` | PASS |
| Table 4 | CAMeL BERT nominative 98.6 / 79.4 / 70.9; wrong gen. 18.9 / 26.0 | `results/10_diacritizers_full.txt` | PASS |
| Table 4 | CAMeL BERT genitive control 98.7 / 98.6 / 97.3 | `results/10_diacritizers_full.txt` | PASS |
| Table 4 | CATT EO accusative 94.5 / 68.9 / 31.4; wrong gen. 23.9 / 58.0 | `results/10_diacritizers_full.txt` | PASS |
| Table 4 | CATT EO nominative 97.7 / 54.0 / 21.4; wrong gen. 32.0 / 71.2 | `results/10_diacritizers_full.txt` | PASS |
| Table 4, Sec. 1 | CATT EO genitive control 99.4 / 90.7 / 87.5 | `results/10_diacritizers_full.txt` | PASS |
| Sec. 5 | Mishkal above 93% at P0 (accusative 94.6) | `results/10_diacritizers_full.txt` | PASS |
| Sec. 5 | Mishkal above 93% at P0 (nominative 93.5) and 0-5% at P1/P2 | `results/10_diacritizers_full.txt` | PASS |
| Sec. 5 | For BERT, 89-97% of all errors are genitive (upper end) | `results/10_diacritizers_full.txt` | PASS |
| Sec. 5 | For BERT, 89-97% of all errors are genitive (lower end) | `results/10_diacritizers_full.txt` | PASS |
| Sec. 5 | LOW: BERT 98.1% (accusative) | `results/10_diacritizers_full.txt` | PASS |
| Sec. 5 | LOW: BERT 98.1% (nominative) | `results/10_diacritizers_full.txt` | PASS |
| Sec. 5 | LOW: CATT 90-97% (lower end) | `results/10_diacritizers_full.txt` | PASS |
| Sec. 5 | LOW: CATT 90-97% (upper end) | `results/10_diacritizers_full.txt` | PASS |
| Sec. 5 | lexical generality: 79% of 123 head nouns, 78% of 134 adjectives (BERT, accusative) | `results/10_diacritizers_full.txt` | PASS |
| Sec. 5 | 149 natural adjectives: BERT 92.2% -> 72.5% (-19.7 [12.6, 27.1]) | `results/11_natural149.txt` | PASS |
| Sec. 5 | 149 natural adjectives: CATT EO 74.8% -> 36.4% (-38.4 [30.2, 46.4]) | `results/11_natural149.txt` | PASS |
| Sec. 5 | 149 natural adjectives: Mishkal 36.2% -> 16.1% | `results/11_natural149.txt` | PASS |
| Sec. 5 | conditional P0 accuracy 97.5-100% in every frame (lower end: Gemma-4-E4B) | `results/22_error_share.txt` | PASS |
| Sec. 5 | conditional P0 accuracy (Fanar) | `results/22_error_share.txt` | PASS |
| Sec. 5 | conditional P0 accuracy (Gemma-4-E4B-Arabic) | `results/22_error_share.txt` | PASS |
| Figure 1 | Fanar zero-shot 57.7 [49.3, 65.6], n = 267 | `results/23_drops_figure1.txt` | PASS |
| Figure 1, Sec. 8 | Fanar few-shot 57.2 [48.7, 66.2], n = 269 | `results/23_drops_figure1.txt` | PASS |
| Figure 1 | Gemma-4-E4B-Arabic 54.6 [44.9, 64.1], n = 260 | `results/23_drops_figure1.txt` | PASS |
| Figure 1 | Gemma-4-E4B 33.7 [25.9, 41.8], n = 312 | `results/23_drops_figure1.txt` | PASS |
| Figure 1 | gemma-2-9b few-shot 52.2 [41.4, 62.4], n = 134 | `results/23_drops_figure1.txt` | PASS |
| Figure 1 | SILMA-9B few-shot 45.7 [33.8, 57.8], n = 70 | `results/23_drops_figure1.txt` | PASS |
| Figure 1, Sec. 8 | Llama-3-8B few-shot 43.5 [34.2, 53.5], n = 147 | `results/23_drops_figure1.txt` | PASS |
| Figure 1 | genitive control: no significant drop (Fanar g1) | `results/23_drops_figure1.txt` | PASS |
| Sec. 10.1 | accuracy in the accusative and nominative frames falls by 34-58 points | `results/23_drops_figure1.txt` | PASS |
| Table 5 | Fanar zero-shot +48.4 [40.6, 55.9]; 95.5%; 85.7% | `results/21_fullsample.txt` | PASS |
| Table 5 | Fanar genitive share 95.5% | `results/22_error_share.txt` | PASS |
| Table 5 | Gemma-4-E4B-Arabic +47.2 [39.1, 55.6]; 85.1% exact | `results/21_fullsample.txt` | PASS |
| Table 5 | Gemma-4-E4B-Arabic genitive share 100% | `results/22_error_share.txt` | PASS |
| Table 5 | Gemma-4-E4B +32.8 [24.7, 40.6]; 93.3% exact | `results/21_fullsample.txt` | PASS |
| Table 5 | Gemma-4-E4B genitive share 98.9% | `results/22_error_share.txt` | PASS |
| Table 5 | gemma-2-9b few-shot +31.6 [23.4, 39.4]; 21.9% exact | `results/21_fullsample.txt` | PASS |
| Table 5 | gemma-2-9b genitive share 85.1% | `results/22_error_share.txt` | PASS |
| Table 5 | Llama-3-8B few-shot +23.8 [17.2, 30.6]; 23.1% exact | `results/21_fullsample.txt` | PASS |
| Table 5 | Llama-3-8B genitive share 63.8% | `results/22_error_share.txt` | PASS |
| Table 5 | SILMA-9B few-shot +10.9 [5.9, 16.2]; 33.5% exact | `results/21_fullsample.txt` | PASS |
| Table 5 | SILMA-9B genitive share 68.5% | `results/22_error_share.txt` | PASS |
| Sec. 6 | probe: Gemma-4-E4B 99.8 / 55.5 / 58.2 / 75.8; cue sensitivity ~ +32 | `results/31_probe_summary.txt` | PASS |
| Sec. 6 | probe: Gemma-4-E4B-Arabic 99.2 / 58.5 / 55.8 / 68.3; ~ +28 | `results/31_probe_summary.txt` | PASS |
| Sec. 6 | probe: Fanar 90.0 / 74.5 / 83.8 / 53.3; +34; names N1 in 40.8% of LOW | `results/31_probe_summary.txt` | PASS |
| Sec. 6 | probe: Llama-3-8B 93.8 / 41.2 / 30.2 / 71.7; ~ +19 | `results/31_probe_summary.txt` | PASS |
| Sec. 6 | gemma-2-9b answers correctly in 65.8% of P0 items | `results/31_probe_summary.txt` | PASS |
| Sec. 6 | SILMA answers correctly in 59.5% of P0 items | `results/31_probe_summary.txt` | PASS |
| Sec. 6 | main models name the head in 90.0-99.8% at P0 and 55.5-83.8% at P1/P2 | `results/31_probe_summary.txt` | PASS |
| Sec. 6 | Gemma-4-E4B within-NP +14.4 [5.1, 23.9], OR 6.0 | `results/32_within_np.txt` | PASS |
| Sec. 6 | Gemma-4-E4B-Arabic +17.8 [4.5, 32.1], OR 4.2 | `results/32_within_np.txt` | PASS |
| Sec. 6 | Fanar +6.9 [-9.1, 22.8], OR 1.7 | `results/32_within_np.txt` | PASS |
| Sec. 6 | 80% of Fanar's wrong genitives occur on items where it named N1 | `results/30_probe.txt` | PASS |
| Table 7 | Fanar: 33.1% pairs correct in both | `results/33_head_bias.txt` | PASS |
| Table 7 | Fanar: 42.9% [27.3, 58.1] (n = 49, 33 families) | `results/33_head_bias.txt` | PASS |
| Table 7 | Fanar: head bias 40.7% [27.6, 53.6] | `results/33_head_bias.txt` | PASS |
| Table 7 | Fanar: nearer noun 57.1% [31.8, 80.0] | `results/33_head_bias.txt` | PASS |
| Table 7 | Gemma-4-E4B: 34.4%; 12.7% [5.1, 22.2] (n = 55) | `results/33_head_bias.txt` | PASS |
| Table 7 | Gemma-4-E4B: 12.7% [5.1, 22.2] (n = 55); 5.7% [0.0, 14.3]; 44.4% [31.3, 58.6] | `results/33_head_bias.txt` | PASS |
| Table 7 | Gemma-4-E4B: head bias 5.7% [0.0, 14.3] | `results/33_head_bias.txt` | PASS |
| Table 7 | Gemma-4-E4B: nearer noun 44.4% [31.3, 58.6] | `results/33_head_bias.txt` | PASS |
| Table 7 | Gemma-4-E4B-Arabic: 30.0%; 11.6% [2.5, 22.0] (n = 43) | `results/33_head_bias.txt` | PASS |
| Table 7 | Gemma-4-E4B-Arabic: 11.6% [2.5, 22.0] (n = 43) | `results/33_head_bias.txt` | PASS |
| Table 7 | Gemma-4-E4B-Arabic: 12.2% [2.6, 22.7]; 61.4% [46.8, 75.0] | `results/33_head_bias.txt` | PASS |
| Table 7 | Llama-3-8B few-shot: 16.9%; 20.0% [4.8, 38.1] (n = 20) | `results/33_head_bias_llama3_fewshot.txt` | PASS |
| Table 7 | Llama-3-8B: 20.0% [4.8, 38.1]; 18.2% [4.5, 33.3]; 21.7% [11.7, 32.7] | `results/33_head_bias_llama3_fewshot.txt` | PASS |
| Sec. 6 | genitive frame shows 0% wrong genitive in every category | `results/33_head_bias.txt` | PASS |
| Sec. 6 | Gemma-4 misattaches about as often in g1 as elsewhere | `results/31_probe_summary.txt` | PASS |
| Table 8 | H2 - A: +14.4 [8.4, 20.9] (original) | `results/40_interventions_fanar.txt` | PASS |
| Table 8 | H6 - A: +10.0 [3.1, 17.8] (original) | `results/40_interventions_fanar.txt` | PASS |
| Table 8 | H2 - H6: +4.4 [-0.6, 9.7] (original) | `results/40_interventions_fanar.txt` | PASS |
| Table 8 | H2 - H5: +6.9 [1.9, 12.8] (original) | `results/40_interventions_fanar.txt` | PASS |
| Table 8 | alt, pre-specified half: H2b - A +5.0 [-8.1, 16.9] | `results/42_interventions_fanar_prespecified_half.txt` | PASS |
| Table 8 | alt, pre-specified half: H6b - A -3.8 [-15.6, 8.8] | `results/42_interventions_fanar_prespecified_half.txt` | PASS |
| Table 8 | alt, pre-specified half: H2b - H6b +8.8 [-3.1, 20.0] | `results/42_interventions_fanar_prespecified_half.txt` | PASS |
| Table 8 | alt, pre-specified half: H2b - H5b -2.5 [-18.8, 13.8] | `results/42_interventions_fanar_prespecified_half.txt` | PASS |
| Table 8, Sec. 7 | alt, extended: H2b - A +3.4 [-5.3, 11.6] | `results/40_interventions_fanar.txt` | PASS |
| Table 8 | alt, extended: H6b - A -5.6 [-13.8, 2.5] | `results/40_interventions_fanar.txt` | PASS |
| Table 8, Sec. 7 | alt, extended: H2b - H6b +9.1 [2.8, 15.3] | `results/40_interventions_fanar.txt` | PASS |
| Table 8 | alt, extended: H2b - H5b -1.9 [-10.9, 6.9] | `results/40_interventions_fanar.txt` | PASS |
| Sec. 7, Table 10 | Fanar - Gemma, relation vs matched words, original: +10.9 [3.8, 18.8] | `results/43_model_differences.txt` | PASS |
| Sec. 7, Table 11 | Fanar - Gemma, relation vs matched words, alternative: +8.8 [2.5, 15.3] | `results/43_model_differences.txt` | PASS |
| Sec. 7 | Gemma-4 improving (-6.6) in the original wording | `results/43_model_differences.txt` | PASS |
| Sec. 7 | Gemma-4 H5 - A = -5.6 [-9.4, -1.6] | `results/41_interventions_gemma4.txt` | PASS |
| Sec. 7 | H3 - H2: Gemma-4 +43.8 against Fanar +13.8 | `results/43_model_differences.txt` | PASS |
| Sec. 7 | alternative: +26.9 against +25.3; difference -1.6 [-10.3, 7.5] | `results/43_model_differences.txt` | PASS |
| Sec. 7 | Fanar condition rates: A 45.6, H5 53.1, H4 54.1, H6 55.6, H2 60.0, H3 73.8 | `results/40_interventions_fanar.txt` | PASS |
| Sec. 7 | H2 60.0% | `results/40_interventions_fanar.txt` | PASS |
| Sec. 7 | H5 53.1% | `results/40_interventions_fanar.txt` | PASS |
| Sec. 7 | H4 54.1% | `results/40_interventions_fanar.txt` | PASS |
| Sec. 7 | H6 55.6% | `results/40_interventions_fanar.txt` | PASS |
| Sec. 7 | H3 73.8% | `results/40_interventions_fanar.txt` | PASS |
| Sec. 7 | H5 - A +7.5 [2.8, 12.5] | `results/40_interventions_fanar.txt` | PASS |
| Sec. 7 | H4 - A +8.4 [1.6, 16.2] | `results/40_interventions_fanar.txt` | PASS |
| Sec. 7 | H3 - A +28.1 [20.3, 36.2] | `results/40_interventions_fanar.txt` | PASS |
| Sec. 7 | H2 - H6 on items scorable in both: +5.3 [0.3, 10.5] | `results/40_interventions_fanar.txt` | PASS |
| Sec. 7 | extended alternative, scorable in both: +9.5 [2.9, 16.0] | `results/40_interventions_fanar.txt` | PASS |
| Sec. 7 | H2 - H2b = +10.9 [3.4, 19.1] | `results/40_interventions_fanar.txt` | PASS |
| Sec. 7 | averaged over both wordings: +6.7 [2.8, 10.9] (exploratory) | `results/44_pooled_wordings.txt` | PASS |
| Sec. 7 | H4 - H2 = -5.9 [-9.4, -2.8] | `results/40_interventions_fanar.txt` | PASS |
| Sec. 7 | H3 - H2 = +13.8 [8.1, 19.4] | `results/40_interventions_fanar.txt` | PASS |
| Sec. 7 | LOW: hint naming N1 increased correct genitives +8.8 [3.8, 15.0] | `results/40_interventions_fanar.txt` | PASS |
| Sec. 7 | Fanar competence: P0 99-100% in every condition (H2 99.3) | `results/40_interventions_fanar.txt` | PASS |
| Sec. 7 | Gemma-4 competence: P0 98.7-100%, exact 93.5-97.4% against 95.3% | `results/41_interventions_gemma4.txt` | PASS |
| Sec. 7 | Gemma-4 exact 93.5% (H3) | `results/41_interventions_gemma4.txt` | PASS |
| Sec. 7 | Gemma-4 alternative wording: P0 98.7-99.4%, exact 96.8-97.4% | `results/41_interventions_gemma4.txt` | PASS |
| Sec. 7 | Gemma-4 alternative wording: H2b exact 97.4, P0 99.4 | `results/41_interventions_gemma4.txt` | PASS |
| Table 10 | H6 - A: +10.0 [3.1, 17.8] / +10.3 [5.0, 16.9] / -0.3 [-9.1, 8.1] | `results/43_model_differences.txt` | PASS |
| Table 10 | H2 - H6: +4.4 [-0.6, 9.7] / -6.6 [-13.1, -0.9] / +10.9 [3.8, 18.8] | `results/43_model_differences.txt` | PASS |
| Table 10 | H2 - A: +14.4 [8.4, 20.9] / +3.8 [-0.6, 8.4] / +10.6 [3.4, 18.1] | `results/43_model_differences.txt` | PASS |
| Table 10 | H5 - A: +7.5 [2.8, 12.5] / -5.6 [-9.4, -1.6] / +13.1 [6.2, 20.0] | `results/43_model_differences.txt` | PASS |
| Table 10 | H4 - A: +8.4 [1.6, 16.2] / +6.2 [0.3, 12.5] / +2.2 [-7.8, 12.2] | `results/43_model_differences.txt` | PASS |
| Table 10 | H3 - A: +28.1 [20.3, 36.2] / +47.5 [39.1, 55.9] / -19.4 [-30.6, -7.8] | `results/43_model_differences.txt` | PASS |
| Table 10 | H3 - H2: +13.8 [8.1, 19.4] / +43.8 [34.7, 52.8] / -30.0 [-39.1, -20.9] | `results/43_model_differences.txt` | PASS |
| Table 11 | H2b - H6b: +9.1 [2.8, 15.3] / +0.3 [-2.8, 3.8] / +8.8 [2.5, 15.3] | `results/43_model_differences.txt` | PASS |
| Table 11 | H6b - A: -5.6 [-13.8, 2.5] / +4.7 [-1.9, 11.9] / -10.3 [-21.2, 0.0] | `results/43_model_differences.txt` | PASS |
| Table 11 | H2b - A: +3.4 [-5.3, 11.6] / +5.0 [-2.8, 13.1] / -1.6 [-13.1, 9.1] | `results/43_model_differences.txt` | PASS |
| Sec. 8, Table 12 | Fanar exact rerun: +59.1 [48.2, 69.6] | `results/50_robustness.txt` | PASS |
| Sec. 8, Table 12 | Fanar reworded system instruction: +57.7 [47.0, 68.3] | `results/50_robustness.txt` | PASS |
| Sec. 8, Table 12 | Fanar single user turn: +52.8 [41.0, 65.0] | `results/50_robustness.txt` | PASS |
| Table 12 | Fanar all-items rise: +51.3 [40.0, 61.9] | `results/50_robustness.txt` | PASS |
| Table 12 | Fanar all-items rise: +49.4 [38.1, 60.6] | `results/50_robustness.txt` | PASS |
| Table 12 | Fanar all-items rise: +47.5 [36.2, 59.4] | `results/50_robustness.txt` | PASS |
| Table 12 | Fanar exact 88.3% / 78.5% / 90.2%; P0 100; genitive share 96.7 / 97.9 / 97.9 | `results/50_robustness.txt` | PASS |
| Table 12 | Fanar reworded: exact 78.5%, genitive share 97.9% | `results/50_robustness.txt` | PASS |
| Table 12 | Fanar single turn: exact 90.2%, genitive share 97.9% | `results/50_robustness.txt` | PASS |
| Sec. 8 | Gemma-4 exact rerun identical in 600 of 600 | `results/50_robustness.txt` | PASS |
| Sec. 8 | Gemma-4: +31.0 [19.7, 42.6] | `results/50_robustness.txt` | PASS |
| Sec. 8 | Gemma-4: +26.5 [15.6, 37.7] | `results/50_robustness.txt` | PASS |
| Sec. 8 | Gemma-4: +23.5 [13.6, 34.7] | `results/50_robustness.txt` | PASS |
| Sec. 8 | Gemma-4 all-items rise +30.0, +25.6, +22.5 | `results/50_robustness.txt` | PASS |
| Sec. 8 | Gemma-4 all-items rise +25.6 | `results/50_robustness.txt` | PASS |
| Sec. 8 | Gemma-4 all-items rise +22.5 | `results/50_robustness.txt` | PASS |
| Sec. 8 | Gemma-4: 82-87% of P1/P2 errors genitive (unscorable counted as errors) | `results/50_robustness.txt` | PASS |
| Sec. 8 | Gemma-4: 82-87% (upper end) | `results/50_robustness.txt` | PASS |
| Sec. 8 | Gemma-4 sentence-level exact reproduction 93.8-95.8% | `results/50_robustness.txt` | PASS |
| Sec. 8 | Qwen2.5-32B passes competence: P0 98.2% (accusative + nominative frames) | `results/22_error_share.txt` | PASS |
| Sec. 8 | Qwen over all items: +43.8 [34.4, 52.5] | `results/21_fullsample.txt` | PASS |
| Sec. 8 | Qwen: 82 preserved pairs (31 families), 2.4% -> 61.0%, +58.5 [47.4, 68.5] | `results/51_qwen_preserved.txt` | PASS |
| Sec. 8 | Qwen: all 23 preserved g1 pairs stay correct | `results/51_qwen_preserved.txt` | PASS |
| Sec. 8 | Qwen: exact 32%, adjective scorable 83% | `results/51_qwen_preserved.txt` | PASS |
| Sec. 8 | Qwen: text up to the adjective preserved in 67.5-71.5% of items in each condition | `results/51_qwen_preserved.txt` | PASS |
| Secs. 8, 10.4 | Qwen: 57.7% wrong genitives when naming the head (82/142), 88.2% (30/34) naming the nearer noun | `results/31_probe_summary.txt` | PASS |
| Sec. 3.1 | LLM set 1,430 distinct among 1,440; full set 19,560 among 20,700; all duplicates P0 | `results/53_duplicates.txt` | PASS |
| Sec. 3.1 | full set 19,560 distinct among 20,700 | `results/53_duplicates.txt` | PASS |
| Sec. 3.1 | four affected families | `results/53_duplicates.txt` | PASS |
| Sec. 3.1 | Fanar without them: +49.7 [41.8, 57.9] instead of +48.4; conditional drop +57.8 instead of +57.7 | `results/53_duplicates.txt` | PASS |
| Sec. 3.1 | Gemma-4-E4B without them: +29.6 [22.0, 37.5] instead of +32.8 | `results/53_duplicates.txt` | PASS |
| Sec. 3.1 | P2 mean log-probability per token -4.45, against -4.12 to -4.16 for P0 and P1 | `results/52_plausibility.txt` | PASS |
| Table 2 | Fanar thirds: +51.9 [38.0, 65.7] / +54.8 [42.3, 67.3] / +38.9 [25.9, 52.8] | `results/52_plausibility.txt` | PASS |
| Table 2 | Gemma-4-E4B thirds: +22.2 [11.1, 34.3] / +35.6 [24.0, 48.1] / +40.7 [25.9, 56.5] | `results/52_plausibility.txt` | PASS |
| Table 2 | Gemma-4-E4B-Arabic thirds: +36.1 [22.2, 50.9] / +53.8 [40.4, 66.3] / +51.9 [37.0, 67.6] | `results/52_plausibility.txt` | PASS |
| Sec. 3.1 | P2 lower vs upper half by probability: Fanar 60.6% vs 36.9% | `results/52_plausibility.txt` | PASS |
| Sec. 3.1 | P2 lower vs upper half: Gemma-4-E4B 43.8% vs 23.1% | `results/52_plausibility.txt` | PASS |
| Sec. 5 | Gemma-4-E4B-Arabic minus base: +20.1 [14.8, 25.7] | `results/24_adaptation.txt` | PASS |
| Sec. 5 | SILMA minus gemma-2-9b: -3.4 [-15.4, 10.2] | `results/24_adaptation.txt` | PASS |
| Sec. 5 | Fanar minus gemma-2-9b: -0.8 [-10.4, 9.6] | `results/24_adaptation.txt` | PASS |
| Secs. 9, 9.1 | rule validation: 88.4% of 353 distant items; 97.5% of 158 with the cue | `results/60_rule_validation.txt` | PASS |
| Secs. 9, 9.1 | 97.5% of the 158 with an agreement cue | `results/60_rule_validation.txt` | PASS |
| Sec. 9 | adjacent items 95.9% (2,381); case matches the tree in all items | `results/60_rule_validation.txt` | PASS |
| Sec. 9 | intervening nouns identified correctly in 98.3%; tree attaches to intervening noun in 10.5% | `results/60_rule_validation.txt` | PASS |
| Sec. 9 | recall 65% (282/434) | `results/60_rule_validation.txt` | PASS |
| Sec. 9.1, Table 13 | WikiNews 393 lines, 16.2k words, 28 (16), 133 | `results/62_benchmarks.txt` | PASS |
| Sec. 9.1, Table 13 | SadeedDiac-25 new MSA part 454 lines, 21.8k words, 6 (2), 152 | `results/62_benchmarks.txt` | PASS |
| Sec. 9.1, Table 13 | CATT test set 742 lines, 11.2k words, 8 (6), 127 | `results/62_benchmarks.txt` | PASS |
| Secs. 9, 9.1 | 146 SadeedDiac-25 MSA examples taken from WikiNews; 98% of their 6-grams occur in WikiNews | `results/62_benchmarks.txt` | PASS |
| Sec. 9.1 | distant set: 266 items in 263 sentences of at most 60 words; 126 with the cue | `results/61_natural_set.txt` | PASS |
| Sec. 9.1 | 212 nominative, 54 accusative; 228 control sentences | `results/61_natural_set.txt` | PASS |
| Sec. 9.1 | 276 adjacent items in control sentences (64 + 212) | `results/61_natural_set.txt` | PASS |
| Sec. 9.1 | 491 sentences, 16.1k words | `results/61_natural_set.txt` | PASS |
| Sec. 9.1 | natural set regenerated byte-identically | `results/61_data_identity.txt` | PASS |
| Secs. 9, 9.1 | no triple, one (head, adjective) pair, seven (head, intervening noun) pairs; no shared sentence | `results/63_lexicon_overlap.txt` | PASS |
| Secs. 9, 9.1 | no natural sentence equals a generated one | `results/63_lexicon_overlap.txt` | PASS |
| Table 14 | CATT EO 28.8 / 1.3 / +27.5 [21.5, 33.6] / 222 / 281 | `results/65_natural_diacritizers.txt` | PASS |
| Table 14 | Mishkal 46.7 / 0.6 / +46.0 [38.0, 54.7] / 150 / 168 | `results/65_natural_diacritizers.txt` | PASS |
| Table 14 | Fanar 17.8 / 0.0 / +17.8 [12.9, 22.9] / 247 / 320 | `results/64_natural_llms.txt` | PASS |
| Table 14 | Gemma-4-E4B 22.8 / 0.0 / +22.8 [17.4, 28.3] / 250 / 324 | `results/64_natural_llms.txt` | PASS |
| Sec. 9.2 | adjective scorable in 95.6-100% of items in every group (lower end, Gemma) | `results/64_natural_llms.txt` | PASS |
| Sec. 9.2 | adjective scorable (upper end, Fanar) | `results/64_natural_llms.txt` | PASS |
| Secs. 9, 9.2 | all items: Fanar +17.9, Gemma +24.2 | `results/64_natural_llms.txt` | PASS |
| Secs. 9, 9.2 | cue only: Fanar +15.1 [8.7, 22.4] | `results/64_natural_llms.txt` | PASS |
| Secs. 9, 9.2 | cue only: Gemma +17.4 [10.7, 24.8] | `results/64_natural_llms.txt` | PASS |
| Secs. 9, 9.2 | without lexicon-overlap items: Fanar +17.9 [12.9, 23.1] | `results/64_natural_llms.txt` | PASS |
| Secs. 9, 9.2 | without lexicon-overlap items: Gemma +21.1 [16.0, 26.4] | `results/64_natural_llms.txt` | PASS |
| Secs. 9, 9.2 | adjacent from the distant sentences only: Fanar +17.8 [13.0, 22.8] | `results/64_natural_llms.txt` | PASS |
| Secs. 9, 9.2 | adjacent from the distant sentences only: Gemma +22.8 [17.7, 28.2] | `results/64_natural_llms.txt` | PASS |
| Sec. 9 | nominative only: Fanar +10.8 [6.2, 15.3]; Gemma +19.4 [13.9, 25.3] | `results/64_natural_llms.txt` | PASS |
| Sec. 9 | nominative only: Gemma +19.4 [13.9, 25.3] | `results/64_natural_llms.txt` | PASS |
| Sec. 9 | accusative only: Fanar +44.2 [31.5, 57.1] | `results/64_natural_llms.txt` | PASS |
| Sec. 9 | accusative only: Gemma +36.7 [24.4, 50.0] | `results/64_natural_llms.txt` | PASS |
| Secs. 9, 9.2 | preserved phrases: Fanar +17.9 [13.0, 23.2] (240 / 316); 255 of 266 and 339 of 344 kept | `results/66_phrase_preservation_and_case_gap.txt` | PASS |
| Sec. 9 | preserved phrases, conditional: Fanar +17.9 [13.0, 23.2] (240 / 316) | `results/66_phrase_preservation_and_case_gap.txt` | PASS |
| Sec. 9 | preserved phrases, all: Fanar +18.0 [12.7, 23.5] | `results/66_phrase_preservation_and_case_gap.txt` | PASS |
| Secs. 9, 9.2 | preserved phrases: Gemma 254 and 333 kept; +22.8 [17.5, 28.5] (241 / 315) | `results/66_phrase_preservation_and_case_gap.txt` | PASS |
| Sec. 9 | preserved phrases, conditional: Gemma +22.8 [17.5, 28.5] (241 / 315) | `results/66_phrase_preservation_and_case_gap.txt` | PASS |
| Sec. 9 | preserved phrases, all: Gemma +23.4 [17.7, 29.3] | `results/66_phrase_preservation_and_case_gap.txt` | PASS |
| Secs. 9, 10.6 | accusative gap exceeds nominative gap by 33.5 [19.9, 47.0] (Fanar) | `results/66_phrase_preservation_and_case_gap.txt` | PASS |
| Secs. 9, 10.6 | ... and 17.3 [3.3, 32.0] (Gemma-4) | `results/66_phrase_preservation_and_case_gap.txt` | PASS |
| Sec. 9.2 | Qwen: adjective scorable in 85.1-94.1% of items per group | `results/64_natural_llms.txt` | PASS |
| Sec. 9.2 | Qwen: 33.3% vs 2.4%, +31.0 [24.5, 37.5] (231 / 254) | `results/64_natural_llms.txt` | PASS |
| Sec. 9.2 | Qwen preserved phrases: +35.4 [27.6, 43.1] (165 / 223) | `results/66_phrase_preservation_and_case_gap.txt` | PASS |
| Sec. 9 | Qwen: whole phrase survives in 68.0% of distant and 74.7% of adjacent items | `results/66_phrase_preservation_and_case_gap.txt` | PASS |
| Sec. 9 | Qwen all items +25.1 [18.6, 31.8] | `results/64_natural_llms.txt` | PASS |
| Sec. 9 | Qwen cue only +16.5 [9.2, 24.4] | `results/64_natural_llms.txt` | PASS |
| Sec. 9 | Qwen accusative +53.9, nominative +26.5 | `results/64_natural_llms.txt` | PASS |
| Sec. 9 | Qwen nominative +26.5 | `results/64_natural_llms.txt` | PASS |
| Secs. 9, 9.2 | Command R+ +46.3 [28.5, 65.0] | `results/67_published_outputs.txt` | PASS |
| Sec. 9 | CATT EO +38.3 [21.2, 54.9] | `results/67_published_outputs.txt` | PASS |
| Sec. 9 | Farasa +80.9 [66.4, 92.9] | `results/67_published_outputs.txt` | PASS |
| Sec. 9 | GPT-4 makes no such error on WikiNews (0 of 28) | `results/67_published_outputs.txt` | PASS |
| Sec. 9 | GPT-4 gives the genitive to 2 of 7 distant adjectives on the CATT test set | `results/67_published_outputs.txt` | PASS |
| Sec. 9 | GPT-4 WikiNews output identical to gold in 97.9% of words | `results/62_benchmarks.txt` | PASS |
| Sec. 9 | GPT-4 on the CATT test set: 61.6% | `results/62_benchmarks.txt` | PASS |
| Sec. 9 | other systems on WikiNews: 1-80% (upper end) | `results/62_benchmarks.txt` | PASS |
| Sec. 9 | other systems on WikiNews: 1-80% (lower end) | `results/62_benchmarks.txt` | PASS |
| Sec. 9 | published samples are small: 22-35 distant items per system | `results/67_published_outputs.txt` | PASS |
| Sec. 9 | ... upper end 35 | `results/67_published_outputs.txt` | PASS |
| Secs. 9, 10.2 | within sentence (62 sentences with both kinds; exploratory): Fanar +17.2 [8.2, 27.6] | `results/68_within_sentence.txt` | PASS |
| Secs. 9, 10.2 | within sentence: Gemma-4 +22.6 [12.7, 33.9] | `results/68_within_sentence.txt` | PASS |
| Sec. 9 | within sentence: Qwen +24.1 [8.9, 39.6] | `results/68_within_sentence.txt` | PASS |

## Statements not produced by the analysis scripts

| Paper location | Statement | Source |
|---|---|---|
| Sec. 4 and Limitations | Gemma-4 used CPU fp32 after the MPS diagnostics. The archived fp32 log shows loops on 5/6 MPS cases and none on CPU, with all six CPU inputs reproduced at the word level | results/reviewer_provenance.md contains the contemporaneous diagnostic excerpt. src/llm_eval/gen_flags.json records the runtime choice. Other model settings are documented in src/llm_eval/run_logs. |
| Sec. 4 | Gemma-4: the template call requested enable_thinking=False first. The historical per-item effective path could not be verified | src/llm_eval/run_hf_eval.py and the archived diagnostic prompt in results/reviewer_provenance.md. The original tokenizer snapshot is absent from the available study records. |
| Historical record, withdrawn from Sec. 3.1 | Preliminary BERT tally: 12 of 20 adjective cases reported clear, four ambiguous and four without recoverable classifications | Earlier author-only summary. Withdrawn from the revised manuscript and its conclusions. The separate independent audit appears in Secs. 3.1 and 9.3 and Online Resource 2. See results/reviewer_provenance.md. |
| Limitations | Tashkeela2 diacritized news portion yields 39 distant adjectives after removing duplicates | Feasibility count with the extraction rule (src/nat/code/extract.py) on github.com/linuxscout/tashkeela2 (data/aljazeera); not part of the analysis, run with src/analysis/tashkeela_count.py. |
| References | model and dataset versions | README.md lists the exact Hugging Face identifiers and the pinned commits of PADT, CATT, Farasa and Sadeed. |
