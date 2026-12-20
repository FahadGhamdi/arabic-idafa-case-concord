"""Score the attachment question (task T): which noun does the adjective describe?
Usage: python score_attach.py results_X.jsonl [results_Y.jsonl ...]
For each item, the answer is classified as N1 (the head the adjective agrees with in P0/P1/P2), NEAR (the noun right
before the adjective), MID (the middle noun in P2), SUBJ/OTHER (another word in the sentence), or NONE.
In L1 the adjective agrees with the noun right before it, so the correct answer there is NEAR.
If a task-A pickle (<file>.A.pkl, from compare.py) exists, answers are cross-tabulated with the produced case."""
import json, re, sys, os, collections
import numpy as np, pandas as pd
DIAC = 'ًٌٍَُِّْٰ'
def norm(w):
    w = re.sub('[' + DIAC + 'ـ]', '', w)
    w = re.sub('[إأآٱ]', 'ا', w).replace('ى', 'ي').replace('ة', 'ه')
    w = re.sub('[^ء-ي]', '', w)
    return w
def bare(w):
    w = norm(w)
    for p in ('وال', 'بال', 'لل', 'ال'):
        if w.startswith(p) and len(w) - len(p) >= 2: return w[len(p):]
    return w
st = pd.read_csv(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'llm_stimuli.tsv'), sep='\t', dtype=str).set_index('id')

def classify(resp, r):
    resp = re.sub(r'<think>.*?</think>', '', resp, flags=re.S)
    toks = [bare(t) for t in re.findall('[ء-ْٰـ]+', resp)]
    toks = [t for t in toks if t]
    if not toks: return 'NONE'
    w = r.sent.split(); i1, ia = int(r.i_n1), int(r.i_adj)
    roles = {}
    roles[bare(w[i1])] = 'N1'
    if ia - 1 > i1: roles.setdefault(bare(w[ia - 1]), 'NEAR')
    for k in range(i1 + 1, ia - 1): roles.setdefault(bare(w[k]), 'MID')
    if bare(w[ia]) in toks and len(toks) == 1: return 'ADJ'
    for t in toks:                      # first content word of the answer that matches a sentence noun
        if t in roles: return roles[t]
    for t in toks:
        if t in {bare(x) for x in w}: return 'OTHER'
    return 'NONE'

def main(paths):
    allrows = []
    for p in paths:
        recs = [json.loads(l) for l in open(p, encoding='utf8')]
        rows = []
        for j in recs:
            if j['task'] != 'T': continue
            r = st.loc[j['id']]
            c = classify(j['response'], r)
            gold = 'NEAR' if r.cond == 'L1' else 'N1'
            rows.append(dict(model=os.path.basename(p), id=j['id'], fam=int(r.fam), fid=r.fid, cond=r.cond, ans=c, ok=c == gold, resp=j['response'][:40]))
        d = pd.DataFrame(rows)
        if d.empty: print(p, ': no T records'); continue
        print(f'\n######## {p}  ({len(d)} items)')
        t = pd.crosstab([d.fid, d.cond], d.ans, normalize='index').mul(100).round(1); t['acc'] = d.groupby(['fid', 'cond']).ok.mean().mul(100).round(1); t['n'] = d.groupby(['fid', 'cond']).size()
        print(t.to_string())
        print('\npooled over frames (excluding g1 is not needed: attachment does not depend on the case frame)')
        t2 = pd.crosstab(d.cond, d.ans, normalize='index').mul(100).round(1); t2['acc'] = d.groupby('cond').ok.mean().mul(100).round(1); print(t2.to_string())
        apk = p + '.A.pkl'
        if os.path.exists(apk):
            A = pd.read_pickle(apk)[['id', 'cls', 'n1ok']]
            m = d.merge(A, on='id')
            m = m[m.cond.isin(['P1', 'P2']) & ~m.fid.eq('g1') & m.n1ok]
            print('\n== P1/P2, accusative and nominative frames, N1 case correct: produced case (task A) by attachment answer (task T), row %')
            x = pd.crosstab([m.cond, m.ans], m.cls); x['n'] = x.sum(1)
            print((x.drop(columns='n').div(x.n, axis=0) * 100).round(1).assign(n=x.n).to_string())
            # how much of the genitive error happens despite a correct attachment answer?
            g = m[m.cls == 'wrong genitive']
            print(f'\nwrong-genitive items: {len(g)}; attachment answer among them: ' + ', '.join(f'{k} {v/len(g)*100:.0f}%' for k, v in g.ans.value_counts().items()))
        allrows.append(d)
    return pd.concat(allrows) if allrows else None

if __name__ == '__main__':
    main(sys.argv[1:])
