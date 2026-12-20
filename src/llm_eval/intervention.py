"""Pre-registered analysis of the head-information interventions (protocols/intervention-preregistration.md).
Usage: python intervention.py partial/results_X.jsonl   (needs partial/results_X.jsonl.<TASK>.pkl for A and each H task)
Primary outcome: wrong genitive on the adjective in P1+P2 of the accusative/nominative frames (a1,a5,a8,n1),
  (i) over ALL items, (ii) conditional on N1 right and adjective scorable (both conditions, same item).
Primary contrasts: H2 - A and H2 - H5, paired on the same items, family-cluster bootstrap (4000).
Competence per condition: P0 conditional accuracy >= 90; genitive frame (g1) no significant drop vs A; exact reproduction
  not more than 15 points below A."""
import sys, os, warnings, numpy as np, pandas as pd
warnings.filterwarnings('ignore')
rng = np.random.default_rng(0); B = 4000; FR = ['a1', 'a5', 'a8', 'n1']
p = sys.argv[1]; base = os.path.basename(p)
ids = set(int(x) for x in open(os.environ.get('SUBSET', 'subset_head.txt')).read().split())   # SUBSET=subset_head_half.txt: pre-specified half
def load(t):
    f = p + '.' + t + '.pkl'
    if not os.path.exists(f): return None
    d = pd.read_pickle(f); d = d[d.id.astype(int).isin(ids)].copy()
    d['gen'] = (d.cls == 'wrong genitive').astype(float); d['ok'] = (d.cls == 'correct').astype(float)
    d['valid'] = d.adj_found & d.n1ok
    return d.set_index('id')
T = {t: load(t) for t in ['A', 'H2', 'H5', 'H4', 'H3', 'H1', 'H6', 'H2b', 'H5b', 'H6b', 'H3b']}
T = {k: v for k, v in T.items() if v is not None and len(v)}
def famboot(diff, fam):
    rng = np.random.default_rng(0)   # fresh generator per contrast: results do not depend on the order of contrasts
    u = np.unique(fam); S = np.array([diff[fam == f].sum() for f in u]); C = np.array([(fam == f).sum() for f in u])
    idx = rng.integers(0, len(u), (B, len(u))); m = S[idx].sum(1) / C[idx].sum(1)
    return f'{diff.mean()*100:+.1f} [{np.percentile(m,2.5)*100:+.1f}, {np.percentile(m,97.5)*100:+.1f}] (n={len(diff)})'
print(f'#### {base}: conditions available: ' + ', '.join(f'{k} ({len(v)})' for k, v in T.items()))
A = T['A']
print('\n== per condition (accusative+nominative frames)')
rows = []
for k, d in T.items():
    x = d[d.fid.isin(FR)]; crit = x[x.cond.isin(['P1', 'P2'])]
    p0 = x[(x.cond == 'P0') & x.valid]
    g = d[d.fid == 'g1']
    rows.append(dict(cond=k, n=len(d), exact=round(d.exact.mean() * 100, 1),
                     P0_cond_acc=round(p0.ok.mean() * 100, 1) if len(p0) else np.nan,
                     gen_P1P2_all=round(crit.gen.mean() * 100, 1), gen_P1P2_cond=round(crit[crit.valid].gen.mean() * 100, 1),
                     correct_P1P2_all=round(crit.ok.mean() * 100, 1), unscorable_P1P2=round((~crit.adj_found).mean() * 100, 1),
                     L1_gen_all=round(x[x.cond == 'L1'].gen.mean() * 100, 1) if (x.cond == 'L1').any() else np.nan,
                     g1_acc_all=round(g.ok.mean() * 100, 1)))
