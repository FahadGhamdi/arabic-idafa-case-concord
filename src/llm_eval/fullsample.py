"""Full-sample accounting (no filtering): for each model x frame x condition, every item falls in exactly one outcome.
Also the unfiltered effect: rise in P(wrong genitive) and fall in P(correct) from P0 to P1/P2 over ALL items,
with a bootstrap over whole lexical families.  Usage: python fullsample.py file.A.pkl [...]"""
import sys, numpy as np, pandas as pd
rng=np.random.default_rng(0); FR=['a1','a5','a8','n1']
def fb(d,a,b,col):
    global rng   # unfiltered difference b-a in rate of `col`, family bootstrap
    g=d[d.cond.isin([a,b])&d.fid.isin(FR)].groupby(['fam','cond'])[col].agg(['sum','count']).unstack('cond').fillna(0)
    sa,ca,sb,cb=g[('sum',a)].values,g[('count',a)].values,g[('sum',b)].values,g[('count',b)].values
    idx=rng.integers(0,len(g),(4000,len(g)))
    bs=sb[idx].sum(1)/cb[idx].sum(1)-sa[idx].sum(1)/ca[idx].sum(1)
    return f'{(sb.sum()/cb.sum()-sa.sum()/ca.sum())*100:+.1f} [{np.percentile(bs,2.5)*100:+.1f}, {np.percentile(bs,97.5)*100:+.1f}]'
for p in sys.argv[1:]:
    rng=np.random.default_rng(0)   # reseed per file so results do not depend on argument order
    d=pd.read_pickle(p); nm=p.split('results_')[-1]
    d['gen']=(d.cls=='wrong genitive').astype(int); d['ok']=(d.cls=='correct').astype(int)
    d['outcome']=np.where(~d.adj_found,'unscorable (text changed)',d.cls)
    print(f'\n######## {nm}  (N={len(d)}, exact reproduction {d.exact.mean()*100:.1f}%)')
    t=pd.crosstab([d.fid,d.cond],d.outcome,normalize='index').mul(100).round(1)
    t.insert(0,'N',d.groupby(['fid','cond']).size()); t['N1 right %']=d.groupby(['fid','cond']).n1ok.mean().mul(100).round(1)
    t['exact %']=d.groupby(['fid','cond']).exact.mean().mul(100).round(1)
    k=d[d.adj_found&d.n1ok]; t['kept n']=k.groupby(['fid','cond']).size(); t['cond. acc %']=k.groupby(['fid','cond']).ok.mean().mul(100).round(1)
    print(t.to_string())
    print('  UNFILTERED effect (accusative+nominative frames, all items):')
    for a,b in [('P0','P1'),('P0','P2')]:
        print(f'    {a}->{b}: wrong genitive {fb(d,a,b,"gen")} | correct {fb(d,a,b,"ok")}')
