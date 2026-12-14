"""Cross-check schedule propagation with explicit choices on tiny and full inputs."""

from fractions import Fraction as F
from random import Random
from base import P, S, Budget, forward, save, sampler
from tiny import probes
from affine import Search, sizes, extract
from geometry import TRIANGLE, splitter, stream
from verify import verify


def finite(b):
    summary = []
    for p,mult,n in [(5,2,4),(7,3,5),(11,2,5),(13,2,6)]:
        depth = 4
        points = {tuple(sampler(n,pt,p)(x) for x in range(1,p)):pt for pt in probes(p,n)}
        targets = {x:[(1<<(n*n))-1]+[0]*depth for x in range(1,p)}
        for point in points.values():
            # Cache only literal completion from a specified forward state.
            outcomes = {(x,h):forward(x,n,point,1,h,p,mult,p-1)
                        for x in targets for h in range(n)}
            for k in range(1,depth+1):
                for v in range(n):
                    for u in range(n):
                        labels = [(u+v*j)%n for j in reversed(range(k))]
                        for x in targets:
                            state = x
                            for h in labels:
                                r = outcomes[state,h]
                                if r is None:
                                    break
                                state = r[0]
                            else:
                                targets[state][k] |= 1<<(n*v+u)
        for x,masks in targets.items():
            assert Search(b,x,n,p,mult,depth).run() == masks
        summary.append(dict(p=p,n=n,points=len(points),cases=(p-1)*depth*n*n))
    return summary


def two(b):
    rows,_ = verify(S,83,('held_force',),b,max_depth=2)
    result = []
    for k in (1,2):
        pairs = set()
        for history in rows['held_force',k]:
            for u in range(83):
                if not (history[0][1]>>u)&1:
                    continue
                for v in range(83):
                    if k==1 or (history[1][1]>>((u+v)%83))&1:
                        pairs.add(v*83+u)
        result.append(sum(1<<j for j in pairs))
    tested = Search(b,depth=2).run()
    assert tested[1:] == result
    return dict(counts=list(map(sizes,result)),masks=list(map(hex,result)))


def plants(b):
    rng = Random(718)
    out = []
    for v in [0,1,82,17]:
        u = rng.randrange(83)
        x = seed = rng.randrange(1,P)
        pt = (F(1,5),F(2,5))
        total = 0
        for j in reversed(range(82)):
            x,d,row = forward(x,83,pt,1,(u+j*v)%83)
            total += d
        # A nonempty two-dimensional cell around the plant, pinned through
        # the tested history and its most recent occurrence after the start.
        read = sampler(83,pt)
        poly = TRIANGLE
        b.check(1)
        for y in stream(x,total+1000):
            q,r = divmod(82*y,P)
            children = dict(splitter(P)(poly,y,P-r))
            if len(children)>1:
                b.check(2)
            poly = children[read(y)-q]
        obj = Search(b,x=x,want=1<<(83*v+u))
        assert obj.run(poly)[82] == 1<<(83*v+u)
        w = extract(x,83,pt,82,total,83*v+u)
        assert w['backwards'][-1]['predecessor'] == seed
        out.append(dict(u=u,v=v,seed=seed,end=x,draws=total))
    return out


if __name__ == '__main__':
    b = Budget()
    s = dict(tiny=finite(b),two=two(b),plants=plants(b),resources=b.report())
    save('affine_controls',s)
    print(s['two']['counts'],s['resources'])
