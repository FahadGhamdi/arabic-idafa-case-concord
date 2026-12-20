"""Extract the pooled conditional P0->P2 drops (accusative + nominative frames) from pairdiff.py output into the
table plotted in Figure 1.  Usage: python figure1_data.py pairdiff_output.txt fig_drop.tsv"""
import sys, re
NAMES = [('Fanar-1-9B-Instruct_bf16mps.jsonl.A2', 'Fanar-1-9B', 'few-shot', 'main'), ('Fanar-1-9B-Instruct_bf16mps', 'Fanar-1-9B', 'zero-shot', 'main'),
         ('Gemma-4-E4B-Arabic-It', 'Gemma-4-E4B-Arabic', 'zero-shot', 'main'), ('gemma-4-E4B-it', 'Gemma-4-E4B', 'zero-shot', 'main'),
         ('gemma-2-9b-it', 'gemma-2-9b', 'few-shot', 'supporting'), ('SILMA-9B', 'SILMA-9B', 'few-shot', 'supporting'), ('llama-3-8b', 'Llama-3-8B', 'few-shot', 'supporting')]
rows, cur = {}, None
for line in open(sys.argv[1], encoding='utf8'):
    if line.startswith('== difference'): break
    if line.startswith('== '):
        cur = next(n for n in NAMES if n[0] in line)
    m = re.search(r'drop P0->P2: .*POOLED ([+-][\d.]+) \[([+-][\d.]+), ([+-][\d.]+)\] \(n=(\d+)\)', line)
    if m and cur: rows[cur[1:]] = m.groups()
order = [('Fanar-1-9B', 'zero-shot', 'main'), ('Fanar-1-9B', 'few-shot', 'main'), ('Gemma-4-E4B-Arabic', 'zero-shot', 'main'), ('Gemma-4-E4B', 'zero-shot', 'main'),
         ('gemma-2-9b', 'few-shot', 'supporting'), ('SILMA-9B', 'few-shot', 'supporting'), ('Llama-3-8B', 'few-shot', 'supporting')]
with open(sys.argv[2], 'w') as f:
    f.write('model\ttask\trole\tdrop\tlo\thi\tn\n')
    for k in order:
        d, lo, hi, n = rows[k]; f.write(f'{k[0]}\t{k[1]}\t{k[2]}\t{float(d):.1f}\t{float(lo):.1f}\t{float(hi):.1f}\t{n}\n')
print(open(sys.argv[2]).read())
