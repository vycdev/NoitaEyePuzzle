"""Finite endpoint certificates and exact seam counts with weak or absent repeats."""
from itertools import combinations
from math import factorial, comb
from screen import (load, physical, edges, PAIRS, ORDER, touched, paircheck, save, permutations,
                    defaultdict, Counter, perf_counter, MENU, score)


def moments(graph):
    # A k-edge subset is present in (9-k)! orders iff it forms vertex-disjoint paths.
    totals = []
    for k in range(9):
        ways = 0
        for picks in combinations(graph,k):
            forward = dict(picks)
            if len(forward)!=k or len(set(forward.values()))!=k:
                continue
            seen = set()
            for u in forward.keys()-set(forward.values()):
                while u in forward:
                    seen.add(u)
                    u = forward[u]
            ways+=len(seen)==k
        totals.append(ways*factorial(9-k))
    counts = {}
    for k in reversed(range(9)):
        counts[k] = totals[k]-sum(c*comb(m,k) for m,c in counts.items())
    return {k:c for k,c in counts.items() if c}


def stats(graph,p):
    total = peak = run = 0
    for e in edges(p):
        if e in graph:
            total+=1
            run+=1
            peak = max(peak,run)
        else:
            run = 0
    return total,peak


def census(graph):
    joint = Counter(stats(graph,p) for p in permutations(ORDER))
    c = Counter()
    for (n,r),v in joint.items():
        c[n]+=v
    assert moments(graph)==dict(c)
    return dict(graph=sorted(graph),printed=stats(graph,ORDER),joint=[[n,r,v] for (n,r),v in sorted(joint.items())])


def attainable(rows,packet):
    # State: end of incoming interval. Zero for a break. Keep one optimal history per state.
    dp = {0:(0,[])}
    for i,j in edges(ORDER):
        nxt = {}
        for end,(n,path) in dp.items():
            for w,s in [(0,0)]+rows[i,j]:
                if end+w<=len(packet[i]):
                    value = n+int(w>0),path+[(w,s)]
                    if w+s not in nxt or value>nxt[w+s]:
                        nxt[w+s] = value
        dp = nxt
    return max(dp.values())


def maximum_run(rows,packet):
    length = 0
    for start in range(8):
        end = 0
        for i in range(start,8):
            # A smaller incoming end dominates every larger one.
            possible = [w+s for w,s in rows[i,i+1] if end+w<=len(packet[i])]
            if not possible:
                break
            end = min(possible)
            length = max(length,i-start+1)
    return length


def main():
    start = perf_counter()
    x,coords = physical()
    assert x==load()
    failures,passes = [],[]
    for i,j,w,s,t in MENU:
        u,v = x[i][-w:],x[j][s:s+w]
        h = paircheck(u,v)
        assert score(u,v)==h
        if h<0:
            a,b = next((a,b) for b in range(w) for a in range(b) if (u[a]==u[b])!=(v[a]==v[b]))
            failures.append([i,j,w,s,a,b])
        else:
            passes.append([i,j,w,s,h,t])
    # Each row of the conflict file gives one inequality/equality mismatch.
    save('conflicts.json',failures)
    short = {}
    for mask in (False,True):
        for threshold in (0,1):
            graph = {(i,j) for i,j,w,s,h,t in passes if h>=threshold and not (mask and t)}
            short[f'mask{int(mask)}_h{threshold}'] = census(graph)
    print(short,flush=True)
    broad = []
    checks = 0
    for i,j in PAIRS:
        for s in range(25):
            for w in range(12,min(len(x[i]),len(x[j])-s)+1):
                u,v = x[i][-w:],x[j][s:s+w]
                h = score(u,v)
                assert h==paircheck(u,v)
                checks+=1
                if h>=0:
                    t = bool(touched(i,len(x[i])-w,len(x[i])) or touched(j,s,s+w))
                    broad.append((i,j,w,s,h,t))
    assert {tuple(row) for row in passes}=={r for r in broad if r[2]<=34 and r[3] in (0,2)}
    large = {}
    for tags in (False,True):
        for mask in (False,True):
            for threshold in (0,1,4):
                rows = defaultdict(list)
                for i,j,w,s,h,t in broad:
                    if (tags or s in (0,2)) and not (mask and t) and h>=threshold:
                        rows[i,j].append((w,s))
                n,path = attainable(rows,x)
                peak = maximum_run(rows,x)
                info = dict(arms=sum(map(len,rows.values())),pairs=sum(bool(v) for v in rows.values()),
                            seams=[len(rows[i,i+1]) for i in range(8)],maximum=n,peak=peak,path=path)
                large[f'tags{int(tags)}_mask{int(mask)}_h{threshold}'] = info
                print(tags,mask,threshold,n,peak,info['seams'])
    save('compatibility.json',dict(short=short,passes=passes,broad_checks=checks,
                                   broad_summary=large,seconds=perf_counter()-start))


if __name__=='__main__':
    main()
