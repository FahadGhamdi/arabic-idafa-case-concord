import os as _os; ROOT=_os.environ['REPRO_SRC']  # reproduction-package root (set by reproduce.sh)
import sys, json, csv, collections, os, random
sys.path.insert(0,ROOT+'/nat/code'); import extract, score
inv=json.load(open(ROOT+'/nat/inventory.json'))
B=ROOT+'/nat/src/catt/benchmarking/'
files={'WikiNews':{p.split('WikiNews_data_')[1].rsplit('.',1)[0]:B+'all_models_WikiNews_data/'+p for p in os.listdir(B+'all_models_WikiNews_data') if 'gt' not in p},
       'CATT':{p.split('CATT_data_')[1].rsplit('.',1)[0]:B+'all_models_CATT_data/'+p for p in os.listdir(B+'all_models_CATT_data') if 'gt' not in p}}
gt={'WikiNews':[l.strip() for l in open(B+'all_models_WikiNews_data/WikiNews_data_gt.txt',encoding='utf8') if l.strip()],
    'CATT':[l.strip() for l in open(B+'all_models_CATT_data/CATT_data_gt.txt',encoding='utf8') if l.strip()]}
# re-extract on the CATT-repo copy of WikiNews (line-aligned with system outputs)
items={}
for src in gt:
    L=[]
    for li,l in enumerate(gt[src]):
        w=extract.tokens(l); its,F=extract.find(w)
        for it in its: it['line']=li; it['w']=w; L.append(it)
    items[src]=L
    print(src,'distant',sum(i['kind']=='dist' for i in L),'cue',sum(i['kind']=='dist' and i['cue'] for i in L),'adjacent',sum(i['kind']=='adj' for i in L))
res=collections.defaultdict(collections.Counter)
for src in files:
    for sysn,path in sorted(files[src].items()):
        out=[l.rstrip('\n') for l in open(path,encoding='utf8')]
        if len([x for x in out if x.strip()])!=len(gt[src]): out=[x for x in out if x.strip()]
        if len(out)<len(gt[src]): print('skip',src,sysn,len(out)); continue
        for it in items[src]:
            m=score.align(it['w'],out[it['line']])
            o=score.outcome(m.get(it['a']),it['case'])
            hc=score.outcome(m.get(it['h']),it['case'])
            res[(sysn),it['kind']][o]+=1
            if hc=='correct': res[(sysn),it['kind']+'|Hok'][o]+=1
def pct(c,k): n=sum(c.values()); return f"{100*c[k]/n:5.1f}" if n else '  -  '
print(f"{'system':42s} {'dist n':>6} {'gen%':>6} {'adj n':>6} {'gen%':>6}  | cond: dist gen% (n)  adj gen% (n)")
names=sorted({k[0] for k in res})
for s in names:
    d=res[s,'dist']; a=res[s,'adj']; dc=res[s,'dist|Hok']; ac=res[s,'adj|Hok']
    print(f"{s:42s} {sum(d.values()):6d} {pct(d,'gen')} {sum(a.values()):6d} {pct(a,'gen')}  | {pct(dc,'gen')} ({sum(dc.values())})  {pct(ac,'gen')} ({sum(ac.values())})   dist unscorable {pct(d,'unscorable')}")
print()
for s in names:
    print(s, 'dist',dict(res[s,'dist']), 'adj',dict(res[s,'adj']))
