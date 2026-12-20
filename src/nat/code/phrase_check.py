import os as _os; ROOT=_os.environ['REPRO_SRC']  # reproduction-package root (set by reproduce.sh)
import sys, json, collections, random
sys.path.insert(0,ROOT+'/nat/code'); import extract, score, natstats, nat_llm
rows=json.load(open(ROOT+'/nat/natural_items.json'))
def run(path,name):
    R=nat_llm.load(path); recs=[]
    for r in rows:
        out=R.get(r['id']); gw=[w if extract.LET.search(w or '') else None for w in r['gold']]
        m=score.align(gw,out) if out else {}
        for it in r['items']:
            span=range(it['h'],it['a']+1)
            keep=all(i in m for i in span)            # every word of the target phrase matched in the output
            recs.append(dict(doc=r['doc'],kind=it['kind'],case=it['case'],cue=it['cue'],o=score.outcome(m.get(it['a']),it['case']),ho=score.outcome(m.get(it['h']),it['case']),keep=keep))
    n=collections.Counter((x['kind'],x['keep']) for x in recs)
    print(f"#### {name}: phrase fully preserved: distant {n['dist',True]}/{n['dist',True]+n['dist',False]} ({100*n['dist',True]/(n['dist',True]+n['dist',False]):.1f}%), adjacent {n['adj',True]}/{n['adj',True]+n['adj',False]} ({100*n['adj',True]/(n['adj',True]+n['adj',False]):.1f}%)")
    K=[x for x in recs if x['keep']]
    print('  preserved phrases, conditional:', natstats.contrast(K,cond=True))
    print('  preserved phrases, unfiltered: ', natstats.contrast(K))
    # direct test of case difference: (acc gap) - (nom gap), document bootstrap, conditional
    R2=[x for x in recs if x['ho']=='correct']
    def gap(rs,c):
        d=[x for x in rs if x['case']==c and x['kind']=='dist']; a=[x for x in rs if x['case']==c and x['kind']=='adj']
        if not d or not a: return None
        return sum(x['o']=='gen' for x in d)/len(d)-sum(x['o']=='gen' for x in a)/len(a)
    by=collections.defaultdict(list)
    for x in R2: by[x['doc']].append(x)
    docs=list(by); rng=random.Random(1); bs=[]
    for _ in range(4000):
        rs=[x for d in (rng.choice(docs) for _ in docs) for x in by[d]]
        ga,gn=gap(rs,'a'),gap(rs,'n')
        if ga is not None and gn is not None: bs.append(ga-gn)
    bs.sort(); obs=gap(R2,'a')-gap(R2,'n')
    print(f'  accusative gap minus nominative gap (conditional): {100*obs:+.1f} [{100*bs[int(.025*len(bs))]:+.1f}, {100*bs[int(.975*len(bs))]:+.1f}]')
for p in sys.argv[1:]: run(p,p.split('/')[-1])
