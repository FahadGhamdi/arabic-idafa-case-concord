import os as _os; ROOT=_os.environ['REPRO_SRC']  # reproduction-package root (set by reproduce.sh)
import sys, pickle, time, re
sys.path.insert(0,ROOT+'/pilot2'); sys.path.insert(0,ROOT+'/pilot')
from systems import *
name=sys.argv[1]; splits=sys.argv[2].split(',')
D=pickle.load(open(ROOT+'/pilot/padt.pkl','rb'))
sysm={'catt_eo':lambda:Catt('eo'),'catt_ed':lambda:Catt('ed'),'mishkal':Mishkal}[name]()
def chunks(s):
    ws=[w['surf'].replace('ـ','') for w in s['words']]
    cur=[];L=0;out=[]
    for i,w in enumerate(ws):
        if AR.match(w):
            cur.append(i); L+=len(w)+1
        if (L>700 and not AR.match(w)) or L>900:
            if cur: out.append(cur)
            cur=[];L=0
    if cur: out.append(cur)
    return ws,out
res={}; t=time.time(); n=fail=0
for sp in splits:
    items=[]
    for d in D[sp]:
        for si,s in enumerate(d['sents']):
            ws,ch=chunks(s); res[(sp,d['id'],si)]=[None]*len(ws)
            for c in ch: items.append(((sp,d['id'],si),c,[ws[i] for i in c]))
    B=64 if name!='mishkal' else 1
    for b in range(0,len(items),B):
        batch=items[b:b+B]; outs=sysm.run([' '.join(x[2]) for x in batch])
        for (key,idx,words),o in zip(batch,outs):
            a=align(words,o); n+=len(words)
            if a is None: fail+=len(words); continue
            for i,w in zip(idx,a): res[key][i]=w
        if (b//B)%20==0: print(sp,b,len(items),n,'fail',fail,round(time.time()-t),flush=True)
    pickle.dump(res,open(f'nat_{name}_{"_".join(splits)}.pkl','wb'))
print('done',n,'fail',fail,round(time.time()-t))
