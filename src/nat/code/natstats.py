import random, collections
def contrast(recs,cond=False,cue_only=False,B=4000,seed=1):
    """recs: list of dict(doc,kind,case,cue,o,ho). Weighted (by distant counts per case) difference in genitive rate distant-adjacent.
    cond: keep items whose head output case is correct. Returns (dist%, adj%, diff, lo, hi, n_dist, n_adj)."""
    R=[r for r in recs if (not cond or r['ho']=='correct') and (not cue_only or r['kind']!='dist' or r['cue'])]
    def stat(rs):
        cnt=collections.defaultdict(lambda:[0,0])
        for r in rs: c=cnt[r['kind'],r['case']]; c[0]+=r['o']=='gen'; c[1]+=1
        w={cs:cnt['dist',cs][1] for cs in ('n','a')}; W=sum(w.values())
        if W==0: return None
        d=sum(cnt['dist',cs][0] for cs in w)/W
        a=0
        for cs in w:
            if w[cs]==0: continue
            if cnt['adj',cs][1]==0: return None
            a+=w[cs]/W*cnt['adj',cs][0]/cnt['adj',cs][1]
        return d,a,d-a
    s=stat(R); bydoc=collections.defaultdict(list)
    for r in R: bydoc[r['doc']].append(r)
    docs=list(bydoc); rng=random.Random(seed); bs=[]
    for _ in range(B):
        rs=[r for d in (rng.choice(docs) for _ in docs) for r in bydoc[d]]
        x=stat(rs)
        if x: bs.append(x[2])
    bs.sort(); lo=bs[int(.025*len(bs))]; hi=bs[int(.975*len(bs))]
    nd=sum(r['kind']=='dist' for r in R); na=sum(r['kind']=='adj' for r in R)
    return tuple(round(100*v,1) for v in (*s,lo,hi))+(nd,na)
