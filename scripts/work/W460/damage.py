"""Structural checks with conditional packets and gaps."""
from itertools import combinations
from math import comb
from screen import (load, physical, edges, PAIRS, ORDER, LEGS, touched, paircheck, save, plant,
                    Random, permutations, defaultdict, Counter, perf_counter, clean, MENU, count)
from displace import evaluate,cost


def conditioned(packet,rng):
    out = []
    for i,x in enumerate(packet):
        fixed = {0,len(x)-1,*range(24)}
        for a,b,_ in LEGS[i]:
            fixed.update(range(a,b))
        y = x[:]
        for lo,hi in edges(sorted(fixed)):
            if hi-lo<=2:
                continue
            mutable = x[lo+1:hi]
            for _ in range(10000):
                rng.shuffle(mutable)
                y[lo+1:hi] = mutable
                if clean(y[lo:hi+1]):
                    break
            else:
                raise TimeoutError
        assert clean(y) and Counter(x)==Counter(y) and all(x[k]==y[k] for k in fixed)
        out.append(y)
    return out


def erase(packet):
    hist = [Counter() for _ in range(4)]
    for i,j,w,s,t in MENU:
        x,y = packet[i][-w:],packet[j][s:s+w]
        m = w//2
        xy = list(zip(x,y))
        val = sum(p in xy[:m] for p in xy[m:])
        assert val==sum(any(x[k]==x[l] and y[k]==y[l] for l in range(m)) for k in range(m,w))
        hist[t][val]+=1
        if j==i+1:
            hist[2+t][val]+=1
    return hist


def omit(x,drop):
    return [v for k,v in enumerate(x) if k not in drop]


def variants(x,w,d,reference):
    m = w//2
    if not reference:
        # A retained split lies at one of d+1 old boundaries.
        if len(x)-len(set(x))<4 or all(sum(v in x[:p] for v in x[p:])<4 for p in range(m,m+d+1)):
            return
    for drop in combinations(range(1,len(x)-1),d):
        y = omit(x,drop)
        if reference:
            last = {}
            sig = []
            hits = 0
            for k,v in enumerate(y):
                sig.append(k-last.get(v,k))
                last[v] = k
                if k>=m and v in y[:m]:
                    hits+=1
            if hits>=4:
                yield bytes(sig),drop
        elif sum(v in y[:m] for v in y[m:])>=4:
            first = {}
            yield bytes(first.setdefault(v,k) for k,v in enumerate(y)),drop


def joins(packet,reference=False):
    found = set()
    for w in range(12,35):
        tails = defaultdict(list)
        for i,x in enumerate(packet):
            for d in range(3):
                for sig,drop in variants(x[-w-d:],w,d,reference):
                    tails[sig].append((i,drop))
        if not tails and not reference:
            continue
        for j,y in enumerate(packet):
            for s in (0,2):
                for e in range(3):
                    if not reference and not any(len(drop)<=2-e for row in tails.values() for _,drop in row):
                        continue
                    for sig,skip in variants(y[s:s+w+e],w,e,reference):
                        for i,drop in tails.get(sig,()):
                            if i==j or len(drop)+e>2:
                                continue
                            a = len(packet[i])-w-len(drop)
                            t = bool(touched(i,a,len(packet[i])) or touched(j,s,s+w+e))
                            assert paircheck(omit(packet[i][a:],drop),omit(y[s:s+w+e],skip))>=4
                            found.add((i,j,w,s,drop,skip,t))
    return found


def insert(x,start,w,d,rng):
    pos = sorted(rng.choices(range(max(1,2-start),w),k=d))
    drops = []
    for k,p in enumerate(pos):
        at = start+p+k
        drops.append(p+k)
        x.insert(at,rng.choice([z for z in range(83) if z not in x[at-1:at+1]]))
    assert clean(x)
    return tuple(drops)


def power():
    rng = Random(46007)
    ok = 0
    for k in range(96):
        while True:
            packet,truth = plant(rng,k)
            paths = set()
            for b,((i,j),(w,s)) in enumerate(truth.items()):
                d = 2-(k+b)%3
                a = len(packet[i])-w
                dx = insert(packet[i],a,w,d,rng)
                dy = insert(packet[j],s,w,2-d,rng)
                paths.add((i,j,w,s,dx,dy,False))
            if all(not touched(i,len(packet[i])-w-len(dx),len(packet[i])) and not touched(j,s,s+w+len(dy))
                   for i,j,w,s,dx,dy,_ in paths):
                break
        ok+=paths<=joins(packet)
    return ok


def main():
    start = perf_counter()
    pos = power()
    print('power',pos,flush=True)
    packet,coords = physical()
    assert packet==load()
    observed = joins(packet)
    assert observed==joins(packet,True)
    sel = {(i,j) for i,j,*_,t in observed if not t}
    obs = count(sel)
    ends = [[coords[i][-w-len(dx)],coords[i][-1],coords[j][s],coords[j][s+w+len(dy)-1]]
            for i,j,w,s,dx,dy,t in sorted(observed)]
    order = Counter(count(sel,p) for p in permutations(ORDER))
    n = sum(144*comb(w+d-2,d)*comb(w+e-2,e)
            for w in range(12,35) for d in range(3) for e in range(3-d))
    result = dict(power=pos,erasure=erase(packet),paths=n,selected=sorted(observed),ends=ends,
                  order=order,adjacent=obs,order_p=sum(v for c,v in order.items() if c>=obs)/362880)
    print(result,flush=True)
    rng = Random(46006)
    null,dist,allpairs = Counter(),Counter(),Counter()
    for _ in range(399):
        draw = conditioned(packet,rng)
        dist[cost(evaluate(draw)[0][0])]+=1
        selected = {(i,j) for i,j,*_,t in joins(draw) if not t}
        null[count(selected)]+=1
        allpairs[len(selected)]+=1
    result.update(displacement=dist,displacement_p=(1+sum(v for c,v in dist.items() if c<=79))/400,
                  null=null,null_pairs=allpairs,p=(1+sum(v for c,v in null.items() if c>=obs))/400,
                  seconds=perf_counter()-start)
    save('damage.json',result)
    print(dist,null,allpairs,result['seconds'])


if __name__=='__main__':
    main()
