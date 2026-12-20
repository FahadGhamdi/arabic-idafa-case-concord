"""Natural PADT adjectives whose attachment is resolved by agreement (Section 5, 'On the 149 natural PADT adjectives').
Combines targets.pkl (gold + CAMeL BERT on PADT) with the CATT-EO and Mishkal outputs on PADT (nat_*.pkl),
applies the gender/number disambiguation rule of disamb.py, and reports accuracy with a document-cluster bootstrap
(4,000 draws) for the difference baseline - resolved.  Self-contained replacement for multi.py + disamb.py
(multi.py additionally fitted regressions that the paper does not use)."""
import os as _os; ROOT=_os.environ['REPRO_SRC']
import pandas as pd, numpy as np, pickle, glob, re
DIAC = 'ًٌٍَُِّْٰ'
def ending(w):
    w = w.replace('ـ', '')
    if re.search(r'ً[اى]?$|[اى]ً$', w): return 'a'
    t = ''
    for ch in reversed(w):
        if ch in DIAC: t = ch + t
        else: break
    for ch, v in [('ٌ', 'u'), ('ُ', 'u'), ('ٍ', 'i'), ('ِ', 'i'), ('َ', 'a'), ('ْ', 'o')]:
        if ch in t: return v
    return ''
df = pd.read_pickle('targets.pkl')
df['camel_bert_v'] = df.bert_v
systems = ['camel_bert']
for name in ['catt_eo', 'mishkal']:
    R = {}
    for f in glob.glob(f'nat_{name}_*.pkl'): R.update(pickle.load(open(f, 'rb')))
    keys = list(zip(df.sp, df.doc, df.sid.str.split('#').str[1].astype(int)))
    def get(k, i):
        if i is None or i != i: return None
        r = R.get(k)
        if r is None: return None
        w = r[int(i)]; return ending(w) if w else None
    df[name + '_v'] = [get(k, i) for k, i in zip(keys, df.wi)]; systems.append(name)
df['cond'] = np.where(df.ndiff > 0, 'diff', np.where(df.nsame > 0, 'same', 'none'))
# --- formal disambiguation (as disamb.py)
D = pickle.load(open(ROOT + '/pilot/padt.pkl', 'rb')); idx = {(sp, d['id']): d for sp in D for d in D[sp]}
NOM = ('NOUN', 'ADJ', 'PROPN')
def gn(t):
    g = t['feats'].get('Gender'); n = t['feats'].get('Number', 'Sing'); f = t['form']
    if g is None: g = 'Fem' if re.search('(ة|ات)$', f) else 'Masc'
    return g, n
def compat(adj, b):
    ag, an = gn(adj); bg, bn = gn(b)
    if bn == 'Plur': return (ag == 'Fem' and an == 'Sing') or (an == 'Plur' and ag == bg)
    if bn == 'Dual': return an == 'Dual' and ag == bg
    return an == 'Sing' and ag == bg
A = df[(df.relb == 'amod') & (df.hc == df.gc) & (df.ndiff > 0)].copy(); res = []
for i, r in A.iterrows():
    s = idx[(r.sp, r.doc)]['sents'][int(r.sid.split('#')[1])]; T = s['tok']; t = s['words'][int(r.wi)]['last']; h = T[t['head']]
    lo, hi = sorted((t['id'], h['id'])); noms = [T[k] for k in range(lo + 1, hi) if T[k]['upos'] in NOM]
    res.append((all(not compat(t, b) for b in noms), compat(t, h)))
A['dis'] = [x[0] and x[1] for x in res]
base = df[(df.relb == 'amod') & (df.hc == df.gc) & (df.ndiff == 0) & (df.gc != 'g')]
print('amod with a different-case intervener: n=%d ; attachment resolved by gender/number: n=%d' % (len(A), A.dis.sum()))
rng = np.random.default_rng(0)
for s in systems:
    a = A[A[s + '_v'].notna() & A.dis]; b = base[base[s + '_v'].notna()]
    a = a.assign(ok=(a[s + '_v'] == a.gv).astype(float)); b = b.assign(ok=(b[s + '_v'] == b.gv).astype(float))
    docs = np.array(sorted(set(a.doc) | set(b.doc)))
    sa = a.groupby('doc').ok.agg(['sum', 'size']).reindex(docs).fillna(0); sb = b.groupby('doc').ok.agg(['sum', 'size']).reindex(docs).fillna(0)
    ii = rng.integers(0, len(docs), (4000, len(docs)))
    d = sb['sum'].values[ii].sum(1) / np.maximum(sb['size'].values[ii].sum(1), 1) - sa['sum'].values[ii].sum(1) / np.maximum(sa['size'].values[ii].sum(1), 1)
    print(f'{s:11s} baseline (non-genitive amod, no different-case intervener) {b.ok.mean()*100:5.1f} (n={len(b)}) | '
          f'resolved attachment {a.ok.mean()*100:5.1f} (n={len(a)}) | baseline - resolved {(b.ok.mean()-a.ok.mean())*100:+.1f} '
          f'[{np.percentile(d,2.5)*100:.1f}, {np.percentile(d,97.5)*100:.1f}] (document bootstrap, 4000)')
