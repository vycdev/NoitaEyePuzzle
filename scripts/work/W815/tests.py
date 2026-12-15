"""Finite permutation, full chart and cut checks independent of search order."""
from itertools import combinations, permutations, product
from collections import defaultdict, Counter
from ctypes import c_int
from random import Random
from data815 import EDGES, packet, model, CELLS
from search import lib, cap, extract, table, native, direct_tables
from charts import complete, certificate, minimum, materialize, permutation_pair
from run import save, Timer


def small():
    n=4
    perms=list(permutations(range(n)))
    sub=defaultdict(list)
    costs={}
    for p in perms:
        for i in range(1<<n):
            sub[tuple((a,p[a]) for a in range(n) if i>>a&1)].append(p)
        seen=[p]
        costs[p,p]=0
        for a in seen:
            for i,j in combinations(range(n),2):
                b=list(a)
                b[i],b[j]=b[j],b[i]
                q=tuple(b)
                if (p,q) not in costs:
                    costs[p,q]=costs[p,a]+1
                    seen.append(q)
    for a,b in product(sub,repeat=2):
        cheap=min(costs[x,y] for x in sub[a] for y in sub[b])
        maps,d=permutation_pair(dict(a),dict(b),n)
        x,y=[tuple(z[i] for i in range(n)) for z in maps]
        assert x in sub[a] and y in sub[b]
        assert costs[x,y]==cheap==d==minimum(a,b)
    return len(sub)**2


def partitions(size):
    def generate(xs,highest):
        if len(xs)==size:
            yield xs
        else:
            for n in range(highest+2):
                yield from generate(xs+(n,),max(highest,n))
    yield from generate((),-1)


def exhaustive(state):
    charts,diff,size=state
    for part in partitions(size):
        if any(part[u]==part[v] for u,v in diff):
            continue
        renamed=[{part[z]:x for z,x in m.items()} for m in charts]
        if all(len(x)==len(y) for x,y in zip(charts,renamed)) and all(
                minimum(x.items(),y.items())<=2 for x,y in zip(renamed[::2],renamed[1::2])):
            return part


def arbitrary(rng):
    # No parallel text assumed. Generate internally injective charts.
    stats=Counter()
    for _ in range(1600):
        size=rng.randrange(4,9)
        def one():
            m=rng.randint(1,min(5,size))
            return dict(zip(rng.sample(range(size),m),rng.sample(range(6),m)))
        state=tuple(one() for _ in range(8)),[tuple(rng.sample(range(size),2)) for _ in range(3)],size
        p=exhaustive(state)
        a,b=complete(state),complete(state,True)
        assert (p is None)==(a is None)==(b is None)
        stats['reject' if p is None else 'merge' if len(set(p))<size else 'distinct']+=1
    return stats


def tiny(rng):
    stats=Counter()
    for trial in range(80):
        n=4+trial%4
        letters=rng.randrange(4,10)
        if trial%3:
            data=[rng.randrange(letters) for _ in range(n)]
            rows=tuple(bytes(rng.sample(range(letters),letters)[x] for x in data)
                       for _ in range(4))
        else:
            rows=tuple(bytes(rng.sample(range(10),n)) for _ in range(4))
        direct_tables(rows)
        tabs={pair:table(rows[pair[0]],rows[pair[1]]) for pair in EDGES}
        groups=Counter()
        passing=set()
        for cuts in product(range(-1,n),repeat=4):
            if any(tabs[i,j][(cuts[i]+1)*(n+1)+cuts[j]+1]!=2 for i,j in EDGES):
                continue
            groups[0]+=1
            status,state=materialize(rows,cuts)
            if status==4:
                p=complete(state)
                if state[2]<=8 and (p is None or trial%5==1):
                    alt=exhaustive(state)
                    assert (p is None)==(alt is None)
                    stats['partitions_checked']+=1
                if p is not None:
                    passing.add(cuts)
                    status=5
            for alt in (2,3):
                assert status==lib.specific(b''.join(rows),n,(c_int*4)(*cuts),alt)
            groups[status]+=1
        for alt in (0,1):
            _,_,out,counts=native(rows,alt,2,limit=(n+1)**4)
            assert all(counts[i]==groups[i] for i in range(6))
            assert set(out)==passing
        stats.update({'state'+str(k):v for k,v in groups.items()})
    return stats


def large():
    stats=Counter()
    for cell in CELLS:
        for i in range(12):
            texts,loc,cuts,k,_=packet(*cell,i)
            for arm in ('long','short'):
                ct=model.encode(texts[arm],k)
                rows=extract(ct,loc,35)
                if i<2:
                    direct_tables(rows)
                    stats['direct_tables']+=6
                for level in (1,2):
                    a=native(rows,0,level,limit=4096)
                    b=native(rows,1,level,limit=4096)
                    if len(a[2])<4096:
                        assert a[3]==b[3] and set(a[2])==set(b[2])
                        stats['full_joins']+=1
                for cut in native(rows,0,1,limit=16)[2]:
                    status,state=materialize(rows,cut)
                    assert status==4
                    p=complete(state)
                    for alt in (2,3):
                        assert (4 if p is None else 5)==lib.specific(b''.join(rows),35,(c_int*4)(*cut),alt)
                    if p is not None:
                        cert=certificate(rows,cut,state,p)
                        stats['merged']+=cert['merges']>0
                    stats['joint']+=1
    return stats


if __name__=='__main__':
    cap()
    timer=Timer()
    rng=Random('815/tests')
    result={}
    for fn in (small,arbitrary,tiny,large):
        result[fn.__name__]=fn(rng) if fn in (arbitrary,tiny) else fn()
        print(fn.__name__,result[fn.__name__],flush=True)
    save('tests',dict(**result,timing=timer.end()))
