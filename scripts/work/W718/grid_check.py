"""Independent grid verification by recency and physical replay of all winners."""
from collections import Counter
import json
from fractions import Fraction as F
from math import gcd

from affine import holds, extract, FULL
from audit import audit, SIZES
from base import A, P, S, OUT, Budget, save
from grid import lines, conditions


def scan(states,i,j,d):
    old = [-1]*83
    order = list(range(83))
    alive = {}
    waiting = {0:FULL}
    reached = {}
    a,c,den = (82*d+i),j*P,d*P
    for f,x in enumerate(states):
        h = (a*x+c)//den
        order.remove(h)
        order.append(h)
        alive.pop(old[h],None)
        old[h] = f
        if waiting:
            alive[f] = waiting
        waiting = {}
        z,y,w = order[:3]
        alive.pop(old[z],None)
        assert f-4096 not in alive
        if not alive:
            return reached
        for label in (y,w):
            e = old[label]
            if e not in alive:
                continue
            for k,prev in alive[e].items():
                both = holds(k,z)|holds(k,y)
                bits = prev & (both if label==w else ~both)
                if bits:
                    if k+1<82:
                        waiting[k+1] = waiting.get(k+1,0) | bits
                    reached[k+1] = reached.get(k+1,0)|bits
                    if k+1==82:
                        yield bits,f+1
    raise TimeoutError('grid lookback')


def test(states,i,j,d,remaining,best):
    flow = scan(states,i,j,d)
    while True:
        try:
            bits,cut = next(flow)
        except StopIteration as stop:
            return stop.value
        new = remaining & bits
        while new:
            bit = new & -new
            new ^= bit
            best.setdefault(bit.bit_length()-1,(d,i,j,cut))


def run():
    b = Budget()
    ref = json.loads((OUT/'grid.json').read_text())
    affine = json.loads((OUT/'affine.json').read_text())
    upper = int(json.loads((OUT/'limits.json').read_text())['masks'][-1],16)
    states = [S*pow(A,-i,P)%P for i in range(40000)]
    pts = {(F(i,d),F(j,d)) for d in range(1,65) for i in range(d+1) for j in range(d+1-i)}
    triples = []
    for a,z in pts:
        d = a.denominator*z.denominator//gcd(a.denominator,z.denominator)
        triples.append((d,int(a*d),int(z*d)))
    assert len(pts)==ref['points']['all']
    union = {k:0 for k in SIZES}
    best = {}
    depths = Counter()
    witnesses = {}
    missing = upper
    for r,(d,i,j) in enumerate(sorted(triples),1):
        reached = test(states,i,j,d,missing,witnesses)
        depths[str(max(reached,default=0))] += 1
        for k in SIZES:
            if k not in reached:
                continue
            union[k] |= reached[k]
            for label in lines(d,i,j):
                for kind,flags in conditions(k).items():
                    if flags & reached[k]:
                        best.setdefault((label,k,kind),(d,i,j))
        missing &= ~reached.get(82,0)
        if r%5000==0:
            print(r,len(witnesses),b.report(),flush=True)
        b.check()
    assert not missing and depths==ref['depths']
    assert all(v==upper==int(ref['schedules'][str(k)],16) for k,v in union.items())
    assert best=={(q['line'],q['k'],q['group']):(q['d'],q['i'],q['j']) for q in ref['examples']}
    assert upper == int(affine['masks'][-1],16)
    compact = []
    for idx,(d,i,j,cut) in sorted(witnesses.items()):
        pt = F(i,d),F(j,d)
        w = extract(S,83,pt,82,cut,idx)
        rows = w['backwards']
        seeds = []
        for k in SIZES:
            start = rows[k-1]['predecessor']
            if k!=82:
                audit(start,83,pt,rows[:k],True)
            seeds.append(start)
        compact.append([w['u'],w['v'],d,i,j,*seeds])
    save('grid_check',dict(columns=['u','v','d','i','j','seed27','seed30','seed74','seed82'],
          rows=compact,points=len(pts),replays=4*len(compact),resources=b.report()))
    print('ok',len(compact),b.report())


if __name__ == '__main__':
    run()
