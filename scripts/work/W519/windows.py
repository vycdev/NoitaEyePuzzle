"""Existence of simultaneous clean windows. Keep no clock or decoded text."""
from itertools import product,combinations
from time import perf_counter
import json
from trial import OUT,read,SIZES,MENU,book,encode,route
from replay import positions


def possibilities(m,width,count):
    return [sum(1<<d for d in range(count) if (x-d)%m<width) for x in range(m)]


def nodes(rows,length,count,period=30,m=83,width=30):
    masks = possibilities(m,width,count)
    for i,row in enumerate(rows):
        for start in range(len(row)+1-length):
            v = [(1<<count)-1]*period
            for j in range(start,start+length):
                v[j%period] &= masks[row[j]]
                if not v[j%period]:
                    break
            else:
                yield i,v


def possible(rows,length,count,need,period=30,m=83,width=30):
    # Iterate in panel order. An edge guarantees only pairwise support.
    old = []
    for i,v in nodes(rows,length,count,period,m,width):
        if need==1:
            return True
        pairs = []
        for j,u in old:
            if i==j:
                continue
            if all(a&b for a,b in zip(u,v)):
                if need==2:
                    return True
                for k,t in pairs:
                    if j!=k and all(a&b&c for a,b,c in zip(u,v,t)):
                        return True
                pairs.append((j,u))
        old.append((i,v))
    return False


def limit(rows,count,need):
    lo,hi = 0,sorted(map(len,rows))[-need]+1
    while lo+1<hi:
        mid = (lo+hi)//2
        if possible(rows,mid,count,need):
            lo = mid
        else:
            hi = mid
    return lo


def covers(values,count):
    # A fitting arc can be slid right until its first observation or
    # until reaching the upper endpoint of the allowed start interval.
    return any(s<count and all((v-s)%83<30 for v in values) for s in (*values,count-1))


def independent(rows,length,count,need):
    # Direct rank groups. Precompute pair incompatibilities, then check
    # higher-order conflicts in each surviving triple by the same geometry.
    groups = []
    for row in rows:
        candidates = []
        for j in range(len(row)-length+1):
            block = tuple(row[j+(r-j)%30:j+length:30] for r in range(30))
            if all(covers(v,count) for v in block):
                candidates.append(block)
        if candidates:
            groups.append(candidates)
    if need==1:
        return bool(groups)
    edges = {}
    for i,j in combinations(range(len(groups)),2):
        pairs = {}
        for a,u in enumerate(groups[i]):
            for b,v in enumerate(groups[j]):
                if all(covers(x+y,count) for x,y in zip(u,v) if x and y):
                    if need==2:
                        return True
                    pairs.setdefault(a,set()).add(b)
        edges[i,j] = pairs
    if need==3:
        for i,j,k in combinations(range(len(groups)),3):
            for a,bs in edges[i,j].items():
                for b in bs:
                    for c in edges[i,k].get(a,set()) & edges[j,k].get(b,set()):
                        if all(covers(x+y+z,count) for x,y,z in zip(groups[i][a],groups[j][b],groups[k][c])):
                            return True
    return False


def checks():
    # 0,28,56 fit in pairs but cannot all fit one 30-cell circular arc.
    trap = [[0],[28],[56]]
    for pair in combinations(trap,2):
        assert possible(pair,1,83,2) and independent(pair,1,83,2)
    assert not possible(trap,1,83,3) and not independent(trap,1,83,3)
    cases = 0
    for digits in product(range(3),repeat=6):
        rows = [digits[i:i+2] for i in [0,2,4]]
        for k in (1,2,3):
            for length in (1,2):
                ok = any(sum(any(all((x-key[(i+j)%2])%3<2 for j,x in enumerate(r[i:i+length]))
                                 for i in range(3-length)) for r in rows)>=k for key in product(range(3),repeat=2))
                assert ok==possible(rows,length,3,k,2,3,2)
                cases += 1
    for lang in ['EN','FI']:
        s = book(lang)
        for a in MENU:
            p = 0
            rows = []
            for n in SIZES:
                y = encode(s[p:p+n],a)
                p += n
                rows.append([y[j] for j,_ in positions(n,a)])
            for need in [1,2,3]:
                length = sorted(SIZES)[-need]
                assert possible(rows,length,26,need) and independent(rows,length,26,need)
    return cases


def main():
    start = perf_counter()
    out = dict(tiny=checks(),limits={})
    packet = read()[2]
    for a in MENU:
        rows,other = [],[]
        for y in packet:
            rows.append([y[j] for j,_ in positions(len(y),a)])
            r = [None]*len(y)
            for x,i in zip(y,route(len(y),a)):
                r[i] = x
            other.append(r)
        assert rows==other
        results = []
        for count in (26,83):
            limits = []
            for need in (1,2,3):
                n = limit(rows,count,need)
                assert independent(other,n,count,need)
                assert not independent(other,n+1,count,need)
                limits.append(n)
            results.append(limits)
        out['limits'][a] = results
        print(a,results,flush=True)
    out['seconds'] = perf_counter()-start
    print(out['seconds'])
    (OUT/'windows.json').write_text(json.dumps(out)+'\n')


if __name__=='__main__':
    main()
