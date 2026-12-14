"""Diagnostic conditioning on all spans that have unique paths, using M graphs only."""
from collections import Counter
import time
from statistics import mean, variance
from trial import old, inputs, rng, score, departures, save
from ceiling import minimum
from power647 import probabilities, bins, cdf, read, combine


def multiple(s):
    # At the first disagreement, the new edge must lead back to the
    # terminal without visiting any element of the common prefix.
    path = departures(s)
    adj = {v:set() for v in s}
    for v,w in zip(s,s[1:]):
        adj[v].add(w)
    prefix = set()
    for v,w in zip(path,path[1:]):
        prefix.add(v)
        frontier = adj[v]-prefix-{w}
        if not frontier:
            continue
        seen = prefix|frontier
        while frontier:
            if s[-1] in frontier:
                return True
            frontier = set.union(*(adj[x] for x in frontier))-seen
            seen.update(frontier)
    return False


def prepare(packet,graph,x,runs):
    active = [[] for m in x]
    y = [m[:] for m in x]
    fixed = 0
    for s,r,(p,a,b) in zip(packet,graph,runs):
        y[p][a:b] = s
        assert multiple(s)==(r['paths']>1)
        if r['paths']>1:
            active[p].append((a,b))
        else:
            fixed += score(s)
    assert old.legal(y)
    panels = []
    for p,ranges in enumerate(active):
        if ranges:
            ix = [i for a,b in ranges for i in range(a,b)]
            vals = [y[p][i] for i in ix]
            panels.append((p,y[p],ranges,ix,vals))
    return fixed,panels


def sample(fixed,panels,g,attempts):
    total = fixed
    for p,m,ranges,ix,vals in panels:
        n = 0
        while True:
            n += 1
            g.shuffle(vals)
            for i,v in zip(ix,vals):
                m[i] = v
            if any(x==y for x,y in zip(m,m[1:])):
                continue
            spans = [m[a:b] for a,b in ranges]
            if all(multiple(s) for s in spans):
                break
        assert all(not minimum(s)[1] for s in spans)
        total += sum(score(s) for s in spans)
        attempts[p][0] += n
        attempts[p][1] = max(attempts[p][1],n)
    return total


def rate(ref,t,q,M):
    counts = [sum(v<=t for v in ref[i:i+199]) for i in range(0,len(ref),199)]
    strict,loose = bins(q,199)
    a = mean(h<10 for h in counts)
    b = mean(loose if h<5 else strict if h<10 else 0 for h in counts)
    x,_,y = probabilities(M(t),q,199)
    return [a,b,x,y]


def main():
    start = time.monotonic()
    _,draw,runs = inputs()
    x,_,_ = old.load()
    exact = read('exact')
    M = cdf(dict(read('ordinary')['hist']))
    rows = []
    for arm in ('base','neg'):
        for i,graph in enumerate(exact[arm]):
            packet = draw(rng(arm,i))
            fixed,panels = prepare(packet,graph,x,runs)
            g = rng('matched',len(rows))
            attempts = [[0,0] for m in x]
            ref = [sample(fixed,panels,g,attempts) for _ in range(995)]
            for p,m,*_ in panels:
                assert Counter(m)==Counter(x[p])
            d = combine(graph,1)
            lo = min(d)
            t = sum(score(s) for s in packet)
            rows.append(dict(hist=sorted(Counter(ref).items()),attempts=attempts,
                             var=variance(ref),floor=rate(ref,lo,cdf(d)(lo),M),
                             ordinary=rate(ref,t,cdf(d)(t),M)))
            if len(rows)%8==0:
                print(len(rows),time.monotonic()-start,flush=True)
    stats = {k:list(map(mean,zip(*(r[k] for r in rows)))) for k in ('floor','ordinary')}
    stats['variance'] = mean(r['var'] for r in rows)
    stats['attempts'] = sum(a for r in rows for a,_ in r['attempts'])
    stats['max'] = max(b for r in rows for _,b in r['attempts'])
    print(stats)
    save('matched',dict(rows=rows,stats=stats,seconds=time.monotonic()-start))


if __name__ == '__main__':
    main()
