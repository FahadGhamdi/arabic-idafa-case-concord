"""Public benchmarks (Sections 9, 9.1): size of each test set, composition of the SadeedDiac-25 MSA part and
its overlap with WikiNews, and how closely each published system output matches the gold diacritization word for
word (the GPT-4 contamination check).  Run from src/nat/code after inventory.py."""
import os as _os; ROOT = _os.environ['REPRO_SRC']
import sys, csv, re, json, collections, os
sys.path.insert(0, ROOT + '/nat/code'); import extract
S = ROOT + '/nat/src/'; DIAC = re.compile('[ً-ْٰـ]'); bare = lambda w: DIAC.sub('', w)
sad = list(csv.DictReader(open(S + 'Sadeed/SadeedDiac-25/SadeedDiac.csv', encoding='utf8')))
src = {'WikiNews': [l.strip() for l in open(S + 'Farasa/WikiNewsTruth.txt', encoding='utf8') if l.strip() and not l.startswith('#')],
       'SadeedMSA': [x['cleaned_sentence'] for x in sad if x['filename'] == 'Our-Benchmark.csv'],
       'CATT': [l.strip() for l in open(S + 'catt/benchmarking/all_models_CATT_data/CATT_data_gt.txt', encoding='utf8') if l.strip()]}
inv = json.load(open(ROOT + '/nat/inventory.json'))
tot_w = tot_d = 0
for k, lines in src.items():
    nw = sum(len([w for w in extract.tokens(l) if w]) for l in lines); nd = sum(i['kind'] == 'dist' for i in inv[k])
    nc = sum(i['kind'] == 'dist' and i['cue'] for i in inv[k]); na = sum(i['kind'] == 'adj' for i in inv[k])
    tot_w += nw; tot_d += nd
    print(f'{k:10s} lines {len(lines)} | words {nw} ({nw/1000:.1f}k) | distant {nd} (with agreement cue {nc}) | adjacent {na}')
print(f'all three: {tot_d} distant adjectives in {tot_w} words')
print('SadeedDiac-25 rows by source file:', dict(collections.Counter(x['filename'] for x in sad)))
wn = [bare(w) for l in src['WikiNews'] for w in l.split()]
G = {tuple(wn[i:i + 6]) for i in range(len(wn) - 5)}
hit = tot = 0
for x in sad:
    if x['filename'] != 'WikiNewsTruth.txt': continue
    w = [bare(t) for t in x['cleaned_sentence'].split()]
    for i in range(len(w) - 5): tot += 1; hit += tuple(w[i:i + 6]) in G
print(f'SadeedDiac-25 MSA rows taken from WikiNewsTruth.txt: {sum(x["filename"]=="WikiNewsTruth.txt" for x in sad)} | share of their word 6-grams found in WikiNews: {hit/tot*100:.1f}%')
# word-level identity with the gold diacritization (published outputs in the CATT repository): each gold word is
# aligned to the output with the scorer's alignment (score.align) and counted as identical if it matches character
# for character.
sys.path.insert(0, ROOT + '/nat/code'); import score
B = S + 'catt/benchmarking/'
for setn, d, gtf in [('WikiNews', 'all_models_WikiNews_data', 'WikiNews_data_gt.txt'), ('CATT', 'all_models_CATT_data', 'CATT_data_gt.txt')]:
    gt = [l.strip() for l in open(B + d + '/' + gtf, encoding='utf8') if l.strip()]
    for f in sorted(os.listdir(B + d)):
        if 'gt' in f: continue
        out = [l.rstrip('\n') for l in open(B + d + '/' + f, encoding='utf8')]
        if len([x for x in out if x.strip()]) != len(gt): out = [x for x in out if x.strip()]
        if len(out) < len(gt): continue
        same = n = 0
        for g, o in zip(gt, out):
            gw = extract.tokens(g); m = score.align(gw, o)
            for i, w in enumerate(gw):
                if not w: continue
                n += 1; same += m.get(i) == w
        print(f'  {setn:8s} {f.split("_data_")[1].rsplit(".",1)[0]:42s} words identical to the gold diacritization: {same/n*100:.1f}%')
