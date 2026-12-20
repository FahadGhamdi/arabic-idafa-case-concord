"""Expert test: restrict to (family, frame) pairs where the model answers the attachment question correctly in BOTH
P1 (gold N1) and L1 (gold = nearer noun), so a correct P1 answer cannot come from a blanket head preference.
Then measure the produced adjective case (task A) in P1 on those same items.  Frames with an L1 cell: a1, n1 (g1 shown as control).
Usage: python pair_attach.py results_X.jsonl [...]   (needs results_X.jsonl.A.pkl beside it)"""
import sys, json, numpy as np, pandas as pd, importlib.util
spec=importlib.util.spec_from_file_location('sa','score_attach.py'); sa=importlib.util.module_from_spec(spec); spec.loader.exec_module(sa)
rng=np.random.default_rng(0)
def boot_fam(df,col):
    if len(df)==0: return 'n=0'
    f=df.fam.values; u=np.unique(f); g={x:df[col].values[f==x] for x in u}; bs=[]
    for _ in range(4000):
        s=rng.choice(u,len(u)); bs.append(np.concatenate([g[x] for x in s]).mean())
    return f'{df[col].mean()*100:.1f}% [{np.percentile(bs,2.5)*100:.1f}, {np.percentile(bs,97.5)*100:.1f}] (n={len(df)}, families={len(u)})'
for p in sys.argv[1:]:
    T=pd.DataFrame([dict(id=j['id'],ans=sa.classify(j['response'],sa.st.loc[j['id']])) for j in map(json.loads,open(p,encoding='utf8')) if j['task']=='T'])
    A=pd.read_pickle(p+'.A.pkl'); m=A.merge(T,on='id')
    w=m[m.cond.isin(['P1','L1'])].pivot_table(index=['fam','fid'],columns='cond',values=['ans','cls','n1ok','adj_found'],aggfunc='first')
    w.columns=[f'{a}_{b}' for a,b in w.columns]; w=w.reset_index()
    w['t_ok_P1']=w.ans_P1.eq('N1'); w['t_ok_L1']=w.ans_L1.eq('NEAR')
    print(f'\n######## {p.split("results_")[-1]}')
    for fids,lab in [(['a1','n1'],'a1+n1 (accusative + nominative)'),(['g1'],'g1 (genitive control)')]:
        x=w[w.fid.isin(fids)]
        print(f'  {lab}: pairs {len(x)} | attachment right in P1 {x.t_ok_P1.mean()*100:.1f}% | right in L1 {x.t_ok_L1.mean()*100:.1f}% | right in BOTH {(x.t_ok_P1&x.t_ok_L1).mean()*100:.1f}%')
        for name,sel in [('BOTH right (P1=N1, L1=near)',x.t_ok_P1&x.t_ok_L1),('P1 right only (L1 also N1: head bias)',x.t_ok_P1&x.ans_L1.eq('N1')),('P1 wrong (answers near noun)',x.ans_P1.eq('NEAR'))]:
            y=x[sel & x.n1ok_P1.astype(bool) & x.adj_found_P1.astype(bool)].copy()
            y['gen']=(y.cls_P1=='wrong genitive').astype(float); y['ok']=(y.cls_P1=='correct').astype(float)
            print(f'     {name:42s} P1 wrong genitive {boot_fam(y,"gen")} | P1 correct {y.ok.mean()*100:.1f}%' if len(y) else f'     {name}: n=0')
