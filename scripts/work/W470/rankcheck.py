"""Follow-up G. Rank test without per-panel support."""
from screen import OUT, load, graphs, null, rng, Counter, time, json
from frequency import tape_pair, enumerate_seven, rank
from distance import blocks
from functools import lru_cache


def optimize(rows, edges):
    counts = Counter(sum(rows,[]))
    pooled = {e:counts[e[0]]+counts[e[1]] for e in edges}
    best = 77
    for t in sorted(set(pooled.values()),reverse=True):
        base = 1+sum(n>t for n in counts.values())
        if base-14>=best:
            break
        allowed = tuple(e for e in edges if pooled[e]>=t)
        if len(allowed)<7:
            continue
        change = {e:int(pooled[e]>t)-sum(counts[x]>t for x in e) for e in allowed}

        @lru_cache(None)
        def search(rem,k):
            if k==0:
                return 0
            if len(rem)<k:
                return 200
            degrees = Counter(x for e in rem for x in e)
            if len(degrees)<2*k:
                return 200
            x = max(degrees,key=degrees.get)
            left = tuple(e for e in rem if x not in e)
            value = search(left,k)
            for e in rem:
                if x in e:
                    sub = tuple(f for f in left if f[0] not in e and f[1] not in e)
                    value = min(value,change[e]+search(sub,k-1))
            return value
        # A matching with actual minimum >t can overestimate rank here,
        # but is evaluated at its own threshold earlier in the scan.
        best = min(best,base+search(allowed,7))
        search.cache_clear()
    return best


def qualifying(rows, edges):
    # Enumerate matchings by their exact minimum pooled count, combining
    # identical remaining states. A selected edge replaces its two signs
    # by one token. Only changes in the number strictly above t matter.
    counts = Counter(sum(rows,[]))
    pooled = {e:counts[e[0]]+counts[e[1]] for e in edges}
    total = 0
    for t in sorted(set(pooled.values()),reverse=True):
        base = sum(n>t for n in counts.values())
        if base>20:
            break
        candidates = tuple(e for e in edges if pooled[e]>=t)
        change = {e:int(pooled[e]>t)-sum(counts[x]>t for x in e) for e in candidates}

        @lru_cache(None)
        def visit(rem,k,above,touched):
            if k==0:
                return int(touched and above<=6)
            if above-k>6 or len(rem)<k:
                return 0
            d = Counter(x for e in rem for x in e)
            if len(d)<2*k:
                return 0
            x = max(d,key=d.get)
            left = tuple(e for e in rem if x not in e)
            value = visit(left,k,above,touched)
            for e in rem:
                if x in e:
                    sub = tuple(f for f in left if f[0] not in e and f[1] not in e)
                    value += visit(sub,k-1,above+change[e],touched or pooled[e]==t)
            return value
        total += visit(candidates,7,base,False)
        visit.cache_clear()
    return total


def score(packet,labels,check=False):
    rows = [r[24:] for r in packet]
    edges = graphs(rows,labels)['strict']
    best = optimize(rows,edges)
    if check:
        assert best==min((rank(rows,p)[0] for p in enumerate_seven(edges)),default=77)
    return best


def main():
    start = time.monotonic()
    bodies,labels = load()
    eye = score(bodies,labels,True)
    result = dict(eye=eye)
    tails = json.loads((OUT/'distance.json').read_text())['tails']
    for name,make in [('null',null),('block',blocks)]:
        scores = [score(make(bodies,i),labels,i==0) for i in range(399)]
        result[name] = scores
        tails[name+'_rank']=(1+sum(t<=eye for t in scores))/400
        print(name,eye,tails[name+'_rank'],flush=True)
    adj = {}
    last = 0
    for i,k in enumerate(sorted(tails,key=tails.get)):
        last = min(1,max(last,(len(tails)-i)*tails[k]))
        adj[k]=last
    cases = []
    for i in range(399):
        tape, alt, fair, pairs, attempt = tape_pair(bodies,labels,3,rng('sensitivity',i))
        record = []
        for packet in [alt,fair]:
            rows = [r[24:] for r in packet]
            edges = graphs(rows,labels)['strict']
            matches = qualifying(rows,edges)
            planted = set(pairs)<=set(edges) and rank(rows,pairs)[0]<=7
            if packet is alt:
                assert planted == (rank(rows,pairs)[0]<=7)
            if i<10:
                assert bool(matches)==(optimize(rows,edges)<=7)
            record.extend([matches,int(planted)])
        cases.append(record)
    result.update(seconds=time.monotonic()-start,tails=tails,holm=adj,cases=cases)
    print(Counter(tuple(r) for r in cases).most_common(10),adj,result['seconds'])
    (OUT/'rankcheck.json').write_text(json.dumps(result)+'\n')


if __name__ == '__main__':
    main()
