"""Count all clean interval charts for the two independent corner groups."""
from collections import Counter, defaultdict
from functools import lru_cache
from itertools import permutations, product
from math import factorial, prod
import json
from time import perf_counter
from corners import solve, mapping, T, V, P, load, OUT


def cube(n):
    return list(product(range(n),repeat=3))


def slices(x,n):
    return [x[i:i+n*n] for i in range(0,n**3,n*n)]


def profile(x,n):
    return tuple(sorted(sum(z) for z in slices(x,n)))


@lru_cache(None)
def axes(n,v):
    return [n*n*t[v[0]]+n*t[v[1]]+t[v[2]] for t in cube(n)]


def transpose(x,n,v):
    return bytes(x[k] for k in axes(n,v))


def choices(columns,required):
    # Return one target-to-source assignment for each distinct tuple of
    # actual slices. Duplicate slices can be freely permuted.
    seen = set()
    for p in permutations(range(len(columns))):
        if all(columns[p[i]][0]==t for i,t in enumerate(required)):
            key = tuple(columns[j][1] for j in p)
            if key not in seen:
                seen.add(key)
                yield p,prod(factorial(k) for k in Counter(key).values())


def count_axis(x,y,n):
    # With output axes chosen, match slab sizes, then line counts within
    # slabs, then entire bit columns. These are necessary and finally exact.
    a,b = slices(x,n),slices(y,n)
    for p,m in choices([(sum(s),s) for s in a],list(map(sum,b))):
        xx = b"".join(a[i] for i in p)
        def lines(z,j):
            return b"".join(s[j*n:j*n+n] for s in slices(z,n))
        def counts(line):
            return tuple(sum(line[i:i+n]) for i in range(0,n*n,n))
        cols = [lines(xx,j) for j in range(n)]
        need = [counts(lines(y,j)) for j in range(n)]
        for q,l in choices([(counts(z),z) for z in cols],need):
            zz = b"".join(cols[j] for j in q)
            yy = b"".join(lines(y,j) for j in range(n))
            planes = [zz[k::n] for k in range(n)]
            target = [yy[k::n] for k in range(n)]
            for r,t in choices([(z,z) for z in planes],target):
                yield m*l*t,(p,q,r)


def interval(n,lo,hi):
    return bytes(int(lo<=i<=hi) for i in range(n**3))


def profiles(x,n):
    return tuple(profile(transpose(x,n,v),n) for v in ((0,1,2),(1,0,2),(2,1,0)))


def targets(n,minimum):
    bins = defaultdict(list)
    for size in range(minimum,n**3+1):
        for lo in range(n**3-size+1):
            hi = lo+size-1
            y = interval(n,lo,hi)
            bins[profiles(y,n)].append((lo,hi,y))
    return bins


def invert(p):
    return tuple(p.index(i) for i in range(len(p)))


def search(x,n,bins):
    prof = profiles(x,n)
    for v in V:
        key = tuple(prof[i] for i in v)
        if key in bins:
            u = transpose(x,n,invert(v))
            for lo,hi,y in bins[key]:
                for mult,perms in count_axis(u,y,n):
                    yield lo,hi,mult,(v,tuple(map(invert,perms)))


def zero_orbit(x,n):
    # Initial segments have nested planes along every axis. Equal-sized
    # planes must coincide. Consequently descending margins force the
    # digit order up to permutations of identical planes.
    coords = [z for z,hit in zip(cube(n),x) if hit]
    orders = []
    multi = 1
    for axis in zip(*coords):
        margins = [axis.count(k) for k in range(n)]
        orders.append(invert(sorted(range(n),key=margins.__getitem__,reverse=True)))
        multi *= prod(factorial(k) for k in Counter(margins).values())
    total = 0
    for i,j,k in V:
        if all((orders[i][z[i]]*n+orders[j][z[j]])*n+orders[k][z[k]]<len(coords)
               for z in coords):
            total += multi
    return total


def toy():
    bins = targets(2,1)
    for mask in range(1,256):
        x = bytes((mask>>i)&1 for i in range(8))
        direct,fast = Counter(),Counter()
        for v in V:
            for p in product(list(permutations(range(2))),repeat=3):
                img = [sum(w*q[z[i]] for w,q,i in zip((4,2,1),p,v))
                       for z,hit in zip(cube(2),x) if hit]
                if max(img)-min(img)+1==len(img):
                    direct[min(img),max(img)] += 1
        for lo,hi,m,_ in search(x,2,bins):
            fast[lo,hi] += m
        assert fast==direct and zero_orbit(x,2)==direct[0,sum(x)-1]


def verify(panels,h,post,lo,hi):
    up = mapping(h)
    v,p = post
    down = [sum(w*q[z[i]] for w,q,i in zip((25,5,1),p,v)) for z in T]
    union = set()
    for panel in panels:
        seq = [down[x if side else up[x]] for side,x in panel]
        assert all(x!=y for x,y in zip(seq,seq[1:]))
        union.update(seq)
    assert union==set(range(lo,hi+1))
    return dict(interval=[lo,hi],relative_up=[V[h[0]], [P[i] for i in h[1:]]],
                common_post=post)


def main(data,b):
    panels = [p[b:] for p in data.values()]
    edges = {(y,x) if s else (x,y) for p in panels
             for (s,x),(t,y) in zip(p,p[1:]) if s!=t}
    U,D = [{x for p in panels for side,x in p if side==s} for s in (0,1)]
    dist = Counter()
    rep = {}
    for i,v in enumerate(V):
        for g in solve(edges,v):
            h = i,*g
            a = mapping(h)
            S = D|{a[x] for x in U}
            key = bytes(int(x in S) for x in range(125))
            dist[key] += 1
            rep[key] = h
    assert sum(dist.values())==[10666,11865][b]
    bins = targets(5,83)
    assert sum(map(len,bins.values()))==946
    total,sizes,clean = Counter(),Counter(),Counter()
    witnesses = {}
    for x,num in dist.items():
        size = sum(x)
        clean[size] += num
        zero = 0
        for lo,hi,m,post in search(x,5,bins):
            total[lo,hi] += m*num
            sizes[size] += m*num
            if lo==0:
                zero += m
            if size not in witnesses or lo<witnesses[size]["interval"][0]:
                witnesses[size] = verify(panels,rep[x],post,lo,hi)
        assert zero==zero_orbit(x,5)
    assert total[0,82]==432
    assert all(total[124-hi,124-lo]==n for (lo,hi),n in total.items())
    print(b,len(dist),sizes,"zero",{hi:n for (lo,hi),n in total.items() if not lo})
    return dict(relative_clean=clean,distinct_supports=len(dist),by_size=sizes,
                intervals={f"{lo}-{hi}":n for (lo,hi),n in total.items()},examples=witnesses)


if __name__=="__main__":
    start = perf_counter()
    toy()
    data = load()
    result = {f:main(data,b) for b,f in enumerate(("raw","body"))}
    (OUT/"intervals.json").write_text(json.dumps(result,sort_keys=True,indent=2)+"\n")
    print("seconds",perf_counter()-start)
