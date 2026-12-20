"""Attachment probe summary (Section 6, Table 6).  For each model: share of answers naming the correct
noun by condition (N1 in P0-P2, the nearer noun in LOW), the share naming N1 in LOW, cue sensitivity
P(N1 | P1) - P(N1 | LOW) (+100 = full use of the gender cue), and misattachment (answer is not N1) in P1/P2 by frame,
which shows that misattachment is as frequent in the genitive frame g1, where it cannot cause a case error.
Usage (from src/llm_eval): python ../analysis/probe_summary.py X.jsonl [...]"""
import sys, os, json, warnings, importlib.util, pandas as pd
warnings.filterwarnings('ignore')
spec = importlib.util.spec_from_file_location('sa', 'score_attach.py'); sa = importlib.util.module_from_spec(spec); spec.loader.exec_module(sa)
for p in sys.argv[1:]:
    rows = []
    for j in map(json.loads, open(p, encoding='utf8')):
        if j['task'] != 'T': continue
        r = sa.st.loc[j['id']]; rows.append(dict(id=j['id'], fid=r.fid, cond=r.cond, ans=sa.classify(j['response'], r)))
    d = pd.DataFrame(rows)
    if d.empty: continue
    acc = {c: ((g.ans == ('NEAR' if c == 'L1' else 'N1')).mean() * 100) for c, g in d.groupby('cond')}
    n1 = {c: (g.ans == 'N1').mean() * 100 for c, g in d.groupby('cond')}
    mis = d[d.cond.isin(['P1', 'P2'])].groupby('fid').ans.apply(lambda a: (a != 'N1').mean() * 100)
    print(f'{p.split("results_")[-1]:55s} correct: P0 {acc["P0"]:.1f} P1 {acc["P1"]:.1f} P2 {acc["P2"]:.1f} LOW {acc["L1"]:.1f} | '
          f'N1 named in LOW {n1["L1"]:.1f} | cue sensitivity {n1["P1"]-n1["L1"]:+.1f} | misattachment in P1/P2 by frame: ' + ', '.join(f'{k} {v:.1f}' for k, v in mis.items()))
    if os.path.exists(p + '.A.pkl'):   # produced case by probe answer (P1/P2, accusative + nominative frames, head right, adjective scorable)
        A = pd.read_pickle(p + '.A.pkl'); m = A.merge(d[['id', 'ans']], on='id')
        m = m[m.cond.isin(['P1', 'P2']) & m.fid.isin(['a1', 'a5', 'a8', 'n1']) & m.n1ok & m.adj_found]
        print('    zero-shot diacritization by probe answer: ' + ' | '.join(f'answer {k}: wrong genitive {(g.cls=="wrong genitive").sum()}/{len(g)} = {(g.cls=="wrong genitive").mean()*100:.1f}%' for k, g in m.groupby('ans') if k in ('N1', 'NEAR')))
