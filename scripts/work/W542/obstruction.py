"""Why does the second complete block alone suffice? Counts only."""
import itertools
import json
import time
from collections import Counter
from functools import reduce
from operator import and_, or_

from direct_shared import compile_rows
from grille import ALPHABET, KEY, OUT, packet
from placement import PROFILES
from replay_bounds import boards
from shared import CLOCKS, clock_masks


def shortage(rows,shifts):
    valid = PROFILES[1]
    demand = Counter(shifts)
    columns = list(zip(*rows))
    neighbors = {k:{i for i,col in enumerate(columns)
                    if all((x-k)%83 in valid for x in col)} for k in demand}
    return max(sum(demand[k] for k in subset)-len(set().union(*(neighbors[k] for k in subset)))
               for n in range(6) for subset in itertools.combinations(demand,n))


def matching_deficit(rows,shifts):
    # Compute maximum matching size by a minimum cut in the reverse graph.
    # A finite cut has to contain, on the wire side, only vertices all of
    # whose compatible shift types are on the same side of the cut.
    chars = set(ALPHABET[:30]+"\"'(),-.:;!?0123456789abcdefghijklmno")
    types = sorted(set(shifts))
    slots = [sum(1<<j for j,k in enumerate(types) if
                 all(ALPHABET[(row[i]+83-k)%83] in chars for row in rows))
             for i in range(36)]
    capacity = [shifts.count(k) for k in types]
    flow = min(sum(bool(v&~side) for v in slots)+sum(c for j,c in enumerate(capacity) if (1<<j)&side)
               for side in range(1<<len(types)))
    return 36-flow


def masks(rows):
    live = []
    for row in rows:
        a,b = [clock_masks(row,0,d) for d in [1,-1]]
        live.append(reduce(or_,a) | (reduce(or_,b)<<(4**9)))
    return live


def replay(rows):
    # Each board contributes once to a nine-bit subset of possible panels.
    tables = [t for _,_,_,t in compile_rows(rows)]
    hist = Counter()
    for route in boards():
        panels = 0
        for i,table in enumerate(tables):
            feasible = (1<<32)-1
            for j,x in enumerate(route):
                feasible &= table[j][x]
                if not feasible:
                    break
            if feasible:
                panels |= 1<<i
        hist[panels] += 1
    assert sum(hist.values())==524288
    return hist


def run():
    t = time.perf_counter()
    saved = [json.loads((OUT/(prefix+'shared.json')).read_text()) for prefix in ('','direct_')]
    for field in ('any_block','possible','fixed'):
        assert saved[0][field]==saved[1][field]
    assert not any(saved[0]['any_block'][1])
    rows = [w[36:72] for w in packet()[2]]
    live = masks(rows)
    hist = replay(rows)
    summary = {}
    schedules = [[KEY[(k+d*j)%8] for j in range(36)] for k,d,z in CLOCKS if not z]
    assert len(set(map(tuple,schedules)))==16
    for n in (2,3):
        data = []
        for subset in itertools.combinations(range(9),n):
            selected = [rows[i] for i in subset]
            ds = [shortage(selected,s) for s in schedules]
            assert ds==[matching_deficit(selected,s) for s in schedules]
            target = sum(1<<i for i in subset)
            count = bin(reduce(and_,(live[i] for i in subset))).count('1')
            assert count==sum(freq for flags,freq in hist.items() if flags&target==target)
            data.append([ds.count(0),count])
        print(n,sum(x>0 for x,y in data),sum(x for x,y in data),sum(y>0 for x,y in data),max(y for x,y in data))
        summary[n] = data
    elapsed = time.perf_counter()-t
    print(elapsed)
    (OUT/'obstruction.json').write_text(json.dumps(dict(counts=summary,seconds=elapsed))+'\n')


if __name__=='__main__':
    run()
