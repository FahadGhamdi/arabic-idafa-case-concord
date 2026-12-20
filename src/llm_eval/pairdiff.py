"""Paired comparison of intervener effects between two models on the same stimuli (task A).
Usage: python pairdiff.py base.A.pkl other.A.pkl [other2.A.pkl ...]
A unit is (family, frame). An item counts only if the model's N1 case is right and the adjective is recoverable.
For each model: drop = acc(P0) - acc(Pk), over units valid in both conditions, with a bootstrap CI over units.
For each other model vs base: difference of drops on units valid for both models in both conditions."""
import sys, warnings, numpy as np, pandas as pd
warnings.filterwarnings('ignore')
FR = ['a1', 'a5', 'a8', 'n1']; B = 4000; rng = np.random.default_rng(0)
def load(p):
    d = pd.read_pickle(p)
    d = d[d.fid.isin(FR + ['g1']) & d.adj_found & d.n1ok]
    return d.assign(ok=(d.cls == 'correct').astype(float)).set_index(['fam', 'fid', 'cond']).ok
FAMBOOT = True   # resample whole lexical families (all their frames together), as the expert asked
def ci(x):
    global rng
    if FAMBOOT and isinstance(x, pd.Series) and 'fam' in (x.index.names or []):
        fam = x.index.get_level_values('fam').values; u = np.unique(fam); v = x.values
        S = np.array([v[fam == f].sum() for f in u]); C = np.array([(fam == f).sum() for f in u])
        idx = rng.integers(0, len(u), (B, len(u))); m = S[idx].sum(1) / C[idx].sum(1)
        x = v
    else:
        x = np.asarray(x); bs = rng.integers(0, len(x), (B, len(x))); m = x[bs].mean(1)
    return f'{x.mean()*100:+.1f} [{np.percentile(m,2.5)*100:+.1f}, {np.percentile(m,97.5)*100:+.1f}] (n={len(x)})'
def drops(s, a, b, fids):
    u = s.unstack('cond'); u = u[u.index.get_level_values('fid').isin(fids)]
    u = u.dropna(subset=[a, b]); return (u[a] - u[b])
paths = sys.argv[1:]; S = [load(p) for p in paths]; names = [p.split('results_')[-1].replace('.jsonl.A.pkl', '') for p in paths]
for nm, s in zip(names, S):
    rng = np.random.default_rng(0)   # reseed per model: results independent of argument order
    print(f'\n== {nm}: accuracy by condition (N1 correct, adjective found)')
    t = s.groupby(['fid', 'cond']).agg(['mean', 'size']).unstack('cond'); print((t['mean'] * 100).round(1).to_string())
    for a, b in [('P0', 'P1'), ('P1', 'P2'), ('P0', 'P2')]:
        print(f'  drop {a}->{b}: ' + ' | '.join(f'{f} {ci(drops(s,a,b,[f]))}' for f in FR) + f' | POOLED {ci(drops(s,a,b,FR))} | g1 {ci(drops(s,a,b,["g1"]))}')
for nm, s in zip(names[1:], S[1:]):
    rng = np.random.default_rng(0)
    print(f'\n== difference of drops, {nm} minus {names[0]} (shared units)')
    for a, b in [('P0', 'P1'), ('P1', 'P2'), ('P0', 'P2')]:
        out = []
        for fids, lab in [([f], f) for f in FR] + [(FR, 'POOLED'), (['g1'], 'g1')]:
            d0 = drops(S[0], a, b, fids); d1 = drops(s, a, b, fids); j = d0.index.intersection(d1.index)
            out.append(f'{lab} {ci(d1[j] - d0[j])}' if len(j) else f'{lab} n=0')
        print(f'  {a}->{b}: ' + ' | '.join(out))
