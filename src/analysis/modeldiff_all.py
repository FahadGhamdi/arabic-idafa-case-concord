"""Fanar vs Gemma-4-E4B under the same head-information notes (Section 7, Tables 10, 11).
For each within-model contrast X - Y (wrong genitive, P1+P2, frames a1/a5/a8/n1, ALL items of the 720-item subset),
the value for each model and the Fanar - Gemma difference, on items shared by both models; families resampled
jointly (4,000 draws; the generator is reseeded for every contrast, so results do not depend on row order).
Run from src/llm_eval."""
import warnings, numpy as np, pandas as pd
warnings.filterwarnings("ignore")
FR = ['a1', 'a5', 'a8', 'n1']; B = 4000
ids = set(int(x) for x in open('subset_head.txt').read().split())
M = {'Fanar': 'partial/results_QCRI_Fanar-1-9B-Instruct_bf16mps.jsonl', 'Gemma': 'partial/results_unsloth_gemma-4-E4B-it_fp32cpu.jsonl'}
def g(m, t):
    d = pd.read_pickle(f'{M[m]}.{t}.pkl'); d = d[d.id.astype(int).isin(ids) & d.fid.isin(FR) & d.cond.isin(['P1', 'P2'])]
    return d.assign(gen=(d.cls == 'wrong genitive').astype(float)).set_index('id')[['fam', 'gen']]
def boot(vals, fam, rng):
    out = []
    u = np.unique(fam); idx = rng.integers(0, len(u), (B, len(u)))
    for v in vals:
        S = np.array([v[fam == f].sum() for f in u]); C = np.array([(fam == f).sum() for f in u]); m = S[idx].sum(1) / C[idx].sum(1)
        out.append(f'{v.mean()*100:+.1f} [{np.percentile(m,2.5)*100:+.1f}, {np.percentile(m,97.5)*100:+.1f}]')
    return out
ROWS = [('H6', 'A', 'Words only vs baseline'), ('H2', 'H6', 'Relation vs matched words'), ('H2', 'A', 'Relation vs baseline'),
        ('H5', 'A', 'Salience on the head vs baseline'), ('H4', 'A', 'Relation + case vs baseline'), ('H3', 'A', 'Wrong head vs baseline'),
        ('H3', 'H2', 'Wrong head vs right head'),
        ('H2b', 'H6b', 'ALT: relation vs matched words'), ('H6b', 'A', 'ALT: words only vs baseline'), ('H2b', 'A', 'ALT: relation vs baseline'),
        ('H3b', 'H2b', 'ALT: wrong head vs right head'), ('H3b', 'A', 'ALT: wrong head vs baseline')]
print(f'{"contrast":42s} | {"Fanar":22s} | {"Gemma-4-E4B":22s} | {"Fanar - Gemma":22s} | n')
for X, Y, lab in ROWS:
    dd = {}
    for m in M:
        x = g(m, X).join(g(m, Y), rsuffix='_y', how='inner'); dd[m] = (x.gen - x.gen_y).rename(m).to_frame().join(x.fam)
    j = dd['Fanar'].join(dd['Gemma'][['Gemma']], how='inner'); fam = j.fam.values
    a, b, c = boot([j.Fanar.values, j.Gemma.values, (j.Fanar - j.Gemma).values], fam, np.random.default_rng(0))
    print(f'{lab+" ("+X+" - "+Y+")":42s} | {a:22s} | {b:22s} | {c:22s} | {len(j)}')
