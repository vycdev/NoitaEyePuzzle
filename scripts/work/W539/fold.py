"""Both ends may serve the same reader. Test arbitrary n and replay."""
from screen import ALL, LENGTHS, OUT, demands, eyes, it, json, piles, rng, solve, time, verify


def folded(ds,n):
    def dist(r):
        return min(r,n-1-r)
    m = (n-1)//2
    return [(min(dist(a),dist(b)),m if a<=m<=b else max(dist(a),dist(b)),p,t,h)
            for a,b,p,t,h in ds]


def evaluate(packet,w,n):
    direct = piles(packet,w,n)
    assert demands(packet,w,n)==direct
    ds = folded(direct,n)
    for (a,b,*_),(l,h,*_) in zip(direct,ds):
        assert {k for k in range((n+1)//2) if a<=k<=b or a<=n-1-k<=b}==set(range(l,h+1))
    out = []
    for rows in [direct,ds]:
        sol = solve(rows)
        verify(rows,sol,n)
        out.append(sol)
    return out


def tiny():
    cases = 0
    for n in range(1,7):
        # Restricted growth sequences enumerate all equality patterns.
        prefixes = [()]
        for t in range(5):
            prefixes = [u+(j,) for u in prefixes for j in range(min(n,max(u,default=-1)+2))]
            for word in prefixes:
                for w in it.product('FB',repeat=t+1):
                    ds = piles([word],w,n)
                    best = solve(folded(ds,n))['complete']
                    brute = min(len(s) for k in range(n+1) for s in it.combinations(range(n),k)
                                if all(any(a<=r<=b or a<=n-1-r<=b for r in s) for a,b,*_ in ds))
                    assert brute==best
                    cases += 1
    return cases


def controls():
    out = []
    for size in (27,30):
        for i,w in enumerate(ALL):
            rand = rng('mirror-'+str(size),i)
            bank = rand.sample(range(42),size)
            deck = list(range(83))
            rand.shuffle(deck)
            j = deck.index(66)
            deck[bank[0]],deck[j] = deck[j],deck[bank[0]]
            packet = []
            choices = []
            for length in LENGTHS:
                d = deck.copy()
                row = []
                for t in range(length):
                    while True:
                        j = rand.choice(bank) if t else bank[0]
                        r = 82-j if t and rand.randrange(2) else j
                        if not t or d[r]!=row[-1]:
                            break
                    choices.append(j)
                    row.append(d.pop(r))
                    d.insert(0 if w[t%len(w)]=='F' else 82,row[-1])
                packet.append(row)
            assert all(a<=j<=b for (a,b,*_),j in zip(folded(demands(packet,w),83),choices))
            fixed,free = evaluate(packet,w,83)
            assert free['complete']<=size
            out.append([size,w,fixed['complete'],free['complete']])
    return out


if __name__=='__main__':
    start = time.perf_counter()
    count = tiny()
    tests = controls()
    packet = eyes()
    # Max number of distinct cards per panel bounds every pile depth.
    stop = 2*max(map(lambda x:len(set(x)),packet))+1
    scores,certs = {},{}
    for w in ALL:
        rows = []
        for n in range(83,stop+1):
            fixed,free = evaluate(packet,w,n)
            rows.append([n,fixed['returns'],fixed['complete'],free['returns'],free['complete']])
            if n==83:
                certs[w] = free
        scores[w] = rows
        print(w,rows[0],list(map(min,zip(*rows))),flush=True)
    (OUT/'fold.json').write_text(json.dumps(dict(seconds=time.perf_counter()-start,tiny=count,
                                     controls=tests,scores=scores,certificates=certs))+'\n')
