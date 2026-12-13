"""Any ordering by capacities and any internal insertions by subsequence."""
from screen import sources,base,pattern,OUT,NAMES
from collections import Counter
import skip,itertools,json,time

def check(seq,rows):
    freq=list(map(Counter,rows))
    ranks=set.intersection(*(set(range(83)) for _ in rows))
    D={v:{r for r in ranks if all(f[r]>=s.count(v) for f,s in zip(freq,seq))}
       for v in set(seq[0]+seq[1])}
    # Check every domain via repetitions of the raw label.
    for v in D:
        assert D[v]=={r for r in range(83) if all(row.count(r)>=sum(a==v for a in s)
                      for s,row in zip(seq,rows))}
    matched={}
    def aug(v):
        seen.add(v)
        for r in sorted(D[v]):
            if r not in matched or (matched[r] not in seen and aug(matched[r])):
                matched[r]=v
                return True
        return False
    possible=True
    for v in sorted(D,key=lambda v:(len(D[v]),v)):
        seen=set()
        if not aug(v):
            # All neighbors already used by vertices inside seen.
            assert len(set.union(*(D[u] for u in seen)))<len(seen)
            possible=False
            break
    if possible:
        assert set(matched.values())==set(D) and all(r in D[v] for r,v in matched.items())
    return possible,sorted(v for v in D if not D[v])

def run(words,mode,x,remove):
    if remove:words=[[w for w in s if not w.startswith('SILM')] for s in words]
    seq=[pattern(s,mode)[0] for s in words]
    pat=[(t,[j for j,w in enumerate(g) for _ in w]) for t,g in zip(seq,words)]
    skip.plants(pat,mode+2*remove)
    counts=Counter()
    for i,j in itertools.permutations(range(9),2):
        rows=[x[i],x[j]]
        ok,missing=check(seq,rows)
        counts['capacity']+=not missing
        counts['distinct']+=ok
        for (c,h) in missing:counts['absent '+c+str(h)]+=1
        keys=skip.demands(pat)
        compat=skip.test({v:skip.options(pat,rows,v,False) for v in keys})
        assert compat==skip.earliest(pat,rows,keys,False)
        counts['subsequence']+=compat
    return dict(counts=counts,demands={c+str(h):[s.count((c,h)) for s in seq] for c,h in sorted(set(sum(seq,[])))})
if __name__=='__main__':
    start=time.monotonic()
    skip.cases()
    words=sources()[1];x=base.eyes()
    d={f'{m}-{r}':run(words,m,x,r) for m in range(2) for r in range(2)}
    d['maxFrequency']=[max(Counter(row).values()) for row in x]
    d['seconds']=time.monotonic()-start
    print(d)
    (OUT/'spread.json').write_text(json.dumps(d,indent=1)+'\n')
