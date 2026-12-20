"""Qwen2.5-32B text preservation (Section 8).
Qwen rewrites part of most sentences, so its effect is re-estimated on items whose output reproduces the input
word for word (diacritics removed, alif/yaa/taa marbuta normalized as in compare.py) up to and including the adjective.  Reports: share of items preserved through
the adjective by condition, adjective scorability, and on (family, frame) pairs preserved in both P0 and P2 the
wrong-genitive rate in each condition with a family-cluster bootstrap (4,000) of the difference.
Usage (from src/llm_eval): python ../analysis/qwen_preserved.py QWEN.jsonl   (needs QWEN.jsonl.A.pkl)"""
import sys, json, re, warnings, numpy as np, pandas as pd
warnings.filterwarnings('ignore')
DIAC = 'ًٌٍَُِّْٰ'
strip = lambda w: re.sub('[' + DIAC + 'ـ]', '', w)
def norm(w): return re.sub('[إأآٱ]', 'ا', strip(w)).replace('ى', 'ي').replace('ة', 'ه')   # as compare.py
def clean(resp):   # identical to compare.py
    resp = re.sub(r'<think>.*?</think>', '', resp, flags=re.S); lines = [l.strip() for l in resp.splitlines() if re.search('[ء-ي]', l)]
    return re.sub('[^ء-ْٰ ]', ' ', lines[-1]).split() if lines else []
FR = ['a1', 'a5', 'a8', 'n1']
p = sys.argv[1]
st = pd.read_csv('llm_stimuli.tsv', sep='\t', dtype=str).set_index('id')
R = {str(j['id']): j['response'] for j in map(json.loads, open(p, encoding='utf8')) if j['task'] == 'A'}
d = pd.read_pickle(p + '.A.pkl'); d['id'] = d.id.astype(str)
def pres(i):
    r = st.loc[i]; w = r.sent.split(); o = clean(R[i]); ia = int(r.i_adj)
    return len(o) > ia and [norm(x) for x in o[:ia + 1]] == [norm(x) for x in w[:ia + 1]]
d['pres'] = [pres(i) for i in d.id]; d['gen'] = (d.cls == 'wrong genitive').astype(float); d['ok'] = (d.cls == 'correct').astype(float)
print(f'items {len(d)} | exact sentence reproduction {d.exact.mean()*100:.1f}% | adjective scorable {d.adj_found.mean()*100:.1f}%')
print('preserved through the adjective, by condition (all frames): ' + ', '.join(f'{c} {v*100:.1f}%' for c, v in d.groupby('cond').pres.mean().items()))
pf = d.groupby(['fid', 'cond']).pres.mean() * 100
print(f'preserved through the adjective, range over frame x condition cells: {pf.min():.1f}% to {pf.max():.1f}%')
# the final adverb: how often is أمس rewritten?
last = [clean(R[i])[-1] if clean(R[i]) else '' for i in d.id[d.fid.isin(['a1', 'a5', 'g1'])]]
print(f'final word أمس rewritten as آمس in {np.mean([strip(x) == "آمس" for x in last])*100:.1f}% of items in frames ending in أمس')
for fids, lab in [(FR, 'accusative + nominative frames'), (['g1'], 'genitive frame g1')]:
    x = d[d.fid.isin(fids) & d.cond.isin(['P0', 'P2'])].pivot_table(index=['fam', 'fid'], columns='cond', values=['pres', 'gen', 'ok'], aggfunc='first')
    k = x[(x[('pres', 'P0')] == True) & (x[('pres', 'P2')] == True)]
    g0, g2 = k[('gen', 'P0')].values.astype(float), k[('gen', 'P2')].values.astype(float); fam = k.index.get_level_values('fam').values
    u = np.unique(fam); rng = np.random.default_rng(0); idx = rng.integers(0, len(u), (4000, len(u)))
    S = np.array([(g2 - g0)[fam == f].sum() for f in u]); C = np.array([(fam == f).sum() for f in u]); m = S[idx].sum(1) / C[idx].sum(1)
    print(f'{lab}: pairs preserved in both P0 and P2: {len(k)} ({len(u)} families) | wrong genitive P0 {g0.mean()*100:.1f}% -> P2 {g2.mean()*100:.1f}% | '
          f'difference {(g2-g0).mean()*100:+.1f} [{np.percentile(m,2.5)*100:.1f}, {np.percentile(m,97.5)*100:.1f}] | adjective correct in both P0 and P2: {((k[("ok","P0")]==1)&(k[("ok","P2")]==1)).sum()} of {len(k)}')
