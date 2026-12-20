# formal (gender/number) disambiguation of adjective attachment, with heuristic noun gender (PADT nouns often lack Gender)
import os as _os; ROOT=_os.environ['REPRO_SRC']  # reproduction-package root (set by reproduce.sh)
import pandas as pd, numpy as np, pickle, re
df=pd.read_pickle('targets_multi.pkl'); D=pickle.load(open(ROOT+'/pilot/padt.pkl','rb'))
idx={(sp,d['id']):d for sp in D for d in D[sp]}
M={'Nom':'n','Acc':'a','Gen':'g'}; NOM=('NOUN','ADJ','PROPN')
def gn(t):
    g=t['feats'].get('Gender'); n=t['feats'].get('Number','Sing'); f=t['form']
    if g is None: g='Fem' if re.search('(ة|ات)$',f) else 'Masc'
    return g,n
def compat(adj,b):
    ag,an=gn(adj); bg,bn=gn(b)
    if bn=='Plur': return (ag=='Fem' and an=='Sing') or (an=='Plur' and ag==bg)
    if bn=='Dual': return an=='Dual' and ag==bg
    return an=='Sing' and ag==bg
A=df[(df.relb=='amod')&(df.hc==df.gc)&(df.ndiff>0)].copy()
res=[]
for i,r in A.iterrows():
    s=idx[(r.sp,r.doc)]['sents'][int(r.sid.split('#')[1])]; T=s['tok']; t=s['words'][int(r.wi)]['last']; h=T[t['head']]
    lo,hi=sorted((t['id'],h['id'])); noms=[T[k] for k in range(lo+1,hi) if T[k]['upos'] in NOM]
    res.append((all(not compat(t,b) for b in noms), compat(t,h), len(noms)))
A['dis']=[x[0] and x[1] for x in res]; A['nint']=[x[2] for x in res]
base=df[(df.relb=='amod')&(df.hc==df.gc)&(df.ndiff==0)&(df.gc!='g')]
print('amod, different-case intervener: n=%d ; formally disambiguated by gender/number (heuristic): n=%d'%(len(A),A.dis.sum()))
for s in ['camel_bert','catt_eo','catt_ed','mishkal']:
    if s+'_v' not in df: continue
    a=A[A[s+'_v'].notna()]; b=base[base[s+'_v'].notna()]
    f=lambda x:(x[s+'_v']==x.gv).mean()*100
    print(f'{s:11s} baseline non-gen amod, no diff-case intervener: {f(b):5.1f} (n={len(b)}) | attractor & formally DISAMBIGUATED: {f(a[a.dis]):5.1f} (n={a.dis.sum()}) | attractor & formally ambiguous: {f(a[~a.dis]):5.1f} (n={(~a.dis).sum()})')
A.to_pickle('amod_attr.pkl')
