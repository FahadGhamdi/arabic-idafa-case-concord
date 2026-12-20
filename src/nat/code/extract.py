"""Rule-based extraction of distant and adjacent adjective items from gold-diacritized Arabic text.
Uses only the gold diacritized words and the CALIMA-MSA analyzer (no syntax), so the same rule runs on any corpus.
Distant:  H G1 [G2 [G3]] A   H noun, no article, no suffix, case n/a (gold); Gs genitive nouns, last one definite;
          A adjective with article, same gold case as H.
Adjacent: N A                 N noun with article, case n/a; A adjective with article, same case.
A must have a surface case vowel that differs from the genitive (no -at in accusative, no -iin/-uun/-aan/-at duals/plurals ambiguity)."""
import os as _os; ROOT=_os.environ['REPRO_SRC']  # reproduction-package root (set by reproduce.sh)
import os, re, functools, difflib
os.environ.setdefault('CAMELTOOLS_DATA',ROOT+'/camel_data')
from camel_tools.morphology.database import MorphologyDB
from camel_tools.morphology.analyzer import Analyzer
AN=Analyzer(MorphologyDB.builtin_db('calima-msa-r13'))
DIAC='ًٌٍَُِّْٰ'
DRE=re.compile('['+DIAC+'ـ]')
LET=re.compile('[ء-ي]')
def bare(w): return DRE.sub('',w)
def gold_case(w):
    """case vowel on the last letter: n/a/g, or None"""
    w=w.replace('ـ','')
    m=re.search('([ء-ي])(['+DIAC+']*)$',w)
    if not m: return None
    d=m.group(2)
    if m.group(1)=='ا' and len(w)>1:  # tanwin fath written before alif: ...ًا
        m2=re.search('([ء-ي])(['+DIAC+']*)ا$',w)
        if m2 and 'ً' in m2.group(2): return 'a'
    if 'ُ' in d or 'ٌ' in d: return 'n'
    if 'َ' in d or 'ً' in d: return 'a'
    if 'ِ' in d or 'ٍ' in d: return 'g'
    return None
def vowels(s): return ''.join(c for c in s if c in 'ًٌٍَُِ')
@functools.lru_cache(maxsize=None)
def analyses(b): return AN.analyze(b)
def best(gold):
    b=bare(gold); A=analyses(b)
    if not A: return None
    gv=vowels(gold); gc=gold_case(gold)
    def score(a):
        s=difflib.SequenceMatcher(None,vowels(a['diac']),gv).ratio()
        if gc and a.get('cas')==gc: s+=1
        return s
    A=sorted(A,key=score,reverse=True); top=score(A[0])
    tops=[a for a in A if score(a)>=top-1e-9]
    return tops
def feats(gold):
    t=best(gold)
    if not t: return None
    a=t[0]; poss={x['pos'] for x in t}
    return dict(pos=a['pos'],poss=poss,gen=a['gen'],num=a['num'],rat=a['rat'],al=a['prc0']=='Al_det',
                enc=a['enc0'] not in ('0','na',''),prep=a['prc1'] in ('bi_prep','li_prep','ka_prep','la_prep') ,lemma=a['lex'],
                cas=gold_case(gold))
PART=('part','conj','prep','pron','adv','verb')
def particle_like(gold):
    gv=vowels(gold)
    return any(a['pos'].startswith(PART) and vowels(a['diac'])==gv for a in analyses(bare(gold)))
def compat(n,a):
    if a['gen'] not in 'mf' or n['gen'] not in 'mf': return None
    if a['gen']==n['gen'] and a['num']==n['num']: return True
    if n['num']=='p' and n['rat']!='r' and a['gen']=='f' and a['num']=='s': return True
    if n['num']=='d' and a['num']=='d' and a['gen']==n['gen']: return True
    return False
def is_adj(gold,f):
    return f['pos']=='adj' or 'adj' in f['poss'] or any(a['pos']=='adj' for a in analyses(bare(gold)))
def a_ok(gold,case):
    b=bare(gold)
    if case=='a' and b.endswith('ات'): return False
    if b.endswith(('ين','ون','ان')): return False
    return True
FUNC={'ان','أن','إن','لأن','فإن','وإن','بأن','كأن','لكن','وأن','فأن','ولكن','لكنه'}
NOUN={'noun','noun_prop','noun_quant'}
def tokens(text):
    """split into words; punctuation becomes a separate break token None"""
    out=[]
    for w in text.split():
        pre=re.match('^[^ء-ي]*',w).group(0); core=w[len(pre):]
        m=re.search('[ء-ي'+DIAC+'ـ]*',core); body=m.group(0); post=core[len(body):]
        if pre: out.append(None)
        if body: out.append(body)
        if post: out.append(None)
    return out
def find(words,maxk=3):
    """words: list of gold-diacritized words or None (break). Returns items (dict) with indices."""
    F=[feats(w) if w else None for w in words]; items=[]
    n=len(words)
    for i in range(n):
        h=F[i]
        if not h: continue
        # adjacent
        if h['pos']=='noun' and h['al'] and not h['prep'] and h['cas'] in ('n','a') and i+1<n and F[i+1]:
            a=F[i+1]
            if is_adj(words[i+1],a) and a['al'] and a['cas']==h['cas'] and a_ok(words[i+1],a['cas']):
                items.append(dict(kind='adj',h=i,a=i+1,gs=[],case=h['cas'],cue=None))
        # distant
        if not(h['pos']=='noun' and not h['al'] and not h['enc'] and not h['prep'] and h['cas'] in ('n','a')): continue
        if particle_like(words[i]) or bare(words[i]) in FUNC: continue
        gs=[]
        for j in range(i+1,min(n,i+1+maxk)):
            g=F[j]
            if not g or g['pos'] not in NOUN or g['prep']: break
            if not (g['cas']=='g' or (g['pos']=='noun_prop' and g['cas'] is None)): break
            gs.append(j)
            last_def = g['al'] or g['pos']=='noun_prop' or g['enc']
            if last_def:
                k=j+1
                if k<n and F[k]:
                    a=F[k]
                    if is_adj(words[k],a) and a['al'] and a['cas']==h['cas'] and a_ok(words[k],a['cas']):
                        ch=compat(h,a); cg=[compat(F[x],a) for x in gs]
                        cue = (ch is True and all(c is False for c in cg))
                        items.append(dict(kind='dist',h=i,a=k,gs=list(gs),case=h['cas'],cue=cue))
                break
            if g['al'] or g['enc']: break
    return items,F
