"""Compress the viable set and recover draw-distance support without a seed search."""
from bisect import bisect_left
from collections import Counter, defaultdict
from fractions import Fraction as F
import json

from base import A, P, S, OUT, Budget, center, save
from coverage import SPAN, Occurrences, measure, homogeneous, compare
from geometry import rational
from region import sweep_regions, convex
from audit import SIZES


class Recorder:
    def __init__(self):
        self.plots = []
        self.rows = defaultdict(list)

    def add(self,poly,k,l,r):
        if k==5:
            self.plots.append(convex(poly))
        else:
            self.rows[k].append((l,r,center(poly)))

    def __call__(self,poly,k,l,r):
        self.add(rational(poly),k,l,r)

    def boundary(self):
        forms = defaultdict(Counter)
        for poly in self.plots:
            for (a,b),(x,y) in zip(poly,poly[1:]+poly[:1]):
                if a==x:
                    key = (None,a)
                    u,v = b,y
                else:
                    m = (y-b)/(x-a)
                    key = (m,b-m*a)
                    u,v = a,x
                forms[key][u]+=1
                forms[key][v]-=1
        edges = []
        for (m,c),deltas in forms.items():
            val = 0
            for z,k in sorted(deltas.items()):
                if not k:
                    continue
                if val:
                    assert abs(val)==1
                    u,v = (prev,z) if val==1 else (z,prev)
                    if m is None:
                        edges.append((c,u,c,v))
                    else:
                        edges.append((u,c+m*u,v,c+m*v))
                prev = z
                val += k
            assert val==0
        area = sum(x*w-y*z for x,y,z,w in edges)
        ref = json.loads((OUT/'coverage.json').read_text())
        assert area==F(ref['coverage']['82'])
        return [list(map(str,e)) for e in sorted(edges)]

    def coverage(self):
        result = {}
        for k in SIZES:
            rows = self.rows[k]
            common = [max(u for u,v,pt in rows),min(v for u,v,pt in rows)]
            union = []
            for u,v,pt in sorted(rows):
                if not union or u>union[-1][1]+1:
                    union.append([u,v])
                else:
                    union[-1][1] = max(union[-1][1],v)
            result[k] = dict(union=union,count=sum(v-u+1 for u,v in union),
                             intersection=common if common[0]<=common[1] else [])
        return result

    def representatives(self,coverage):
        out = []
        for k in SIZES:
            rows = sorted(self.rows[k])
            for start,end in coverage[k]['union']:
                while start<=end:
                    reach,pt = max((v,pt) for u,v,pt in rows if u<=start)
                    assert reach>=start
                    out.append([k,start,reach,list(map(str,pt))])
                    start = reach+1
        return out


def prove_lag(engine,plots,b):
    # Every window of 4,096 draws contains an aligned block of 2,048.
    # Require >=82 fixed labels in each block. This caps every rank cutoff,
    # even for interior offsets that the exact endpoint propagation skips.
    minimum = 83
    for polygon in plots:
        poly = homogeneous(polygon)
        for start in range(2048,28603+2048,2048):
            count = 0
            for keys,entries in engine.index:
                idx = bisect_left(keys,start)
                while idx<len(keys) and keys[idx]<start+2048:
                    _,x,c,flag = entries[idx]
                    if compare(poly,x,c)==flag:
                        count+=1
                        break
                    idx+=1
            minimum = min(minimum,count)
        b.check()
    return minimum


def run():
    b = Budget()
    xs = [S*pow(A,-i,P)%P for i in range(SPAN)]
    regions = sweep_regions(xs[:697],b)
    recorder = Recorder()
    obj = Occurrences(xs)
    result = measure(obj,b,list(regions.values()),'support',recorder)
    assert result['by_maximum']=={int(k):v for k,v in json.loads((OUT/'coverage.json').read_text())['by_maximum'].items()}
    assert result['horizon']<=28603
    coverage = recorder.coverage()
    edges = recorder.boundary()
    selected = recorder.representatives(coverage)
    low = prove_lag(obj,recorder.plots,b)
    save('support',dict(coverage=coverage,edges=edges,examples=selected,
                       fifth_cells=len(recorder.plots),min_block=low,resources=b.report()))
    print(coverage,len(edges),len(selected),low,b.report())


if __name__ == '__main__':
    run()
