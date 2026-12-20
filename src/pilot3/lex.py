# Automatic lexicon: attested (N1, ADJ) amod pairs and (N1, N2) idafa pairs from PADT, with opposite genders for N1/N2.
import os as _os; ROOT=_os.environ['REPRO_SRC']  # reproduction-package root (set by reproduce.sh)
import pickle, re, collections, json
D=pickle.load(open(ROOT+'/pilot/padt.pkl','rb'))
DIAC=re.compile('[ً-ْٰـ]')
st=lambda s: DIAC.sub('',s)
FEMNOTA=set('حرب أرض ارض شمس دار نفس يد عين سوق طريق حال ريح نار بئر كأس روح سن أذن قدم ساق رجل ذراع أم ام بنت أخت اخت مصر سماء صحراء'.split())
def okform(f):
    return re.fullmatch('[ء-غف-ي]{3,8}',f) and not re.search('[ىاءيوئؤ]$',f) and not f.startswith('ال')
def gender(f): return 'f' if f.endswith('ة') else 'm'
pos=collections.defaultdict(collections.Counter); amod=collections.Counter(); idafa=collections.Counter(); nfreq=collections.Counter(); afreq=collections.Counter()
for sp in D:
    for d in D[sp]:
        for s in d['sents']:
            T=s['tok']; single={w['ids'][0] for w in s['words'] if len(w['ids'])==1}
            for t in T.values(): pos[st(t['form'])][t['upos']]+=1
            for t in T.values():
                if t['id'] not in single or t['head']==0 or t['head'] not in single: continue
                h=T[t['head']]; f=st(t['form']); hf=st(h['form'])
                if h['upos']!='NOUN' or h['feats'].get('Number')!='Sing': continue
                if t['upos']=='ADJ' and t['rel']=='amod' and t['feats'].get('Number')=='Sing' and t['feats'].get('Degree')!='Cmp':
                    # lemma-level: masculine base of adjective, bare head noun
                    ab=f[2:] if f.startswith('ال') else f; ab=ab[:-1] if ab.endswith('ة') else ab
                    hb=hf[2:] if hf.startswith('ال') else hf
                    if okform(ab) and okform(hb) and not ab.startswith('أ'): amod[(hb,ab)]+=1; afreq[ab]+=1
                if t['upos']=='NOUN' and t['rel'].startswith('nmod') and t['feats'].get('Case')=='Gen' and h['feats'].get('Definite')=='Cons' and t['feats'].get('Number')=='Sing' and t['id']==h['id']+1 and t['feats'].get('Definite')=='Def':
                    tb=f[2:] if f.startswith('ال') else f
                    if okform(tb) and okform(hf): idafa[(hf,tb)]+=1
def nounish(f): c=pos[f]; return c['NOUN']/max(1,sum(c.values()))>=0.9 and c['NOUN']>=5
def adjish(f): c=pos[f]+pos['ال'+f]; return (c['ADJ'])/max(1,sum(c.values()))>=0.8
fam=[]
for (n1,a),ca in amod.items():
    if not nounish(n1) or n1 in FEMNOTA or not adjish(a): continue
    for (h,n2),ci in idafa.items():
        if h!=n1 or n2 in FEMNOTA or not nounish(n2) and pos['ال'+n2]['NOUN']<3: continue
        if gender(n1)==gender(n2): continue
        fam.append(dict(n1=n1,n2=n2,adj=a,g1=gender(n1),c_amod=ca,c_idafa=ci))
print('attested amod pairs',len(amod),'idafa pairs',len(idafa),'-> candidate families',len(fam))
import pandas as pd
F=pd.DataFrame(fam); print('unique N1',F.n1.nunique(),'N2',F.n2.nunique(),'ADJ',F.adj.nunique(),'by gender',F.g1.value_counts().to_dict())
F.to_pickle('families_all.pkl')
print(F.sample(25,random_state=1).to_string())
print('top N1:',F.n1.value_counts().head(25).to_dict()); print('top ADJ:',F.adj.value_counts().head(30).to_dict())
