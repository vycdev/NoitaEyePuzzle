"""Sharpness of geometric bounds on the common sampler."""
from fractions import Fraction as F

from math import gcd

from base import A, P, S, Budget, area, center, save, digest, clip
from geometry import TRIANGLE, rational, splitter, sweep
from limits import polygon, H1
from verify import Local
from simple import intervals, recency, trace
from audit import audit, SIZES

AXES = {'a':(1,0),'b':(0,1),'sum':(1,1),'bias':(1,2)}


def project(poly,axis):
    u,v = AXES[axis]
    pts = [u*a+v*b for a,b in poly]
    return min(pts),max(pts)


def convex(points):
    def half(seq):
        out = []
        for x,y in seq:
            while len(out)>1:
                a,b = out[-2]
                u,v = out[-1]
                if (u-a)*(y-b)>(v-b)*(x-a):
                    break
                out.pop()
            out.append((x,y))
        return out[:-1]
    return half(sorted(points))+half(sorted(points,reverse=True))


def sweep_regions(xs,b):
    lines = [(-x,P-82*x%P) for x in xs]
    options = {0:Local(xs,83,P,('held_force',))}
    paths = {}
    for word in sweep(xs,83,b):
        for d in options[0].get(word)[1]:
            if d not in options:
                options[d] = Local(xs[d:],83,P,('held_force',))
            if options[d].get(word>>d)[1]:
                poly = polygon(lines,word)[2]
                paths[word] = convex({(a,z/P) for a,z in poly})
                break
    return paths


def viable(xs,word):
    order = list(range(83))
    last = [-1]*83
    ok = {0}
    for i,x in enumerate(xs):
        val = 82*x//P+((word>>i)&1)
        order.remove(val)
        order.append(val)
        last[val] = i
        for h in order[1:3]:
            if last[h] in ok:
                if last[h]:
                    return True
                ok.add(i+1)
    return False


def direct_regions(xs,b):
    divide = splitter(P)
    active = [(TRIANGLE,0)]
    b.check(1)
    for i,x in enumerate(xs):
        nxt = []
        for poly,word in active:
            for high,child in divide(poly,x,P-82*x%P):
                nxt.append((child,word|(high<<i)))
        b.check(2*(len(nxt)-len(active)))
        active = nxt
    return {word:convex(rational(poly)) for poly,word in active if viable(xs,word)}


def summary(regions):
    coords = {}
    for name in AXES:
        groups = []
        for lo,hi in sorted(project(poly,name) for poly in regions.values()):
            if groups and lo <= groups[-1][1]:
                groups[-1][1] = max(hi,groups[-1][1])
            else:
                groups.append([lo,hi])
        coords[name] = [[str(x),str(y)] for x,y in groups]
    size = 2*sum(map(area,regions.values()),F(0))
    return dict(count=len(regions),axes=coords,area=str(size),ratio=float(size),words=digest(regions))


def endpoint_probes(polys,want):
    seen = set()
    for poly in polys:
        if not project(poly,'bias')[0]<=want<=project(poly,'bias')[1]:
            continue
        pts = {v for v in poly if v[0]+2*v[1]==want}
        for high in (0,1):
            part = clip(poly,(1,2,want),high)
            pts.update(v for v in part if v[0]+2*v[1]==want)
        if len(pts)>1:
            pts.add(center(list(pts)))
        for v in sorted(pts):
            if (v,None) not in seen:
                yield v,v,0
                seen.add((v,None))
            d,e = [coord.denominator for coord in v]
            den = d*e//gcd(d,e)
            t = F(1,2*P*den)
            near = tuple(x+t*(y-x) for x,y in zip(v,center(poly)))
            yield v,near,t


def extremes(regions,report,b):
    want = min((min(max(F(1),F(x)),F(y)) for x,y in report['axes']['bias']),
               key=lambda z:abs(z-1))
    trials = []
    for v,pt,t in endpoint_probes(regions.values(),want):
        b.check()
        first,edges,depths = recency(pt)
        assert intervals(pt)==first
        rows = trace(first,edges,depths)
        tests = {}
        for k in SIZES:
            if k<=len(rows):
                tests[k] = audit(rows[k-1]['predecessor'],83,pt,rows[:k],True)
        trials.append(dict(bound=list(map(str,v)),point=list(map(str,pt)),t=str(t),
                           depth=len(first),tests=tests))
    return trials


def run():
    b = Budget()
    xs = [S*pow(A,-i,P)%P for i in range(H1+1)]
    regions = sweep_regions(xs,b)
    result = summary(regions)
    assert len(regions)==2458
    print(result['axes'],result['ratio'],b.report(),flush=True)
    other = direct_regions(xs,b)
    assert regions==other and result==summary(other)
    result['trials'] = extremes(regions,result,b)
    print([x['depth'] for x in result['trials']],b.report(),flush=True)
    save('region',dict(**result,resources=b.report()))


if __name__ == '__main__':
    run()
