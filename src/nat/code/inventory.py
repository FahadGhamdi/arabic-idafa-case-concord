import os as _os; ROOT=_os.environ['REPRO_SRC']  # reproduction-package root (set by reproduce.sh)
import sys, csv, collections, json
sys.path.insert(0,ROOT+'/nat/code'); import extract
S=ROOT+'/nat/src/'
src={
 'WikiNews':[l.strip() for l in open(S+'Farasa/WikiNewsTruth.txt',encoding='utf8') if l.strip() and not l.startswith('#')],
 'SadeedMSA':[x['cleaned_sentence'] for x in csv.DictReader(open(S+'Sadeed/SadeedDiac-25/SadeedDiac.csv',encoding='utf8')) if x['filename']=='Our-Benchmark.csv'],
 'CATT':[l.strip() for l in open(S+'catt/benchmarking/all_models_CATT_data/CATT_data_gt.txt',encoding='utf8') if l.strip()],
}
out={}
for k,lines in src.items():
    c=collections.Counter(); items=[]
    for li,l in enumerate(lines):
        w=extract.tokens(l); its,F=extract.find(w)
        for it in its:
            key=it['kind']+('_cue' if it['cue'] else '')
            c[it['kind'],it['case']]+=1
            if it['kind']=='dist': c['dist_cue' if it['cue'] else 'dist_nocue',it['case']]+=1; c['dist_k',len(it['gs'])]+=1
            it.update(src=k,line=li,words=w[it['h']:it['a']+1]); items.append(it)
    out[k]=items
    print(k,len(lines),'lines |',dict(sorted(c.items())))
json.dump(out,open(ROOT+'/nat/inventory.json','w'),ensure_ascii=False)
for it in [x for x in out['SadeedMSA'] if x['kind']=='dist'][:8]: print(it['cue'],' '.join(it['words']))
