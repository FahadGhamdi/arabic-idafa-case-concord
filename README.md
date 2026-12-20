# Genitive Overprediction in Arabic Iḍāfa

Code and dated analysis plans for the adjective case-concord diagnostic. The [plans](protocols/README.md) include the Arabic originals, English translations and recorded amendments. This is a code-only distribution. The separate Online Resource 1, `ESM_1_Reproduction.zip`, contains the archived inputs and outputs needed to reproduce the paper's automatic analyses.

## Reproduce the archived automatic results

1. Obtain Online Resource 1 from the article's supplementary material and extract it into a separate working directory.
2. Inside its `ESM_1_Reproduction` folder, install the pinned Python dependencies from `requirements.txt` and run `bash setup_data.sh` to fetch the required external sources.
3. Run `bash reproduce.sh` to recompute analyses from the saved system outputs. Run `python check_numbers.py` to check the tracked historical results. You can run the checker directly against the archived reports without rerunning the pipeline.
4. Appendix S2 programs in `appendix_s2/` run beside the extracted `ESM_1_Reproduction` directory. Review their README for the expected layout. See `REGENERATE.md` for optional model reruns.

[Revision provenance](results/reviewer_provenance.md) documents the withdrawal of the preliminary BERT tally and the evidence for Gemma-4's runtime settings. [NUMBERS.md](NUMBERS.md) records how these changes affect the evidence trail.

Only load saved pickle files from a trusted source. The code-only tree does not include model weights, raw model responses, corpus extracts or item-level linguistic judgments. The latter are documented in the separate journal supplement. See `LICENSE` for software licensing and third-party data notes. Downstream datasets and models retain their own terms.
