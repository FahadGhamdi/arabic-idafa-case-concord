import os as _os; ROOT=_os.environ['REPRO_SRC']  # reproduction-package root (set by reproduce.sh)
import sys, json, pickle, collections
sys.path.insert(0,ROOT+'/nat/code'); import extract, score, natstats
rows=json.load(open(ROOT+'/nat/natural_items.json'))
P=ROOT+'/pilot2/'
for name in ['catt_eo','mishkal']:
    res={}
    for f in [f'nat_{name}_dev.pkl',f'nat_{name}_test_train.pkl']: res.update(pickle.load(open(P+f,'rb')))
    recs=[]
    for r in rows:
        out=res.get((r['src'],r['doc'],r['si']))
        for it in r['items']:
            ow=out[it['a']] if out else None; hw=out[it['h']] if out else None
            recs.append(dict(doc=r['doc'],kind=it['kind'],case=it['case'],cue=it['cue'],o=score.outcome(ow,it['case']),ho=score.outcome(hw,it['case'])))
    c=collections.Counter((x['kind'],x['o']) for x in recs)
    print(name, dict(sorted(c.items())))
    for lab,kw in [('unfiltered',{}),('conditional',dict(cond=True)),('cue, conditional',dict(cond=True,cue_only=True))]:
        print(f'  {lab:18s} dist%, adj%, diff [CI], n_dist, n_adj =',natstats.contrast(recs,**kw))
