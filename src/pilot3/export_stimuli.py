"""Write the generated controlled stimuli (stim.pkl from gen.py) in the released TSV format and check that they are
identical to the released files: round3_stimuli.tsv (full controlled set, 20,700 sentences) and that every sentence of
the LLM set (llm_eval/llm_stimuli.tsv: 80 families x 5 frames, sampled once from the 300 families) is the generated
sentence for its (family, frame, condition)."""
import os as _os; ROOT = _os.environ['REPRO_SRC']
import hashlib, pandas as pd
df = pd.read_pickle('stim.pkl').reset_index(drop=True); df.insert(0, 'id', range(len(df)))
cols = ['id', 'fam', 'fid', 'cell', 'frame', 'cond', 'g1', 'n1', 'n2', 'adj', 'sent', 'i_n1', 'i_adj', 'gold_n1', 'gold_adj']
df[cols].to_csv('round3_stimuli.regenerated.tsv', sep='\t', index=False)
md5 = lambda f: hashlib.md5(open(f, 'rb').read()).hexdigest()
a, b = md5('round3_stimuli.regenerated.tsv'), md5(ROOT + '/round3_stimuli.tsv')
print(f'full controlled set: {len(df)} sentences, {df.fam.nunique()} families, {df.fid.nunique()} frames | regenerated file identical to the released round3_stimuli.tsv: {a == b} ({a})')
L = pd.read_csv(ROOT + '/llm_eval/llm_stimuli.tsv', sep='\t', dtype=str); R = df.astype(str)
m = L.merge(R, on=['fam', 'fid', 'cond'], suffixes=('', '_g'))
print(f'LLM set: {len(L)} sentences, {L.fam.nunique()} families, frames {sorted(L.fid.unique())} | identical to the generated sentence: {(m.sent == m.sent_g).sum()} of {len(L)}')
print('LLM set conditions per frame:', {k: sorted(v) for k, v in L.groupby('fid').cond.unique().items()})
