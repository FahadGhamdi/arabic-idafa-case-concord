import os as _os; ROOT=_os.environ['REPRO_SRC']  # reproduction-package root (set by reproduce.sh)
import sys, time, pandas as pd
sys.path.insert(0,ROOT+'/pilot2')
from systems import *
df=pd.read_pickle('stim.pkl')
for name in sys.argv[1].split(','):
    t=time.time()
    if name=='bert':
        from camel_tools.disambig.bert import BERTUnfactoredDisambiguator
        m=BERTUnfactoredDisambiguator.pretrained('msa',use_gpu=False)
        outs=[]
        for k,s in enumerate(df.sent):
            outs.append([x.analyses[0].analysis.get('diac','') if x.analyses else '' for x in m.disambiguate(s.split())])
            if k%2000==0: print('bert',k,round(time.time()-t),flush=True)
    else:
        sysm={'catt_eo':lambda:Catt('eo'),'catt_ed':lambda:Catt('ed'),'mishkal':Mishkal}[name]()
        sub=df if name!='catt_ed' else df[df.fam%4==0]
        raw=sysm.run(list(sub.sent)); o=[(align(s.split(),x) or ['']*len(s.split())) for s,x in zip(sub.sent,raw)]
        outs=[['']*len(s.split()) for s in df.sent]
        for i,x in zip(sub.index,o): outs[i]=x
    df[name+'_adj']=[ending(o[i]) for o,i in zip(outs,df.i_adj)]; df[name+'_n1']=[ending(o[i]) for o,i in zip(outs,df.i_n1)]; df[name+'_ok']=[len(''.join(o))>0 for o in outs]
    df[name+'_out']=[' '.join(o) for o in outs]
    df.to_pickle('res.pkl'); print(name,'done',round(time.time()-t),flush=True)
