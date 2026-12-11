"""Follow-up F. Exact matching enumeration and frequency-conditioned sensitivity."""
from screen import (OUT, load, graphs, project, certificate, subset, screen, rng, clean,
                    itertools, Counter, time, json)


def enumerate_seven(edges, k=7):
    if not k:
        yield []
        return
    for i,(a,b) in enumerate(edges):
        later = [e for e in edges[i+1:] if a not in e and b not in e]
        if len(later)>=k-1:
            for tail in enumerate_seven(later,k-1):
                yield [(a,b)]+tail


def rank(rows, pairs):
    merge = {b:a for a,b in pairs}
    collapsed = [[merge.get(x,x) for x in r] for r in rows]
    count = Counter(sum(collapsed,[]))
    minimum = min(count[a] for a,b in pairs)
    return 1+sum(n>minimum for n in count.values()), minimum, all(map(clean,collapsed))


def study(rows, labels):
    strict = graphs(rows,labels)['strict']
    freq = Counter(sum(rows,[]))
    hist = Counter()
    best = 100
    witness = None
    for pairs in enumerate_seven(strict):
        r,m,c = rank(rows,pairs)
        hist[r,m,c] += 1
        if r<best:
            witness = pairs
            best = r
    # Second route: independently accumulate edge sums, distinct high
    # singletons consumed, and edge ties at each possible lower threshold.
    totals = {e:sum(freq[x] for x in e) for e in strict}
    frontier = {}
    for t in sorted(set(totals.values())):
        allowed = [e for e in strict if totals[e]>=t]
        if certificate(allowed)['size']<7:
            continue
        singles = {x for x in labels if freq[x]>t}
        states = {(frozenset(),0)}
        for _ in range(7):
            states = {(used.union(e),n+int(totals[e]>t))
                      for used,n in states for e in allowed if used.isdisjoint(e)}
        eligible = [1+len(singles-used)+n for used,n in states if n<7]
        if eligible:
            frontier[t]=min(eligible)
    assert min(frontier.values())==best and max(frontier)==max(m for r,m,c in hist)
    return dict(frontier=frontier, rank=best, witness=witness,
                totals=[(e,totals[e]) for e in witness], number=sum(hist.values()),
                clean=sum(v for (r,m,c),v in hist.items() if c),
                histogram=[(*k,v) for k,v in sorted(hist.items())])


def tape_pair(bodies,labels,w,g):
    for attempt in itertools.count(1):
        chosen = g.sample([x for x in labels if x!=66],14)
        pairs = sorted(tuple(sorted(p)) for p in zip(chosen[::2],chosen[1::2]))
        special = dict(pairs)
        tokens = sorted(set(labels)-set(chosen))+list(special)*w
        tape, alt, fair = [], [], []
        for body in bodies:
            r = [66]
            while len(r)<len(body):
                x = g.choice(tokens)
                if x!=r[-1]:
                    r.append(x)
            tape.append(r)
            p = {x:g.randrange(2) for x in special}
            a,b = [],[]
            for x in r:
                if x in special:
                    a.append(special[x] if p[x] else x)
                    p[x] ^= 1
                    b.append(special[x] if g.randrange(2) else x)
                else:
                    a.append(x)
                    b.append(x)
            alt.append(a)
            fair.append(b)
        if all(sorted(set(sum(packet,[])))==labels for packet in [alt,fair]):
            break
    return tape, alt, fair, pairs, attempt


def draw(bodies,labels,w,i):
    tape, alt, fair, pairs, attempt = tape_pair(bodies,labels,w,rng(f'rate-{w}',i))
    counts = [Counter(r[24:]) for r in tape]
    exposure = set()
    for e in pairs:
        x = e[0]
        if (sum(c[x]>=4 for c in counts[:6])>=2 and sum(c[x]>=2 for c in counts[6:])>=2
                and sum(max(0,c[x]-1) for c in counts[6:])>=8):
            exposure.add(e)
    retained = []
    for packet in (alt,fair):
        rows = [r[24:] for r in packet]
        hits = set()
        for e in pairs:
            s = project(rows,*e)
            if (all(map(clean,s)) and sum(len(r)>=4 for r in s[:6])>=2 and
                sum(len(r)>=2 for r in s[6:])>=2 and sum(len(r[1:]) for r in s[6:])>=8):
                hits.add(e)
        if i in (0,398):
            _,graph = screen(packet,labels)
            assert hits==set(pairs).intersection(graph['test'])
        if packet is alt:
            assert hits==exposure
        retained.append(len(hits))
    r,_,c = rank([row[24:] for row in alt],pairs)
    assert c
    return (*retained, r<=7, attempt)


def main():
    start = time.monotonic()
    bodies,labels = load()
    eye = study([r[24:] for r in bodies],labels)
    print({k:v for k,v in eye.items() if k!='histogram'},flush=True)
    results = {}
    for w in range(1,7):
        cases = [draw(bodies,labels,w,i) for i in range(399)]
        results[w] = dict(retained=sorted(Counter(x for x,y,r,n in cases).items()),
                          all_seven=sum(x==7 for x,y,r,n in cases),
                          top_seven=sum(r for x,y,r,n in cases),
                          both=sum(x==7 and r for x,y,r,n in cases),
                          fair_edges=sum(y for x,y,r,n in cases),
                          draws=sum(n for x,y,r,n in cases))
        print(w,results[w],flush=True)
    elapsed = time.monotonic()-start
    print(elapsed)
    (OUT/'frequency.json').write_text(json.dumps(dict(eye=eye,rates=results,seconds=elapsed))+'\n')


if __name__ == '__main__':
    main()
