"""Integer physical exposure bounds without SciPy, using the checked piece census."""
from check import *
from audit import group_list
from tight import pace
from itertools import product

B,C,S0=load()
receipt=json.loads((OUT/'exempt.json').read_text())
loc=[tuple(r) for r in receipt['loc']]
edges=list(map(tuple,receipt['edges']))
positions=[]
for r in json.loads(A.read_text())['rows']:
    (x,y),(a,b)=r['coordinates']
    n,m=r['bodies']
    positions.extend(tuple(sorted((loc.index((n,x+i)),loc.index((m,a+i))))) for i in range(y-x))
assert len(set(loc))==len(loc)==363 and sorted(set(positions))==edges
labels=[B[NAMES.index(n)][j] for n,j in loc]
pairs=[tuple(sorted((labels[x],labels[y]))) for x,y in edges]
pairset=set(pairs)
groups=group_list(edges,363)
@lru_cache(None)
def valid(r):
    return all(phases(w,r,2) for w in B)

def min_exceptions(group,failed):
    return next(k for k in range(len(group)+1) if any(
        all(x in exc or y in exc for x,y in failed) for exc in combinations(group,k)))

def check_cover(cover,exc):
    assert len(set(exc))==len(exc)
    total=0
    for g in groups:
        bad=[(a,b) for (a,b),(x,y) in zip(edges,pairs)
             if a in g and not any(x in r and y in r for r in cover)]
        assert all(x in exc or y in exc for x,y in bad)
        total+=min_exceptions(g,bad)
    assert total==len(exc)

def local_cost(g,w,scale):
    ii=[i for i,(x,y) in enumerate(edges) if x in g]
    best=None
    for status in product([0,1],repeat=len(ii)):
        yes=[i for i,z in zip(ii,status) if z]
        no=[i for i,z in zip(ii,status) if not z]
        used=set(labels[j] for j in g)
        rows=[tuple(r) for r in group_list([pairs[i] for i in yes]) if r[0] in used]
        if any(set(pairs[i])<=set(r) for i in no for r in rows):continue
        if not all(valid(r) for r in rows):continue
        v=sum(w[i] for i in yes)+scale*min_exceptions(g,[edges[i] for i in no])
        best=v if best is None else min(best,v)
    return best

def verify(raw,rows):
    y,w,s=raw['y'],raw['w'],raw['scale']
    assert len(y)==83 and len(w)==len(pairs) and min(y)>=0 and s>0
    assert all(type(i)==int for i in y+w+[s])
    weight=Counter()
    for (x,z),p in zip(pairs,w):
        assert x!=z or p==0
        weight[(x,z)]+=p
    for r in rows:
        assert sum(y[x] for x in r)>=sum(weight[z] for z in combinations(r,2))
    if raw['local']:
        val=sum(local_cost(g,w,s) for g in groups)
    else:
        assert min(w)>=0 and all(sum(p for p,e in zip(w,edges) if j in e)<=s for j in range(363))
        val=sum(w)
    assert val==raw['raw'] and -((sum(y)-val)//s)==raw['lb']
    witness=raw['witness']
    assert stocks(B,witness['cover'])==witness['cuts']
    check_cover(witness['cover'],witness['exceptions'])
    print(raw['local'],(val-sum(y))/s,raw['lb'],len(witness['exceptions']),flush=True)

if __name__=='__main__':
    start=time.monotonic()
    for c,e in zip(S0,receipt['sparse']):check_cover(c,e)
    used=set()
    for p,(x,y) in zip(pairs,edges):
        if x not in used and y not in used and not valid(p):used.update([x,y])
    assert len(used)==2*receipt['disjoint']
    rows=[tuple(map(int,z.split())) for z in (ROOT/'generated/work_W612/rows.txt').read_text().splitlines()]
    assert len(rows)==len(set(rows))==json.loads((OUT/'packing.json').read_text())[-1]['stock']['pieces']
    for i,r in enumerate(rows):
        if i%150==0:pace()
        assert tuple(sorted(set(r)))==r and 2<=len(r)<=5 and valid(r)
        es=[z for z in combinations(r,2) if z in pairset]
        assert list(r) in group_list(es)
    for arm in ('False','True'):verify(receipt[arm],rows)
    print(time.monotonic()-start)
