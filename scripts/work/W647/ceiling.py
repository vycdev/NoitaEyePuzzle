"""Graph floors in an independent M sample. Assumes inputs from precision.py."""
from collections import Counter
import math
import time
from trial import old, rng, score, save
from precision import ordinary
from power647 import read, cdf, bins


def minimum(s):
    out = {v:set() for v in s}
    back = {v:set() for v in s}
    for x,y in zip(s,s[1:]):
        out[x].add(y)
        back[y].add(x)
    start,root = s[0],s[-1]
    queue = [root]
    parent = {root:None}
    for x in queue:
        if x==start:
            break
        for y in back[x]:
            if y not in parent:
                queue.append(y)
                parent[y] = x
    path = [start]
    while path[-1]!=root:
        path.append(parent[path[-1]])
    seen = {start}
    layer = {start}
    size = 1
    while root not in seen:
        layer = set.union(*(out[x] for x in layer))-seen
        assert layer
        seen.update(layer)
        size += 1
    assert size==len(path)
    for x,y in zip(path,path[1:]):
        if len(out[x])<2:
            continue
        # A detour must reach root without re-using the removed edge.
        seen = {start}
        queue = [start]
        for a in queue:
            for b in out[a]:
                if b not in seen and (a!=x or b!=y):
                    if b==root:
                        return size,False
                    seen.add(b)
                    queue.append(b)
    return size,True


def collect():
    start = time.monotonic()
    x,mask,runs = old.load()
    hist = Counter()
    joint = Counter()
    local = [Counter() for r in runs]
    fixed = Counter()
    for i in range(19999):
        y = ordinary(x,mask,rng('precision',i))
        t = low = unique = count = 0
        for h,(p,a,b) in zip(local,runs):
            s = y[p][a:b]
            k = score(s)
            m,u = minimum(s)
            assert m<=k and (not u or m==k)
            t += k
            low += m
            unique += k*u
            count += u
            h.update(dict(total=k,minimum=m,unique=u,fixed=k*u,can_improve=k>m))
        hist[t] += 1
        joint[t,low] += 1
        fixed[count,unique] += 1
    assert hist==Counter(dict(read('precision')['hist']))
    save('floors',dict(local=local,joint=[[a,b,v] for (a,b),v in sorted(joint.items())],
                       fixed=[[a,b,v] for (a,b),v in sorted(fixed.items())],seconds=time.monotonic()-start))


def report():
    data = read('floors')
    F = cdf(dict(read('ordinary')['hist']))
    n = sum(v for a,b,v in data['joint'])
    out = dict(n=n)
    for B in (199,999,0):
        pr = sum(v*(bins(F(b),B)[1] if B else int(F(b)<=.05))
                 for a,b,v in data['joint'])/n
        upper = min(1.,pr+math.sqrt(math.log(100)/(2*n)))
        out[B] = dict(ceiling=pr,upper99=upper,
                      pass_bound=sum(math.comb(24,j)*upper**j*(1-upper)**(24-j) for j in range(18,25)))
    out['means'] = {key:sum(h[key] for h in data['local'])/n for key in data['local'][0]}
    print(out)
    save('ceiling',out)


if __name__ == '__main__':
    import sys
    if 'collect' in sys.argv:
        collect()
    else:
        report()
