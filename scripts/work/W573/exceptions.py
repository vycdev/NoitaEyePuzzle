"""Minimum number of off-bank draws on folded intervals."""
from screen573 import old, trace, time, Counter, it, random, json, OUT


def cover(intervals,cap,n):
    # A new point y following x hits new intervals with x<low<=y<=high.
    gain = [[0]*n for _ in range(n+1)]
    for (a,b),c in intervals.items():
        for y in range(a,b+1):
            gain[a][y] += c
    for x in range(n-2,-1,-1):
        for y in range(x,n):
            gain[x][y] += gain[x+1][y]
    dp = {-1:(0,())}
    for k in range(cap):
        dp = {y:max((v+gain[x+1][y],seq+(y,)) for x,(v,seq) in dp.items() if x<y)
              for y in range(k,n-cap+k+1)}
    v,seq = max(dp.values())
    cost = sum(intervals.values())-v
    assert cost==miss(intervals,seq)
    return cost,seq


def reverse(intervals,cap,n):
    # Charge all missed intervals inside the gaps between consecutive points.
    empty = {}
    for y in range(-1,n):
        hist = [0]*(n+1)
        for (a,b),c in intervals.items():
            if a>y:
                hist[b+1]+=c
        empty[y] = list(it.accumulate(hist))
    dp = {n:0}
    for k in range(cap):
        dp = {y:min(v+empty[y][x] for x,v in dp.items() if x>y)
              for y in range(cap-1-k,n-k)}
    return min(v+empty[-1][x] for x,v in dp.items())


def miss(intervals,bank):
    return sum(c for (a,b),c in intervals.items() if not any(a<=d<=b for d in bank))


def tests():
    rand = random.Random(57303)
    count = 0
    for n in range(1,10):
        for _ in range(24):
            intervals = Counter(tuple(sorted((rand.randrange(n),rand.randrange(n)))) for _ in range(3*n))
            for k in range(n+1):
                best = min(miss(intervals,s) for s in it.combinations(range(n),k))
                assert best==cover(intervals,k,n)[0]==reverse(intervals,k,n)
                count+=1
    for i in range(4):
        packet,sites,table,starts,bank = old.plant(i)
        k = len(set(min(d,82-d) for d in bank))
        intervals = Counter((a,b) for p,row in enumerate(packet)
                            for a,b,*_ in trace(row,table,starts[p],p,83,True)[0])
        assert cover(intervals,k,42)[0]==reverse(intervals,k,42)==0
    return count


def verify(packet,record):
    cost,bank,table,starts = record
    reads,missed = [],[]
    for p,(row,s) in enumerate(zip(packet,starts)):
        deck = [None]*83
        walk = []
        for t,g in enumerate(row):
            seen = g in deck
            sites = [i for i,x in enumerate(deck) if x==(g if seen else None)]
            j = min(sites,key=lambda x:min(x,82-x) not in bank)
            if min(j,82-j) not in bank:
                missed.append([p,t,j])
            walk.append(j)
            deck.pop(j)
            side,s = divmod(table[2*s+seen],2)
            deck.insert(82 if side else 0,g)
        reads.append(walk)
    assert cost==len(missed)
    return dict(cost=cost,bank=bank,table=table,starts=starts,positions=reads,missed=missed)


def main():
    start = time.monotonic()
    checks = tests()
    packet = old.w539.eyes()
    best = {27:(1028,),30:(1028,)}
    hist = Counter()
    runs = Counter()
    seen = set()
    for table in old.TABLES:
        parts = []
        for p,row in enumerate(packet):
            pair = {}
            for s in [0,1]:
                a,b = trace(row,table,s,p,83,True)
                freq = [0]*42
                for l,h,i,t,j in a:
                    if j>=0:
                        freq[l]+=1
                literal = Counter(l for l,h,i,t,j in b if j>=0)
                assert [literal[k] for k in range(42)]==freq
                intervals = Counter((l,h) for l,h,*_ in a)
                pair.setdefault((tuple(freq),tuple(sorted(intervals.items()))),[]).append(s)
            parts.append(list(pair.items()))
        for selection in it.product(*parts):
            starts = tuple(v[0] for _,v in selection)
            mult = 1
            for _,v in selection:
                mult *= len(v)
            totals = tuple(map(sum,zip(*(key[0] for key,v in selection))))
            counts = sorted(totals)
            hist[sum(counts[:15]),sum(counts[:12])] += mult
            for cap in best:
                if sum(counts[:42-cap])>=best[cap][0]:
                    continue
                intervals = Counter()
                for key,v in selection:
                    intervals.update(dict(key[1]))
                fingerprint = cap,tuple(sorted(intervals.items()))
                if fingerprint in seen:
                    continue
                seen.add(fingerprint)
                cost,bank = cover(intervals,cap,42)
                assert reverse(intervals,cap,42)==cost
                runs[cap]+=1
                if cost<best[cap][0]:
                    best[cap] = cost,bank,table,starts
    assert sum(hist.values())==131072
    answers = {k:verify(packet,v) for k,v in best.items()}
    result = dict(small=checks,seconds=time.monotonic()-start,dp=runs,
                  lower_hist=[[x,y,v] for (x,y),v in sorted(hist.items())],answers=answers)
    (OUT/'exceptions.json').write_text(json.dumps(result)+'\n')
    print(result['seconds'],runs,sorted(hist)[:5],best,flush=True)


if __name__=='__main__':
    main()
