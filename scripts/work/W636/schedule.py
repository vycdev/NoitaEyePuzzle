"""Minimum shared phase resets as a finite hitting set."""
from itertools import product, combinations
from functools import lru_cache
from time import perf_counter

from run636 import eyes, prior, save
from wheels import graph, place

STRIDE = 256


def popcount(value):
    return bin(value).count("1")


def build(packet, trim, sync):
    visits = {}
    for p, panel in enumerate(packet):
        for i in range(trim, len(panel)-1):
            visits.setdefault(panel[i], {}).setdefault(p, []).append((i,panel[i+1]))
    clauses = set()
    for panels in visits.values():
        d = len({v for row in panels.values() for i,v in row})
        edges = {}
        for p,row in panels.items():
            base = 0 if sync else STRIDE*p
            for (i,u),(j,v) in zip(row,row[1:]):
                mask = ((1 << (j-i))-1) << (base+i+1)
                edges.setdefault((u,v), []).append(mask)
        for (u,v),(x,y) in combinations(edges,2):
            if u == x or v == y:
                clauses.update(a|b for a in edges[u,v] for b in edges[x,y])

        def cycles(start, path, mask):
            last = path[-1]
            for (u,v), spans in edges.items():
                if u != last or v < start:
                    continue
                for span in spans:
                    if v == start and len(path) < d:
                        clauses.add(mask|span)
                    elif v not in path:
                        cycles(start,path+[v],mask|span)

        for s in set(u for u,v in edges):
            cycles(s,[s],0)
    return minimal(clauses)


def minimal(clauses):
    kept = []
    for c in sorted(set(clauses), key=lambda x:(popcount(x),x)):
        if not any(k & c == k for k in kept):
            kept.append(c)
    return tuple(kept)


def bits(mask):
    while mask:
        b = mask & -mask
        yield b
        mask ^= b


def reduce_columns(cs):
    patterns = {}
    for i,c in enumerate(cs):
        for b in bits(c):
            patterns[b] = patterns.get(b,0) | 1 << i
    kept = {}
    for b,v in sorted(patterns.items(), key=lambda item:-popcount(item[1])):
        if not any(w & v == v for w in kept.values()):
            kept[b] = v
    mask = sum(kept)
    return minimal(c & mask for c in cs)


def pack(cs):
    chosen, used = [], 0
    for c in cs:
        if not c & used:
            used |= c
            chosen.append(c)
    return chosen


def hit(cs):
    deadline = perf_counter()+300
    @lru_cache(None)
    def visit(cs):
        if perf_counter() > deadline:
            raise TimeoutError
        if not cs:
            return 0
        cs = reduce_columns(cs)
        floor = len(pack(cs))
        best = None
        for b in sorted(bits(cs[0]), key=lambda b:-sum(bool(b & c) for c in cs)):
            rest = tuple(c for c in cs if not c & b)
            if best is not None and 1+len(pack(rest)) >= popcount(best):
                continue
            sol = b | visit(rest)
            if best is None or popcount(sol) < popcount(best):
                best = sol
            if popcount(best) == floor:
                break
        return best
    answer = visit(cs)
    nodes = visit.cache_info().misses
    visit.cache_clear()
    assert all(c & answer for c in cs)
    return answer, nodes


def certify(cs, k):
    # Independent include/exclude branching on the most frequent
    # incidence pattern, without subset dominance or memoization.
    deadline = perf_counter()+300
    columns = {}
    for i,clause in enumerate(cs):
        for bit in bits(clause):
            columns[bit] = columns.get(bit, frozenset()) | {i}
    nodes = 0

    def possible(todo, cols, room):
        nonlocal nodes
        nodes += 1
        if perf_counter() > deadline:
            raise TimeoutError
        if room < 0:
            return False
        if not todo:
            return True
        if room <= 0 or not cols:
            return False
        options = {i: set() for i in todo}
        for v in cols:
            for i in v:
                options[i].add(v)
        used, lb = set(), 0
        for i in sorted(options,key=lambda j:len(options[j])):
            if not options[i]:
                return False
            if not used.intersection(options[i]):
                lb += 1
                used.update(options[i])
        if lb > room:
            return False
        v = max(cols,key=lambda c:(len(c),tuple(sorted(c))))
        return possible(todo-v,{c-v for c in cols if c-v},room-1) or possible(todo,cols-{v},room)

    assert not possible(set(range(len(cs))),set(columns.values()),k-1)
    return nodes


def replay(packet, trim, schedules, witness=False):
    data = {}
    for p, (panel,cuts) in enumerate(zip(packet,schedules)):
        epoch = 0
        for i in range(trim,len(panel)-1):
            epoch += i in cuts
            data.setdefault(panel[i],{}).setdefault((p,epoch),[]).append(panel[i+1])
    fail = []
    for x, blocks in data.items():
        rows = list(blocks.values())
        if graph(rows):
            fail.append(x)
        elif witness:
            d = len(set(v for row in rows for v in row))
            word, phases = place(rows, d)
            assert all(y == word[(s+i)%d] for row,s in zip(rows,phases) for i,y in enumerate(row))
    return fail


def schedule(mask, n, sync):
    return [[b.bit_length()-1-STRIDE*(0 if sync else p) for b in bits(mask)
             if sync or (b.bit_length()-1)//STRIDE == p] for p in range(n)]


def tiny():
    count = 0
    for packet in product(list(product(range(2),repeat=5)),repeat=2):
        for sync in (False,True):
            cs = build(packet,0,sync)
            win = popcount(hit(cs)[0])
            certify(cs,win)
            brute = 10
            for flags in product((0,1), repeat=3 if sync else 6):
                s = [[j+1 for j in range(3) if flags[3*p+j]] for p in range(1 if sync else 2)]
                if not replay(packet,0,s*2 if sync else s):
                    brute = min(brute,sum(flags))
            assert brute == win
            count += 1
    print(count)


def main():
    start = perf_counter()
    tiny()
    packet = eyes()
    messages = prior.corpus.load()
    native = []
    for name in prior.corpus.NAMES:
        tri = messages[name]['trigrams'][1:]
        native.append([i for i in range(1,len(tri)) if tri[i]['row_pair'] != tri[i-1]['row_pair']])
    for t in (0,1):
        output = dict(native=native, failed=replay(packet,t,native))
        print(t,'native',output['failed'])
        for sync in (True,False):
            cs = build(packet,t,sync)
            print(sync,len(cs),len(pack(cs)),len(reduce_columns(cs)))
            answer,nodes = hit(cs)
            k = popcount(answer)
            s = schedule(answer,len(packet),sync)
            print(k,nodes,s)
            assert not replay(packet,t,s,True)
            checks = certify(cs,k)
            print('certificate',checks)
            output['sync' if sync else 'separate'] = dict(cost=k,schedule=s,clauses=len(cs),
                                                         nodes=nodes,checks=checks)
        save('schedule'+str(t),output)
    print(perf_counter()-start)


if __name__ == '__main__':
    main()
