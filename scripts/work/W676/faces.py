"""One-draw homophone intervals. Certificates use only necessary conditions."""
from bisect import bisect_left
from itertools import product, combinations
from collections import defaultdict
from time import perf_counter
import json
from random import Random
from programs import draw_source, MOD, OUT
from replay import csv_rows, slots, advance
from schedules import ORIGINS, rng_rows
from ranks import forward, inverse


def compatible(a,b):
    # A and B label nonempty sets of distinct observed draw states.
    if not a.isdisjoint(b):
        return False
    order = [z in b for z in sorted(a|b)]
    return sum(i!=j for i,j in zip(order,order[1:]+order[:1])) == 2


def gap(a,b):
    # The points of B must all be strictly in one gap of A.
    s = sorted(a)
    k = None
    for z in b:
        j = bisect_left(s,z)
        if j<len(s) and z==s[j]:
            return False
        j %= len(s)
        if k is None:
            k = j
        if j!=k:
            return False
    return True


def certify(values):
    graph = {i:set() for i in sorted(values)}
    for i,j in combinations(graph,2):
        if compatible(values[i],values[j]):
            graph[i].add(j)
            graph[j].add(i)
    while True:
        bad = max(graph,key=lambda i:len(graph[i]))
        if not graph[bad]:
            break
        for other in graph.pop(bad):
            graph[other].remove(bad)
    keep = list(graph)
    for i,j in combinations(keep,2):
        assert not gap(values[i],values[j])
    # On a line, every interval containing a common point must be distinct.
    depth = best = 0
    events = [(min(v),-1) for v in values.values()]+[(max(v),1) for v in values.values()]
    for x,s in sorted(events):
        depth -= s
        if depth>best:
            best,point=depth,x
    assert sum(min(v)<=point<=max(v) for v in values.values()) == best
    return dict(observed=len(values),circle=keep,linear=max(best,len(keep)))


def tiny():
    trials = 0
    # Each point absent, A, B, or both. Exhaustive contiguous cyclic intervals.
    for n in range(2,7):
        arcs = [{(a+j)%n for j in range(k)} for a in range(n) for k in range(1,n)]
        for tags in product(range(4),repeat=n):
            a = {i for i,v in enumerate(tags) if v&1}
            b = {i for i,v in enumerate(tags) if v&2}
            if not a or not b:
                continue
            assert compatible(a,b) == gap(a,b) == any(a<=arc and arc.isdisjoint(b) for arc in arcs)
            trials += 1
    return trials


def pairs(wires, origin, start, style):
    # Extend lengths only for continuous stream offsets and draw counts.
    factor = 1 if style=='same' else 2
    expanded = [w[:start]+w[start:]*factor for w in wires]
    states = rng_rows(expanded,start,origin)
    face,turn = [],[]
    carry = 278659395
    for s in states:
        if style=='same':
            face.append(s)
            turn.append(s)
        else:
            i = int(style=='turn-first')
            face.append(s[i::2])
            turn.append(s[1-i::2])
        if origin=='serial':
            for j in range(len(s)):
                carry = advance(carry)
                assert carry == s[j]
    return face,turn


def plant(r, width, face):
    # Assign ranks to 27 letters, each with a separate cyclic origin.
    codes = list(range(width))
    r.shuffle(codes)
    cuts = [r.randrange(MOD) for _ in range(27)]
    owner = {x:i%27 for i,x in enumerate(codes)}
    by = defaultdict(set)
    rows = []
    for draws in face:
        row = []
        for z in draws:
            c = r.randrange(27)
            group = codes[c::27]
            x = group[((z+cuts[c])%MOD)*len(group)//MOD]
            row.append(x)
            by[x].add(z)
        rows.append(row)
    report = certify(by)
    assert len({owner[x] for x in report['circle']}) == len(report['circle']) <= 27
    return rows


def run():
    t0 = perf_counter()
    trials = tiny()
    wires = csv_rows()
    inv = slots()[0]
    deck = draw_source()[0]
    random = Random(67606)
    records = {}
    for origin in ORIGINS:
        for mode in ['raw','I','G','J','close']:
            start = 1 if mode=='raw' else 3
            styles = ['same'] if mode in ('raw','I') else ['same','face-first','turn-first']
            for style in styles:
                face,turn = pairs(wires,origin,start,style)
                fake = plant(random,83 if mode=='raw' else 82,face)
                values = defaultdict(set)
                for w,z,draws,xs in zip(wires,face,turn,fake):
                    actual = w[start:]
                    if mode=='raw':
                        xs2 = [inv[y] for y in actual]
                        assert [deck[x] for x in xs2]==actual
                        assert [inv[deck[x]] for x in xs]==xs
                    else:
                        m = 'G' if mode=='I' else mode
                        turns = [0 if mode=='I' else int(82*(s*4.656612875e-10)) for s in draws]
                        xs2 = inverse(actual,m,turns,deck[:])
                        assert forward(xs2,m,turns,inv[:])==actual
                        assert inverse(forward(xs,m,turns,inv[:]),m,turns,deck[:])==xs
                    assert len(xs2)==len(z)
                    for x,point in zip(xs2,z):
                        values[x].add(point)
                records['/'.join([mode,origin,style])] = certify(values)
    assert len(records)==66
    for mode in ['raw','I','G','J','close','all']:
        part = [r for tag,r in records.items() if mode=='all' or tag.split('/')[0]==mode]
        a = [len(v['circle']) for v in part]
        b = [v['linear'] for v in part]
        print(mode,len(part),min(a),max(a),min(b),max(b),
              [sum(i>x for i in a) for x in [27,30,41,74]])
    out = dict(tiny=trials,positive=len(records),menu=records,seconds=perf_counter()-t0)
    (OUT/'faces.json').write_text(json.dumps(out,indent=2)+'\n')
    print(trials,out['seconds'])


if __name__ == '__main__':
    run()
