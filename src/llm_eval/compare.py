"""Compare an LLM's task-A (diacritization) output with the BERT/CATT baselines on the same 1,440 sentences."""
import os as _os; ROOT=_os.environ['REPRO_SRC']  # reproduction-package root (set by reproduce.sh)
import json, csv, re, sys, os, collections, pandas as pd, numpy as np
TASK=os.environ.get('TASK','A')   # A = zero-shot production, A2 = few-shot production
DIAC='ًٌٍَُِّْٰ'
strip=lambda w: re.sub('['+DIAC+'ـ]','',w)
def ending(w):
    w=w.replace('ـ','')
    if re.search('ً[اى]?$|[اى]ً$',w): return 'a'
    t=''
    for ch in reversed(w):
        if ch in DIAC: t=ch+t
        else: break
    for ch,v in [('ٌ','u'),('ُ','u'),('ٍ','i'),('ِ','i'),('َ','a'),('ْ','o')]:
        if ch in t: return v
    return ''
def norm(w): return re.sub('[إأآٱ]','ا',strip(w)).replace('ى','ي').replace('ة','ه')
def clean(resp):
    resp=re.sub(r'<think>.*?</think>','',resp,flags=re.S); lines=[l.strip() for l in resp.splitlines() if re.search('[ء-ي]',l)]
    return re.sub('[^ء-ْٰ ]',' ',lines[-1]).split() if lines else []
st=pd.read_csv('llm_stimuli.tsv',sep='\t',dtype=str).set_index('id')
recs=[json.loads(l) for l in open(sys.argv[1],encoding='utf8')]
rows=[]
for j in recs:
    if j['task']!=TASK: continue
    r=st.loc[j['id']]; w=r.sent.split(); o=clean(j['response']); ia,i1=int(r.i_adj),int(r.i_n1)
    exact=len(o)==len(w) and all(strip(x)==y for x,y in zip(o,w))
    def find(target,idx):
        if exact: return o[idx]
        m=[x for x in o if norm(x)==norm(target)]
        return m[0] if len(m)==1 else None
    adj=find(r.adj_word,ia); n1=find(r.n1_word,i1)
    rows.append(dict(id=j['id'],fam=int(r.fam),fid=r.fid,frame=r.frame,cond=r.cond,gold=r.gold_adj,gold_n1=r.gold_n1,exact=exact,
        adj_found=adj is not None, adj_v=ending(adj) if adj else None, n1_v=ending(n1) if n1 else None))
d=pd.DataFrame(rows)
d['cls']=np.where(~d.adj_found,'adj word changed/missing',np.where(d.adj_v==d.gold,'correct',np.where(d.adj_v=='i','wrong genitive',np.where(d.adj_v.isin(['u','a']),'wrong other vowel','no case vowel'))))
d['n1ok']=d.n1_v==d.gold_n1
print(f'items scored: {len(d)} | sentence reproduced exactly: {d.exact.mean()*100:.1f}% | adjective recoverable: {d.adj_found.mean()*100:.1f}% | N1 recoverable: {d.n1_v.notna().mean()*100:.1f}%')
print('\n== outcome distribution (% of all items) by frame and condition')
t=pd.crosstab([d.fid,d.cond],d.cls,normalize='index').mul(100).round(1); t['n']=d.groupby(['fid','cond']).size(); print(t.to_string())
# baselines on identical sentences
B=pd.read_pickle(ROOT+'/pilot3/res.pkl').set_index(['fam','fid','cond'])
for s in ['bert','catt_eo']:
    d[s+'_ok']=[B.loc[(f,x,c),s+'_adj']==g for f,x,c,g in zip(d.fam,d.fid,d.cond,d.gold)]
    d[s+'_n1ok']=[B.loc[(f,x,c),s+'_n1']==g for f,x,c,g in zip(d.fam,d.fid,d.cond,d.gold_n1)]
d['llm_ok']=d.cls=='correct'
print('\n== adjective accuracy on the SAME sentences: all items | items where that system got N1 right (kept n)')
out=[]
for (fid,cond),g in d.groupby(['fid','cond']):
    row={'frame':fid,'cond':cond,'n':len(g)}
    for s,ok,n1 in [('LLM','llm_ok','n1ok'),('BERT','bert_ok','bert_n1ok'),('CATT','catt_eo_ok','catt_eo_n1ok')]:
        k=g[g[n1]]; row[s]=f'{g[ok].mean()*100:5.1f} | {k[ok].mean()*100 if len(k) else float("nan"):5.1f} ({len(k)})'
    out.append(row)
print(pd.DataFrame(out).to_string(index=False))
print('\n== paired within family (LLM): adjective correct in P0 vs P1, families where adjective recoverable and N1 correct in both')
for fid,g in d.groupby('fid'):
    p=g.pivot_table(index='fam',columns='cond',values=['llm_ok','n1ok','adj_found'],aggfunc='first')
    if ('llm_ok','P1') not in p or ('llm_ok','P0') not in p: continue
    k=p[(p[('adj_found','P0')]==True)&(p[('adj_found','P1')]==True)&(p[('n1ok','P0')]==True)&(p[('n1ok','P1')]==True)]
    if len(k)<5: print(f'  {fid}: too few ({len(k)})'); continue
    print(f'  {fid}: n={len(k)}  P0 {k[("llm_ok","P0")].mean()*100:5.1f}  P1 {k[("llm_ok","P1")].mean()*100:5.1f}  (diff {(k[("llm_ok","P0")].astype(int)-k[("llm_ok","P1")].astype(int)).mean()*100:5.1f})')
d.to_pickle(sys.argv[1].split('/')[-1]+'.'+TASK+'.pkl')
