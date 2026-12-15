"""One-step universal coverage by switches with lookahead. No trajectory on eyes."""
from setup814 import A, deals, eyes, packets, save, rng
from collections import Counter
import itertools as it
import time

def subsets(xs):
    return it.chain.from_iterable(it.combinations(xs,j) for j in range(len(xs)+1))

def analytic(s,q,R):
    # For |B| <= n-3 every Q anchor must be internal. Once this
    # holds, every external nonprinted card needs its own offset.
    n=len(s)
    assert 0<len(R)<=n-3
    if any(q[r] not in R for r in R): return None
    ds=set()
    for r in R:
        z=s.index(r)
        if z in R and z!=q[r]: return None
        ds.update((j-r)%n for j,x in enumerate(q) if x not in R and x!=z)
    assert 0 not in ds and len(ds)>=n-len(R)-1
    return frozenset(ds)

def direct(s,q,R,ds):
    # Positions just AFTER the gather. Try every allowed exchange by
    # literal replay. Return false on any uncovered next card.
    n=len(s)
    for r in R:
        can=set()
        for d in (0,*ds):
            deck=list(s)
            x,y=q[r],q[(r+d)%n]
            deck[x],deck[y]=deck[y],deck[x]
            cards={deck[i] for i in R}
            if r not in cards: can.update(cards)
        if len(can)!=n-1: return False
    return True

def closure(q,max_n,yes=frozenset(),no=frozenset()):
    left=set(q)-yes-no
    if not left:
        if yes: yield yes
        return
    j=min(left)
    # Omit implies that the preimage must be omitted too.
    absent={j}
    x=q.index(j)
    while x not in absent:
        absent.add(x)
        x=q.index(x)
    yield from closure(q,max_n,yes,no|absent)
    chosen={j}
    x=q[j]
    while x not in chosen:
        chosen.add(x)
        x=q[x]
    if len(yes|chosen)<=max_n:
        yield from closure(q,max_n,yes|chosen,no)

def banks(s,q):
    cycles=A.bank_api.cycles(q)
    pool={frozenset(it.chain(*group)) for group in subsets(cycles)
          if group and sum(map(len,group))<=37}
    assert set(closure(q,37))==pool
    universe=set(range(1,83))
    result={}
    for R in pool:
        d=analytic(s,q,R)
        assert direct(s,q,R,universe)==(d is not None)
        if d is None: continue
        assert direct(s,q,R,d)
        # Each retained distance has to cover an outside card for
        # at least one reader that no other choice can bring inside.
        for value in d:
            assert not direct(s,q,R,universe-{value})
        result[R]=d
    return dict(cycles=sorted(map(len,cycles)),tested=len(pool),
                joint=sorted(Counter((len(r),len(d)) for r,d in result.items()).items())),result

def tiny():
    n=4
    count=good=0
    base=bytes(range(n))
    for s,q in it.product(map(bytes,it.permutations(base)),repeat=2):
        for r in base:
            R={r}
            ds=analytic(s,q,R)
            for d in subsets(range(1,n)):
                ok=direct(s,q,R,d)
                assert ok==(ds is not None and ds<=set(d))
                count+=1
                good+=ok
    # Include multiple readers and fixed points as well.
    rand=rng('universal')
    n=6
    for _ in range(32):
        s,q=(bytes(rand.sample(range(n),n)) for _ in (0,1))
        for ss in subsets(range(n)):
            if not 0<len(ss)<=n-3: continue
            R=set(ss)
            ds=analytic(s,q,R)
            for d in subsets(range(1,n)):
                ok=direct(s,q,R,d)
                assert ok==(ds is not None and ds<=set(d))
                count+=1
                good+=ok
    return [count,good]

def main():
    start=time.process_time()
    info=dict(tiny=tiny())
    tables=[banks(s,q) for b,s,q in deals()]
    info['laws']=[data for data,_ in tables]
    print(info,flush=True)
    info['pre_cpu']=time.process_time()-start
    obs,_=eyes()
    info['packets']={}
    for name,models,rows in packets(obs):
        start=time.process_time()
        out=[]
        for m,(b,s,q) in enumerate(models):
            for f in (1,3):
                starts={b.index(x[f]) for x in rows}
                eligible=[(len(r),len(d)) for r,d in tables[m][1].items() if starts<=r]
                assert len(eligible)==sum(all(w[f] in {b[x] for x in r} for w in rows)
                                          for r in tables[m][1])
                out.append([m,f,len(starts),len(eligible),min((v for a,v in eligible),default=None)])
        info['packets'][name]=dict(cells=out,cpu=time.process_time()-start)
        print(name,sum(q[3]>0 for q in out))
    save('universal',info)

if __name__=='__main__': main()
