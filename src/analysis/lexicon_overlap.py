"""Lexical overlap between the natural PADT distant items and the 300 generated stimulus families (Section 9.1,
Sec. 9).  Same matching as nat_llm.overlap_ids(): bare forms without article/conjunction prefixes; adjectives in
their masculine form.  Run from src/nat/code."""
import os as _os; ROOT = _os.environ['REPRO_SRC']
import sys, csv, json, re
sys.path.insert(0, ROOT + '/nat/code'); import nat_llm
rows = json.load(open(ROOT + '/nat/natural_items.json'))
D = re.compile('[ً-ْٰـ]'); b = lambda w: D.sub('', w)
def base(w):
    w = b(w)
    for p in ('وال', 'فال', 'بال', 'لل', 'ال'):
        if w.startswith(p) and len(w) - len(p) >= 3: return w[len(p):]
    return w
F = list(csv.DictReader(open(ROOT + '/round3_stimuli.tsv', encoding='utf8'), delimiter='\t'))
lexA = {(r['n1'], r['adj']) for r in F}; lexI = {(r['n1'], r['n2']) for r in F}; lexT = {(r['n1'], r['n2'], r['adj']) for r in F}
nA = nI = nT = nd = 0
for r in rows:
    for it in r['items']:
        if it['kind'] != 'dist': continue
        nd += 1
        h = base(r['gold'][it['h']]); H = {h, h[1:] if h[:1] in 'وف' else h}
        g = base(r['gold'][it['gs'][-1]]); a = base(r['gold'][it['a']]); a = a[:-1] if a.endswith('ة') else a
        nA += any((x, a) in lexA for x in H); nI += any((x, g) in lexI for x in H); nT += any((x, g, a) in lexT for x in H)
print(f'distant items {nd}: sharing a (head, intervening noun, adjective) triple with a stimulus family: {nT} | a (head, adjective) pair: {nA} | a (head, intervening noun) pair: {nI} | any: {len(nat_llm.overlap_ids())}')
gen = {x['sent'] for x in F}; nat = set()
for r in rows: nat.add(' '.join(b(w) for w in r['gold'] if w))
print(f'natural sentences identical to a generated sentence: {len(gen & nat)}')
