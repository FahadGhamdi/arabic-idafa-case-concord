"""After diag_gen.py (g2 or big mode) has run for a model, choose the first setting with no diacritic loops and
>=5/6 sentences reproduced, and record it in gen_flags.json under `key` (a substring of the model name).
Exit 1 (so the chained run does not start) if no setting is clean."""
import json, re, sys
model, key = sys.argv[1], sys.argv[2]
res = json.load(open('diag_gen_results_' + re.sub(r'[^A-Za-z0-9_.-]+', '_', model) + '.json'))
for r in res:
    if 'error' in r: continue
    print(f"{r['name']}: loops {r['loops']}, words {r['words']}")
ref = [r['words'] for r in res if 'error' not in r and r['dev'] == 'cpu']
need = min(ref[0], 5) if ref else 4
ok = [r for r in res if 'error' not in r and r['loops'] == 0 and r['words'] >= need]
if not ok: print('no clean setting for', model); sys.exit(1)
r = ok[0]; dt = r['dtype'].replace('torch.', '')
tag = '_' + {'bfloat16': 'bf16', 'float16': 'fp16', 'float32': 'fp32'}[dt] + r['dev']
fl = json.load(open('gen_flags.json'))
fl[key] = {'device': r['dev'], 'dtype': dt, 'attn_implementation': r['attn'], 'generate': r['gen'] or {}, 'tag': tag}
json.dump(fl, open('gen_flags.json', 'w'), indent=1)
print('chosen for', model, '->', fl[key])
