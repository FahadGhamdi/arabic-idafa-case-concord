# Re-running the systems (optional)

`reproduce.sh` starts from the released raw outputs. To produce them again:

## LLMs

Requirements: `torch`, `transformers`, `accelerate`, `huggingface_hub`, the model weights, and enough memory
(Qwen2.5-32B in bfloat16 needs about 70 GB). We used an Apple M5 Max with 128 GB; `gen_flags.json` holds the device and
precision chosen for each model (Gemma-4 produced runaway repeated diacritics on the Apple GPU at every precision and
therefore runs in float32 on the CPU). Run from `src/llm_eval/`; each command appends to (and resumes) the model's
`results_*.jsonl`.

```bash
M=QCRI/Fanar-1-9B-Instruct
python run_hf_eval.py --model $M --local --tasks A,A2,T
python run_hf_eval.py --model $M --local --tasks Arep,Av1,Av2 --subset subset_robust.txt
python run_hf_eval.py --model $M --local --tasks H2,H5,H4,H3,H1,H6,H2b,H5b,H6b,H3b --subset subset_head.txt
python run_hf_eval.py --model $M --local --tasks NA --stim ../nat/natural_stimuli.tsv

M=unsloth/gemma-4-E4B-it                       # same as Fanar, without H1 and H5b
python run_hf_eval.py --model $M --local --tasks A,T
python run_hf_eval.py --model $M --local --tasks Arep,Av1,Av2 --subset subset_robust.txt
python run_hf_eval.py --model $M --local --tasks H2,H5,H4,H3,H6,H2b,H6b,H3b --subset subset_head.txt
python run_hf_eval.py --model $M --local --tasks NA --stim ../nat/natural_stimuli.tsv

python run_hf_eval.py --model noman-asif/Gemma-4-E4B-Arabic-It --local --tasks A,T
for M in unsloth/gemma-2-9b-it silma-ai/SILMA-9B-Instruct-v1.0 unsloth/llama-3-8b-Instruct; do
  python run_hf_eval.py --model $M --local --tasks A,A2,T; done
M=Qwen/Qwen2.5-32B-Instruct
python run_hf_eval.py --model $M --local --tasks L
python run_hf_eval.py --model $M --local --tasks A,T --subset subset_head.txt
python run_hf_eval.py --model $M --local --tasks NA --stim ../nat/natural_stimuli.tsv
python run_hf_eval.py --model ALLaM-AI/ALLaM-7B-Instruct-preview --local --tasks A
```

`--smoke 3` prints three outputs without writing; `diag_gen.py <model>` is the six-sentence check used to choose a
numeric setting (`auto_flags.py` writes the choice to `gen_flags.json`). `worker.py` runs a queue of such commands
(`run_logs/queue.txt` is the complete, ordered list of commands that produced the released outputs, and `run_logs/queue_done.txt` their exit codes) and keeps the machine awake.

Prompts are defined at the top of `run_hf_eval.py` (`SYS_A`, `SHOTS`, `SYS_T`, `SYS_V1`, `USR_V2`, `USR_H*`).
Token budget: 160 new tokens for the generated stimuli; `min(1024, 12 x words + 40)` for natural sentences.

## Diacritizers

* CAMeL BERT on PADT: `src/pilot/rundis.py` and `rundis_train.py` (needs `camel_data -i disambig-bert-unfactored-msa`),
  writing `dis_all.pkl` / `dis_train.pkl`.
* CATT and Mishkal on PADT: `src/pilot2/run_natural.py` (wrappers in `src/pilot2/systems.py`; CATT code and checkpoints
  from github.com/abjadai/catt placed in `src/data/catt`; Mishkal via `pip install mishkal`), writing `nat_*.pkl`.
* All three on the 20,700 controlled sentences: `src/pilot3/run.py bert,catt_eo,mishkal,catt_ed`, writing `res.pkl`.
