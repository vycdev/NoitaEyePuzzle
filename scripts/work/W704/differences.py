"""Different proof by necessary disequalities of counts in two prefixes."""
from itertools import combinations
from collections import Counter
from random import Random
from time import perf_counter
from core import from_csv,save,frame
from controls import plants,encode
from relax import direct


def bare(g,rows,prior):
    common={}
    for row in rows:
        at=[i for i,x in enumerate(row) if x in g]
        for j,i in enumerate(at):
            parent=row[i-1] if i else prior
            if parent not in g and common.setdefault(j,row[i])!=row[i]:
                return False
    return True


def search(n,rows,prior,limit=50_000_000,full=False):
    """Use counts in prefixes as linear forms on the incidence vector.
    Slots with equal coefficients in two events cancel exactly, irrespective
    of what happens to other undecided bits.
    """
    before=[]
    event=[]
    loc=[0]*n
    for m,row in enumerate(rows):
        counters=[0]*n
        prev=0 if prior is None else 1<<prior
        for x in row:
            pos=len(event)
            loc[x]|=1<<pos
            event.append((m,x,prev))
            before.append(tuple(counters))
            counters[x]+=1
            prev=1<<x
    diff={}
    def change(i,j):
        key=(i,j)
        if key not in diff:
            mask=event[i][2]|event[j][2]
            for k,(a,b) in enumerate(zip(before[i],before[j])):
                if a!=b:
                    mask|=1<<k
            diff[key]=mask
        return diff[key]

    ok=Counter()
    strict=Counter()
    calls=0
    mass=0
    dead=0
    def branch(fixed,available,hits):
        nonlocal calls,mass,dead
        if calls==limit:
            raise TimeoutError
        calls+=1
        tables={}
        m0=-1
        choices=available
        best=n+1
        valid=True
        scan=hits
        while scan:
            i=(scan&-scan).bit_length()-1
            scan&=scan-1
            m,x,prev=event[i]
            if m!=m0:
                t=0
                m0=m
            if not prev&fixed:
                j=tables.setdefault(t,i)
                if event[j][1]!=x:
                    valid=False
                    options=change(i,j)&available
                    if not options:
                        choices=0
                        break
                    count=bin(options).count('1')
                    if count<best:
                        choices=options
                        best=count
            t+=1
        if valid:
            g=tuple(i for i in range(n) if (fixed>>i)&1)
            ok[len(g)]+=1
            if full and direct(g,rows,prior):
                strict[len(g)]+=1
        elif not choices:
            dead+=1
        # The subcube that takes no repair includes the current subset.
        # If valid, options were set to all undecided labels, hence mass 1.
        mass+=1<<bin(available^choices).count('1')
        while choices:
            bit=choices&-choices
            choices^=bit
            available^=bit
            branch(fixed|bit,available,hits|loc[bit.bit_length()-1])
    limited=False
    try:
        branch(0,(1<<n)-1,0)
    except TimeoutError:
        limited=True
    if not limited:
        assert mass==1<<n
    return dict(capped=limited,nodes=calls,conflicts_without_repair=dead,
                distinct_event_pairs=len(diff),represented=str(mass),
                counts=ok,strict=strict)


def check(rng):
    seen=0
    for _ in range(160):
        n=rng.randrange(2,12)
        rows=[[rng.randrange(n) for _ in range(rng.randrange(14))]
              for _ in range(rng.randrange(1,10))]
        prior=rng.choice([None,rng.randrange(n)])
        a=search(n,rows,prior,full=True)
        counts=Counter()
        strict=Counter()
        for k in range(n+1):
            for g in combinations(range(n),k):
                if bare(g,rows,prior):
                    counts[k]+=1
                if direct(g,rows,prior):
                    strict[k]+=1
                seen+=1
        assert not a['capped'] and a['counts']==counts and a['strict']==strict
    assert search(3,[[0],[1]],None,1)['capped']
    positive=0
    for b,state,c,offset,skip,mixed,groups,sources,prev,lang,stop in plants(rng):
        rows=encode(groups,b,state,offset,skip,sources,prev,Counter())
        for g in groups:
            if skip and len(g)==2:
                continue
            assert bare(tuple(b[i] for i in g),rows,prev)
            positive+=1
    return dict(subsets=seen,packets=160,positive=positive)


if __name__=='__main__':
    t=perf_counter()
    res={'tests':check(Random(704))}
    print(res,flush=True)
    for c in (1,3):
        rows,prior=frame(from_csv(),c)
        a=search(83,rows,prior,full=True)
        # Requiring only equal non-deletion outputs in order after skipping
        # the forced calls. Each pair has at most one possible forced output.
        a['skipping_pairs']=sum(len(set.union(*[
            {(j,v) for j,v in enumerate(r)} for r in tapes]))
            == max(map(len,tapes)) for g in combinations(range(83),2)
            for tapes in [[[v for v,p in zip(r,[prior]+r) if v in g and p not in g]
                           for r in rows]])
        print(c,a,perf_counter()-t,flush=True)
        res[c]=a
    res['seconds']=perf_counter()-t
    save('differences.json',res)
