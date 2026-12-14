"""Whole-triangle reachability via the two monotone rank cutoffs.

The lower and upper rank dates use possible and guaranteed first occurrences.
If the dates disagree, split only on a disputed occurrence. Every counted
piece has exact dates, even if labels between the dates remain ambiguous.
"""
from bisect import bisect_left
from collections import Counter

from itertools import product
from math import gcd
import json

from base import A, P, S, OUT, Budget, area, save, LIMIT
from geometry import splitter, rational
from region import sweep_regions, summary
from audit import SIZES

SPAN = 45000


def interval(left,right):
    a,b = left
    c,d = right
    assert a<=c and b<=d and a<=b and c<=d
    if a==c:
        assert b==d
        return None
    if b<d:
        assert b<=c
        return a,d-1
    return a,c-1


def tiny():
    cases = 0
    for n,size in ((3,7),(4,6),(5,5)):
        for seq in product(range(n),repeat=size):
            cuts = []
            for e in range(size+1):
                first = {}
                for i in range(e,size):
                    first.setdefault(seq[i],i+1)
                ds = sorted(first.values())+[size+1]*n
                cuts.append((ds[n-3],ds[n-2]))
            for l in range(size):
                actual = set()
                for r in range(l,size):
                    for f in range(r+1,size+1):
                        t = seq[r]
                        if t in seq[r+1:f]:
                            break
                        if any(h!=t and len(set(seq[r:f])-{h})==n-2 for h in range(n)):
                            actual.add(f)
                    reach = interval(cuts[l],cuts[r+1])
                    assert (set(range(reach[0],reach[1]+1)) if reach else set())==actual
                    cases += 1
    return cases


def homogeneous(poly):
    ans = []
    for a,b in poly:
        x,y = a.denominator,b.denominator
        d = x*y//gcd(x,y)
        ans.append((int(a*d),int(b*d),d))
    return ans


def compare(poly,x,c):
    plus = minus = False
    for a,b,d in poly:
        z = x*a+P*b-c*d
        if z>0:
            plus = True
        elif z<0:
            minus = True
        if plus and minus:
            return -1
    return int(plus)


class Occurrences:
    def __init__(self,xs):
        self.xs = xs
        self.entries = [[] for _ in range(83)]
        self.keys = [[] for _ in range(83)]
        for t,x in enumerate(xs):
            q,r = divmod(82*x,P)
            for bit in (0,1):
                self.entries[q+bit].append((t,x,P-r,bit))
                self.keys[q+bit].append(t)
        self.index = list(zip(self.keys,self.entries))

    def cut(self,poly,e):
        early,late,uncertain = [],[],[]
        for keys,entries in self.index:
            i = bisect_left(keys,e)
            start = None
            while i<len(keys) and keys[i]<e+LIMIT:
                t,x,c,bit = entries[i]
                flag = compare(poly,x,c)
                if flag==bit:
                    break
                if flag<0 and start is None:
                    start = (t,x,c)
                i += 1
            else:
                t = e+LIMIT
            late.append(t)
            if start is not None:
                uncertain.append((start,t))
                early.append(start[0])
            else:
                early.append(t)
        late.sort()
        if uncertain:
            early.sort()
            for rank in (80,81):
                if early[rank]!=late[rank]:
                    for (t,x,c),end in uncertain:
                        if t<=early[rank]<end:
                            return None,(x,c)
                    raise AssertionError('no active event')
        if late[81]>=e+LIMIT or late[81]>=len(self.xs):
            raise TimeoutError('cutoff lag')
        return (late[80]+1,late[81]+1),None


def measure(engine,b,inputs,tag,record=None):
    divide = splitter(P)
    pieces = Counter()
    masses = Counter()
    max_lag = max_span = max_f = 0
    pending = [(homogeneous(poly),0,0,0) for poly in inputs]
    b.check(len(pending))
    last = 0
    status = 'complete'
    try:
        while pending:
            if b.nodes//5000>last:
                last = b.nodes//5000
                print(tag,last*5000,len(pending),sum(pieces.values()),b.report(),flush=True)
            b.check()
            poly,k,l,r = pending.pop()
            while k<82:
                left,dispute = engine.cut(poly,l)
                if not dispute:
                    right,dispute = engine.cut(poly,r+1)
                if dispute:
                    split = list(divide(poly,*dispute))
                    assert len(split)==2
                    pending.extend((child,k,l,r) for flag,child in split)
                    b.check(2)
                    break
                max_lag = max(max_lag,left[1]-l,right[1]-r-1)
                max_span = max(max_span,right[1]-l-1)
                max_f = max(max_f,right[1])
                reach = interval(left,right)
                if reach is None:
                    assert k>=2
                    break
                l,r = reach
                k += 1
                if record and (k==5 or k in SIZES):
                    record(poly,k,l,r)
            else:
                dispute = None
            if not dispute:
                pieces[k] += 1
                masses[k] += 2*area(rational(poly))
    except TimeoutError as exc:
        status = 'UNKNOWN '+str(exc)
    total = sum(masses.values())
    original = sum(2*area(poly) for poly in inputs)
    if status=='complete':
        assert original==total
    remaining = original-total
    result = dict(status=status,unresolved=str(remaining),pieces=pieces,max_lag=max_lag,
                  max_row_bound=max_span,horizon=max_f,
                  by_maximum={k:str(v) for k,v in sorted(masses.items())},
                  coverage={k:str(sum(v for j,v in masses.items() if j>=k)) for k in SIZES})
    print(status,pieces,{k:float(v) for k,v in masses.items()},float(remaining),flush=True)
    return result


def run():
    b = Budget()
    cases = tiny()
    xs = [S*pow(A,-i,P)%P for i in range(SPAN)]
    regions = sweep_regions(xs[:697],b)
    assert summary(regions)['words']==json.loads((OUT/'region.json').read_text())['words']
    result = measure(Occurrences(xs),b,list(regions.values()),'dates')
    save('coverage',dict(**result,tiny=cases,resources=b.report()))
    print(b.report())


if __name__ == '__main__':
    run()
