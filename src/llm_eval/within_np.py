"""Within the same noun phrase (family x condition), across the four non-genitive carrier frames:
does the produced genitive error co-occur with a wrong attachment answer? Removes item-difficulty confounds.
Usage: python within_np.py results_X.jsonl   (needs results_X.jsonl.A.pkl)"""
import sys, json, numpy as np, pandas as pd
sys.argv=[sys.argv[0]]+sys.argv[1:]
import importlib.util
spec=importlib.util.spec_from_file_location('sa','score_attach.py'); sa=importlib.util.module_from_spec(spec); spec.loader.exec_module(sa)
p=sys.argv[1]
T=[]
for l in open(p,encoding='utf8'):
    j=json.loads(l)
    if j['task']!='T': continue
    r=sa.st.loc[j['id']]; T.append(dict(id=j['id'],ans=sa.classify(j['response'],r)))
T=pd.DataFrame(T); A=pd.read_pickle(p+'.A.pkl')
m=A.merge(T,on='id'); m=m[m.cond.isin(['P1','P2'])&m.fid.isin(['a1','a5','a8','n1'])&m.adj_found&m.n1ok]
m['gen']=(m.cls=='wrong genitive').astype(int); m['mis']=(m.ans!='N1').astype(int)
print('pooled: P(gen | attach N1) = %.1f%%, P(gen | attach not N1) = %.1f%%, n=%d'%(m[m.mis==0].gen.mean()*100,m[m.mis==1].gen.mean()*100,len(m)))
g=m.groupby(['fam','cond'])
rows=[]
for k,s in g:
    if s.mis.nunique()<2: continue
    rows.append(dict(fam=k[0],cond=k[1],d=s[s.mis==1].gen.mean()-s[s.mis==0].gen.mean(),n=len(s),
        a=((s.mis==1)&(s.gen==1)).sum(),b=((s.mis==1)&(s.gen==0)).sum(),c=((s.mis==0)&(s.gen==1)).sum(),dd=((s.mis==0)&(s.gen==0)).sum()))
R=pd.DataFrame(rows)
mh=(R.a*R.dd/R.n).sum()/(R.b*R.c/R.n).sum()
fams=R.fam.unique(); rng=np.random.default_rng(0); bs=[]
for _ in range(4000):
    f=rng.choice(fams,len(fams)); bs.append(pd.concat([R[R.fam==x] for x in f]).d.mean())
print('informative strata (NP x condition with both kinds of answer): %d, from %d families'%(len(R),len(fams)))
print('within-NP difference P(gen|misattach) - P(gen|attach N1): %+.1f pts [%+.1f, %+.1f]; Mantel-Haenszel OR %.2f'%(R.d.mean()*100,np.percentile(bs,2.5)*100,np.percentile(bs,97.5)*100,mh))
