"""Verify incompatibility receipts independently of the C++ implementation."""
import csv, itertools, json, time
from collections import defaultdict
from functools import lru_cache
from pathlib import Path
O=Path('results/work/W639')
def panels():
    rows=defaultdict(list)
    with open('data/derived/trigrams.csv') as f:
        for x in csv.DictReader(f):
            if int(x['index'])>0:rows[x['message']].append(int(x['digits_base5'],5))
    chart=sorted(set(itertools.chain(*rows.values())))
    assert len(chart)==83
    return [[chart.index(x) for x in y[1:]] for y in rows.values()]

def verify(rows,d,limit,clique):
    allr=set(itertools.chain(*rows))
    assert set(clique)<=allr and len(set(clique))==len(clique)
    prev={x:set() for x in allr}
    nexts={x:set() for x in allr}
    for y in rows:
        for x,z in zip(y,y[1:]):prev[z].add(x);nexts[x].add(z)
    pairs=[(x,z) for x,z in itertools.combinations(allr,2) if prev[x]<={z} or prev[z]<={x}]
    @lru_cache(None)
    def matching(edges):
        if not edges:return 0
        # Branch on entire stars. Removing a vertex either consumes
        # one of its incident edges or leaves it unused.
        counts=defaultdict(int)
        for u,v in edges:counts[u]+=1;counts[v]+=1
        z=min(counts,key=counts.get)
        others=tuple(e for e in edges if z not in e)
        options=[u+v-z for u,v in edges if z in (u,v)]
        if len(options)==1:
            return 1+matching(tuple(e for e in others if options[0] not in e))
        return max([matching(others)]+[1+matching(tuple(e for e in others if x not in e)) for x in options])
    cap=matching(tuple(pairs))
    table=prev if d=='I' else nexts
    def too_large(c,a):
        if len(c)>limit+cap:return True
        if len(a)==2:
            free=c-set(a)
            return len(c)-1-matching(tuple((u,v) for u,v in pairs if u in free and v in free))>limit
        return len(c)-matching(tuple((u,v) for u,v in pairs if u in c and v in c))>limit
    checked=0
    for A in [(x,) for x in allr]+(pairs if d=='F' else []):
        potential=[]
        for x in clique:
            group=set(A)
            pending=[x]
            while pending and len(group)<=limit+cap:
                v=pending.pop()
                if v not in group:
                    group.add(v)
                    pending.extend(table[v]-group)
            if not too_large(group,A):potential.append(group)
        for first,second in itertools.combinations(potential,2):
            assert too_large(first|second,A)
        checked+=len(clique)*(len(clique)-1)//2
    matching.cache_clear()
    return checked

def main():
    start=time.perf_counter()
    ys=panels();groups={}
    for line in (O/'closure.tsv').read_text().splitlines()[1:]:
        mask,d,L,n,k,ids=line.split()
        ranks=tuple(map(int,ids.split(',')))
        assert len(ranks)==int(k)
        key=int(mask),d,ranks
        groups[key]=max(int(L),groups.get(key,0))
    total=0
    for (mask,d,ranks),L in groups.items():
        total+=verify([y for i,y in enumerate(ys) if mask>>i&1],d,L,ranks)
    out=dict(certificates=len(groups),triples=total,seconds=time.perf_counter()-start)
    print(out)
    (O/'independent.json').write_text(json.dumps(out,indent=2)+'\n')
if __name__=='__main__':main()
