"""Score task NA (natural text, PADT) for one results file, as pre-registered."""
import os as _os; ROOT=_os.environ['REPRO_SRC']  # reproduction-package root (set by reproduce.sh)
import sys, json, collections
sys.path.insert(0,ROOT+'/nat/code'); import extract, score, natstats
rows=json.load(open(ROOT+'/nat/natural_items.json'))
OVER=None
def load(path,task='NA'):
    R={}
    for l in open(path,encoding='utf8'):
        j=json.loads(l)
        if j['task']==task: R[str(j['id'])]=j['response']
    return R
def overlap_ids():
    import csv,re
    D=re.compile('[ً-ْٰـ]'); b=lambda w:D.sub('',w)
    def base(w):
        w=b(w)
        for p in ('وال','فال','بال','لل','ال'):
            if w.startswith(p) and len(w)-len(p)>=3: return w[len(p):]
        return w
    F=list(csv.DictReader(open(ROOT+'/round3_stimuli.tsv',encoding='utf8'),delimiter='\t'))
    lexA={(r['n1'],r['adj']) for r in F}; lexI={(r['n1'],r['n2']) for r in F}
    S=set()
    for r in rows:
        for k,it in enumerate(r['items']):
            if it['kind']!='dist': continue
            h=base(r['gold'][it['h']]); H={h,h[1:] if h[:1] in 'وف' else h}
            g=base(r['gold'][it['gs'][-1]]); a=base(r['gold'][it['a']]); a=a[:-1] if a.endswith('ة') else a
            if any((x,a) in lexA or (x,g) in lexI for x in H): S.add((r['id'],k))
    return S
def run(path,name):
    R=load(path); recs=[]; prs=collections.Counter()
    ov=overlap_ids()
    for r in rows:
        out=R.get(r['id'])
        gw=[w if extract.LET.search(w or '') else None for w in r['gold']]
        m=score.align(gw,out) if out else {}
        exact= out is not None and [score.nb(w) for w in extract.tokens(out) if w]==[score.nb(w) for w in gw if w]
        for k,it in enumerate(r['items']):
            grp='dist' if it['kind']=='dist' else ('adj_in_dist' if r['id'][4]=='d' else 'adj_ctrl')
            o=score.outcome(m.get(it['a']),it['case']); ho=score.outcome(m.get(it['h']),it['case'])
            recs.append(dict(doc=r['doc'],kind=it['kind'],case=it['case'],cue=it['cue'],o=o,ho=ho,grp=grp,ov=(r['id'],k) in ov))
            prs[grp,'n']+=1; prs[grp,'scorable']+=o!='unscorable'; prs[grp,'exact']+=exact
    print(f'#### {name}: responses {len(R)}/{len(rows)}')
    for g in ['dist','adj_in_dist','adj_ctrl']:
        n=prs[g,'n']; print(f'  {g:12s} n={n:4d} adjective scorable {100*prs[g,"scorable"]/n:5.1f}% | sentence exact {100*prs[g,"exact"]/n:5.1f}%')
    c=collections.Counter((x['kind'],x['o']) for x in recs); print('  outcomes',dict(sorted(c.items())))
    for lab,kw,sub in [('conditional (PRIMARY)',dict(cond=True),None),('unfiltered',{},None),('conditional, cue only',dict(cond=True,cue_only=True),None),
                       ('conditional, excl. 8 lexicon-overlap items',dict(cond=True),lambda x: not x['ov']),
                       ('conditional, adjacent from distant sentences only',dict(cond=True),lambda x: x['grp']!='adj_ctrl'),
                       ('conditional, nominative only',dict(cond=True),lambda x: x['case']=='n'),('conditional, accusative only',dict(cond=True),lambda x: x['case']=='a')]:
        rr=[x for x in recs if sub is None or sub(x)]
        print(f'  {lab:50s} dist%, adj%, diff, lo, hi, n_dist, n_adj =',natstats.contrast(rr,**kw))
    return recs
if __name__=='__main__':
    for p in sys.argv[1:]: run(p,p.split('/')[-1])
