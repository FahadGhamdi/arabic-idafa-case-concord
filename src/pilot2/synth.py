# Controlled paradigm: gender agreement fixes the attachment of the adjective; attachment fixes its case.
import os as _os; ROOT=_os.environ['REPRO_SRC']  # reproduction-package root (set by reproduce.sh)
import random, pickle, itertools, sys, time, pandas as pd
sys.path.insert(0,ROOT+'/pilot2')
N1m=['مدير','رئيس','مكتب','مشروع','تقرير','برنامج','مركز','فرع','موقع','مستشار']
N2f=['الشركة','الوزارة','الجامعة','المؤسسة','اللجنة','المنظمة','الحكومة','المدرسة','الهيئة','الوكالة']
N1f=['مديرة','رئيسة','خطة','ميزانية','سياسة','مكتبة','قاعة','وثيقة','رسالة','مجلة']
N2m=['البنك','المصنع','المعهد','الحزب','المجلس','الاتحاد','الفريق','المتحف','المسرح','المطار']
ADJ=['الجديد','القديم','الكبير','الصغير','السابق','المعروف','المشهور','الناجح','الحديث','العريق']
FR={'n':[('ظهر','ظهرت','{NP} في الأخبار أمس'),('تغير','تغيرت','{NP} كثيرا هذا العام')],
    'a':[('انتقد الوزير',None,'{NP} أمس'),('تابع الصحفي',None,'{NP} باهتمام')],
    'g':[('تحدث الوزير عن',None,'{NP} أمس'),('سأل الصحفي عن',None,'{NP} أمس')]}
V={'n':'u','a':'a','g':'i'}
def build(seed=0,ntrip=150):
    rnd=random.Random(seed); items=[]
    for g1,L1,L2 in [('m',N1m,N2f),('f',N1f,N2m)]:
        trip=rnd.sample(list(itertools.product(L1,L2,ADJ)),ntrip)
        for case,frs in FR.items():
            for fi,(vm,vf,tail) in enumerate(frs):
                pre=(vf if (g1=='f' and vf) else vm)
                for n1,n2,adj in trip:
                    a_h=adj+('ة' if g1=='f' else ''); a_l=adj+('ة' if g1=='m' else '')
                    for cond,a,gold in [('HIGH',a_h,V[case]),('LOW',a_l,'i')]:
                        np_=f'{n1} {n2} {a}'; s=f'{pre} '+tail.format(NP=np_); w=s.split(); i1=w.index(n1)
                        items.append(dict(cond=cond,frame=case,fi=fi,g1=g1,n1=n1,n2=n2,adj=adj,sent=s,i_n1=i1,i_n2=i1+1,i_adj=i1+2,gold_adj=gold,gold_n1=V[case]))
                for n1,adj in sorted(set((t[0],t[2]) for t in trip)):
                    a=adj+('ة' if g1=='f' else ''); np_=f'ال{n1} {a}'; s=f'{pre} '+tail.format(NP=np_); w=s.split(); i1=w.index('ال'+n1)
                    items.append(dict(cond='NOINT',frame=case,fi=fi,g1=g1,n1=n1,n2=None,adj=adj,sent=s,i_n1=i1,i_n2=None,i_adj=i1+1,gold_adj=V[case],gold_n1=V[case]))
    return pd.DataFrame(items)
if __name__=='__main__':
    from systems import *
    df=build(); print(len(df), df.cond.value_counts().to_dict()); print(df.groupby('cond').sent.first().to_string())
    which=sys.argv[1].split(',')
    for name in which:
        t=time.time()
        if name in('bert','mle'):
            from camel_tools.disambig.bert import BERTUnfactoredDisambiguator
            from camel_tools.disambig.mle import MLEDisambiguator
            m=BERTUnfactoredDisambiguator.pretrained('msa',use_gpu=False) if name=='bert' else MLEDisambiguator.pretrained('calima-msa-r13')
            outs=[]; cas=[]
            for s in df.sent:
                r=m.disambiguate(s.split()); outs.append([x.analyses[0].analysis.get('diac','') if x.analyses else '' for x in r]); cas.append([x.analyses[0].analysis.get('cas') if x.analyses else None for x in r])
            df[name+'_cas_adj']=[c[i] for c,i in zip(cas,df.i_adj)]; df[name+'_cas_n1']=[c[i] for c,i in zip(cas,df.i_n1)]
        else:
            sysm={'catt_eo':lambda:Catt('eo'),'catt_ed':lambda:Catt('ed'),'mishkal':Mishkal}[name]()
            raw=sysm.run(list(df.sent)); outs=[(align(s.split(),o) or ['']*len(s.split())) for s,o in zip(df.sent,raw)]
        df[name+'_adj']=[ending(o[i]) for o,i in zip(outs,df.i_adj)]; df[name+'_n1']=[ending(o[i]) for o,i in zip(outs,df.i_n1)]
        df[name+'_n2']=[ending(o[int(i)]) if i==i and i is not None else None for o,i in zip(outs,df.i_n2)]
        df[name+'_out']=[' '.join(o) for o in outs]
        print(name,'done',round(time.time()-t),flush=True)
        df.to_pickle(f'synth_{"_".join(which)}.pkl')
