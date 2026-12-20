#!/usr/bin/env python3
"""Score results_<model>.jsonl against llm_stimuli.tsv. No dependencies.
Task A (diacritize): the adjective's final vowel is classed as correct / wrong_genitive / wrong_other / unmarked / altered_text.
Task B (choose): correct / wrong_genitive / wrong_other / unparsed.
Reports, per frame and condition: accuracy on all items, accuracy when the head noun N1 was vowelled correctly (task A), and how many items that filter keeps."""
import csv, json, re, sys, collections
DIAC='\u064B\u064C\u064D\u064E\u064F\u0650\u0651\u0652\u0670'
strip=lambda w: re.sub('['+DIAC+'\u0640]','',w)
def ending(w):
    w=w.replace('\u0640','')
    if re.search('\u064B[\u0627\u0649]?$|[\u0627\u0649]\u064B$',w): return 'a'
    t=''
    for ch in reversed(w):
        if ch in DIAC: t=ch+t
        else: break
    for ch,v in [('\u064C','u'),('\u064F','u'),('\u064D','i'),('\u0650','i'),('\u064E','a'),('\u0652','o')]:
        if ch in t: return v
    return ''
def clean(resp):
    resp=re.sub(r'<think>.*?</think>','',resp,flags=re.S); lines=[l.strip() for l in resp.splitlines() if re.search('[\u0621-\u064A]',l)]
    return re.sub('[^\u0621-\u0652\u0670 ]',' ',lines[-1]).split() if lines else []
def classify(v,gold): return 'correct' if v==gold else 'unmarked' if v not in('u','a','i') else 'wrong_genitive' if v=='i' else 'wrong_other'
stim={r['id']:r for r in csv.DictReader(open(sys.argv[2] if len(sys.argv)>2 else 'llm_stimuli.tsv',encoding='utf8'),delimiter='\t')}
A={};B={};C={};B3=collections.defaultdict(dict)
for l in open(sys.argv[1],encoding='utf8'):
    j=json.loads(l); r=stim[j['id']]; words=r['sent'].split()
    if j['task']=='C':
        lp=j['logp']; C[j['id']]=classify(max(lp,key=lp.get),r['gold_adj']); continue
    if j['task'].startswith('B3r'):
        m=re.search('[123١٢٣]',re.sub(r'<think>.*?</think>','',j['response'],flags=re.S))
        B3[j['id']][j['task']]=(j['order']['123١٢٣'.index(m.group())%3] if m else None, ('123١٢٣'.index(m.group())%3+1) if m else 0); continue
    if j['task']=='A':
        o=clean(j['response'])
        if len(o)==len(words) and all(strip(x)==y for x,y in zip(o,words)):
            A[j['id']]=(classify(ending(o[int(r['i_adj'])]),r['gold_adj']), ending(o[int(r['i_n1'])])==r['gold_n1'])
        else:
            m=[x for x in o if strip(x)==r['adj_word']]; n1=[x for x in o if strip(x)==r['n1_word']]   # text altered: salvage the two words if each is found exactly once
            A[j['id']]=(('altered_text' if len(m)!=1 else classify(ending(m[0]),r['gold_adj'])+'*'), len(n1)==1 and ending(n1[0])==r['gold_n1'])
    else:
        m=re.search('[123١٢٣]',re.sub(r'<think>.*?</think>','',j['response'],flags=re.S))
        if not m: B[j['id']]='unparsed'
        else: k='123١٢٣'.index(m.group())%3; B[j['id']]=classify(j['order'][k],r['gold_adj'])
def table(res,name,cond_filter=None):
    print(f'\n== {name}'); cells=collections.defaultdict(list)
    for i,v in res.items():
        r=stim[i]; cells[(r['fid'],r['frame'],r['cond'])].append((i,v))
    for key in sorted(cells):
        it=cells[key]; lab=[(v[0] if isinstance(v,tuple) else v).rstrip('*') for i,v in it]; n=len(lab); c=collections.Counter(lab)
        line=f' {key[0]} case={key[1]} {key[2]}: n={n} correct {c["correct"]/n*100:5.1f} | wrong-gen {c["wrong_genitive"]/n*100:5.1f} | wrong-other {c["wrong_other"]/n*100:4.1f} | unmarked/unparsed {(c["unmarked"]+c["unparsed"])/n*100:4.1f} | altered {c["altered_text"]/n*100:4.1f}'
        if cond_filter:
            keep=[(i,v) for i,v in it if cond_filter(i)]
            if keep: line+=f' || N1-correct subset: kept {len(keep)}/{n}, correct {sum((v[0] if isinstance(v,tuple) else v).rstrip("*")=="correct" for i,v in keep)/len(keep)*100:5.1f}'
        print(line)
n1ok=lambda i: A.get(i,(None,False))[1]
def table3(name):
    print(f'\n== {name}'); cells=collections.defaultdict(list); posc=collections.Counter()
    for i,rots in B3.items():
        r=stim[i]; cells[(r['fid'],r['frame'],r['cond'])].append((i,rots))
        for v,p in rots.values(): posc[p]+=1
    print(' chosen option position over all rotations (0=unparsed):',dict(sorted(posc.items())))
    for key in sorted(cells):
        it=cells[key]; g=stim[it[0][0]]['gold_adj']
        bal=[sum(v==g for v,p in rots.values())/len(rots) for i,rots in it]
        gen=[sum(v=='i' and g!='i' for v,p in rots.values())/len(rots) for i,rots in it]
        cons=[len(rots)==3 and len(set(v for v,p in rots.values()))==1 for i,rots in it]
        allok=[len(rots)==3 and all(v==g for v,p in rots.values()) for i,rots in it]
        line=f' {key[0]} case={key[1]} {key[2]}: n={len(it)} position-balanced acc {sum(bal)/len(bal)*100:5.1f} | right in all 3 rotations {sum(allok)/len(it)*100:5.1f} | same answer in all 3 {sum(cons)/len(it)*100:5.1f} | wrong-gen {sum(gen)/len(gen)*100:5.1f}'
        if A:
            keep=[k for k,(i,rots) in enumerate(it) if n1ok(i)]
            if keep: line+=f' || N1-correct subset (kept {len(keep)}/{len(it)}): balanced acc {sum(bal[k] for k in keep)/len(keep)*100:5.1f}'
        print(line)
if A: table(A,'TASK A: diacritize the sentence',n1ok)
if B: table(B,'TASK B: choose the vowelled form',n1ok if A else None)
if C: table(C,'TASK C: log-probability of the three vowelled variants (argmax)',n1ok if A else None)
if B3: table3('TASK B3: instructed choice, 3 rotations of the options')
SEL=C if C else B
both=[i for i in A if i in SEL]
if both:
    ct=collections.Counter((A[i][0].rstrip('*')=='correct',SEL[i]=='correct') for i in both if stim[i]['cond'] in('P1','P2') and stim[i]['frame']!='g')
    print('\n== production (A) vs '+('log-prob choice (C)' if C else 'instructed choice (B)')+' on P1/P2 items (nominative+accusative):',{f'A_{"ok" if a else "wrong"}/B_{"ok" if b else "wrong"}':n for (a,b),n in ct.items()})
