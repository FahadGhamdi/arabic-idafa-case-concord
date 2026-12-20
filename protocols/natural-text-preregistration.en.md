# Natural-text validation: Inventory and prespecified analysis plan

English translation of [the dated Arabic record](natural-text-preregistration.md). The original is authoritative. The translation preserves the proposed procedures, recorded counts and two dated amendments.

**Date:** 13 November 2026, approximately 13:30 UTC. This plan was written **before any model output on these texts was seen**. Published outputs in the CATT repository (GPT-4, Command R+, Farasa and others) had not been opened. The plan specifies automatic evaluation. The reference is the source's gold diacritization and, when available, its dependency tree.

## 1. Extraction rule (automatic, without a syntactic parse)

Apply the rule to the gold-diacritized text using CALIMA-MSA, the morphological analyzer in CAMeL Tools.

- **Distant adjective:** `H G1 [G2] ADJ`.
  - **H:** A noun without the definite article, an attached pronoun or a preposition. Its gold case is nominative or accusative.
  - **G:** Genitive nouns. The final one is definite, with the article, a proper name or an attached pronoun.
  - **ADJ:** An adjective with the definite article and the same gold case as H.
- **Adjacent adjective:** A noun with the definite article and nominative or accusative case, immediately followed by an adjective with the definite article in the same case.
- **Adjective restrictions:** The case must be marked by a vowel distinguishable from the genitive. Exclude adjectives ending in `-īn`, `-ūn` or `-ān`, and those ending in `-āt` in the accusative.
- **Excluded candidates for H:** Forms that can be read as a particle or verb with the same vowels, such as «أنّ» (‘that’), «إنّ» (‘indeed’) and «تناولَ» (‘took’ or ‘discussed’).
- **Agreement cue:** The adjective agrees with H in gender and number and with none of the intervening nouns. Apply the distinction between human and non-human plurals.

## 2. Validation against PADT

Apply the rule to diacritized text alone across the three PADT splits, then compare it with the gold tree.

| Type | Items | Tree assigns H as the adjective's head | Tree case agrees with case read from diacritics |
|---|---:|---:|---:|
| Adjacent | 2,381 | 95.9% | 100% |
| Distant (all) | 353 | 88.4% | 100% |
| Distant with agreement cue | 158 | **97.5%** | 100% |

- The intervening nouns are identified correctly in 98.3% of items.
- In 10.5% of distant items, the tree attaches the adjective to the intervening noun even though the gold case ending agrees with H. Examples include «وزيرُ الدفاعِ الأمريكيُّ» (‘the American minister of defence’) and «وكالةُ الأمنِ القوميُّ» (‘the National Security Agency’, as rendered in the record). The tree and diacritics conflict. Resolving the conflict requires a human judgment, so these items are excluded from the primary set.
- **Recall:** 282/434 (65%) relative to a tree-defined set of definite nominative or accusative adjectives separated from their heads by one to three genitive nouns.

## 3. Inventory of publicly available diacritized sources

| Source | Lines | Words | Distant (with cue) | Adjacent |
|---|---:|---:|---:|---:|
| WikiNews (Darwish et al., 2017) | 393 | 16.2k | 28 (16) | 133 |
| SadeedDiac-25, new MSA portion | 454 | 21.9k | 6 (2) | 152 |
| CATT test set | 742 | 11.2k | 8 (6) | 127 |

- **Source overlap measured with 6-grams:** The 146 SadeedDiac-25 examples taken from WikiNews show 95% overlap and were excluded. The new MSA portion of SadeedDiac-25 and the CATT test set overlap neither with WikiNews nor with each other. The Classical Arabic portion of SadeedDiac-25 (Fadel) is out of scope.
- The three sources together supply only 42 distant items, 24 with an agreement cue. None supplies enough for the primary test. The construction is too sparse in these benchmarks for the aggregate diacritic error rate (DER) to reveal the problem.

## 4. Prespecified choice of primary source

**Use PADT across all three splits.** It is the only available MSA source that combines gold diacritization with enough items. Check case against the diacritics and the head against the dependency tree.

**Distant sentences**

