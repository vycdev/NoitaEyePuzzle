"""Constrain the anagram envelope by each half's content."""
import itertools as it,json,time
from collections import Counter,defaultdict
import crib as c
from anagrams import profiles,profile,exact

a,b=''.join(c.A),''.join(c.B)
target=Counter((a.count(v),b.count(v)) for v in set(a+b))


def paired(x,y):
    # Generate groups via required predecessor, branch on first uncovered label.
    labels=set(x+y)
    by=defaultdict(list)
    for z in labels:
        groups=[{z}]
        noninitial={row[j-1] if j else None for row in (x,y) for j,v in enumerate(row) if v==z}
        if len(noninitial)==1 and None not in noninitial:
            groups.append({z,next(iter(noninitial))})
        for group in groups:
            key=tuple(sum(v in group for v in row) for row in [x,y])
            if key in target:
                for v in group: by[v].append((group,key))
    def visit(s,needs):
        if not s: return not any(needs.values())
        v=min(s,key=lambda z:len(by[z]))
        for g,k in by[v]:
            if needs[k] and g<=s:
                needs[k]-=1
                if visit(s-g,needs): return True
                needs[k]+=1
        return False
    return visit(labels,target.copy())


def replay(x,y):
    # Enumerate one- and two-rank combinations per required multiplicity.
    options=defaultdict(set)
    labels=set(x+y)
    for size in (1,2):
        for g in it.combinations(labels,size):
            key=(sum(x.count(z) for z in g),sum(y.count(z) for z in g))
            if key not in target: continue
            if len({v for r in (x,y) for j,v in enumerate(r) if v in g and (j==0 or r[j-1] not in g)})!=1: continue
            options[key].add(frozenset(g))
    needs=sorted(target.elements(),key=lambda z:len(options[z]))
    def test(i,s):
        if not s: return i==len(needs)
        return any(test(i+1,s-g) for g in options[needs[i]] if g<=s)
    return test(0,labels)


if __name__=='__main__':
    start=time.monotonic()
    for i in range(24):
        r=c.rng('halves',i+1)
        x,y=[c.flags(''.join(r.sample(s,len(s)))) for s in [a,b]]
        assert paired(x,y) and replay(x,y)
    p=c.eyes()
    prof=profiles(a+b)
    counts=profile(Counter(a+b).values())
    hits=[]
    n=0
    for u,x in zip(c.NAMES,p):
        for v,y in zip(c.NAMES,p):
            for i in range(len(x)-10):
                for j in range(len(y)-31):
                    if u==v and max(i,j)<min(i+11,j+32): continue
                    l,r=x[i:i+11],y[j:j+32]
                    if profile(Counter(l+r).values()) not in prof or not exact(counts,l+r,11): continue
                    n+=1
                    ok=paired(l,r)
                    assert ok==replay(l,r)
                    if ok: hits.append([u,i,v,j])
    assert n==518
    result=dict(unrestricted=n,restricted=hits,seconds=time.monotonic()-start)
    print(result)
    (c.OUT/'halves.json').write_text(json.dumps(result,indent=1)+'\n')
