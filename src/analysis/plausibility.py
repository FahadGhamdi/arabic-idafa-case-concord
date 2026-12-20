"""Plausibility sensitivity (Sections 3, 3.1).
Each LLM-set sentence is scored by its per-token log-probability under Qwen2.5-32B-Instruct (task L in the Qwen
results file: lp = summed log-probability of the undiacritized sentence, ntok = number of tokens).
Families are split into thirds by the mean per-token log-probability of their P1 and P2 sentences in the accusative
and nominative frames, and the P0->P2
rise in wrong genitives (accusative + nominative frames, ALL items) is re-estimated in each third with a
family-cluster bootstrap (4,000 draws).  Pre-specified criterion: positive rise with an interval excluding zero in
the most probable third.
Usage (from src/llm_eval): python ../analysis/plausibility.py QWEN.jsonl MODEL1.jsonl [MODEL2.jsonl ...]
(each MODEL needs its scored task-A pickle MODEL.jsonl.A.pkl)."""
import sys, json, warnings, numpy as np, pandas as pd
warnings.filterwarnings('ignore')
FR = ['a1', 'a5', 'a8', 'n1']; B = 4000
st = pd.read_csv('llm_stimuli.tsv', sep='\t', dtype=str)
L = {}
for l in open(sys.argv[1], encoding='utf8'):
    j = json.loads(l)
    if j['task'] == 'L': L[j['id']] = j['lp'] / j['ntok']
st['lpt'] = st.id.map(L); st['fam'] = st.fam.astype(int)
print(f'sentences with a log-probability: {st.lpt.notna().sum()} of {len(st)}')
print('mean log-probability per token by condition:', {c: round(v, 2) for c, v in st.groupby('cond').lpt.mean().items()})
fm = st[st.cond.isin(['P1', 'P2']) & st.fid.isin(FR)].groupby('fam').lpt.mean().sort_values(ascending=False)
k = len(fm); cut = [fm.index[:round(k / 3)], fm.index[round(k / 3):round(2 * k / 3)], fm.index[round(2 * k / 3):]]
names = ['most probable third', 'middle third', 'least probable third']
print('families per third:', [len(c) for c in cut])
def rise(d, fams, rng):
    x = d[d.fid.isin(FR) & d.fam.isin(fams) & d.cond.isin(['P0', 'P2'])]
    g = x.groupby(['fam', 'cond']).gen.agg(['sum', 'count']).unstack('cond').fillna(0)
    s0, c0, s2, c2 = g[('sum', 'P0')].values, g[('count', 'P0')].values, g[('sum', 'P2')].values, g[('count', 'P2')].values
    idx = rng.integers(0, len(g), (B, len(g)))
    bs = s2[idx].sum(1) / c2[idx].sum(1) - s0[idx].sum(1) / c0[idx].sum(1)
    return f'{(s2.sum()/c2.sum()-s0.sum()/c0.sum())*100:+.1f} [{np.percentile(bs,2.5)*100:.1f}, {np.percentile(bs,97.5)*100:.1f}]'
for p in sys.argv[2:]:
    d = pd.read_pickle(p + '.A.pkl'); d['gen'] = (d.cls == 'wrong genitive').astype(float); d = d.merge(st[['id', 'lpt']], on='id')
    print(f'\n######## {p.split("results_")[-1]}')
    rng = np.random.default_rng(0)   # one generator per model, used for the three thirds in order
    print('  P0->P2 rise in wrong genitives, all items: ' + ' | '.join(f'{n}: {rise(d, c, rng)}' for n, c in zip(names, cut)))
    for cond in ['P1', 'P2']:
        x = d[d.fid.isin(FR) & (d.cond == cond)]; med = x.lpt.median()
        print(f'  {cond}: wrong genitives in the lower vs upper half by log-probability: {x[x.lpt < med].gen.mean()*100:.1f}% vs {x[x.lpt >= med].gen.mean()*100:.1f}%')