- 263 sentences at most 60 words long.
- 266 distant items with agreement between diacritics and tree: 212 nominative and 54 accusative. Of these, 126 have the agreement cue.
- The same sentences contain 68 adjacent items.

**Control sentences**

- 228 sentences from the same documents, sampled with seed 7.
- These contain only adjacent items: 212 nominative and 64 accusative.
- Sample so that each case has at least as many adjacent items as distant ones.

**Model input:** The undiacritized surface text with original punctuation. In total, 491 sentences and 16.1k words.

## 5. Models and task

- **Primary:** Fanar and Gemma-4 using task A, the same zero-shot prompt.
- **Secondary if time permits:** Gemma-4-Ar using task A and any models requiring demonstrations using task A2.
- **Specialized diacritizers:** Rescore existing PADT outputs on the same items.
- **Generation cap:** 12 tokens per input word plus 40, with a maximum of 1,024.

## 6. Scoring and statistics

- **Alignment.** Remove diacritics and normalize alif, hamza, yāʾ and tāʾ marbūṭa. Align the output words to the input with sequence matching. Score the adjective only when its normalized word matches the input. Outcomes are correct, genitive conflicting with the reference, another vowel, no case vowel, or unscorable.
- **Primary outcome.** Genitive rate on the adjective. Compute an unfiltered rate over all items, with unscorable items counted as non-genitive errors, and a conditional rate restricted to outputs with the correct head case.
- **Primary contrast.** Distant minus adjacent genitive rate. Compute within case (nominative or accusative), then weight by the number of distant items in each case. Use 4,000 bootstrap resamples clustered by **document** for 95% confidence intervals.
- **Recorded prediction.** A positive conditional contrast with an interval excluding zero for both Fanar and Gemma-4.
- **Secondary analyses.** Restrict to items with an agreement cue or restrict the adjacent comparison to adjectives in the distant sentences themselves.

## 7. Independent secondary set (descriptive)

- 42 distant items from the three public sources, selected using the rule alone. On PADT its accuracy is 88–97%.
- Apply the same scoring to published outputs from the CATT repository on WikiNews and the CATT test set, including GPT-4 and Command R+.
- The set is small and is reported descriptively with confidence intervals.

## Amendment 1 (13 November, approximately 17:15 UTC, before any LLM output on PADT)

Added in response to the expert's tenth comment.

**Final evidence counts**

- 266 distant adjectives, 212 nominative and 54 accusative, including 126 with the agreement cue.
- 344 adjacent adjectives, comprising 68 in the distant sentences and 276 in controls. There are 254 nominative and 90 accusative adjectives.
- There are no genitive targets. The comparison is entirely within the nominative and accusative cases.

**Independence from the template lexicon**

- The lexicon was built from pairs occurring in all three splits of PADT. No documents were held out.
- Overlap between the 266 natural distant items and the 300 template families is small: zero head–intervener–adjective triples, one head–adjective pair, and seven head–intervener pairs. No natural sentence equals a generated sentence.
- **Description used in the study:** Naturally occurring, non-generated sentences from the corpus that supplied the lexicon, with almost no lexical overlap. The documents were not held out.
- **Prespecified sensitivity analysis:** Repeat the primary analysis after excluding the eight items that share a lexical pair with the templates.

**Text preservation**

- For each group (distant, adjacent within distant sentences, and adjacent controls), report the percentage of scorable adjectives and the percentage of exact sentence matches.
- If adjective scorability differs by more than 10 points between distant and adjacent items, report the unfiltered outcome first.

## Amendment 2 (13 November, approximately 17:30 UTC, before any output on PADT)

- Add **Qwen2.5-32B** as a secondary model for the same NA task. It was added to the queue after Gemma-4 and before AceGPT to test the direction of the effect outside the Gemma lineage.
- Apply the analysis specified for the two primary models.
- Treat Qwen as secondary and descriptive. Its outcome does not determine the submission decision.
- If Qwen adjective scorability is below 70% in any group, report the unfiltered result first and note the limitation.
- Gemma-4-Ar is deliberately omitted because it comes from the same lineage.
