"""Finite oracle: all nonzero states and threshold faces, literal forward rows."""
from collections import defaultdict
from fractions import Fraction as F
from itertools import product

from base import Budget, POLICIES, save, forward
from chain import Solver, starts, explicit_bounds
from verify import verify
from geometry import leaves, values, stream


def probes(p,n):
    # Vertical slabs as in W681/rounding, with the breakpoints themselves too.
    def cuts(entries):
        xs = sorted(set(entries))
        return xs+[(a+b)/2 for a,b in zip(xs,xs[1:])]
    lines = [(0,0),(p,p)]+[(s,p-(n-1)*s%p) for s in range(1,p)]
    points = [F(0),F(1)]
    for (x,c),(y,d) in product(lines,repeat=2):
        if x!=y and 0 <= F(c-d,x-y) <= 1:
            points.append(F(c-d,x-y))
    for a in cuts(points):
        for b in cuts([F(c-a*x,p) for x,c in lines if 0 <= c-a*x <= p*(1-a)]):
            yield a,b


def oracle(p,mult,n,depth):
    result = defaultdict(lambda:defaultdict(set))
    replicas = {}
    ties = cells = rows = 0
    for a,b in probes(p,n):
        vec = tuple(int((n-1+a)*x/p+b) for x in range(1,p))
        cells += 1
        ties += any(((n-1+a)*x/p+b).denominator == 1 for x in range(1,p))
        replicas[vec] = (a,b)
    for vec,pt in replicas.items():
        by_end = defaultdict(lambda:defaultdict(dict))
        for start in range(1,p):
            for h in range(n+1):
                for f in (0,1):
                    ret = forward(start,n,pt,f,None if h==n else h,p,mult,p-1)
                    rows += 1
                    if ret:
                        end,d,row = ret
                        assert len(row) == n-(h!=n)
                        suffix = 'force' if f else 'draw'
                        for prefix in (('','optional_') if h==n else ('held_','optional_')):
                            table = by_end[end][prefix+suffix]
                            table[d] = table.get(d,0) | (1<<h)
        for end in range(1,p):
            for rule in POLICIES:
                todo = [(end,())]
                while todo:
                    prev,hist = todo.pop()
                    for d,mask in by_end[prev][rule].items():
                        new = hist+((d,mask),)
                        result[end][rule,len(new)].add(new)
                        if len(new) < depth:
                            todo.append((prev*pow(mult,-d,p)%p,new))
    return result,dict(probes=cells,ties=ties,words=len(replicas),literal_rows=rows)


def switching(x,r,n,p,mult):
    for rule in POLICIES[:4]:
        if (rule,2) in r[x]:
            continue
        for seq in r[x].get((rule,1),()):
            d = seq[0][0]
            prev = x*pow(mult,-d,p)%p
            choices = r[prev].get((rule,1))
            if choices:
                e = min(choices)[0][0]
                points = []
                for end,length in [(x,d),(prev,e)]:
                    seed = end*pow(mult,-length,p)%p
                    for pt in probes(p,n):
                        for h in (range(n) if rule.startswith('held') else [None]):
                            res = forward(seed,n,pt,rule.endswith('force'),h,p,mult,length)
                            if res and res[1] == length:
                                points.append(dict(end=end,start=seed,d=length,point=list(map(str,pt)),hold=h))
                                break
                        else:
                            continue
                        break
                assert len(points)==2 and points[0]['point'] != points[1]['point']
                return dict(rule=rule,x=x,n=n,p=p,mult=mult,backwards=points)


def run():
    b = Budget()
    rows = []
    example = None
    depth = 3
    for p,mult in [(5,2),(7,3),(11,2),(13,2),(17,3),(19,2)]:
        assert set(stream(1,p-1,p,mult)) == set(range(1,p))
        for n in range(4,min(p,7)):
            r,s = oracle(p,mult,n,depth)
            compared = 0
            for x in range(1,p):
                paths = list(leaves(x,n,b,p=p,mult=mult))
                for code,poly in paths:
                    seq = values(x,n,code,p,mult)
                    assert dict(starts(seq,n,POLICIES)) == explicit_bounds(seq,n,POLICIES)
                    compared += 1
                primary = Solver(x,n,POLICIES,b,p,mult,depth,False).solve()
                alternative,_ = verify(x,n,POLICIES,b,p,mult,depth)
                assert primary == alternative == r[x],(x,n,p)
                if example is None:
                    example = switching(x,r,n,p,mult)
            rows.append(dict(p=p,multiplier=mult,n=n,paths=compared,
                             histories=sum(len(vals) for d in r.values() for vals in d.values()),**s))
            print(rows[-1],flush=True)
    assert example
    print(example,b.report())
    save('tiny',dict(depth=depth,rows=rows,switch=example,resources=b.report()))


if __name__ == '__main__':
    run()
