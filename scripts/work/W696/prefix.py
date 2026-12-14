"""Joint prefix boundary with fixed source eligibility."""
from collections import Counter
import itertools
import random
import time

import inputs as inp
from checks import indices, emit
from match import compatible, independent, CAP


def paths(index, ct, deck, b, names, safe, physical):
    levels = [{} for _ in range(index.length+1)]
    # At t emissions a path contains exactly t-1 action demands.
    def walk(node, d, prefix, assigned, weight):
        t = len(prefix)
        if t:
            levels[t][prefix] = (assigned, weight)
        if t == index.length:
            return
        for a, child, count in index.children(node,t):
            r = names[a]
            if t == 0:
                if deck[r] == ct[0]:
                    walk(child, d, bytes([a]), assigned, count)
                continue
            p = names[prefix[-1]]
            if physical:
                matches = [q for j,q in enumerate(b.acts)
                           if d[q[r]] == ct[t] and j in b.direct[safe][p]]
                if not matches:
                    continue
                q, = matches
                cut = b.Q.index(q[0])
                after = bytes(d[s] for s in q)
            else:
                cut = (b.IQ[d[ct[t]]]-r) % b.m
                if cut not in b.cuts or (safe and cut not in b.allowed[p]):
                    continue
                after = d.translate(b.inv[cut])
            if assigned.get(p,cut) != cut:
                continue
            demands = assigned.copy()
            demands[p] = cut
            walk(child, after, prefix+bytes([a]), demands, count)

    walk(index.root, deck if physical else inp.screen.inverse(deck), b'', {}, 0)
    return levels


def lcp(u, v):
    return next((i for i,(a,b) in enumerate(zip(u,v)) if a!=b), min(len(u),len(v)))


def boundary(ix, ct, deck, b, names, safe, cap=CAP):
    levels = []
    for (index, audit), wire in zip(ix,ct):
        a = paths(index,wire,deck,b,names,safe,False)
        z = paths(audit,wire,deck,b,names,safe,True)
        assert a == z
        levels.append(a)
    split = lcp(*ct)
    checks = 0
    excluded = 0
    local = [max(i for i,row in enumerate(side) if row or not i) for side in levels]
    for t in range(ix[0][0].length,0,-1):
        m = min(t, ix[1][0].length)
        count = pairs = 0
        for (u,(x,nu)),(v,(y,nv)) in itertools.product(levels[0][t].items(),
                                                         levels[1][m].items()):
            if checks == cap:
                return dict(bound=None, upper=t, checks=checks)
            checks += 1
            ok = compatible(x,y)
            # Second route: require exact common plaintext length first,
            # then tabulate whether any reader occurs with two distinct cuts.
            fork = lcp(u,v) == min(m,split)
            assert ok == (fork and independent(x,y))
            if ok:
                count += 1
                pairs += nu*nv
            else:
                excluded += 1
        if count:
            return dict(bound=t, checks=checks, local=local, pairs=pairs,
                        distinct=count, conflicts=excluded)
    return dict(bound=0, checks=checks, local=local, pairs=0, distinct=0, conflicts=excluded)


def main():
    start = time.perf_counter()
    tables, _ = inp.banks()
    books = {n: inp.source(n)[0] for n in inp.BOOKS}
    ix = {n: indices(text) for n,text in books.items()}
    checks = Counter()
    rng = random.Random(696)
    for n in books:
        # Same S and actions for both wires. Include equal starts and a
        # deliberately changed character at each clock, in tiny source lists.
        b = next(b for b in tables.values() if b.n == n)
        for j,names in enumerate(inp.namings(n,b.read)):
            x = books[n][30000:30024]
            f = {p:rng.choice(b.direct[1][p]) for p in names}
            for k in range(21):
                y = bytearray(x[:20])
                if k < 20:
                    y[k] = (y[k]+1)%n
                ct = [emit(inp.D,names,b,w,f) for w in [x,y]]
                assert lcp(*ct) == k
                toy = indices(x+bytes(y))
                v = boundary(toy,ct,inp.D,b,names,1)
                assert v['bound']==24
                assert boundary(toy,ct,inp.D,b,names,1,cap=0)['bound'] is None
                checks['splits'] += 1
            for key in [0,1]:
                i = rng.randrange(len(books[n])-48)
                wires = [emit(inp.D,names,b,books[n][h:h+48],f) for h in (i,i+key)]
                assert boundary(ix[n],wires,inp.D,b,names,1)['bound']==24
                checks['full_book_pairs'] += 1
    ct,_ = inp.panels()
    rows,_ = inp.selected(tables)
    meta = dict(controls=checks, split=lcp(*ct))
    stats = Counter()
    records = []
    for row in rows:
        b = tables[row['tag']]
        for j,names in enumerate(inp.namings(b.n,b.read)):
            v = boundary(ix[b.n],ct,inp.D,b,names,row['safe'])
            stats[v['bound']] += 1
            records.append([row['idx'], j, v])
    meta.update(hist=stats, runs=records, total_s=time.perf_counter()-start)
    inp.save('prefix.json',meta)
    print(checks,stats,meta['total_s'])


if __name__ == '__main__':
    main()
