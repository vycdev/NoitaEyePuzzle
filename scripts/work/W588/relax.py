"""One-way implications on fixed text. No key enumeration."""
from orders import cuts
from crib import *
from itertools import combinations


def cost(x,q):
    # Minimum number of erasures, no tie breaking or rank naming.
    freq = {}
    for g,t in zip(x,q):
        v = freq.setdefault(g,{})
        v[t] = v.get(t,0)+1
    return sum(sum(v.values())-max(v.values()) for v in freq.values() if len(v)>1)


def graph(x,q):
    # Incidence lists of same-rank cliques. In each clique the smallest
    # number of unequal-token neighbors equals the required erasures.
    groups = [[] for _ in range(83)]
    for i,g in enumerate(x):
        groups[g].append(i)
    return sum(min(sum(q[i]!=q[j] for j in v) for i in v)
               for v in groups if len(v)>1)


def brute(x,q):
    for k in range(len(x)+1):
        for keep in combinations(range(len(x)),len(x)-k):
            if all(x[i]!=x[j] or q[i]==q[j] for i,j in combinations(keep,2)):
                return k


def check():
    for x in product(range(3),repeat=5):
        for q in product('AB',repeat=5):
            assert cost(x,q)==graph(x,q)==brute(x,q)
    for r in range(24):
        rng = seed('split',r)
        q = ''.join(rng.choices('ABCDEFGH',k=40))
        # One rank per flagged token, or use distinct ranks throughout.
        for x in [code(tokens([q],False)),bytes(range(40))]:
            assert cost(x,q)==graph(x,q)==0
            j = next(i for i in range(2,len(x)-1) if q[i]!=q[0] and x[0] not in (x[i-1],x[i+1]))
            y = x[:j]+x[:1]+x[j+1:]
            assert legal(y) and cost(y,q)==graph(y,q)==1


def layouts(rows,a,b):
    for q in [a,b]:
        yield [((i,s),x[s:s+len(q)]) for i,x in enumerate(rows)
               for s in range(len(x)-len(q)+1)]
    for pairs in (PAIRS,JOINS):
        def gen(pairs):
            for i,j in pairs:
                starts = product(range(len(rows[i])-len(a)+1),range(len(rows[j])-len(b)+1))
                if pairs is JOINS:
                    starts = [(len(rows[i])-len(a),0)]
                for s,t in starts:
                    yield (i,s,j,t),rows[i][s:s+len(a)]+rows[j][t:t+len(b)]
        yield gen(pairs)


def run(rows,m,space):
    chunks,spelling = cuts(m)
    a,b = [space.join(w).replace('EYES',spelling) for w in WORDS]
    u,v = len(a)-len(spelling),len(a)+len(space.join(WORDS[1][:3]))+len(space)
    assert a[u:]==(a+b)[v:v+len(spelling)]==spelling
    summary = []
    for arm,q in zip(layouts(rows,a,b),[a,b,a+b,a+b]):
        hist = Counter()
        best = len(q)+1
        hits = []
        linked = 0
        for coords,x in arm:
            z = cost(x,q)
            assert z==graph(x,q)
            hist[z]+=1
            if z<best:
                best = z
                first = coords
            if not z:
                assert all(x[i]!=x[j] or q[i]==q[j] for i,j in combinations(range(len(q)),2))
                hits.append(coords)
                if len(coords)==4:
                    linked += x[u:len(a)]==x[v:v+len(spelling)]
        summary.append(dict(n=sum(hist.values()),minimum=best,first=first,
                            ties=hist[best],hits=hits,linked=linked))
    return dict(cuts=chunks,space=bool(space),arms=summary)


def main():
    start = perf_counter()
    check()
    rows,_ = data()
    results = []
    for space in ['',' ']:
        for m in range(8):
            row = run(rows,m,space)
            print(space,m,[(a['minimum'],len(a['hits'])) for a in row['arms']],flush=True)
            results.append(row)
    (OUT/'relax.json').write_text(json.dumps(dict(rows=results,seconds=perf_counter()-start),indent=2)+'\n')


if __name__=='__main__':
    main()
