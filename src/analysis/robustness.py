"""Prompt robustness on the fixed 600-item subset (Section 8, Table 12).
For each model: whether the exact rerun (task Arep) reproduces the original zero-shot outputs (task A) character for
character, and for each run (Arep = exact rerun, Av1 = reworded system instruction, Av2 = single user turn without a
system instruction): sentence-level exact reproduction, conditional P0 accuracy, and the share of P1/P2 errors that
are genitive, (i) among scorable items with the head's case right and (ii) counting unscorable outputs as errors.
The conditional P0->P2 drops come from pairdiff.py and the all-items rises from fullsample.py (see reproduce.sh).
Usage (from src/llm_eval): python ../analysis/robustness.py MODEL.jsonl [...]"""
import sys, json, warnings, pandas as pd
warnings.filterwarnings('ignore')
FR = ['a1', 'a5', 'a8', 'n1']
sub = set(open('subset_robust.txt').read().split())
for p in sys.argv[1:]:
    R = {}
    for l in open(p, encoding='utf8'):
        j = json.loads(l); R[(j['task'], str(j['id']))] = j.get('response')
    same = sum(R.get(('A', i)) == R.get(('Arep', i)) for i in sub)
    print(f'######## {p.split("results_")[-1]}')
    print(f'  exact rerun (Arep) identical to the original output (A): {same} of {len(sub)}')
    for t in ['A', 'Arep', 'Av1', 'Av2']:
        d = pd.read_pickle(f'{p}.{t}.pkl'); d = d[d.id.astype(str).isin(sub)]
        x = d[d.fid.isin(FR) & d.cond.isin(['P1', 'P2'])]
        e_cond = x[x.adj_found & x.n1ok & (x.cls != 'correct')]
        e_unsc = x[x.n1ok & ((x.cls != 'correct') | ~x.adj_found)]
        p0 = d[d.fid.isin(FR) & (d.cond == 'P0') & d.adj_found & d.n1ok]
        print(f'  {t:4s}: items {len(d)} | exact reproduction {d.exact.mean()*100:.1f}% | P0 conditional accuracy {(p0.cls=="correct").mean()*100:.1f}% | '
              f'genitive share of P1/P2 errors: {(e_cond.cls=="wrong genitive").mean()*100:.1f}% (scorable, head right), '
              f'{(e_unsc.cls=="wrong genitive").mean()*100:.1f}% (unscorable counted as errors)')
