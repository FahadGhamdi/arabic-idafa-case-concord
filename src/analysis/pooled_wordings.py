"""Exploratory (not pre-registered), Sec. 7: the relation-vs-matched contrast averaged over the two wordings,
((H2 - H6) + (H2b - H6b)) / 2 per item, Fanar, wrong genitive, P1+P2, frames a1/a5/a8/n1, all 320 items;
family-cluster bootstrap (4,000).  Run from src/llm_eval."""
import warnings, numpy as np, pandas as pd
warnings.filterwarnings('ignore')
FR = ['a1', 'a5', 'a8', 'n1']; ids = set(int(x) for x in open('subset_head.txt').read().split())
p = 'partial/results_QCRI_Fanar-1-9B-Instruct_bf16mps.jsonl'
def g(t):
    d = pd.read_pickle(f'{p}.{t}.pkl'); d = d[d.id.astype(int).isin(ids) & d.fid.isin(FR) & d.cond.isin(['P1', 'P2'])]
    return d.assign(gen=(d.cls == 'wrong genitive').astype(float)).set_index('id')[['fam', 'gen']]
x = g('H2').join(g('H6').gen.rename('h6')).join(g('H2b').gen.rename('h2b')).join(g('H6b').gen.rename('h6b'))
v = (((x.gen - x.h6) + (x.h2b - x.h6b)) / 2).values; fam = x.fam.values
u = np.unique(fam); rng = np.random.default_rng(0); idx = rng.integers(0, len(u), (4000, len(u)))
S = np.array([v[fam == f].sum() for f in u]); C = np.array([(fam == f).sum() for f in u]); m = S[idx].sum(1) / C[idx].sum(1)
print(f'Fanar, relation vs matched words averaged over both wordings: {v.mean()*100:+.1f} [{np.percentile(m,2.5)*100:.1f}, {np.percentile(m,97.5)*100:.1f}] (n={len(v)})')
