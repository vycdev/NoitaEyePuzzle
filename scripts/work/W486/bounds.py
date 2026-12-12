"""Necessary support conditions only. No fitted keys, paths or plaintexts."""
from collections import Counter, defaultdict
from functools import lru_cache
import itertools as it
import json
from time import monotonic

import trial as t
import audit

SUPPORT = [set(range(30)), {i for i,c in enumerate(t.ABC) if c.isalpha() or c==' '}]


def translate_cost(values, valid):
    freq = Counter(values)
    costs = [len(values)-sum(freq[(k+s)%83] for s in valid) for k in range(83)]
    excluded = [0]*83
    outside = set(range(83))-valid
    for v in values:
        for bad in outside:
            excluded[(v-bad)%83] += 1
    assert costs == excluded
    return min(costs)


def periods(packet, routes, setting, valid):
    local = []
    shared = defaultdict(list)
    clock = defaultdict(list)
    actual = 0
    for c, path in zip(packet,routes):
        groups = defaultdict(list)
        for j,(i,h) in enumerate(path):
            v = (c[i]-(c[path[j-1][0]] if h and setting[2] else 0))%83
            actual += (v-t.KEY[h%8])%83 not in valid
            groups[h%8].append(v)
            shared[h%8].append(v)
            clock[h].append(v)
        local.append(sum(translate_cost(a, valid) for a in groups.values()))
    total = sum(translate_cost(a,valid) for a in shared.values())
    free = sum(translate_cost(a,valid) for a in clock.values())
    assert max(free,sum(local)) <= total <= actual
    return dict(word=actual, shared8=total, individual8=local, shared_clock=free)


def interval(row, valid, phase, fb):
    # After removing t ends, record number taken from left and previous value.
    states = {(0,None):0}
    n = len(row)
    for j in range(n):
        after = {}
        k = t.KEY[(phase+j)%8]
        for (l,prev), cost in states.items():
            for new_l, v in [(l+1,row[l]),(l,row[n-j+l-1])]:
                extra = 0 if fb and j==0 else (v-k-(prev if fb else 0))%83 not in valid
                key = new_l,v
                after[key] = min(after.get(key, n+1), cost+extra)
        states = after
    return min(states.values())


def recursive(row, valid, phase, fb):
    n = len(row)

    @lru_cache(None)
    def visit(lo,hi,was_left):
        if lo == hi:
            return 0
        j = n-hi+lo
        prev = (row[lo-1] if was_left else row[hi]) if fb and j else 0
        step = prev+audit.K[(phase+j)%8]
        left = int((row[lo]-step)%83 not in valid) if j or not fb else 0
        right = int((row[hi-1]-step)%83 not in valid) if j or not fb else 0
        return min(left+visit(lo+1,hi,True), right+visit(lo,hi-1,False))

    value = visit(0,n,True)
    visit.cache_clear()
    return value


def brute(row, valid, phase, fb):
    best = len(row)
    for choices in it.product([0,-1],repeat=len(row)-1):
        pool = row.copy()
        seq = [pool.pop(i) for i in choices]+pool
        diff = [b-a for a,b in zip(seq,seq[1:])] if fb else seq
        best = min(best,sum((v-audit.K[(j+phase+fb)%8])%83 not in valid
                            for j,v in enumerate(diff)))
    return best


def main():
    before = monotonic()
    _, _, packet, shapes, physical = t.inputs()
    base, _ = audit.read()
    assert [sum(panel,[]) for panel in base] == packet
    checks = Counter()
    result = {}
    for valid in SUPPORT:
        arr = []
        for s in t.MENU:
            paths = [list(t.schedule(p,s)) for p in physical]
            bounds = periods(packet,paths,s,valid)
            arr.append(bounds)
            for plant in list(t.plants())[:2]:
                encoded = []
                offset = 0
                for lengths in shapes:
                    encoded.append(t.encode(plant[offset:offset+sum(lengths)],lengths,s))
                    offset += sum(lengths)
                assert periods(encoded,paths,s,valid)['word'] == 0
                checks['period_plants'] += 1
                for msg, lengths in zip(encoded,shapes):
                    start = 0
                    for n in lengths:
                        row = msg[start:start+n]
                        assert interval(row,valid,0 if s[1] else start%8,s[2]) == 0
                        checks['row_plants'] += 1
                        start += n
        # Short controls include wraps, duplicates and interior ranks.
        rows = [list((37*j+11*n)%83 for j in range(n)) for n in range(1,10)]
        rows += [[82]*9, [0,82,0,1,1,42,6,6]]
        table = []
        for panel in [rows]+base:
            costs = []
            for row in panel:
                values = []
                for phase,fb in it.product(range(8),[False,True]):
                    v = interval(row,valid,phase,fb)
                    assert v == recursive(row,valid,phase,fb)
                    checks['dual'] += 1
                    if len(row) <= 9:
                        assert v == brute(row,valid,phase,fb)
                        checks['exhaustive'] += 1
                    values.append(v)
                costs.append(min(values))
            if panel is not rows:
                table.append(costs)
        for arm,b in enumerate(arr):
            total = 0
            for panel,costs in zip(base,table):
                for part,cost in zip(audit.transcript(panel,arm),costs):
                    score = sum(t.ABC.index(c) not in valid for c in part)
                    assert cost <= score
                    total += score
            assert total == b['word']
        print(len(valid), table, sum(map(sum,table)))
        for b in arr:
            print(b['word'],b['shared8'],sum(b['individual8']),b['shared_clock'])
        result[len(valid)] = dict(rows=table,periods=arr)
    result.update(seconds=monotonic()-before,checks=checks)
    print(checks,result['seconds'])
    (t.OUT/'bounds.json').write_text(json.dumps(result,indent=1)+'\n')


if __name__ == '__main__':
    main()
