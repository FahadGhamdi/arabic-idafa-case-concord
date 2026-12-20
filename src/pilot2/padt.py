# parse PADT into docs -> sentences -> surface words with gold diacritics + syntax for the last syntactic token
import os as _os; ROOT=_os.environ['REPRO_SRC']  # reproduction-package root (set by reproduce.sh)
import re, pickle, sys, collections
B=ROOT+'/data/UD_Arabic-PADT/ar_padt-ud-%s.conllu'
DIAC='ًٌٍَُِّْٰ'
def strip(s): return re.sub('['+DIAC+'ـ]','',s)
def load(split):
    docs=[];doc=None;sent=None
    for line in open(B%split,encoding='utf8'):
        line=line.rstrip('\n')
        if line.startswith('# newdoc'): doc={'id':line.split('=')[1].strip(),'sents':[]}; docs.append(doc)
        elif line.startswith('#'): continue
        elif not line:
            if sent: doc['sents'].append(sent); sent=None
        else:
            c=line.split('\t'); sent=sent if sent is not None else {'tok':{}, 'mwt':[]}
            if '-' in c[0]: a,b=c[0].split('-'); sent['mwt'].append((int(a),int(b),c[1]))
            elif '.' in c[0]: continue
            else:
                misc=dict(x.split('=',1) for x in c[9].split('|') if '=' in x); feats=dict(x.split('=',1) for x in c[5].split('|') if '=' in x)
                sent['tok'][int(c[0])]=dict(id=int(c[0]),form=c[1],lemma=c[2],upos=c[3],feats=feats,head=int(c[6]),rel=c[7],vform=misc.get('Vform',c[1]))
    for d in docs:
        for s in d['sents']:
            cov={}; 
            for a,b,f in s['mwt']:
                for i in range(a,b+1): cov[i]=(a,b,f)
            words=[];i=1;n=max(s['tok'])
            while i<=n:
                if i in cov: a,b,f=cov[i]; words.append(dict(surf=f,ids=list(range(a,b+1)))); i=b+1
                else: words.append(dict(surf=s['tok'][i]['form'],ids=[i])); i+=1
            for w in words: w['gold']=''.join(s['tok'][k]['vform'] for k in w['ids']); w['last']=s['tok'][w['ids'][-1]]
            s['words']=words
    return docs
if __name__=='__main__':
    D={sp:load(sp) for sp in ['train','dev','test']}
    for sp,docs in D.items(): print(sp,len(docs),'docs',sum(len(d['sents']) for d in docs),'sents',sum(len(s['words']) for d in docs for s in d['sents']),'words')
    pickle.dump(D,open('padt.pkl','wb'))
    # ---- model-free check of "one diacritization per discourse" (lemma-level vocalization of the stem = LEMMA field, case-free)
    for sp in ['train']:
        glob=collections.defaultdict(collections.Counter); perdoc=[]
        for d in D[sp]:
            dc=collections.defaultdict(collections.Counter)
            for s in d['sents']:
                for t in s['tok'].values():
                    if t['upos'] in('NOUN','VERB','ADJ','PROPN') :
                        key=strip(t['form']); 
                        if len(key)<2: continue
                        glob[key][t['lemma']]+=1; dc[key][t['lemma']]+=1
            perdoc.append(dc)
        amb={k for k,c in glob.items() if len(c)>1 and sorted(c.values())[-2]>=3}
        tot=multi=mixed=0; gmaj=dmaj=occ=0
        for dc in perdoc:
            for k,c in dc.items():
                if k in amb and sum(c.values())>=2:
                    multi+=1; mixed+= len(c)>1
                    occ+=sum(c.values()); dmaj+=max(c.values()); gmaj+=c[glob[k].most_common(1)[0][0]]
        print(f'{sp}: ambiguous undiacritized forms (>=2 lemmas, 2nd lemma>=3 occ): {len(amb)}')
        print(f'  (doc,form) cells with >=2 occurrences: {multi}; cells with MORE than one lemma: {mixed} ({100*mixed/multi:.1f}%) -> one-lemma-per-discourse holds {100-100*mixed/multi:.1f}%')
        print(f'  token accuracy on those cells: global-majority lemma {100*gmaj/occ:.1f}%  vs  oracle doc-majority {100*dmaj/occ:.1f}%')
