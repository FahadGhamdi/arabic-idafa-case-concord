# Head-information intervention experiment: Prespecified analysis plan

English translation of [the dated Arabic record](intervention-preregistration.md). The original is authoritative. The translation preserves the distinction between the original plan and the later results and amendments.

**Written before any intervention condition was run:** 12 November 2026, approximately 17:00 UTC.
**Design basis:** Combine the proposed correct-head, case-marked-head and attention controls with two additional conditions: a wrong head and a head named by the model itself.

## Research question

Why do models mark a distant adjective in an iḍāfa with the genitive even when agreement identifies its head?

- **(A) Misattachment:** The model does not identify the head.
- **(B) Failure to use the head:** The model identifies the head but does not retrieve it during production.
- **(C) Failure to transfer case:** Even when given the head and its case explicitly, the model does not assign that case to the adjective.
- **(D) Surface salience:** Any improvement comes from drawing attention to a word rather than from stating its syntactic relation.

## Items

`subset_head.txt` contains 720 items.

- 40 lexical families, those in even-numbered positions in `llm_stimuli.tsv`.
- Five frames (a1/a5/a8/n1/g1) crossed with P0/P1/P2.
- L1 additionally occurs in a1/n1/g1.
- The same fixed sample is used for all models and conditions.

## Conditions

Every condition uses the same system instruction, SYS_A, and greedy decoding.

| Code | Addition to the user message | Question |
|---|---|---|
| A (baseline) | The sentence alone, using the original run on the same items | How often does an unintended genitive occur without help? |
| H2 | “Note: The adjective ‘X’ describes ‘HEAD’.” | Is an explicit syntactic relation sufficient? |
| H5 (control) | “Note: Pay attention to the word ‘HEAD’ in the sentence.” | Does salience alone account for any improvement? |
| H4 | As in H2, with the head's final case vowel shown (e.g., «حزبَ», ‘party’ in the accusative). The adjective remains unmarked. | Do the relation and target case together help? |
| H3 | As in H2, with the wrong head: the nearer noun in P1/P2 and N1 in L1. Omitted in P0. | Does the model follow attachment information at all? |
| H1 | The model first writes “Head: …” and then the diacritized sentence. | Does having the model name the head itself help? |

The correct head is N1 in P0/P1/P2 and the nearer noun (always genitive) in L1. The English prompt wording is a gloss. The Arabic record and inference code give the wording used in the runs.

## Models

1. **Fanar-1-9B-Instruct:** MPS, bf16. Represents the pattern in which the model can identify the head despite making a case error.
2. **Gemma-4-E4B-it:** CPU, fp32. Represents the pattern in which case errors are associated with misattachment.
3. **Qwen2.5-32B-Instruct:** Include if it passes the P0 criterion and preserves the input text.

## Measures

**Primary outcome:** The proportion of adjectives with an unintended genitive in P1 and P2 combined, in the nominative and accusative frames a1/a5/a8/n1.

- All-item rate, with all items in the denominator.
- Conditional rate, with N1 correctly inflected and the adjective scorable.

**Report for every intervention condition, model, frame and experimental condition:**

- Full outcome distribution: correct, unintended genitive, another wrong vowel, no case vowel, and unscorable.
- Rate of correctly inflected N1.
- Exact reproduction rate.
- Number of items valid in both conditions being compared.

**Statistics:** Paired differences on the same items, using 4,000 bootstrap resamples clustered by lexical family. Compute differences over all items and over items valid in both conditions.

## Prespecified comparisons

**Primary**

1. **H2 − A:** Does stating the relation reduce unintended genitives?
2. **H2 − H5:** Does the relation have an effect beyond salience alone?

**Secondary**

3. **H4 − H2:** Does showing the target case add anything? Interpret cautiously because the model could copy the vowel.
4. **H3 − A:** Does wrong information increase the genitive rate in P1/P2? Does it induce the genitive in L1?
5. **H1 − A**, and, within H1, the unintended genitive rate when the model itself names N1.
6. Fanar versus Gemma-4 on **H2 − A**, the model-by-intervention interaction.

## Interpretation rules set before seeing the results

| Pattern | Interpretation |
|---|---|
| H2 significantly below A and H5, with H3 above A | (B). The model uses the relation when it is stated explicitly and fails to retrieve it spontaneously. |
| H2 approximately A and H4 approximately A (no significant difference and the lower interval bound allows less than 10 points of improvement) | (C). Failure to transfer case despite explicit information. |
| H2 approximately A and H4 below A | The model needs the target case in addition to the relation, or copies the vowel. Examine H5 and P0. |
| H5 approximately H2 and both below A | (D). A salience effect. |
| H3 approximately A | The model fails to use the attachment information in production. This supports (C) or indicates that it ignored the note. |

## Competence criteria for each intervention condition

Evaluate within each wording before interpreting the condition.

- Conditional P0 accuracy of at least 90%.
- No significant decline in the genitive-frame control (g1) relative to A.
- Exact reproduction at most 15 percentage points below A.

## Scope of the claims

- The outcome is behavioural and measures how the intervention changes the error. It does not identify an internal mechanism.
- Arabic adaptation remains a secondary comparison between the two Gemma-4 variants.

## Follow-up validation planned for the main track

1. Repeat the two primary comparisons with Qwen-32B if it passes P0.
2. Test wording robustness on half the sample, with one alternative wording of the H2 and H5 notes fixed before the run.
3. Test on an existing diacritized source using documents that were not used to build the lexicon and templates, with an automatic attachment check on a sample.

