"""Different whole-region calculation: enclose distinct counts as draws arrive."""
from collections import Counter
import json
from fractions import Fraction as F


from base import A, P, S, OUT, Budget, clip, area, save
from region import direct_regions


def make_forms(poly):
    forms = []
    for a,b in poly:
        d = a.denominator*b.denominator
        forms.append((int(d*a),int(d*b)*P,d))
    return forms


def dates(forms,start,xs):
    # Every bin whose presence is guaranteed contributes to lower. A bin
    # appearing at some vertex (one sign or both) contributes to upper.
    lower = upper = 0
    definite = possible = 0
    ambiguous = []
    result = []
    for k in range(start,start+4096):
        x,c,bit = xs[k]
        down = up = False
        for a,b,d in forms:
            z = x*a+b-c*d
            if z<0:
                down = True
            if z>0:
                up = True
        assert down or up
        if down and up:
            ambiguous.append((bit,x,c))
            if not bit & upper:
                upper |= bit
                possible += 1
            bit *= 2
        else:
            if up:
                bit *= 2
            if not lower & bit:
                lower |= bit
                definite += 1
        if not upper & bit:
            upper |= bit
            possible += 1
        if possible>80+len(result):
            if possible!=definite:
                for val,u,v in reversed(ambiguous):
                    if (val*3)&~lower:
                        return None,(u,P,v)
                raise AssertionError('missing split')
            result.append(k+1)
            if definite==82:
                return result,None
    raise TimeoutError('rank not determined')


def check(extra=False):
    if extra:
        from support import Recorder
        verify = Recorder()
    b = Budget()
    x = S
    xs = []
    for _ in range(45000):
        q,r = divmod(82*x,P)
        xs.append((x,P-r,1<<q))
        x = x*pow(A,-1,P)%P
    initial = direct_regions([s[0] for s in xs[:697]],b)
    b.check(len(initial))
    stack = [(poly,0,(0,1)) for poly in initial.values()]
    weights = Counter()
    leaves = Counter()
    checkpoint = 0
    while stack:
        b.check()
        poly,k,ends = stack.pop()
        forms = make_forms(poly)
        while k<82:
            low,split = dates(forms,ends[0],xs)
            if not split:
                high,split = dates(forms,ends[1],xs)
            if split:
                for side in (True,False):
                    child = clip(poly,split,side)
                    assert area(child)>0
                    stack.append((child,k,ends))
                b.check(2)
                break
            intervals = [(l,h) for l,h in zip(low,high) if l<h]
            if not intervals:
                break
            assert len(intervals)==1 or intervals[0][1]>=intervals[1][0]
            ends = intervals[0][0],intervals[-1][1]
            k += 1
            if extra and k in (5,27,30,74,82):
                verify.add(poly,k,ends[0],ends[1]-1)
        else:
            split = None
        if not split:
            weights[k] += 2*area(poly)
            leaves[k] += 1
        if b.nodes//5000>checkpoint:
            checkpoint = b.nodes//5000
            print(sum(leaves.values()),len(stack),b.report(),flush=True)
    ref = json.loads((OUT/'coverage.json').read_text())
    assert ref['status']=='complete'
    assert {str(k):str(v) for k,v in weights.items()}==ref['by_maximum']
    assert sum(weights.values())==F(json.loads((OUT/'region.json').read_text())['area'])
    if extra:
        save('support_check',dict(coverage=verify.coverage(),edges=verify.boundary(),
                                  pieces=leaves,resources=b.report()))
    else:
        save('coverage_check',dict(matched=sorted(weights),pieces=leaves,resources=b.report()))
    print('matched',leaves,b.report())


if __name__ == '__main__':
    import sys
    check('--support' in sys.argv)
