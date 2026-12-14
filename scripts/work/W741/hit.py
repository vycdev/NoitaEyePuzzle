"""Minimum number of distinct reset-card positions to touch all failures.
The value six means at least six. No candidate reset is generated."""
from check import *
from stops import slices
from collections import Counter


def pairs(rows):
    if not rows:return 0,0
    start=time.process_time()
    labels=sorted(set.union(*rows))
    full=(1<<len(rows))-1
    covers=[sum(1<<j for j,r in enumerate(rows) if x in r) for x in labels]
    if full in covers:return 1,len(covers)
    hit=[0]*len(rows)
    seen=len(covers)
    for i,(a,b) in enumerate(combinations(covers,2)):
        seen+=1
        if a|b==full:return 2,seen
        m=a|b
        while m:
            low=m&-m
            hit[low.bit_length()-1]|=1<<i
            m^=low
    for extra in (1,2,3):
        for choices in combinations(covers,extra):
            seen+=1
            if seen>=CAP or (seen%1024==0 and time.process_time()-start>1500):
                return -1,seen
            todo=full
            for bits in choices:todo&=~bits
            ok=-1
            while todo and ok:
                low=todo&-todo
                ok&=hit[low.bit_length()-1]
                todo^=low
            if ok:return extra+2,seen
    return 6,seen


def native(collection):
    lines=[' '.join(map(str,[len(rows)]+[x for r in rows for x in [len(r)]+sorted(r)])) for rows in collection]
    return run('hit',lines)


def oracle(rows):
    labels=sorted(set().union(*rows))
    for k in range(6):
        for s in combinations(labels,k):
            if all(not r.isdisjoint(s) for r in rows):return k
    return 6


def go():
    rng=random.Random(741)
    sm=[]
    for n in range(3,14):
        for _ in range(50):
            sm.append([set(rng.sample(range(n),rng.randrange(n//2+1)+1))
                       for _ in range(rng.randrange(24))])
    results,tiny_time=native(sm)
    for k,rows in enumerate(sm):
        assert oracle(rows)==pairs(rows)[0]==results[k][0]
    print('tiny',len(sm),Counter(x[0] for x in results),flush=True)
    data=json.loads((OUT/'stops.json').read_text())
    W=slices(eyes())
    assert data['offsets']==[list(x[:2]) for x in W]
    fixed=set(DECKS['D'][74:])
    tests=[]
    for k,lengths,counts in data['rows']:
        assert len(lengths)==len(W)
        conflicts=[set(w[:l]) for l,(_,i,w) in zip(lengths,W) if l>0]
        tests.extend([conflicts,[r-fixed for r in conflicts]])
    stats,t=native(tests)
    start=time.process_time()
    pairs_data=[pairs(z) for z in tests]
    second=time.process_time()-start
    assert all(x[0]==y[0] for x,y in zip(stats,pairs_data))
    print(t,second,Counter(x[0] for x in stats[::2]),Counter(x[0] for x in stats[1::2]))
    out=dict(controls=len(sm),control_cpu=tiny_time,native=t,second=second,
             rows=[[9+i,len(tests[2*i]),[stats[2*i],pairs_data[2*i]],
                    [stats[2*i+1],pairs_data[2*i+1]]] for i in range(len(tests)//2)])
    (OUT/'hit.json').write_text(json.dumps(out)+'\n')


if __name__=='__main__':go()
