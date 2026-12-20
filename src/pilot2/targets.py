import os as _os; ROOT=_os.environ['REPRO_SRC']  # reproduction-package root (set by reproduce.sh)
import pickle, sys, collections, numpy as np, pandas as pd
sys.path.insert(0,ROOT+'/pilot2'); from systems import ending, strip
D=pickle.load(open(ROOT+'/pilot/padt.pkl','rb'))
O=pickle.load(open(ROOT+'/pilot/dis_all.pkl','rb')); O.update(pickle.load(open(ROOT+'/pilot/dis_train.pkl','rb')))
M={'Nom':'n','Acc':'a','Gen':'g'}; NOM=('NOUN','ADJ','PROPN')
SH='ًٌٍَُِ'
def overt(v): return v[-1] in SH or (len(v)>1 and v[-2]=='ً')
fun=collections.Counter(); rows=[]
for sp in ['train','dev','test']:
    for d in D[sp]:
        for si,s in enumerate(d['sents']):
            T=s['tok']; pb=O[(sp,d['id'],si,'bert')]; pm=O[(sp,d['id'],si,'mle')]
            widx={w['last']['id']:wi for wi,w in enumerate(s['words'])}   # token id -> word index, only if token is last in its word
            for wi,w in enumerate(s['words']):
                fun['0 surface words']+=1
                t=w['last']
                if t['upos'] not in NOM: continue
                fun['1 word-final token is NOUN/ADJ/PROPN']+=1
                if t['feats'].get('Case') not in M: continue
                fun['2 has gold Case in {Nom,Acc,Gen}']+=1
                if not overt(t['vform']): continue
                fun['3 gold ending is an overt short vowel/tanween']+=1
                if t['head']==0: continue
                fun['4 not root']+=1
                h=T[t['head']]; lo,hi=sorted((t['id'],h['id']))
                noms=[T[k] for k in range(lo+1,hi) if T[k]['upos'] in NOM and T[k]['feats'].get('Case') in M]
                gc=M[t['feats']['Case']]
                diff=[b for b in noms if M[b['feats']['Case']]!=gc]
                prev=[T[k] for k in range(t['id']-1,0,-1) if T[k]['upos'] in NOM and T[k]['feats'].get('Case') in M][:1]
                def compat(b):  # could adjective t agree with noun b in gender/number?
                    tg,tn=t['feats'].get('Gender'),t['feats'].get('Number'); bg,bn=b['feats'].get('Gender'),b['feats'].get('Number')
                    if bn=='Plur' and tg=='Fem' and tn=='Sing': return True   # deflected agreement
                    return (tg==bg or bg is None or tg is None) and (tn==bn or bn is None or tn is None)
                hc=M.get(h['feats'].get('Case')) if h['upos'] in NOM else None
                rows.append(dict(sp=sp,doc=d['id'],src=d['id'].split('.')[0].split('_')[0],sid=f"{d['id']}#{si}",wi=wi,hwi=widx.get(h['id']),pwi=widx.get(prev[0]['id']) if prev else None,
                    rel=t['rel'],relb=t['rel'].split(':')[0],gc=gc,gv=ending(t['vform']),upos=t['upos'],defn=t['feats'].get('Definite'),gen=t['feats'].get('Gender'),num=t['feats'].get('Number'),
                    hupos=h['upos'],hc=hc,hv=ending(h['vform']) if h['id'] in widx else None,dist=hi-lo,headfirst=h['id']<t['id'],
                    nsame=len(noms)-len(diff),ndiff=len(diff),nearc=M[prev[0]['feats']['Case']] if prev else None,
                    diff_all_incompat=all(not compat(b) for b in diff) if diff else None, head_compat=compat(h) if h['upos'] in NOM else None,
                    diffcases=''.join(sorted(set(M[b['feats']['Case']] for b in diff))),
                    bert=pb[wi][1],mle=pm[wi][1],bert_v=ending(pb[wi][0]) if pb[wi][0] else None,
                    bert_h=pb[widx[h['id']]][1] if h['id'] in widx else None,
                    ctx=' '.join(x['surf'] for x in s['words'][max(0,min(wi,widx.get(h['id'],wi))-2):max(wi,widx.get(h['id'],wi))+2])))
df=pd.DataFrame(rows); df.to_pickle('targets.pkl')
for k in sorted(fun): print(f'{k:55s} {fun[k]:7d}')
print('relations among targets:'); print(df.relb.value_counts().head(14).to_string())
c=df[df.relb.isin(['amod','conj'])]; print('amod/conj targets',len(c),' head nominal w/ case',c.hc.notna().sum(),' concord (same case as head)',(c.hc==c.gc).sum())
print('sources:',df.src.value_counts().to_dict())
print('gold ending vowel vs gold case (sanity):'); print(pd.crosstab(df.gc,df.gv).to_string())
print('CAMeL BERT: ending-vowel acc %.3f  vs cas-feature acc %.3f ; agreement between two metrics %.3f'%((df.bert_v==df.gv).mean(),(df.bert==df.gc).mean(),((df.bert_v==df.gv)==(df.bert==df.gc)).mean()))
