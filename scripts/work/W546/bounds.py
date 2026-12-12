"""Translation-invariant necessary conditions. Retain only counts."""
from itertools import combinations
from pathlib import Path
import json
from time import perf_counter
from trial import A, encode, inputs, merge, MENU, replay, verse, WORDS, OUT
from audit import positions, wires

WIDTHS = (30,45,60)
CAPS = (5,10,15,20,30,146)


def outside(values,width):
    """Two pointers on the doubled sorted multiset. No shift is returned."""
    x = sorted(values)
    n = len(x)
    x += [v+83 for v in x]
    end = best = 0
    for start in range(n):
        while end<start+n and x[end]-x[start]<width:
            end+=1
        best=max(best,end-start)
    return n-best


def gap_bound(values,width):
    """Complement gap must occupy 83-width slots. Count its skipped points."""
    x = sorted(values)
    n = len(x)
    if not n:
        return 0
    gaps = [b-a for a,b in zip(x,x[1:]+[83+x[0]])]
    # The gap from one retained extreme to the next skips d exceptions.
    jumps = gaps.copy()
    for d in range(n):
        if max(jumps)>83-width:
            return d
        jumps = [j+gaps[(i+d+1)%n] for i,j in enumerate(jumps)]
    raise AssertionError


def groups(packet,events,sign,source,period):
    cells = [[] for _ in range(period)]
    for w in packet:
        t = 0
        for c,(i,p) in zip(w,events):
            if source==i:
                cells[t%period].append((c+sign*p)%83)
                t+=1
    return cells


def check(packet,rev,sign,src,length):
    events = list(merge())[::(-1 if rev else 1)]
    cells = groups(packet,events,sign,src,length)
    # Independent grouping by physical page difference from first, panel-major
    # order replaced by page-major order. Distances are invariant to reversal.
    alt = [[] for _ in range(length)]
    for j,(book,page) in enumerate(positions(rev)):
        if book==src:
            r = ((81,146)[src]-page if rev else page-1)%length
            alt[r].extend((w[j]+sign*page)%83 for w in packet if len(w)>j)
    assert sum(map(len,cells))==sum(map(len,alt))
    totals = [0]*len(WIDTHS)
    for x,y in zip(cells,alt):
        assert sorted(x)==sorted(y)
        for k,b in enumerate(WIDTHS):
            v = outside(x,b)
            assert v==gap_bound(y,b)
            totals[k]+=v
    return totals


def plus(rows):
    return [sum(col) for col in zip(*rows)]


def given(packet,rev,sign,lens):
    return plus(check(packet,rev,sign,s,n) for s,n in enumerate(lens))


def tests():
    assert A[-15:]=='abcdefghijklmno' and A[30:45]==''.join(map(chr,range(33,48)))
    for f in (outside,gap_bound):
        assert f([82,82,0,1],3)==0 and f([82,82,0,1],2)==1
        assert [f(list(range(83)),b) for b in WIDTHS]==[53,38,23]
        assert f([0,30],30)==1
    for m in MENU:
        rev,swap,sign = m
        lengths = [len(WORDS[s^swap]) for s in (0,1)]
        for t in verse():
            wire = encode([],t[:135],replay(m,135))
            assert given([wire],rev,sign,lengths)==[0,0,0]


def run():
    start = perf_counter()
    tests()
    packet = [w[2:] for w in inputs()]
    assert packet==wires()
    result = {}
    for rev in (False,True):
        for sign in (1,-1):
            name = 'FR'[rev]+('+' if sign==1 else '-')
            events = positions(rev)[:max(map(len,packet))]
            counts = [sum(i==s for i,p in events) for s in (0,1)]
            grid = [[check(packet,rev,sign,s,l) for l in range(1,c+1)]
                    for s,c in enumerate(counts)]
            row = dict(counts=counts,caps={})
            for cap in CAPS:
                # The two books partition the cells. Their universal lower
                # bounds add even when lengths vary independently.
                row['caps'][cap] = plus([min(col) for col in zip(*g[:cap])] for g in grid)
                assert row['caps'][cap]==[min(a[k]+b[k] for a in grid[0][:cap]
                    for b in grid[1][:cap]) for k in range(3)]
            for swap in (False,True):
                lengths = [len(WORDS[i^swap]) for i in (0,1)]
                triples = [given(t,rev,sign,lengths) for t in combinations(packet,3)]
                solo = [given([w],rev,sign,lengths) for w in packet]
                all_nine = given(packet,rev,sign,lengths)
                assert all_nine==plus(grid[i][l-1] for i,l in enumerate(lengths))
                row['MS'[swap]] = dict(shared=all_nine,independent=plus(solo),
                    weakest_three=list(map(min,zip(*triples))),solo=solo)
            result[name]=row
            print(name,counts,row['caps'])
            for item in 'MS':
                print(item,{k:v for k,v in row[item].items() if k!='solo'})
    print('seconds',perf_counter()-start)
    (OUT/'bounds.json').write_text(json.dumps(result,indent=2)+'\n')


if __name__=='__main__':
    run()
