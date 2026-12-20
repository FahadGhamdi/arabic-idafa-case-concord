"""Duplicate sentences (Sec. 3.1).  Counts distinct sentences in the LLM set and the full controlled set, locates
the duplicates, and re-estimates the main paired effects without the affected families.
Usage (from src/llm_eval): python ../analysis/duplicates.py FANAR.jsonl GEMMA4.jsonl"""
import sys, warnings, numpy as np, pandas as pd
warnings.filterwarnings('ignore')
FR = ['a1', 'a5', 'a8', 'n1']; B = 4000
st = pd.read_csv('llm_stimuli.tsv', sep='\t', dtype=str); full = pd.read_csv('../round3_stimuli.tsv', sep='\t', dtype=str)
for nm, s in [('LLM set', st), ('full controlled set', full)]:
    dup = s[s.duplicated('sent', keep=False)]
    print(f'{nm}: {s.sent.nunique()} distinct sentences among {len(s)}; duplicated sentences by condition: {dup.groupby("cond").sent.nunique().to_dict()}')
dup = st[st.duplicated('sent', keep=False)]; bad = set(dup.fam.astype(int))
print(f'LLM set: families involved in duplicates: {sorted(bad)} ({len(bad)})')
def rise(d, rng):
    x = d[d.fid.isin(FR) & d.cond.isin(['P0', 'P2'])]
    g = x.groupby(['fam', 'cond']).gen.agg(['sum', 'count']).unstack('cond').fillna(0)
    s0, c0, s2, c2 = g[('sum', 'P0')].values, g[('count', 'P0')].values, g[('sum', 'P2')].values, g[('count', 'P2')].values
    idx = rng.integers(0, len(g), (B, len(g))); bs = s2[idx].sum(1) / c2[idx].sum(1) - s0[idx].sum(1) / c0[idx].sum(1)
    return f'{(s2.sum()/c2.sum()-s0.sum()/c0.sum())*100:+.1f} [{np.percentile(bs,2.5)*100:.1f}, {np.percentile(bs,97.5)*100:.1f}]'
def cdrop(d):
    v = d[d.fid.isin(FR) & d.adj_found & d.n1ok].assign(ok=lambda z: (z.cls == 'correct').astype(float))
    u = v.pivot_table(index=['fam', 'fid'], columns='cond', values='ok', aggfunc='first').dropna(subset=['P0', 'P2'])
    return f'{(u.P0 - u.P2).mean()*100:+.1f}'
for p in sys.argv[1:]:
    d = pd.read_pickle(p + '.A.pkl'); d['gen'] = (d.cls == 'wrong genitive').astype(float)
    k = d[~d.fam.isin(bad)]
    print(f'{p.split("results_")[-1]}: wrong-genitive rise P0->P2 all items {rise(d, np.random.default_rng(0))} -> without the affected families {rise(k, np.random.default_rng(0))} | '
          f'conditional drop {cdrop(d)} -> {cdrop(k)}')
