"""Natural-text stimuli from PADT, fixed before any model output on them (13 Nov 2026).
Distant sentences: <=60 words, >=1 distant item whose gold case and PADT tree head both point to H.
Control sentences: <=60 words, no distant item, >=1 adjacent item (tree-agreed); sampled (seed 7) so the number of
adjacent control items per head case matches the number of distant items per head case, same documents first."""
import os as _os; ROOT=_os.environ['REPRO_SRC']  # reproduction-package root (set by reproduce.sh)
import sys, json, random, collections, re
sys.path.insert(0,ROOT+'/pilot2'); sys.path.insert(0,ROOT+'/nat/code')
import padt, extract
CAP=60
def content(s,w):
    ids=w['ids']; c=[k for k in ids if s['tok'][k]['upos'] in ('NOUN','ADJ','PROPN','X','NUM')]
    return c[-1] if c else ids[-1]
def detok(ws):
    t=' '.join(ws)
    t=re.sub(r' ([.,،:؛؟!)\]»])',r'\1',t); t=re.sub(r'([(\[«]) ',r'\1',t); t=re.sub(r' " ([^"]*) " ',r' "\1" ',t)
    return t
dist=[]; ctrl=[]
for sp in ['train','dev','test']:
    for d in padt.load(sp):
        for si,s in enumerate(d['sents']):
            W=s['words']
            if len(W)>CAP: continue
            words=[w['gold'] if extract.LET.search(w['surf']) else None for w in W]
            items,F=extract.find(words); keep=[]
            for it in items:
                ta=s['tok'][content(s,W[it['a']])]
                it['tree_ok']= ta['head']==content(s,W[it['h']])
                if it['tree_ok']: keep.append(it)
            rec=dict(src=sp,doc=d['id'],si=si,surf=[w['surf'] for w in W],gold=[w['gold'] for w in W],items=keep)
            if any(it['kind']=='dist' for it in keep): dist.append(rec)
            elif any(it['kind']=='adj' for it in keep): ctrl.append(rec)
need=collections.Counter(it['case'] for r in dist for it in r['items'] if it['kind']=='dist')
docs={r['doc'] for r in dist}
rng=random.Random(7); rng.shuffle(ctrl)
ctrl.sort(key=lambda r: r['doc'] not in docs)   # same-document sentences first (stable sort keeps the shuffle within groups)
have=collections.Counter(); chosen=[]
for r in ctrl:
    cs=collections.Counter(it['case'] for it in r['items'] if it['kind']=='adj')
    if any(have[c]<need[c] for c in cs):
        chosen.append(r); have.update(cs)
    if all(have[c]>=need[c] for c in need): break
rows=[]
for tag,L in (('d',dist),('c',chosen)):
    for k,r in enumerate(L):
        r['id']=f'nat_{tag}{k:03d}'; r['sent']=detok(r['surf']); rows.append(r)
json.dump(rows,open(ROOT+'/nat/natural_items.json','w'),ensure_ascii=False)
with open(ROOT+'/nat/natural_stimuli.tsv','w',encoding='utf8') as f:
    f.write('id\tsent\n')
    for r in rows: f.write(f"{r['id']}\t{r['sent']}\n")
cnt=collections.Counter()
for r in rows:
    for it in r['items']: cnt[r['id'][4],it['kind'],it['case'],bool(it['cue'])]+=1
print('distant sentences',len(dist),'control sentences',len(chosen),'need',dict(need),'have',dict(have))
for k,v in sorted(cnt.items()): print(k,v)
print('words total',sum(len(r['surf']) for r in rows), 'same-doc controls',sum(r['doc'] in docs for r in chosen))
print(rows[0]['sent']); print(rows[-1]['sent'])
