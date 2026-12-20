import os as _os; ROOT=_os.environ['REPRO_SRC']  # reproduction-package root (set by reproduce.sh)
import sys, collections
sys.path.insert(0,ROOT+'/nat/code')
exec(open(ROOT+'/nat/code/secondary.py').read().split("res=collections.defaultdict")[0])
import natstats
recs=collections.defaultdict(list)
for src in files:
    for sysn,path in sorted(files[src].items()):
        out=[l.rstrip('\n') for l in open(path,encoding='utf8')]
        if len([x for x in out if x.strip()])!=len(gt[src]): out=[x for x in out if x.strip()]
        key={'GPT4_output':'GPT-4','GPT4_output_fixed':'GPT-4','Command_R_Plus_v2':'Command R+','Command_R_Plus_fixed':'Command R+','CBHG_200K_output':'CBHG','CBHG_output_200K':'CBHG'}.get(sysn,sysn)
        if 'deep_diac' in sysn: continue
        for it in items[src]:
            m=score.align(it['w'],out[it['line']])
            recs[key,src].append(dict(doc=f"{src}{it['line']}",kind=it['kind'],case=it['case'],cue=it['cue'],o=score.outcome(m.get(it['a']),it['case']),ho=score.outcome(m.get(it['h']),it['case'])))
for k in sorted({k[0] for k in recs}):
    for srcs in (('WikiNews',),('CATT',),('WikiNews','CATT')):
        R=[r for s in srcs for r in recs.get((k,s),[])]
        if not R or not any(r['kind']=='dist' for r in R): continue
        try: print(f"{k:24s} {'+'.join(srcs):14s}", natstats.contrast(R,cond=True,B=2000))
        except Exception as e: print(k,srcs,'n/a',e)
