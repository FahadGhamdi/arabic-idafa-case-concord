import os as _os; ROOT=_os.environ['REPRO_SRC']  # reproduction-package root (set by reproduce.sh)
import sys, re, os, torch
CATT=ROOT+'/data/catt'
DIAC='ًٌٍَُِّْٰ'
def strip(s): return re.sub('['+DIAC+'ـ]','',s)
AR=re.compile(r'^[ء-غف-ي]+$')
class Catt:
    def __init__(self,kind):
        sys.path.insert(0,CATT)
        from tashkeel_tokenizer import TashkeelTokenizer
        tok=TashkeelTokenizer()
        if kind=='eo':
            from eo_pl import TashkeelModel
            m=TashkeelModel(tok,max_seq_len=1024,n_layers=6,learnable_pos_emb=False); ck='best_eo_mlm_ns_epoch_193.pt'
        else:
            from ed_pl import TashkeelModel
            m=TashkeelModel(tok,max_seq_len=1024,n_layers=3,learnable_pos_emb=False); ck='best_ed_mlm_ns_epoch_178.pt'
        m.load_state_dict(torch.load(f'{CATT}/models/{ck}',map_location='cpu')); self.m=m.eval()
    def run(self,texts,bs=16): return self.m.do_tashkeel_batch(texts,bs,False)
class Mishkal:
    def __init__(self):
        import mishkal.tashkeel; self.v=mishkal.tashkeel.TashkeelClass()
    def run(self,texts): return [self.v.tashkeel(t) for t in texts]
def align(words, out):
    """words: list of undiacritized arabic-only words fed (joined by space); out: system string -> list aligned or None"""
    o=out.split()
    if len(o)!=len(words): return None
    for a,b in zip(words,o):
        if strip(b)!=a: return None
    return o
def ending(w):
    """vowel quality of word-final case diacritic: u/a/i/o/'' """
    w=w.replace('ـ','')
    # tanween fath written before/after final alef
    m=re.search(r'([ً-ْٰ]*)[اى]?([ً-ْٰ]*)$',w)
    core=re.sub(r'[اى]$','',w) if re.search(r'ً[اى]$|[اى]ً$',w) else w
    core=core.rstrip('ً') if core.endswith('ً') else core
    if re.search(r'ً[اى]?$|[اى]ً$',w): return 'a'
    t=''
    for ch in reversed(w):
        if ch in DIAC: t=ch+t
        else: break
    for ch,v in [('ٌ','u'),('ُ','u'),('ٍ','i'),('ِ','i'),('َ','a'),('ْ','o')]:
        if ch in t: return v
    return ''
