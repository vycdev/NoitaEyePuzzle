"""Palette-independent support lower bounds, paired with support.cpp."""
from itertools import permutations
import json
import subprocess
import time
from bounds import (OUT,eyes,rules,spec,rng,books,LENGTHS,transform,
                    stream,U,V)


def make(rows,trim,rule,phase):
    var,fast,offset,s,rev = rule
    v = V[::-1] if rev else V
    fixed,free = (U,v) if var=='V' else (v,U)
    n = len(free)
    sets = [[set() for _ in free] for _ in free]
    shifts = [[s*(ord(x)-64+offset)*(ord(y)-64+offset)%83
               for y in free] for x in fixed]
    for row in rows:
        for t in range(trim,len(row)):
            q = (t+phase)%144
            if var==fast:
                a,b = divmod(q,n)
            else:
                b,a = divmod(q,len(fixed))
            d = row[t]-(row[t-1] if t else 66)
            for cell,k in zip(sets[b],shifts[a]):
                cell.add((d-k)%83)
    packed = [[sum(1<<x for x in cell) for cell in line] for line in sets]
    # Independent route using ascending chart positions and nested counters.
    left = [2,1,4,13,7,9,3,11]
    right = [i for i in range(1,27) if i not in left]
    if rev:
        right.reverse()
    grid = []
    for i,x in enumerate(left):
        line = []
        for j,y in enumerate(right):
            z,options,slot = (x,right,j) if var=='V' else (y,left,i)
            line.append((slot,[(s*(z+offset)*(k+offset))%83 for k in options]))
        grid.append(line)
    board = [cell for lane in (zip(*grid) if fast=='U' else grid) for cell in lane]
    alt = [[0]*n for _ in range(n)]
    for row in rows:
        for (prev,c),(slot,ks) in zip(zip(([66]+row)[trim:],row[trim:]),
                                      (board*2)[trim+phase:]):
            for j,k in enumerate(ks):
                alt[slot][j] |= 1<<((c-k-prev)%83)
    assert alt==packed
    return packed


def solve(jobs):
    data = []
    for a in jobs:
        data.append(str(len(a)))
        for line in a:
            for x in line:
                data.append(f'{x>>64} {x%2**64}')
    r = subprocess.run(['generated/work_W658/support'],text=True,
                       input='\n'.join(data)+'\n',stdout=subprocess.PIPE,check=True)
    got = [list(map(int,line.split())) for line in r.stdout.splitlines()]
    assert len(got)==len(jobs)
    return got


def validate():
    g = rng('sets',1)
    tiny = [[[g.getrandbits(83) for _ in range(n)] for _ in range(n)]
            for n in range(3,8) for trial in range(8)]
    for a,low in zip(tiny,solve(tiny)):
        sets = [[{i for i in range(83) if x>>i&1} for x in row] for row in a]
        exact = min(len(set.union(*(row[k] for row,k in zip(sets,p))))
                    for p in permutations(range(len(a))))
        assert max(low)<=exact
    plants = []
    for lang,book in books():
        for rule in rules():
            var,fast,off,s,rev = rule
            key = ('R' if rev else 'F')+fast+('a' if off else '1')+('+' if s==1 else '-')
            k = stream(key)
            phase = g.randrange(144)
            scatter = g.sample(range(83),30)
            rows = [transform([scatter[x] for x in r[:n-1]],k[phase:]+k[:phase])
                    for r,n in zip(book,LENGTHS)]
            plants.append(make(rows,0,rule,phase))
    assert all(max(low)<=30 for low in solve(plants))


def main():
    start = time.monotonic()
    validate()
    rows,h,_ = eyes()
    assert h==66
    report = {}
    for trim in [0,24]:
        for var in 'VU':
            scores = []
            for rule in rules():
                if rule[0]!=var:
                    continue
                got = solve([make(rows,trim,rule,i) for i in range(144)])
                scores.extend(got)
                report[str((trim,)+rule)]=dict(single=min(x[0] for x in got),
                    pair=min(x[1] for x in got),triple=min(x[2] for x in got),
                    combined=min(map(max,got)))
            print(trim,var,list(map(min,zip(*scores))),min(map(max,scores)),flush=True)
    elapsed=time.monotonic()-start
    print(elapsed)
    (OUT/'support.json').write_text(json.dumps(dict(seconds=elapsed,report=report))+'\n')


if __name__=='__main__':
    main()
