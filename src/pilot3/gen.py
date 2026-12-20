import pandas as pd, random, sys
V={'n':'u','a':'a','g':'i'}
BAD=set('اول أول آخر اخر اسبق أسبق أخير اخير متعلق موجود منشغل تابع قائم'.split())
MID={'f':['إدارة','لجنة','هيئة','وكالة','مؤسسة'],'m':['مكتب','فرع','مجلس','مركز','قسم']}   # gender of MID = opposite of N1
# (id, cell, case, prefix_m, prefix_f, suffix_m, suffix_f)
FR=[('n1','n_none','n','أثار','أثارت','جدلا واسعا','جدلا واسعا'),('n2','item1','n','جاء','جاءت','بعد نقاش طويل','بعد نقاش طويل'),('n3','item1','n','كان','كانت','موضوع النقاش','موضوع النقاش'),('n4','item1','n','يبقى','تبقى','محل خلاف','محل خلاف'),
    ('a1','a_arg','a','ناقش الوزير','ناقش الوزير','أمس','أمس'),('a2','item1','a','تناول التقرير','تناول التقرير','بالتفصيل','بالتفصيل'),('a3','item1','a','ذكرت الصحيفة','ذكرت الصحيفة','أمس','أمس'),('a4','a_arg','a','انتقد النواب','انتقد النواب','بشدة','بشدة'),
    ('g1','item1','g','تحدث الوزير عن','تحدث الوزير عن','أمس','أمس'),('g2','item1','g','أشار التقرير إلى','أشار التقرير إلى','أمس','أمس'),('g3','item1','g','اطلعت اللجنة على','اطلعت اللجنة على','أمس','أمس'),('g4','item1','g','علق النواب على','علق النواب على','بشدة','بشدة'),
    ('n5','n_none','n','انتقده','انتقدته','بشدة','بشدة'),('n6','n_pp','n','في الاجتماع أثار','في الاجتماع أثارت','جدلا واسعا','جدلا واسعا'),('n7','n_arg','n','الوزير انتقده','الوزير انتقدته','بشدة','بشدة'),
    ('a5','a_none','a','ناقشنا','ناقشنا','أمس','أمس'),('a6','a_none','a','انتقدنا','انتقدنا','بشدة','بشدة'),('a7','a_pp','a','في الاجتماع ناقشنا','في الاجتماع ناقشنا','أمس','أمس'),('a8','a_inna','a','إن','إن','أثار جدلا واسعا','أثارت جدلا واسعا')]
ITEM1={'n1','n2','n3','n4','a1','a2','a3','a4','g1','g2','g3','g4'}
def families(n=300,seed=11):
    F=pd.read_pickle('families_all.pkl'); F=F[~F.adj.isin(BAD)&~F.adj.str.match('^[اأآإ]...$')]
    F=F.sample(frac=1,random_state=seed); out=[]; c1={};ca={};c2={}
    for g in ['m','f']:
        k=0
        for r in F[F.g1==g].itertuples():
            if c1.get(r.n1,0)>=4 or ca.get(r.adj,0)>=6 or c2.get(r.n2,0)>=5: continue
            c1[r.n1]=c1.get(r.n1,0)+1; ca[r.adj]=ca.get(r.adj,0)+1; c2[r.n2]=c2.get(r.n2,0)+1; out.append(r); k+=1
            if k>=n//2: break
    return pd.DataFrame(out).drop(columns='Index').reset_index(drop=True)
def build(n=300):
    F=families(n); rnd=random.Random(3); items=[]
    for fam,r in F.iterrows():
        mid=rnd.choice(MID['f' if r.g1=='m' else 'm']); ah=r.adj+('ة' if r.g1=='f' else ''); al=r.adj+('ة' if r.g1=='m' else '')
        for fid,cell,case,pm,pf,sm,sf in FR:
            pre,suf=(pm,sm) if r.g1=='m' else (pf,sf)
            conds=[('P0',f'ال{r.n1} ال{ah}',1,V[case]),('P1',f'{r.n1} ال{r.n2} ال{ah}',2,V[case]),('P2',f'{r.n1} {mid} ال{r.n2} ال{ah}',3,V[case])]
            if fid in ITEM1: conds.append(('L1',f'{r.n1} ال{r.n2} ال{al}',2,'i'))
            for cond,np_,k,gold in conds:
                i1=len(pre.split()); s=f'{pre} {np_} {suf}'
                items.append(dict(fam=fam,fid=fid,cell=cell,frame=case,cond=cond,g1=r.g1,n1=r.n1,n2=r.n2,adj=r.adj,sent=s,i_n1=i1,i_adj=i1+k,gold_n1=V[case],gold_adj=gold))
    return F,pd.DataFrame(items)
if __name__=='__main__':
    F,df=build(); print(len(F),'families | N1',F.n1.nunique(),'N2',F.n2.nunique(),'ADJ',F.adj.nunique(),'|',len(df),'sentences')
    for fid in ['n3','a4','g2','n7','a8','a7']: print(df[(df.fam==7)&(df.fid==fid)].sent.to_list())
    print(df[(df.fam==160)&(df.fid=='a1')].sent.to_list())
    df.to_pickle('stim.pkl'); F.to_pickle('families.pkl')
