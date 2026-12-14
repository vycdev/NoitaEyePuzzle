"""Turn-independent rank constraints on the wheel and held-card programs."""
from itertools import zip_longest
import json
from math import gcd
from random import Random
from time import perf_counter
from programs import draw_source, OUT
from replay import csv_rows, slots
from ranks import forward, inverse

UNITS = [i for i in range(82) if gcd(i,82)==1]


def width(values):
    z = sorted(values)
    space = max(b-a for a,b in zip(z,z[1:]+[z[0]+82]))
    return 83-space


def width_replay(values):
    run = longest = 0
    for i in range(164):
        run = run+1 if i%82 not in values else 0
        longest = max(longest,run)
    return 82-longest


def controls():
    d = draw_source()[0]
    inv = slots()[0]
    r = Random(67608)
    count = 0
    for mode in ['G','J','close']:
        for step in UNITS:
            turns = [r.randrange(82) for _ in range(140)]
            mult = pow(step,-1,82)
            k = r.choice([27,30,41,74])
            actual = []
            for m in range(9):
                src = [r.randrange(k) for _ in range(100+5*m)]
                physical = [x*step%82 for x in src]
                wire = forward(physical,mode,turns,inv[:])
                no_turn = inverse(wire,mode,[0]*len(wire),d[:])
                cumulative = 0
                for p,t,x in zip(no_turn,turns,physical):
                    assert p == (x+(t if mode=='G' else cumulative))%82
                    cumulative += t
                actual.append(no_turn)
            for column in zip_longest(*actual):
                ranks = {z*mult%82 for z in column if z is not None}
                assert width(ranks) == width_replay(ranks) <= k
            count += 1
    return count


def run():
    t0 = perf_counter()
    good = controls()
    inv = slots()[0]
    d = draw_source()[0]
    rows = csv_rows()
    report = {}
    for mode in ['G','J','close']:
        columns = []
        unturned = []
        for w in rows:
            zero = [0]*(len(w)-3)
            z = inverse(w[3:],mode,zero,d[:])
            assert forward(z,mode,zero,inv[:])==w[3:]
            unturned.append(z)
        for col in zip_longest(*unturned):
            columns.append(set(col)-{None})
        bad = {g:next(i for i,s in enumerate(columns) if len({x%g for x in s})>1)
               for g in [2,41,82]}
        widths = []
        for a in UNITS:
            line = []
            for z in columns:
                xs = {x*a%82 for x in z}
                v = width(xs)
                assert v == width_replay(xs)
                line.append(v)
            widths.append(line)
        ordinary = max(widths[0])
        t = widths[0].index(ordinary)
        static = min(map(max,widths))
        varying = max(map(min,zip(*widths)))
        report[mode] = dict(ordinary=ordinary, index=t+3, ranks=sorted(columns[t]),
                            fixed_stride=static, varying_unit=varying,
                            non_unit_witness={g:i+3 for g,i in bad.items()},
                            fixed_bounds=sorted(map(max,widths)),columns=len(columns))
        print(mode, report[mode])
    result = dict(controls=good,units=len(UNITS),traces=report,seconds=perf_counter()-t0)
    print(result['seconds'])
    (OUT/'turns.json').write_text(json.dumps(result,indent=2)+'\n')


if __name__ == '__main__':
    run()
