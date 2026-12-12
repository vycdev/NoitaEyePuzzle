"""Sharp bounds for unrestricted reads and an unknown prefix."""
from collections import Counter
from screen import ALL, MENU, OUT, demands, eyes, it, json, piles, plant, solve, time, verify


def optimize(intervals,n,k):
    # A hit belongs to the first chosen point inside its interval.
    gain = [[0]*n for _ in range(n+1)]
    for j in range(n):
        starts = Counter(l for l,h in intervals if l<=j<=h)
        for i in range(j,-1,-1):
            gain[i][j] = gain[i+1][j]+starts[i]
    dp = {-1:(0,())}
    for size in range(k):
        dp = {j:max((v+gain[i+1][j],points+(j,)) for i,(v,points) in dp.items() if i<j)
              for j in range(size,n)}
    hits,bank = max(dp.values())
    assert hits==sum(any(l<=j<=h for j in bank) for l,h in intervals)
    return len(intervals)-hits,bank


def gap_cost(rows,n,k):
    # Count misses in the k+1 open gaps including the two tails.
    grid = [[0]*(n+1) for _ in range(n+1)]
    for l,h in rows:
        grid[l][h+1] += 1
    for a in range(n-1,-1,-1):
        for b in range(1,n+1):
            grid[a][b] += grid[a+1][b]+grid[a][b-1]-grid[a+1][b-1]
    dp = [grid[a][n] for a in range(n+1)]
    for size in range(1,k+1):
        dp = [min(grid[a][b]+dp[b+1] for b in range(a,n-size+1))
              for a in range(n-size+1)]
    return dp[0]


def small():
    count = 0
    for n in range(1,6):
        intervals = list(it.combinations_with_replacement(range(n),2))
        for ds in it.combinations_with_replacement(intervals,4):
            for k in range(1,n+1):
                brute = min(sum(all(i<l or i>h for i in bank) for l,h in ds)
                            for bank in it.combinations(range(n),k))
                assert gap_cost(ds,n,k)==brute==optimize(ds,n,k)[0]
                count += 1
    return count


def exception_table(packet):
    out = {}
    for w in ALL:
        ds = demands(packet,w)
        replay = piles(packet,w)
        counts = Counter(lo for lo,hi,p,t,a in ds if a>=0)
        out[w] = []
        for k in (27,30):
            lower = sum(v for r,v in counts.most_common()[k:])
            misses,bank = optimize([r[:2] for r in ds],83,k)
            assert lower<=misses==gap_cost([r[:2] for r in replay],83,k)
            out[w].append([k,lower,misses,bank])
        print(w,[v[:3] for v in out[w]],flush=True)
    return out


def spans(packet):
    # Exhaust fixed lengths by monotone bisection. The actual phase at
    # a cut is immaterial because the set of words is closed under rotation.
    def find(start,length,other=False):
        for i,row in enumerate(packet):
            for j in range(start,len(row)-length+1):
                window = row[j:j+length]
                vals = []
                for w in MENU:
                    if not other:
                        ds = piles([window],w)
                        prev = -1
                        c = 0
                        for lo,hi,*_ in sorted(ds,key=lambda r:r[1]):
                            if lo>prev:
                                prev = hi
                                c += 1
                    else:
                        ds = demands([window],w)
                        # Independent interval packing, starting on the right.
                        prev = 83
                        c = 0
                        for lo,hi,*_ in sorted(ds,reverse=True):
                            if hi<prev:
                                prev = lo
                                c += 1
                    if c<=30:
                        break
                    vals.append(c)
                else:
                    return [i,j,j+length,vals]

    out = {}
    for start in (0,24):
        # Extend a window inside its panel only. Panels shorter than
        # a global test length must also enter the existence predicate.
        cap = max(map(len,packet))-start

        def upto(length,other=False):
            for size in sorted({min(length,len(row)-start) for row in packet}):
                hit = find(start,size,other)
                if hit:
                    return hit

        lo,hi = 0,cap+1
        while hi-lo>1:
            mid = (lo+hi)//2
            if upto(mid):
                hi = mid
            else:
                lo = mid
        assert not upto(lo,True)
        best = upto(hi) if hi<=cap else None
        if best:
            assert best==upto(hi,True) and best[2]-best[1]==hi
            i,j,e,scores = best
            certs = {}
            for w,c in zip(MENU,scores):
                ds = piles([packet[i][j:e]],w)
                certs[w] = solve(ds)
                verify(ds,certs[w])
                assert certs[w]['complete']==c
        out[start] = dict(best=best,certificates=certs if best else {})
        print(start,best,flush=True)
    return out


if __name__=='__main__':
    start = time.perf_counter()
    count = small()
    for k in (27,30):
        for w in ALL:
            x,_ = plant(k,w,0)
            rows = [r[:2] for r in piles(x,w)]
            assert optimize(rows,83,k)[0]==gap_cost(rows,83,k)==0
    x = eyes()
    table = exception_table(x)
    windows = spans(x)
    (OUT/'exceptions.json').write_text(json.dumps(dict(seconds=time.perf_counter()-start,
                                cases=count,table=table,windows=windows))+'\n')
