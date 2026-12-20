"""Share of adjective errors that are genitive, specialized diacritizers, full controlled set (Section 5: 'For BERT,
89-97% of all errors are genitive').  Same item selection as ana.py (ITEM1 frames, head N1 correct in P0, P1 and P2)."""
import warnings, pandas as pd
warnings.filterwarnings('ignore')
df = pd.read_pickle('res.pkl')
ITEM1 = ['n1', 'n2', 'n3', 'n4', 'a1', 'a2', 'a3', 'a4', 'g1', 'g2', 'g3', 'g4']
print('\n== share of adjective errors that are genitive (head correct in P0, P1, P2)')
for s in ['bert', 'catt_eo', 'mishkal']:
    d = df[df[s + '_ok']].copy(); d['ok'] = d[s + '_adj'] == d.gold_adj; d['n1ok'] = d[s + '_n1'] == d.gold_n1; d['gen'] = d[s + '_adj'] == 'i'
    W = d.pivot_table(index=['fam', 'fid', 'frame'], columns='cond', values=['ok', 'n1ok', 'gen'], aggfunc='first').reset_index()
    W = W[W.fid.isin(ITEM1) & W[('n1ok', 'P0')].astype(bool) & W[('n1ok', 'P1')].astype(bool) & W[('n1ok', 'P2')].astype(bool)]
    for fr in ['a', 'n']:
        w = W[W.frame == fr]
        for c in ['P1', 'P2']:
            err = ~w[('ok', c)].astype(bool); g = w[('gen', c)].astype(bool)
            print(f'  {s:8s} case={fr} {c}: items {len(w)} | errors {err.sum()} | wrong genitive {g.sum()} = {g.mean()*100:.1f}% of all items, {g[err].mean()*100:.1f}% of errors')
