import os as _os; ROOT=_os.environ['REPRO_SRC']  # reproduction-package root (set by reproduce.sh)
import sys, pickle, collections
sys.path.insert(0,ROOT+'/pilot2'); sys.path.insert(0,ROOT+'/nat/code')
import padt, extract
D={sp:padt.load(sp) for sp in ['train','dev','test']}
def content(s,w):
    ids=w['ids']; c=[k for k in ids if s['tok'][k]['upos'] in ('NOUN','ADJ','PROPN','X','NUM')]
    return c[-1] if c else ids[-1]
CM={'Nom':'n','Acc':'a','Gen':'g'}
res=collections.Counter(); bad=[]; recall_tot=recall_hit=0; byk=collections.Counter()
for sp,docs in D.items():
    for d in docs:
        for s in d['sents']:
            W=s['words']; words=[w['gold'] if any(ch.isalpha() for ch in w['surf']) and extract.LET.search(w['surf']) else None for w in W]
            items,F=extract.find(words)
            found=set()
            for it in items:
                h=content(s,W[it['h']]); a=content(s,W[it['a']]); ta=s['tok'][a]
                ok_head = ta['head']==h
                ok_rel = ta['rel'].startswith('amod')
                ok_case = CM.get(ta['feats'].get('Case'))==it['case']
                chain=True; prev=h
                for g in it['gs']:
                    gt=content(s,W[g]); chain &= s['tok'][gt]['head']==prev; prev=gt
                key=it['kind']
                res[key,'n']+=1; res[key,'head']+=ok_head; res[key,'head+rel']+=ok_head and ok_rel; res[key,'case']+=ok_case
                if key=='dist':
                    res[key,'chain']+=chain; gtok=[content(s,W[g]) for g in it['gs']]; res[key,'head_is_G']+=ta['head'] in gtok; byk[len(it['gs']),'n']+=1; byk[len(it['gs']),'head']+=ok_head
                    res['dist_cue','n']+=it['cue']; res['dist_cue','head']+=it['cue'] and ok_head
                    found.add(a)
                    if not ok_head and len(bad)<25: bad.append((sp,' '.join(w['gold'] for w in W[it['h']:it['a']+1]),ta['rel'],ta['head'],h))
            # recall: tree-defined distant adjectives
            for wi,w in enumerate(W):
                a=content(s,w); ta=s['tok'][a]
                if ta['upos']!='ADJ' or not ta['rel'].startswith('amod') or CM.get(ta['feats'].get('Case')) not in ('n','a'): continue
                hi=[k for k,x in enumerate(W) if ta['head'] in x['ids']]
                if not hi or hi[0]>=wi-1 or wi-hi[0]>4: continue
                if ta['feats'].get('Definite')!='Def': continue
                mids=W[hi[0]+1:wi]
                if all(s['tok'][content(s,m)]['feats'].get('Case')=='Gen' and s['tok'][content(s,m)]['upos'] in ('NOUN','PROPN') for m in mids):
                    recall_tot+=1; recall_hit+= a in found
for k in ['adj','dist','dist_cue']:
    n=res[k,'n']; print(k,'n=',n,' '.join(f"{m}={100*res[k,m]/max(n,1):.1f}" for m in ['head','head+rel','case','chain','head_is_G'] if (k,m) in res))
print('by #intervening:',{k:(byk[k,'n'],round(100*byk[k,'head']/byk[k,'n'],1)) for k in (1,2,3) if byk[k,'n']})
print(f'recall vs tree-defined distant definite adjectives (case n/a, 1-3 genitive nouns between): {recall_hit}/{recall_tot}')
for b in bad: print(b)
