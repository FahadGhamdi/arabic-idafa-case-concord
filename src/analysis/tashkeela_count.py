"""Feasibility count for an independent natural source (Limitations): how many distant adjectives does the extraction
rule find in Tashkeela2 (github.com/linuxscout/tashkeela2)?  Only its news portion (data/aljazeera) carries case endings.
Usage (from src/nat/code): git clone https://github.com/linuxscout/tashkeela2 /tmp/tashkeela2 && git -C /tmp/tashkeela2 checkout 2f1cce8
                           python ../../analysis/tashkeela_count.py /tmp/tashkeela2/data"""
import os as _os; ROOT = _os.environ['REPRO_SRC']
import sys, glob, re, collections
sys.path.insert(0, ROOT + '/nat/code'); import extract
c = collections.Counter(); items = []; nw = 0
for f in sorted(glob.glob(sys.argv[1] + '/*/*')):
    t = re.sub(r'<[^>]+>', ' ', open(f, encoding='utf8', errors='ignore').read())
    for l in t.split('\n'):
        if not l.strip(): continue
        w = extract.tokens(l); nw += len([x for x in w if x]); its, _ = extract.find(w)
        for it in its:
            c[f.split('/')[-2], it['kind']] += 1
            if it['kind'] == 'dist': items.append(' '.join(x for x in w[it['h']:it['a'] + 1] if x))
print(f'words {nw}; items by folder and kind: {dict(c)}')
print(f'distant adjectives: {len(items)}, distinct phrases: {len(set(items))}')
