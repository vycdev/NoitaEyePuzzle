"""Upper bounds on clean-phase coverage by disjoint groups."""
from collections import Counter
import csv
import hashlib
from itertools import combinations
import json
import time
from screen import OUT,BULK


def size_bound(groups):
    # Pairwise-disjoint graph by direct bit masks and by incidence complements.
    n=len(groups)
    assert n*(n-1)//2<=10**8
    encoded=[sum(1<<j for j in g) for g in groups]
    incidence=[sum(1<<i for i,g in enumerate(groups) if j in g) for j in range(83)]
    edges=[set() for _ in groups]
    for i,j in combinations(range(n),2):
        if not (encoded[i]&encoded[j]):
            edges[i].add(j)
            edges[j].add(i)
    residual=[]
    for group,adjacent in zip(groups,edges):
        mask=(1<<n)-1
        for j in group:
            mask &= ~incidence[j]
        assert mask==sum(1<<j for j in adjacent)
        residual.append(mask)
    steps=[0,0]
    def upper(options,d):
        steps[0]+=1
        if steps[0]>10**8:
            raise TimeoutError
        best=d
        while options and best<6 and len(options)+d>best:
            v=options.pop()
            best=max(best,upper(options & edges[v],d+1))
        return best
    def exists(options,k):
        steps[1]+=1
        if steps[1]>10**8:
            raise TimeoutError
        if k==0:
            return True
        while options:
            v=options.bit_length()-1
            options^=1<<v
            if exists(options&residual[v],k-1):
                return True
        return False
    result=upper(set(range(n)),0)
    assert exists((1<<n)-1,result)
    assert result==6 or not exists((1<<n)-1,result+1)
    common=sorted(set.intersection(*map(set,groups))) if groups else []
    return dict(maximum_capped_at_six=result,pairs=sum(map(len,edges))//2,
                steps=steps,common=common)


def main():
    start=time.perf_counter()
    labels=[set() for i in range(83)]
    with open('data/derived/trigrams.csv') as f:
        for x in csv.DictReader(f):
            t=int(x['index'])-2
            if t>=0:
                labels[t%83].add(int(x['value']))
    results=[]
    for m,q in [(30,7),(45,14),(45,13)]:
        meta=[]
        groups=None
        for mode in [0,1]:
            path=BULK/f'packing{m}-{q}-{mode}'
            lines=path.read_text().splitlines()
            meta.append(dict(status=lines[0],bytes=path.stat().st_size,
                             sha256=hashlib.sha256(path.read_bytes()).hexdigest()))
            assert lines[0].startswith('complete')
            sets=sorted(tuple(map(int,x.split())) for x in lines[1:])
            assert len(sets)==len(set(sets))==int(lines[0].split()[1])
            assert groups is None or sets==groups
            groups=sets
        for group in groups:
            assert len(set(group))==q and len(set.union(*(labels[x] for x in group)))<=m
        report=size_bound(groups)
        print(m,q,len(groups),report)
        results.append(dict(m=m,q=q,meta=meta,report=report))
    (OUT/'packing.json').write_text(json.dumps(dict(results=results,seconds=time.perf_counter()-start))+'\n')


if __name__=='__main__':
    main()
