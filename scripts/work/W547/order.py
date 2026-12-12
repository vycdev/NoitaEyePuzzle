"""Any line permutation, repeated signs constrained only, no Eye map emitted."""
from base import *
from itertools import permutations, product, chain
from time import perf_counter

def fits(options,cap):
    if not options:return True
    choices,rest=options[0],options[1:]
    for need in choices:
        if all(cap[i,v]>=n for i,v,n in need):
            for i,v,n in need:cap[i,v]-=n
            ok=fits(rest,cap)
            for i,v,n in need:cap[i,v]+=n
            if ok:return True
    return False

def analyze(rows,wire):
    # Index occurrences in a line as layers: slots (i,1)...(i,m).
    # All required slots must support the same feature.
    cap=Counter((i,v) for i,row in enumerate(rows) for v in row)
    slots=defaultdict(set)
    for (i,v),n in cap.items():
        for h in range(1,n+1):slots[i,h].add(v)
    demand=defaultdict(Counter)
    ids=[i for i,row in enumerate(rows) for _ in row]
    assert len(ids)==len(wire)
    for i,c in zip(ids,wire):demand[c][i]+=1
    pair=True
    empty=miss=0
    options=[]
    for req in demand.values():
        n=sum(req.values())
        if n<2:continue
        support=Counter()
        for i,k in req.items():
            for h in range(1,k+1):
                support.update(slots[i,h])
        if pair:
            pair=all(slots[i,2] for i,h in req.items() if h>=2) and all(
                not slots[i,1].isdisjoint(slots[j,1]) for i,j in combinations(req,2))
        good=[v for v,count in support.items() if count==n]
        empty+=int(not good)
        miss+=n-max(support.values())
        options.append([[(i,v,h) for i,h in req.items()] for v in sorted(good)])
    possible=not empty and fits(sorted(options,key=len),cap)
    # Independent via literal line multisets aligned with each occurrence.
    bins=[Counter(row) for row in rows]
    groups=defaultdict(list)
    for c,i in zip(wire,ids):groups[c].append(i)
    fail=lost=0
    pairs=True
    for occ in groups.values():
        if len(occ)==1:continue
        if pairs:
            for a,b in combinations(occ,2):
                if not any(bins[b][v]>(a==b) for v in bins[a]):
                    pairs=False
                    break
        counts=Counter(occ)
        best=max(sum(min(m,bins[i][v]) for i,m in counts.items()) for v in
                 set().union(*(bins[i] for i in counts)))
        fail+=int(best<len(occ))
        lost+=len(occ)-best
    assert (fail,lost,pairs)==(empty,miss,pair)
    return int(pair),empty,miss,int(possible)

def test():
    g=rng('order',1)
    for i in range(500):
        rows=[[g.randrange(3) for _ in range(g.randrange(1,4))] for j in range(3)]
        wire=[g.randrange(4) for _ in chain(*rows)]
        ok=any(len(set(zip(wire,chain(*perm))))==len(set(wire))
               for perm in product(*(permutations(row) for row in rows)))
        assert ok==analyze(rows,wire)[-1]
    # Two distinct repeated classes compete for the only common value.
    assert analyze([[1,2],[1,3]],[1,2,1,2])==(1,0,0,0)
    assert analyze([[1,2],[2,1]],[1,2,1,2])==(1,0,0,1)

def main():
    start=perf_counter()
    test()
    head,y,w=inputs()
    counts=defaultdict(Counter)
    examples={}
    for l,runs in books().items():
        for shape in sorted(set(q[3] for q in w)):
            ws=[q for q in w if q[3]==shape]
            for r,ends,lines in pack(runs,shape):
                for name,feature in [('both',lambda s:s[0]+s[-1]),('first',lambda s:s[0]),('last',lambda s:s[-1])]:
                    rows=[[feature(s) for s in line] for line in lines]
                    for p,j,a,_,scopes in ws:
                        pair,fail,lost,ok=analyze(rows,y[p][a:a+sum(shape)])
                        for s in scopes:
                            key=f'{s} {l} {name}'
                            d=counts[key]
                            d.update(n=1,pair=pair,classes=int(fail==0),feasible=ok)
                            d['min_empty']=min(d.get('min_empty',999),fail)
                            if lost<d.get('min_wrong',999):
                                d['min_wrong']=lost
                                examples[key]=N[p],j,r,ends
    print(dict(counts))
    save('order.json',dict(stats=counts,witness=examples,tiny=502,seconds=perf_counter()-start))
if __name__=='__main__':main()
