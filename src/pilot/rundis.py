import os as _os; ROOT=_os.environ['REPRO_SRC']  # reproduction-package root (set by reproduce.sh)
import pickle, sys, time, os
sys.path.insert(0,ROOT+'/pilot')
from camel_tools.disambig.bert import BERTUnfactoredDisambiguator
from camel_tools.disambig.mle import MLEDisambiguator
D=pickle.load(open('padt.pkl','rb'))
bert=BERTUnfactoredDisambiguator.pretrained('msa',use_gpu=False); mle=MLEDisambiguator.pretrained('calima-msa-r13')
lim=int(sys.argv[1]) if len(sys.argv)>1 else 10**9
out={}; t=time.time(); n=0
for sp in ['dev','test']:
    for d in D[sp][:lim]:
        for si,s in enumerate(d['sents']):
            ws=[w['surf'] for w in s['words']]
            for name,m in [('bert',bert),('mle',mle)]:
                r=m.disambiguate(ws)
                out[(sp,d['id'],si,name)]=[(x.analyses[0].analysis.get('diac'),x.analyses[0].analysis.get('cas'),x.analyses[0].analysis.get('lex'),x.analyses[0].analysis.get('pos')) if x.analyses else (None,None,None,None) for x in r]
            n+=len(ws)
        print(sp,d['id'],n,round(time.time()-t),flush=True)
pickle.dump(out,open('dis_%s.pkl'%(sys.argv[1] if len(sys.argv)>1 else 'all'),'wb'))
s=D['dev'][0]['sents'][0]
for w,b,m in zip(s['words'],out[('dev',D['dev'][0]['id'],0,'bert')],out[('dev',D['dev'][0]['id'],0,'mle')]): print(w['surf'],'| gold',w['gold'],'| bert',b,'| mle',m[0])
