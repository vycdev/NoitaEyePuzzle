"""Palette exception certificates for W658. No key or plaintext selection."""
from itertools import product, permutations
import json
import time
from trial import (U,V,ALPHABET,LENGTHS,OUT,books,eyes,transform,stream,
                   rectangle,rng,NAMES)

PUNCT = """.,?!:;-'"()"""
PALETTES = [set(i for i,c in enumerate(ALPHABET)
                if i<30 or (lower and c.isalpha()) or (punct and c in PUNCT))
            for lower,punct in product(range(2),repeat=2)]
assert [len(p) for p in PALETTES]==[30,41,45,56]

# No carries between 12-bit counters.
ONES = sum(1<<(12*i) for i in range(4))
BAD = [sum(1<<(12*i) for i,p in enumerate(PALETTES) if x not in p)
       for x in range(83)]


def unpack(x):
    return [(x>>(12*i))&4095 for i in range(4)]


def floor_sum(groups):
    values = [0]*4
    for g in groups:
        for i,col in enumerate(zip(*map(unpack,g))):
            values[i] += min(col)
    return values


def rules():
    for variable,fast,offset,s in product('VU','UV',[0,96],[1,-1]):
        for reverse in ([False,True] if variable=='U' else [False]):
            yield variable,fast,offset,s,reverse


def spec(rule):
    var,fast,offset,s,rev = rule
    v = V[::-1] if rev else V
    a,b = (U,v) if var=='V' else (v,U)
    def value(c):
        return ord(c)-64+offset
    masks = [[s*value(x)*value(y)%83 for y in b] for x in a]
    indices = [(t%len(a),t//len(a)) if var!=fast else (t//len(b),t%len(b))
               for t in range(144)]
    return len(b),indices,[[[BAD[(d-k)%83] for k in row]
                           for d in range(83)] for row in masks]


def direct(rows,rule,phases,trim):
    n,index,loss = spec(rule)
    groups = [[0]*n for _ in range(n)]
    for row,phase in zip(rows,phases):
        for t in range(trim,len(row)):
            a,b = index[(phase+t)%144]
            d = (row[t]-(row[t-1] if t else 66))%83
            g = groups[b]
            for j,x in enumerate(loss[a][d]):
                g[j]+=x
    return floor_sum(groups)


def board(rule):
    # Second construction: walk the table by nested loops. Each integer
    # stores one bit per candidate at spacing 12. Count errors independently.
    var,fast,off,s,rev = rule
    u = [2,1,4,13,7,9,3,11]
    v = [5,6,8,10,12,14,15,16,17,18,19,20,21,22,23,24,25,26]
    if rev:
        v.reverse()
    n = len(v if var=='V' else u)
    grid = []
    for i,x in enumerate(u):
        line = []
        for j,y in enumerate(v):
            options = [(x,z) for z in v] if var=='V' else [(z,y) for z in u]
            line.append((j if var=='V' else i,
                         tuple((s*(a+off)*(b+off))%83 for a,b in options)))
        grid.append(line)
    cells = [cell for row in (zip(*grid) if fast=='U' else grid) for cell in row]
    cache = {}
    for _,opts in cells:
        if opts not in cache:
            cache[opts] = [[sum(1<<(12*j) for j,k in enumerate(opts)
                                if (d-k)%83 not in palette)
                            for palette in PALETTES] for d in range(83)]
    return n,[(slot,cache[opts]) for slot,opts in cells]*2


def second(row,phase,trim,chart):
    n,cells = chart
    groups = [[0]*4 for _ in range(n)]
    for (a,b),(slot,loss) in zip(zip(([66]+row)[trim:],row[trim:]),cells[phase+trim:]):
        z = loss[b-a]
        g = groups[slot]
        for j in range(4):
            g[j]+=z[j]
    return groups


def read_groups(groups):
    n = len(groups)
    return [sum(min((x>>(12*i))&4095 for i in range(n)) for x in col)
            for col in zip(*groups)]


def check():
    gen = rng('check',1)
    for n in range(2,7):
        for _ in range(12):
            costs = [[sum(gen.randrange(10)<<(12*i) for i in range(4))
                      for j in range(n)] for k in range(n)]
            alt = [min(col) for col in zip(*(unpack(sum(row[j] for row,j in zip(costs,p)))
                                             for p in permutations(range(n))))]
            assert all(x<=y for x,y in zip(floor_sum(costs),alt))
    for _,book in books():
        for rule in rules():
            var,fast,off,s,rev = rule
            key = ('R' if rev else 'F')+fast+('a' if off else '1')+('+' if s==1 else '-')
            k = stream(key)
            assert k==rectangle(key)
            phases = gen.sample(range(144),9)
            rows = [transform(r[:n-1],k[h:]+k[:h])
                    for r,n,h in zip(book,LENGTHS,phases)]
            assert direct(rows,rule,phases,0)==[0]*4
            chart = board(rule)
            assert all(read_groups(second(r,h,0,chart))==[0]*4 for r,h in zip(rows,phases))


def run():
    start = time.monotonic()
    check()
    rows,h,_ = eyes()
    assert h==66
    report = {}
    for trim in [0,24]:
        for rule in rules():
            chart = board(rule)
            totals = []
            for phase in range(144):
                byrow = [second(row,phase,trim,chart) for row in rows]
                pooled = [[sum(col) for col in zip(*g)] for g in zip(*byrow)]
                got = list(map(read_groups,byrow))+[read_groups(pooled)]
                alt = [direct([row],rule,[phase],trim) for row in rows]
                alt.append(direct(rows,rule,[phase]*9,trim))
                assert got==alt
                totals.append(got)
            minima = [[min(col) for col in zip(*r)] for r in zip(*totals)]
            report[str((trim,)+rule)]=dict(zero=totals[0][-1],shared=minima[-1],
                                          independent=minima[:-1])
    for trim,var in product([0,24],'VU'):
        active = [report[str((trim,)+r)] for r in rules() if r[0]==var]
        panel = [[min(col) for col in zip(*r)] for r in zip(*(a['independent'] for a in active))]
        print(trim,var,*[[min(c) for c in zip(*(a[k] for a in active))]
                         for k in ['zero','shared']],list(map(sum,zip(*panel))),panel)
    elapsed = time.monotonic()-start
    print(elapsed)
    (OUT/'bounds.json').write_text(json.dumps(dict(seconds=elapsed,report=report))+'\n')


if __name__=='__main__':
    run()
