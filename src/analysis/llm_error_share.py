"""Share of P1/P2 errors that are genitive (Table 5, Section 5): among items in the accusative and nominative frames
whose head case is right and whose adjective is scorable, the share of wrong adjective endings that are genitive.
Also: conditional P0 accuracy per frame (competence criterion).  Usage: python llm_error_share.py X.pkl [...]"""
import sys, warnings, pandas as pd
warnings.filterwarnings('ignore')
FR = ['a1', 'a5', 'a8', 'n1']
for p in sys.argv[1:]:
    d = pd.read_pickle(p); x = d[d.fid.isin(FR) & d.cond.isin(['P1', 'P2']) & d.adj_found & d.n1ok]
    e = x[x.cls != 'correct']
    p0 = d[(d.cond == 'P0') & d.adj_found & d.n1ok].groupby('fid').cls.apply(lambda c: (c == 'correct').mean() * 100)
    print(f'{p.split("results_")[-1]:60s} genitive share of P1/P2 errors {(e.cls=="wrong genitive").mean()*100:5.1f}% (errors n={len(e)}) | '
          f'conditional P0 accuracy by frame: ' + ', '.join(f'{k} {v:.1f}' for k, v in p0.items()) + f' (min {p0.min():.1f}, max {p0.max():.1f})'
          + f' | pooled P0 accuracy, accusative + nominative frames: {(d[d.fid.isin(FR) & (d.cond == "P0") & d.adj_found & d.n1ok].cls == "correct").mean()*100:.1f}%')
