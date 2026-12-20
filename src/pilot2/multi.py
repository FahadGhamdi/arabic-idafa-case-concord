import pandas as pd, numpy as np, pickle, glob, sys, warnings; warnings.filterwarnings('ignore')
import os as _os; sys.path.insert(0,_os.path.dirname(_os.path.abspath(__file__)))
import re
DIAC='ًٌٍَُِّْٰ'
def ending(w):
    w=w.replace('ـ','')
    if re.search(r'ً[اى]?$|[اى]ً$',w): return 'a'
    t=''
    for ch in reversed(w):
        if ch in DIAC: t=ch+t
        else: break
    for ch,v in [('ٌ','u'),('ُ','u'),('ٍ','i'),('ِ','i'),('َ','a'),('ْ','o')]:
        if ch in t: return v
    return ''
from reg import run as logit
df=pd.read_pickle('targets.pkl')
V={'n':'u','a':'a','g':'i'}
systems={'camel_bert':None}
df['camel_bert_v']=df.bert_v
for name in ['catt_eo','catt_ed','mishkal']:
    R={}
    for f in glob.glob(f'nat_{name}_*.pkl'): R.update(pickle.load(open(f,'rb')))
    if not R: continue
    keys=list(zip(df.sp,df.doc,df.sid.str.split('#').str[1].astype(int)))
    def get(k,i):
        if i is None or i!=i: return None
        r=R.get(k); 
        if r is None: return None
        w=r[int(i)]; return ending(w) if w else None
    df[name+'_v']=[get(k,i) for k,i in zip(keys,df.wi)]; df[name+'_hv']=[get(k,i) for k,i in zip(keys,df.hwi)]
    systems[name]=1; print(name,'coverage of targets: %.3f'%df[name+'_v'].notna().mean())
df['cond']=np.where(df.ndiff>0,'diff',np.where(df.nsame>0,'same','none'))
rng=np.random.default_rng(0)
def cboot(x,ok,a,b,B=2000):
    t=x.assign(ok=ok)[x.cond.isin([a,b])].groupby(['doc','cond']).ok.agg(['sum','size']).unstack('cond').reindex(x.doc.unique()).fillna(0)
    sa,na,sb,nb=[t[(k,c)].values for k,c in [('sum',a),('size',a),('sum',b),('size',b)]]
    idx=rng.integers(0,len(t),(B,len(t))); d=sa[idx].sum(1)/np.maximum(na[idx].sum(1),1)-sb[idx].sum(1)/np.maximum(nb[idx].sum(1),1)
    return np.percentile(d,[2.5,97.5])
out=[]
for s in systems:
    X=df[df[s+'_v'].notna()].copy(); X['ok']=(X[s+'_v']==X.gv)
    Cc=X[X.relb.isin(['amod','conj'])&(X.hc==X.gc)]; Ss=X[X.relb.isin(['nsubj','obj','obl'])]
    print(f'\n################ {s}: overall case-ending accuracy on all {len(X)} targets = {X.ok.mean()*100:.1f}%')
    for nm,Y in [('concord (amod+conj)',Cc),('  amod',Cc[Cc.relb=='amod']),('  conj',Cc[Cc.relb=='conj']),('  concord, non-genitive targets',Cc[Cc.gc!='g']),('structural (nsubj/obj/obl)',Ss)]:
        m=Y.groupby('cond').ok.agg(['size','mean']); 
        e1=m.loc['none','mean']-m.loc['diff','mean']; e2=m.loc['same','mean']-m.loc['diff','mean']; c1=cboot(Y,Y.ok,'none','diff'); c2=cboot(Y,Y.ok,'same','diff')
        try: lg=logit(Y,'ok',nm,quiet=True)['diff']
        except Exception as ex: lg=(np.nan,)*4
        print(f'{nm:32s} none {m.loc["none","mean"]*100:5.1f} (n={int(m.loc["none","size"])}) | same {m.loc["same","mean"]*100:5.1f} (n={int(m.loc["same","size"])}) | diff {m.loc["diff","mean"]*100:5.1f} (n={int(m.loc["diff","size"])}) | none-diff {e1*100:5.1f} [{c1[0]*100:.1f},{c1[1]*100:.1f}] | same-diff {e2*100:5.1f} [{c2[0]*100:.1f},{c2[1]*100:.1f}] | adj.OR(diff)={lg[0]:.2f} [{lg[1]:.2f},{lg[2]:.2f}]')
        out.append(dict(system=s,set=nm.strip(),none=m.loc['none','mean'],same=m.loc['same','mean'],diff=m.loc['diff','mean'],n_diff=int(m.loc['diff','size']),none_diff=e1,nd_lo=c1[0],nd_hi=c1[1],same_diff=e2,sd_lo=c2[0],sd_hi=c2[1],OR=lg[0],OR_lo=lg[1],OR_hi=lg[2]))
    # within-case cells
    t=Cc.groupby(['relb','gc','cond']).ok.agg(['size','mean']).round(3).unstack('cond'); print(t.to_string())
    # mechanism
    E=Cc[(Cc.cond=='diff')&(~Cc.ok)&Cc[s+'_v'].isin(list('uai'))&Cc.nearc.notna()].copy(); E['nv']=E.nearc.map(V)
    N=Cc[(Cc.cond!='diff')&(~Cc.ok)&Cc[s+'_v'].isin(list('uai'))]; pb=N.groupby('gv')[s+'_v'].value_counts(normalize=True)
    E2=E[E.nv!=E.gv]; exp=np.mean([pb.get((g,c),0.0) for g,c in zip(E2.gv,E2.nv)])
    print(f'mechanism: attractor-condition errors with nearest!=gold: n={len(E2)}; pred==nearest nominal vowel: {(E2[s+"_v"]==E2.nv).mean():.3f} ; expected from no-attractor error directions: {exp:.3f}')
    for nc in ['i','u','a']:
        e=E2[E2.nv==nc]
        if len(e)>=15: print(f'    nearest vowel={nc}: n={len(e)} observed {(e[s+"_v"]==e.nv).mean():.3f} expected {np.mean([pb.get((g,nc),0.0) for g in e.gv]):.3f}')
    if s!='camel_bert':
        Z=Cc[Cc[s+'_hv'].notna()]; print('internal concord P(dep vowel == head vowel as predicted):',Z.groupby('cond').apply(lambda z:(z[s+'_v']==z[s+'_hv']).mean()).round(3).to_dict(),' head correct:',Z.groupby('cond').apply(lambda z:(z[s+'_hv']==z.hv).mean()).round(3).to_dict())
    # by source for diff effect
    Cc2=Cc.assign(patb=Cc.src.isin(['afp','ummah','annahar'])); print('by PATB-source:',Cc2.groupby(['patb','cond']).ok.mean().round(3).unstack('cond').to_dict('index'))
pd.DataFrame(out).to_pickle('multi_summary.pkl'); df.to_pickle('targets_multi.pkl')