---

# Fanar-1-9B results

**Added 12 November 2026, 21:40 UTC. The preceding plan was left as written.**

**Run note.** H2/H3/H1 ran first. The first run skipped H5/H4 because the loaded code did not contain them. They were rerun with the same configuration. At the time of writing, H4 was available for half the sample (360/720).

## Results by condition

Nominative and accusative frames, P1 and P2 combined, 320 items in the full sample. Entries are percentages.

| Condition | Exact reproduction | Conditional P0 accuracy | Unintended genitive, all items | Unintended genitive, conditional | Correct, all items | Genitive control g1 |
|---|---:|---:|---:|---:|---:|---:|
| A | 87.5 | 100 | 45.6 | 50.0 | 44.7 | 92.5 |
| H5 (salience only) | 89.2 | 100 | 53.1 | 58.4 | 36.9 | 92.5 |
| H2 (correct head) | 93.1 | 99.3 | **60.0** | 63.2 | 35.0 | 94.4 |
| H4 (correct head and vowel, half sample) | 92.5 | 100 | 49.4 | 51.5 | 46.5 | 95.5 |
| H3 (wrong head) | 91.2 | — | **73.8** | 78.1 | 20.3 | 93.3 |
| H1 (model names the head first) | 58.9 | 94.6 | 57.2 | 74.4 | 23.1 | 93.8 |

**Competence.** All conditions pass the three checks except H1, for which exact reproduction falls to 58.9%. No condition shows a drop on the genitive control.

## Comparisons

Paired differences in the unintended genitive rate on the same items. Negative values indicate improvement. Bootstrap resampling is clustered by family.

| Contrast | All items | Valid under both conditions |
|---|---|---|
| **H2 − A (primary)** | **+14.4 [+8.4, +20.9]** | +13.4 [+7.7, +19.7] |
| **H2 − H5 (primary)** | **+6.9 [+1.6, +13.1]** | +4.5 [+0.0, +9.6] |
| H5 − A | +7.5 [+2.8, +12.2] | +7.8 [+3.7, +12.4] |
| H4 − H2 | −5.8 [−10.2, −1.9] | −5.5 [−10.1, −1.7] |
| H4 − A | +7.6 [−1.8, +17.4] | +5.7 [−3.0, +14.5] |
| H3 − A | +28.1 [+20.0, +35.9] | +28.5 [+20.6, +36.7] |
| H3 − H2 | +13.8 [+8.1, +19.4] | +15.7 [+10.6, +21.2] |
| H1 − A | +11.6 [+3.1, +20.3] | +23.1 [+15.0, +32.3] |
| H3 − A in L1 (genitive is correct) | Accuracy +8.8 [+3.8, +15.0] | +4.4 [+0.0, +9.5] |

**By frame** (unintended genitives, all P1/P2 items):

| Frame | A | H5 | H2 | H3 |
|---|---:|---:|---:|---:|
| a1 | 53.8 | 55.0 | 80.0 | 83.8 |
| a5 | 55.0 | 65.0 | 66.2 | 77.5 |
| a8 | 40.0 | 43.8 | 48.8 | 67.5 |
| n1 | 33.8 | 48.8 | 45.0 | 66.2 |

In every frame, giving the correct head fails to reduce the unintended genitive rate.

## Interpretation under the prespecified rules

1. **(B) is unsupported.** H2 raised the error rate relative to A, with a lower interval bound of +8.4. The interval excludes an improvement.
2. **(C) is the closest rule.** H2 gives no improvement. Showing the case vowel in H4 also gives no improvement over A (+7.6 [−1.8, +17.4]). The observed increase with the correct information goes beyond the pattern described by rule (C).
3. **(D) operates in the reverse direction.** Salience alone increases genitives (+7.5). Adding the correct relation increases them further relative to salience (+6.9).
4. **The prompt note affects the model.** The wrong head increases genitives more than the correct head (+13.8). The model follows information that favours the nearer genitive but the information favouring the distant head does not correct the error. In L1, wrongly identifying N1 as the head increased correct genitives.
5. **H1 has limited validity.** Fanar names the adjective itself as the head in most cases (174 of 219 valid items), suggesting it misunderstands the term “head modified by the adjective” in this wording. No conclusion is based on H1.

**Provisional Fanar conclusion in the dated record.** Providing explicit grammatical information about the head, even with its case, did not correct the excess genitives. In these early results, mentioning the head pushed the adjective toward the genitive and the wrong information had a larger effect than the correct information.

## Planned checks before adopting the result

1. **Alternative wording, fixed before running it at 21:35 UTC.** Place a differently worded note before the sentence. Use half the sample (`subset_head_half.txt`, 20 families, 360 items).
   - **H2b:** “‘X’ in the following sentence is an adjective modifying ‘HEAD’.” Then give the sentence and ask, “Diacritize it fully.”
   - **H5b:** “The following sentence contains the word ‘HEAD’.” Then give the sentence and ask, “Diacritize it fully.”
   - **Criterion:** Replication requires H2b − A ≥ 0 (no significant improvement) and H2b − H5b not significantly below zero.
2. Complete H4.
3. Run Gemma-4 (comparison 6) to see whether identifying the head helps a model whose error is associated with misattachment.
4. Run Qwen-32B if it can be evaluated.
