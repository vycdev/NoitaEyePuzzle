"""Two exact counts with movable interior returns."""
from conditional import *
from itertools import product

def events(m):
    v = visits(m)
    kinds = []
    for i,k in enumerate(m):
        if k not in v:
            kinds.append('S')
        elif i==v[k][0]:
            kinds.append('A')
        elif i==v[k][-1]:
            kinds.append('D')
        else:
            kinds.append('I')
    return ''.join(kinds)

def interior_orders(m):
    pos = [i for i,k in enumerate(events(m)) if k=='I']
    left = Counter(m[i] for i in pos)
    y = m.copy()
    def fill(j):
        if j==len(pos):
            yield y.copy()
            return
        i = pos[j]
        for k in left:
            if left[k] and k in y[:i] and y[i-1]!=k:
                left[k] -= 1
                y[i] = k
                yield from fill(j+1)
                left[k] += 1
    yield from fill(0)

def sum_orders(m):
    cases = Counter()
    for y in interior_orders(m):
        # The old D values are placeholders. Ignore them when computing releases.
        e = events(m)
        qs = {k:[] for k in visits(m)}
        for i,k in enumerate(y):
            if e[i] in 'AI':
                qs[k].append(i)
        slots = [j for j,t in enumerate(e) if t=='D']
        rel = tuple(bisect_left(slots,z[-1]+2) for z in qs.values())
        cases[rel] += 1
    a = [0]*(1+e.count('A')*(e.count('A')-1)//2)
    for rel,w in cases.items():
        poly,_ = law(rel,-1)
        assert sum(poly)==volume(rel,-1)
        for i,t in enumerate(poly):
            a[i] += t*w
    return a,sum(cases.values()),len(cases)

def sweep(m,quota):
    e = events(m)
    v = visits(m)
    @lru_cache(None)
    def f(i,active,prev):
        if i==len(m):
            return [int(not active)]
        if e[i]=='S':
            return f(i+1,active,-1)
        if e[i]=='A':
            return f(i+1,active+((len(v[m[i]])-2 if quota else 0),),len(active))
        sums = []
        for j,k in enumerate(active):
            if j==prev:
                continue
            if e[i]=='D':
                if k:
                    continue
                b = f(i+1,active[:j]+active[j+1:],-1)
                shift = j
            else:
                if quota and not k:
                    continue
                b = f(i+1,active[:j]+(k-1,)+active[j+1:] if quota else active,j)
                shift = 0
            if b:
                sums.extend([0]*max(0,shift+len(b)-len(sums)))
                for t,n in enumerate(b):
                    sums[shift+t] += n
        return sums
    poly = f(0,(),-1)
    states = f.cache_info().misses
    f.cache_clear()
    return poly,states

def tiny():
    total = 0
    for size in range(1,9):
        groups = [defaultdict(Counter),defaultdict(Counter)]
        witness = {}
        for m in product(range(3),repeat=size):
            if not clean(m):
                continue
            e = events(m)
            fixed = tuple(k for k,t in zip(m,e) if t in 'SA')
            for quota in (0,1):
                key = (e,fixed,tuple(sorted(Counter(m).items())) if quota else ())
                groups[quota][key][enumerate_ends(m)[4]] += 1
                witness[key] = list(m)
        for quota,bag in enumerate(groups):
            for key,counts in bag.items():
                m = witness[key]
                poly,_ = sweep(m,quota)
                assert +Counter(dict(enumerate(poly)))==counts
                if quota:
                    assert +Counter(dict(enumerate(sum_orders(m)[0])))==counts
                total += 1
    return total

def main():
    start = time.perf_counter()
    x,f,spans = setup()
    out = dict(groups=tiny(),spans=[])
    joint = [[1],[1]]
    for p,l,h in spans:
        assert framing(x[p],l,h)[1]<0
        m = x[p][l:h]
        a,n,u = sum_orders(m)
        obs = count(m)[4]
        row = dict(panel=NAMES[p],start=l,orders=n,patterns=u)
        for quota in (0,1):
            b,states = sweep(m,quota)
            if quota:
                assert a[:len(b)]==b and not any(a[len(b):])
            row[['free','fixed'][quota]] = dict(states=states,**describe(b,obs))
            joint[quota] = convolve(joint[quota],b)
        out['spans'].append(row)
    for name,b in zip(['free','fixed'],joint):
        out[name] = describe(b,evaluate(x,spans)[0][4])
        print(name,out[name])
    out.update(seconds=time.perf_counter()-start)
    print(out['groups'],out['seconds'])
    (OUT/'interior.json').write_text(json.dumps(out,indent=2)+'\n')

if __name__=='__main__':
    main()
