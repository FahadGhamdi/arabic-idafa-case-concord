import os as _os; ROOT=_os.environ['REPRO_SRC']  # reproduction-package root (set by reproduce.sh)
import re, difflib, sys
sys.path.insert(0,ROOT+'/nat/code')
import extract
NRM=[('[إأآٱ]','ا'),('ى','ي'),('ة','ه'),('ؤ','و'),('ئ','ي')]
def nb(w):
    w=extract.bare(w)
    for a,b in NRM: w=re.sub(a,b,w)
    return w
def align(gold_words,out_text):
    """map index of gold word -> output word (diacritized) when the normalized bare forms match"""
    ow=[w for w in extract.tokens(out_text) if w]
    gi=[i for i,w in enumerate(gold_words) if w]
    G=[nb(gold_words[i]) for i in gi]; O=[nb(w) for w in ow]
    m={}
    for tag,i1,i2,j1,j2 in difflib.SequenceMatcher(None,G,O,autojunk=False).get_opcodes():
        if tag=='equal':
            for k in range(i2-i1): m[gi[i1+k]]=ow[j1+k]
    return m
def outcome(out_word,gold_case):
    if out_word is None: return 'unscorable'
    c=extract.gold_case(out_word)
    if c is None: return 'none'
    if c==gold_case: return 'correct'
    if c=='g': return 'gen'
    return 'other'
