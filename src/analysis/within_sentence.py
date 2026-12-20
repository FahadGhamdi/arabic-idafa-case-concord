"""Strict within-sentence comparison on the natural PADT set (exploratory, added after review; Sections 9, 10.2).
Keeps only the sentences that contain BOTH a distant and an adjacent adjective, and compares the genitive rate of the
distant and adjacent adjectives in those sentences (same scoring, weighting by head case and document bootstrap as the
pre-registered contrast, natstats.contrast).  The pre-registered secondary analysis 'adjacent items drawn only from the
distant sentences' keeps all distant items; this one restricts both sides.
Usage (from src/nat/code): python ../../analysis/within_sentence.py RESULTS.jsonl [...]"""
import os as _os; ROOT = _os.environ['REPRO_SRC']
import sys
sys.path.insert(0, ROOT + '/nat/code'); import nat_llm, score, extract, natstats
for p in sys.argv[1:]:
    R = nat_llm.load(p); recs = []
    for r in nat_llm.rows:
        out = R.get(r['id']); gw = [w if extract.LET.search(w or '') else None for w in r['gold']]
        m = score.align(gw, out) if out else {}
        for it in r['items']:
            recs.append(dict(sid=r['id'], doc=r['doc'], kind=it['kind'], case=it['case'], cue=it['cue'],
                             o=score.outcome(m.get(it['a']), it['case']), ho=score.outcome(m.get(it['h']), it['case'])))
    kinds = {}
    for x in recs: kinds.setdefault(x['sid'], set()).add(x['kind'])
    both = {s for s, k in kinds.items() if k == {'dist', 'adj'}}
    rr = [x for x in recs if x['sid'] in both]
    print(f'#### {p.split("/")[-1]}: sentences containing both kinds: {len(both)}')
    print('  within sentence, conditional  dist%, adj%, diff, lo, hi, n_dist, n_adj =', natstats.contrast(rr, cond=True))
    print('  within sentence, unfiltered   dist%, adj%, diff, lo, hi, n_dist, n_adj =', natstats.contrast(rr))
