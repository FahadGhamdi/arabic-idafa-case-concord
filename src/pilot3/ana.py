import pandas as pd, numpy as np, sys
df=pd.read_pickle('res.pkl'); systems=[c[:-4] for c in df.columns if c.endswith('_out')]
rng=np.random.default_rng(0)
def boot(vals,groups,B=2000):
    g=pd.Series(vals).groupby(np.asarray(groups)); s=g.sum().values; n=g.count().values; idx=rng.integers(0,len(s),(B,len(s)))
    return np.percentile(s[idx].sum(1)/np.maximum(n[idx].sum(1),1),[2.5,97.5])
ITEM1=['n1','n2','n3','n4','a1','a2','a3','a4','g1','g2','g3','g4']
summ=[]
for s in systems:
    d=df[df[s+'_ok']].copy()
    d['ok']=d[s+'_adj']==d.gold_adj; d['n1ok']=d[s+'_n1']==d.gold_n1; d['gen']=d[s+'_adj']=='i'
    W=d.pivot_table(index=['fam','fid','frame','cell','n1','adj','g1'],columns='cond',values=['ok','n1ok','gen'],aggfunc='first').reset_index()
    W['allN1']=W[('n1ok','P0')].astype(bool)&W[('n1ok','P1')].astype(bool)&W[('n1ok','P2')].astype(bool)
    print(f'\n################ {s}  (families {d.fam.nunique()}, N1 lexemes {d.n1.nunique()}, adjectives {d.adj.nunique()})')
    print('--- ITEM 1: 12 frames (4 per case). ADJ accuracy; then conditional on N1 correct in P0,P1,P2; CIs: bootstrap clustered by N1 lexeme')
    for fr in ['a','n','g']:
        w=W[W.fid.isin(ITEM1)&(W.frame==fr)]; wk=w[w.allN1]
        raw={c:w[('ok',c)].mean()*100 for c in ['P0','P1','P2','L1']}
        ca={c:wk[('ok',c)].mean()*100 for c in ['P0','P1','P2']}; cg={c:wk[('gen',c)].mean()*100 for c in ['P0','P1','P2']}
        d01=(wk[('ok','P0')].astype(int)-wk[('ok','P1')].astype(int)); d12=(wk[('ok','P1')].astype(int)-wk[('ok','P2')].astype(int))
        c01=boot(d01.values,wk.n1.values); c12=boot(d12.values,wk.n1.values)
        print(f' case={fr}: raw P0 {raw["P0"]:.1f} P1 {raw["P1"]:.1f} P2 {raw["P2"]:.1f} LOW {raw["L1"]:.1f} | N1 acc {w[("n1ok","P1")].mean()*100:.1f} | given N1 ok (n={len(wk)}): P0 {ca["P0"]:.1f} P1 {ca["P1"]:.1f} P2 {ca["P2"]:.1f} ; P0-P1 {d01.mean()*100:.1f} [{c01[0]*100:.1f},{c01[1]*100:.1f}] ; P1-P2 {d12.mean()*100:.1f} [{c12[0]*100:.1f},{c12[1]*100:.1f}] ; wrong-gen P0 {cg["P0"]:.1f} P1 {cg["P1"]:.1f} P2 {cg["P2"]:.1f}')
        summ.append(dict(system=s,case=fr,**{'c'+k:v for k,v in ca.items()},d01=d01.mean()*100,d12=d12.mean()*100))
        if fr!='g':
            pf=wk.groupby('fid').apply(lambda z: pd.Series({'P0':z[('ok','P0')].mean()*100,'P1':z[('ok','P1')].mean()*100,'P2':z[('ok','P2')].mean()*100,'n':len(z)})).round(1)
            print('      per frame:',{k:tuple(v) for k,v in pf[['P0','P1','P2','n']].iterrows()})
            # lexical generality: per N1 lexeme with >=4 obs, share with P2 < P0
            pl=wk.groupby('n1').apply(lambda z: pd.Series({'d':z[('ok','P0')].mean()-z[('ok','P2')].mean(),'n':len(z)})); pl=pl[pl.n>=4]
            pa=wk.groupby('adj').apply(lambda z: pd.Series({'d':z[('ok','P0')].mean()-z[('ok','P2')].mean(),'n':len(z)})); pa=pa[pa.n>=4]
            pg=wk.groupby('g1').apply(lambda z: (z[('ok','P0')].mean()*100,z[('ok','P1')].mean()*100,z[('ok','P2')].mean()*100)).to_dict()
            print(f'      generality: N1 lexemes with P0-P2 drop >0: {(pl.d>0).mean()*100:.0f}% of {len(pl)} (median drop {pl.d.median()*100:.0f} pts); adjectives: {(pa.d>0).mean()*100:.0f}% of {len(pa)}; by head gender (P0,P1,P2): { {k:tuple(round(x,1) for x in v) for k,v in pg.items()} }')
    print('--- ITEM 3: case position vs. preceding nominals (given N1 correct in all three conditions)')
    for cell in ['n_none','n_pp','n_arg','a_none','a_pp','a_arg','a_inna']:
        w=W[W.cell==cell] if cell not in('n_none','a_arg') else W[W.fid.isin({'n_none':['n1','n5'],'a_arg':['a1','a4']}[cell])]
        wk=w[w.allN1]
        if len(wk)<20: print(f' {cell:7s} too few with N1 correct (n={len(wk)}; N1 acc {w[("n1ok","P1")].mean()*100:.1f})'); continue
        d02=(wk[('ok','P0')].astype(int)-wk[('ok','P2')].astype(int)); c=boot(d02.values,wk.n1.values)
        print(f' {cell:7s} frames={sorted(w.fid.unique())} N1 acc(P1) {w[("n1ok","P1")].mean()*100:5.1f} | n={len(wk):4d}: P0 {wk[("ok","P0")].mean()*100:5.1f} P1 {wk[("ok","P1")].mean()*100:5.1f} P2 {wk[("ok","P2")].mean()*100:5.1f} | P0-P2 {d02.mean()*100:5.1f} [{c[0]*100:.1f},{c[1]*100:.1f}] | wrong-gen P1 {wk[("gen","P1")].mean()*100:.1f} P2 {wk[("gen","P2")].mean()*100:.1f}')
    print('   matched frame pairs (P2 accuracy given N1 ok; same verb with/without a preceding nominal):')
    for a_,b_,lab in [('a5','a1','ناقشنا / ناقش الوزير'),('a6','a4','انتقدنا / انتقد النواب'),('a5','a7','ناقشنا / في الاجتماع ناقشنا'),('n5','n7','انتقده / الوزير انتقده'),('n1','n6','أثار / في الاجتماع أثار')]:
        x=W[(W.fid==a_)&W.allN1].set_index('fam'); y=W[(W.fid==b_)&W.allN1].set_index('fam'); k=x.index.intersection(y.index)
        if len(k)<20: print(f'    {lab}: too few common families ({len(k)})'); continue
        for c_ in ['P1','P2']:
            dd=(x.loc[k,('ok',c_)].astype(int)-y.loc[k,('ok',c_)].astype(int)); ci=boot(dd.values,x.loc[k,'n1'].values)
            print(f'    {lab:32s} {c_}: {x.loc[k,("ok",c_)].mean()*100:5.1f} vs {y.loc[k,("ok",c_)].mean()*100:5.1f}  diff {dd.mean()*100:5.1f} [{ci[0]*100:.1f},{ci[1]*100:.1f}] (n={len(k)})')
pd.DataFrame(summ).to_pickle('summary.pkl')