print(pd.DataFrame(rows).set_index('cond').to_string())
def contrast(a, b, conds, lab, col='gen'):
    if a not in T or b not in T: return
    x = T[a].join(T[b], lsuffix='_a', rsuffix='_b', how='inner')
    x = x[x.fid_a.isin(FR) & x.cond_a.isin(conds)]
    d_all = (x[col+'_a'] - x[col+'_b']).values
    v = x[x.valid_a & x.valid_b]; d_val = (v[col+'_a'] - v[col+'_b']).values
    print(f'  {lab}: {a} - {b} {"wrong genitive" if col=="gen" else "correct"} | ALL items {famboot(d_all, x.fam_a.values)} | valid in both {famboot(d_val, v.fam_a.values) if len(v) else "n=0"}')
print('\n== PRIMARY (P1+P2, a1/a5/a8/n1; negative = fewer wrong genitives)')
contrast('H2', 'A', ['P1', 'P2'], 'relation stated')
contrast('H2', 'H5', ['P1', 'P2'], 'relation vs salience')
contrast('H2', 'H6', ['P1', 'P2'], 'relation vs MATCHED control')
contrast('H6', 'A', ['P1', 'P2'], 'matched (words only) vs baseline')
contrast('H6b', 'A', ['P1', 'P2'], 'alt matched vs baseline')
print('\n== ALTERNATIVE WORDING (half sample)')
contrast('H2b', 'A', ['P1', 'P2'], 'alt relation vs baseline')
contrast('H2b', 'H5b', ['P1', 'P2'], 'alt relation vs alt salience')
contrast('H2b', 'H6b', ['P1', 'P2'], 'alt relation vs alt MATCHED')
contrast('H5b', 'A', ['P1', 'P2'], 'alt salience vs baseline')
contrast('H2', 'H2b', ['P1', 'P2'], 'original vs alt relation (same items)')
print('\n== SECONDARY')
contrast('H4', 'H2', ['P1', 'P2'], 'case vowel added')
contrast('H5', 'A', ['P1', 'P2'], 'salience only')
contrast('H4', 'A', ['P1', 'P2'], 'relation + case vowel vs baseline')
contrast('H3', 'A', ['P1', 'P2'], 'WRONG head stated (P1/P2)')
contrast('H3', 'A', ['L1'], 'WRONG head stated (L1: says N1)', col='ok')
contrast('H3', 'H2', ['P1', 'P2'], 'wrong vs right head')
contrast('H3b', 'A', ['P1', 'P2'], 'alt WRONG head vs baseline')
contrast('H3b', 'H2b', ['P1', 'P2'], 'alt wrong vs right head')
contrast('H1', 'A', ['P1', 'P2'], 'self-named head first')
if 'H1' in T:
    import json, importlib.util
    spec = importlib.util.spec_from_file_location('sa', 'score_attach.py'); sa = importlib.util.module_from_spec(spec); spec.loader.exec_module(sa)
    heads = {j['id']: j.get('head', '') for j in map(json.loads, open(p, encoding='utf8')) if j['task'] == 'H1'}
    h = T['H1'].copy(); h['named'] = [sa.classify(heads.get(i, ''), sa.st.loc[str(i)]) if heads.get(i) else 'NONE' for i in h.index]
    c = h[h.fid.isin(FR) & h.cond.isin(['P1', 'P2']) & h.valid]
    print('  H1: wrong genitive by the head the model named itself (P1/P2, valid):',
          {k: f'{g.gen.mean()*100:.1f}% (n={len(g)})' for k, g in c.groupby('named')})
print('\n== COMPETENCE CHECKS (vs A): P0 cond. acc >= 90; g1 no significant drop; exact >= A - 15')
for k in T:
    if k == 'A': continue
    x = T[k].join(A, lsuffix='_k', rsuffix='_a', how='inner'); g = x[x.fid_k == 'g1']
    r = [r for r in rows if r['cond'] == k][0]; ra = [r for r in rows if r['cond'] == 'A'][0]
    print(f'  {k}: P0 {r["P0_cond_acc"]} | g1 drop {famboot((g.ok_a - g.ok_k).values, g.fam_k.values)} | exact {r["exact"]} vs A {ra["exact"]}')
