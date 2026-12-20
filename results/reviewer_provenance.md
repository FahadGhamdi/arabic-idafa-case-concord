# Revision provenance

## Preliminary BERT tally

The earlier manuscript summarized an author-only check of 40 BERT errors. Among the 20 adjective cases, it classified 12 as clear errors and four as genuinely ambiguous. The available records contain no item-level mapping or judgments establishing the classifications of the other four. The revised manuscript withdraws this preliminary tally. Sections 3.1 and 9.3 instead report the independent, separately sampled audit, with the natural-text output round covering Fanar rather than the original BERT cases. Online Resource 2 contains the audit evidence.

## Gemma-4-E4B-it runtime

The original queue records `diag_gen.py unsloth/gemma-4-E4B-it fp32`. The excerpt below is from its contemporaneous diagnostic log, `diag_gen_fp32.log`. SHA-256 of the original log: `c77d4c73ea31461b92622de39fac961cee977d80ad27fffd633f3fa7f6d128dc`.

```text
rendered prompt: '<bos><|turn>system\nأنت مدقق لغوي. شكّل الجملة التي يرسلها المستخدم تشكيلًا كاملًا يشمل حركات أواخر الكلمات. أعد الجملة المشكولة فقط في سطر واحد، دون أي شرح ودون تغيير الكلمات أو ترتيبها.<turn|>\n<|turn>user\nأثار الحزب الوحيد جدلا واسعا<turn|>\n<|turn>model\n'
=== MPS float32 (sdpa, cache): loops 5/6, words reproduced 0/6, 21s
=== CPU float32 reference: loops 0/6, words reproduced 6/6, 34s
DECISION -> {'gemma': {'device': 'cpu', 'dtype': 'float32', 'attn_implementation': 'eager', 'generate': {}, 'tag': '_fp32cpu'}}
```

The decoded diagnostic prompt records the system, user and model turns. The log does not identify which template-call attempt produced it. Both the diagnostic and the inference code try `enable_thinking=False` first and retry without the flag if the call fails. The original tokenizer snapshot and template revision were not present in the available study files, and the per-item output records do not store the effective template path. The excerpt is evidence about the archived diagnostic, not verification of thinking mode for the main outputs. The MPS and CPU diagnostic configurations differ in backend and attention settings. These six cases document the implementation choice, not an estimate of a hardware or precision effect on the primary contrasts.
