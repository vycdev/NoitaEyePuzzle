"""E3 support by partition into repeated slots followed by singleton runs."""
from collections import Counter
import itertools,time,json
from functools import lru_cache
from padding import choices,ordered
from signs import OUT,base
from replay import read

T = 'SEeKTHEeNDTELEPORTYOURrEWARD'
K = len(T)
BREAKS = {4,7,10,18,22}
BOUND = [j for j in range(18,K) if T[j] in T[:18]]


def anchors(x):
    bank = {c:choices(T,list(range(K)),x,c) for c in set(T) if T.count(c)>1}
    order = sorted(bank,key=lambda c:(len(bank[c]),c))
    def add(h,path,used):
        if h==len(order):
            yield {i:1+i+s for i,s in path}
            return
        for v,r in bank[order[h]]:
            if v not in used:
                z = sorted(r+path)
                if ordered(z):
                    yield from add(h+1,z,used|{v})
    yield from add(0,[],set())


def segments(x,a):
    used = {x[j] for j in a.values()}
    keys = [-1]+sorted(a)
    out = []
    for lo,hi in zip(keys,keys[1:]):
        left,right = a.get(lo,0),a[hi]
        row = []
        for js in itertools.combinations(range(left+1,right),hi-lo-1):
            ranks = {x[j] for j in js}
            if len(ranks)!=len(js) or ranks&used:
                continue
            path = (left,)+js+(right,)
            gaps = [lo+i+1 for i,(l,r) in enumerate(zip(path,path[1:])) if r-l>1 and lo+i+1>0]
            row.append((sum(1<<v for v in ranks),js+(right,),len(gaps),len(set(gaps)-BREAKS)))
        out.append(row)
    assert keys[-1]==K-1
    return out


def count(x,a):
    parts = segments(x,a)
    if not all(parts):
        return None
    other = [0]*(len(parts)+1)
    for h in reversed(range(len(parts))):
        other[h]=other[h+1]
        for m,*_ in parts[h]:
            other[h]|=m
    @lru_cache(None)
    def visit(h,seen):
        if h==len(parts):
            return 1,0,(0,()),(0,()),()
        n,after,first,second = 0,0,(999,()),(999,())
        union = None
        for mask,path,gaps,inside in parts[h]:
            if mask&seen:
                continue
            v,late,p,q,possible = visit(h+1,(seen|mask)&other[h+1])
            if not v:
                continue
            n+=v
            after+=(v if path[0]>=24 else 0) if h==0 else late
            first=min(first,(gaps+p[0],path+p[1]))
            second=min(second,(inside+q[0],path+q[1]))
            bits = tuple(1<<j for j in path)+possible
            union = bits if union is None else tuple(u|z for u,z in zip(union,bits))
        return n,after,first,second,union
    return visit(0,0)


def main():
    start = time.monotonic()
    x = read()[4]
    supports = [0]*K
    total=late=raw=good=0
    predictions = Counter()
    best = [(999,()),(999,())]
    for a in anchors(x):
        raw+=1
        if time.monotonic()-start>600:
            raise TimeoutError
        row = count(x,a)
        if not row or not row[0]:
            continue
        n,l,p,q,sets = row
        total+=n
        late+=l
        good+=1
        predictions[tuple(a[i] for i in BOUND)]+=n
        for j,cand in enumerate((p,q)):
            best[j]=min(best[j],cand)
        supports=[u|v for u,v in zip(supports,sets)]
    for j,(score,path) in enumerate(best):
        assert base.pairs_ok(T,[x[i] for i in path])
        assert score==sum(v-u>1 and (not j or i not in BREAKS)
                          for i,(u,v) in enumerate(zip(path,path[1:]),1))
    byslot = [[i for i in range(len(x)) if mask&(1<<i)] for mask in supports]
    out = dict(raw=raw,good=good,total=total,late=late,best=best,supports=byslot,
               predicted=BOUND,tuples=sorted(predictions.items()))
    print(raw,good,total,late,best,len(predictions),list(map(len,byslot)))
    (OUT/'census.json').write_text(json.dumps(out))
    print(time.monotonic()-start)


if __name__=='__main__':
    main()
