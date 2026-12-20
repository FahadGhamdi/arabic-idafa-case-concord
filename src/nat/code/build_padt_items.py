"""Build the natural-text item set from PADT (all splits): rule-extracted items whose gold case and tree head agree."""
import os as _os; ROOT=_os.environ['REPRO_SRC']  # reproduction-package root (set by reproduce.sh)
import sys, json, collections
sys.path.insert(0,ROOT+'/pilot2'); sys.path.insert(0,ROOT+'/nat/code')
import padt, extract
def content(s,w):
    ids=w['ids']; c=[k for k in ids if s['tok'][k]['upos'] in ('NOUN','ADJ','PROPN','X','NUM')]
    return c[-1] if c else ids[-1]
sents=[]; c=collections.Counter()
for sp in ['train','dev','test']:
    for d in padt.load(sp):
        for si,s in enumerate(d['sents']):
            W=s['words']; words=[w['gold'] if extract.LET.search(w['surf']) else None for w in W]
            items,F=extract.find(words); keep=[]
            for it in items:
                h=content(s,W[it['h']]); ta=s['tok'][content(s,W[it['a']])]
                it['tree_ok']= ta['head']==h
                keep.append(it)
            if any(it['kind']=='dist' and it['tree_ok'] for it in keep):
                sents.append(dict(id=f"{sp}|{d['id']}|{si}",surf=[w['surf'] for w in W],gold=[w['gold'] for w in W],items=keep))
L=[len(s['surf']) for s in sents]
import statistics
print('sentences with >=1 tree-agreed distant item:',len(sents),' words median',statistics.median(L),'p90',sorted(L)[int(.9*len(L))],'max',max(L))
for cap in (40,60,80,120):
    ss=[s for s in sents if len(s['surf'])<=cap]
    nd=sum(1 for s in ss for it in s['items'] if it['kind']=='dist' and it['tree_ok']); nc=sum(1 for s in ss for it in s['items'] if it['kind']=='dist' and it['tree_ok'] and it['cue'])
    na=sum(1 for s in ss for it in s['items'] if it['kind']=='adj' and it['tree_ok'])
    print(cap,len(ss),'sents | distant',nd,'cue',nc,'| adjacent in same sentences',na, '| words',sum(len(s['surf']) for s in ss))
json.dump(sents,open(ROOT+'/nat/padt_sents.json','w'),ensure_ascii=False)
