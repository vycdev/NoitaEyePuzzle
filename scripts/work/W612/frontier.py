"""Whole-core frontier for 27 disjoint pools, with no stock restrictions."""
from check import *
from audit import group_list
from tight import pace
from math import comb

def frontier(cores):
    evaluated={}
    blocked=Counter()
    def go(mask,start,depth):
        if (len(evaluated)+sum(blocked.values()))%1000==0:pace()
        rows=components(chain(*(c for i,c in enumerate(cores) if mask>>i&1)),83)
        if len(rows)<27:
            for k in range(19-start):blocked[depth+k]+=comb(18-start,k)
            return
        evaluated[mask]=(depth,len(rows),max(map(len,rows)))
        for i in range(start,18):go(mask|1<<i,i+1,depth+1)
    go(0,0,0)
    assert len(evaluated)+sum(blocked.values())==1<<18
    # In a different order apply all immediate-subset tests then reconstruct
    # components directly from edge sets; compare every still-possible case.
    seen={0}
    for size in range(1,19):
        for j,idx in enumerate(combinations(range(18),size)):
            if j%5000==0:pace()
            mask=sum(1<<i for i in idx)
            if all(mask^(1<<i) in seen for i in idx):
                rows=group_list(list(chain(*(cores[i] for i in idx))))
                if len(rows)>=27:
                    assert evaluated[mask]==(size,len(rows),max(map(len,rows)))
                    seen.add(mask)
    assert seen==set(evaluated)
    points={}
    for depth in sorted(set(v[0] for v in evaluated.values())):
        cases=[(v[2],m) for m,v in evaluated.items() if v[0]==depth]
        lb=max(4,min(cases)[0])
        assert len(cases)+blocked[depth]==comb(18,depth)
        for biggest,m in sorted(cases):
            if biggest>lb:break
            edges=list(chain(*(c for i,c in enumerate(cores) if m>>i&1)))
            rows=group_list(edges)
            while len(rows)>27:
                rows.sort(key=len)
                rows.append(rows.pop(0)+rows.pop(0))
            if max(map(len,rows))<=lb:
                assert sorted(chain(*rows))==list(range(83)) and len(rows)==27
                assert all(any(a in r and b in r for r in rows) for a,b in edges)
                points[depth]=dict(count=len(cases),cap=lb,mask=m,cover=rows)
                print(depth,len(cases),lb,m)
                break
        assert depth in points
    return dict(frontier=points,too_few=blocked)

if __name__=='__main__':
    t=time.monotonic()
    save('frontier',frontier(load()[1]))
    print(time.monotonic()-t)
