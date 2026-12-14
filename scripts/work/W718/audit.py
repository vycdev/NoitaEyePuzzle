"""Independent forward audit, exact positive-region check, and planted controls."""
from fractions import Fraction as F
import json
from random import Random

from base import A, P, S, OUT, Budget, clip, area, save, forward, sampler, policies, digest
from geometry import stream, splitter, TRIANGLE, rational, point
from chain import starts, explicit_bounds


SIZES = (27,30,74,82)


def schrage(x):
    k,r = divmod(x,127773)
    v = 16807*r-2836*k
    return v if v > 0 else v+2147483647


def audit(x,n,pt,certificate,force,end=S):
    """No calls to the forward model. Reconstruct physical rows then swap-pop."""
    a,b = map(F,pt)
    factor = (n-1+a)/P
    emitted = []
    firsts = []
    preceding = x
    for row in reversed(certificate):
        distinct = {}
        h = row.get('hold')
        used = 0
        while len(distinct) < n-(h is not None)-force:
            x = schrage(x)
            used += 1
            assert used <= 4096
            label = int(x*factor+b)
            if label != h:
                distinct.setdefault(label,used)
        assert used == row['length']
        firsts.append(min(distinct.values()))
        order = list(distinct)
        if force:
            [last] = [i for i in range(n) if i!=h and i not in distinct]
            order.append(last)
        assert len(set(order)) == n-(h is not None)
        emitted.extend(order)
    assert end == x == preceding*pow(A,sum(r['length'] for r in certificate),P)%P
    tail = []
    pool = list(range(83))
    for _ in range(9):
        x = schrage(x)
        # Closest existing index via rational rounding. Odd p prevents half ties.
        j = round(F((len(pool)-1)*x,P))
        tail.insert(0,pool[j])
        pool[j] = pool[-1]
        pool.pop()
    if end == S:
        assert tail == json.loads((OUT/'relax.json').read_text())['check']['c0']
        assert x == 1465118639
    return dict(predecessor=preceding,draws=sum(r['length'] for r in certificate),
                entries=len(emitted),leading_rejects=sum(i-1 for i in firsts),
                order_sha256=digest([bytes(emitted).hex()]),tail=tail)


def cell(x,n,pt,rows,budget):
    """Clip the exact *consumed* word (no extra repeat constraint).
    Check every boundary by independent last-occurrence masks.
    """
    read = sampler(n,pt)
    poly = [(F(0),F(0)),(F(0),F(1)),(F(1),F(0))]
    budget.check(1)
    stream_it = stream(x,sum(r['length'] for r in rows))
    for r in rows:
        mask = 0
        t = None
        for _ in range(r['length']):
            y = next(stream_it)
            q,rem = divmod((n-1)*y,P)
            j = read(y)
            line = (y,P,P-rem)
            if any((y*u+P*v-(P-rem))*(1 if j>q else -1)<0 for u,v in poly):
                poly = clip(poly,line,j>q)
                budget.check(2)
            assert poly and j != t
            if t is None:
                t = j
            mask |= 1<<j
        if 'mask' in r:
            choices = (mask ^ (1<<t)) if bin(mask).count('1') == 82 else ((1<<83)-1)^mask
            assert bin(mask).count('1') in (81,82) and int(r['mask'],16) == choices
    assert area(poly)>0
    return poly


def check_planted(x,n,rule,pt,rows,budget):
    """Follow the actual branch at every split, keeping the full inherited polygon."""
    read = sampler(n,pt)
    region = TRIANGLE
    divide = splitter(P)
    budget.check(1)
    for row in rows:
        terminal = read(x)
        seq = []
        for i,y in enumerate(stream(x,4097)):
            q,r = divmod((n-1)*y,P)
            j = read(y)
            pieces = dict(divide(region,y,P-r))
            if len(pieces)>1:
                budget.check(2)
            region = pieces[j-q]
            seq.append(j)
            if i and j == terminal:
                break
        else:
            raise TimeoutError('planted repeat')
        starts1 = dict(starts(seq,n,[rule]))
        assert starts1 == explicit_bounds(seq,n,[rule])
        h = row.get('hold')
        assert starts1[row['length']][rule] & (1<<(n if h is None else h))
        x = x*pow(A,-row['length'],P)%P
    assert area(rational(region)) > 0
    return x,point(region)


def plants(budget):
    rng = Random(718)
    out = []
    for n in (82,83):
        for rule in policies(n):
            x = initial = rng.randrange(1,P)
            force = int(rule.endswith('force'))
            tie = '_' in rule
            if tie:
                while True:
                    z = P - (n-1)*(x*A%P)%P
                    if P//4 <= z <= 3*P//4:
                        break
                    initial = x = rng.randrange(1,P)
                pt = (F(0),F(z,P))
                assert ((n-1)*F(x*A%P,P)+pt[1]).denominator == 1
            else:
                pt = (F(0),F(1,2)) if force else (F(1),F(0))
            read = sampler(n,pt)
            rows = []
            for k in range(82):
                held = rule.startswith('held') or (rule.startswith('optional') and k%2==0)
                h = read(x*A%P) if held and k%4==0 else (rng.randrange(n) if held else None)
                x,d,_ = forward(x,n,pt,force,h)
                rows.append(dict(length=d,hold=h))
            rows.reverse()
            seed,rep = check_planted(x,n,rule,pt,rows,budget)
            assert seed == initial
            checked = audit(seed,n,pt,rows,force,x)
            assert checked == audit(seed,n,rep,rows,force,x)
            if tie:
                assert checked['leading_rejects'] >= 21
            out.append(dict(n=n,policy=rule,point=list(map(str,pt)),end=x,**checked))
    return out


def run():
    b = Budget()
    w = json.loads((OUT/'chain.json').read_text())['witness']
    pt = tuple(map(F,w['point']))
    rows = w['backwards']
    assert len(rows)==82
    poly = cell(S,83,pt,rows,b)
    tests = {}
    for k in SIZES:
        pred = rows[k-1]['predecessor']
        tests[k] = audit(pred,83,pt,rows[:k],True)
    result = dict(physical=tests,cell=[list(map(str,k)) for k in poly],
                  area_ratio=str(2*area(poly)),plants=plants(b),resources=b.report())
    save('audit',result)
    print(tests,result['resources'])


if __name__ == '__main__':
    run()
