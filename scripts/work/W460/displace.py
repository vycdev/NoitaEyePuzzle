"""Enumerate overlaps with arbitrary trims, using a necessary previous-gap filter."""
from screen import (load, physical, edges, PAIRS, ORDER, LEGS, touched, paircheck, save, plant,
                    Random, euler, permutations, defaultdict, Counter, perf_counter)
from math import comb

INF = 999


def gaps(v):
    prev = {}
    out = defaultdict(list)
    for k,x in enumerate(v):
        if x in prev:
            out[k-prev[x]].append(k)
        prev[x] = k
    return out


def runs(x,y,g,h):
    # Four forecasts imply at least four aligned previous-equal distances.
    diag = Counter()
    for gap in g.keys() & h.keys():
        for a in g[gap]:
            for b in h[gap]:
                diag[a-b]+=1
    for d,c in diag.items():
        if c<4:
            continue
        for a in range(max(0,d),min(len(x),len(y)+d)-4):
            yield a,a-d


def evaluate(packet,brute=False,anycut=False):
    index = list(map(gaps,packet))
    best = [{},{}]
    counts = [0,0]
    for i,j in PAIRS:
        x,y = packet[i],packet[j]
        starts = ((a,b) for a in range(len(x)) for b in range(len(y))) if brute else runs(x,y,index[i],index[j])
        for a,b in starts:
            f,r = {},{}
            repeats = []
            for k in range(min(len(x)-a,len(y)-b)):
                u,v = x[a+k],y[b+k]
                if u in f:
                    if f[u][0]!=v:
                        break
                    repeats.append((f[u][1],k))
                elif v in r:
                    break
                else:
                    f[u] = v,k
                    r[v] = u
                if len(repeats)<4:
                    continue
                w = k+1
                cuts = range(1,w) if anycut else (w//2,)
                for m in cuts:
                    hits = sum(p<m<=q for p,q in repeats)
                    if hits>=4:
                        t = int(bool(touched(i,a,a+w) or touched(j,b,b+w)))
                        counts[t]+=1
                        option = (len(x)-a-w+b,-w,b,a,m,hits)
                        if (i,j) not in best[t] or option<best[t][i,j]:
                            best[t][i,j] = option
                        break
    return best,counts


def cost(best,order=ORDER):
    return sorted(best.get(e,(INF,))[0] for e in edges(order))[1]


def verify(packet,coords,anycut=False):
    # Independent exhaustive canonical-prefix trie via ranks, no gap pruning.
    index = defaultdict(list)
    best = [{},{}]
    counts = [0,0]
    mask = [{p for lo,hi,_ in legs for p in range(lo,hi)} for legs in LEGS]
    for i,x in enumerate(packet):
        for a in range(len(x)):
            rank = {}
            sig = bytearray()
            for end in range(a,len(x)):
                sig.append(rank.setdefault(x[end],len(rank)))
                w = len(sig)
                if w-len(rank)<4:
                    continue
                for m in (range(1,w) if anycut else (w//2,)):
                    hits = sum(v in sig[:m] for v in sig[m:])
                    if hits>=4:
                        index[bytes(sig)].append((i,a,m,hits))
                        break
    for sig,locations in index.items():
        w = len(sig)
        for (i,a,m,hits),(j,b,_,_) in permutations(locations,2):
            if i==j:
                continue
            t = int(bool(mask[i].intersection(range(a,a+w)) or mask[j].intersection(range(b,b+w))))
            counts[t]+=1
            candidate = (len(packet[i])-(a+w)+b,-w,b,a,m,hits)
            best[t][i,j] = min(best[t].get((i,j),(INF,)),candidate)
    selected = []
    for t,table in enumerate(best):
        for (i,j),(c,neg,b,a,m,hits) in table.items():
            w = -neg
            x,y = packet[i][a:a+w],packet[j][b:b+w]
            assert paircheck(x,y)>=0 and sum(u in x[:m] for u in x[m:])==hits
            selected.append(dict(i=i,j=j,cost=c,width=w,a=a,b=b,split=m,hits=hits,
                                 tags=[touched(i,a,a+w),touched(j,b,b+w)],
                                 ends=[[coords[l][k],coords[l][k+w-1]] for l,k in ((i,a),(j,b))]))
    return best,counts,selected


def plants():
    rng = Random(46005)
    out = []
    for k in range(96):
        packet,truth = plant(rng,k)
        target = {}
        for (i,j),(w,s) in truth.items():
            n = rng.randrange(9)
            assert not touched(i,len(packet[i])-w,len(packet[i]))
            for _ in range(n):
                packet[i].append(rng.choice([x for x in range(83) if x!=packet[i][-1]]))
            target[i,j] = n+s
        b,_ = evaluate(packet)
        out.append(all(b[0].get(e,(INF,))[0]<=c for e,c in target.items()))
    return sum(out)


def main():
    start = perf_counter()
    pos = plants()
    packet,coords = physical()
    assert packet==load()
    result = dict(plants=pos,missing=INF)
    for mode in (False,True):
        b,n = evaluate(packet,anycut=mode)
        alt,z,sel = verify(packet,coords,mode)
        assert (b,n)==(alt,z)
        print(mode,n,[len(u) for u in b],cost(b[0]),flush=True)
        result['any' if mode else 'half'] = dict(counts=n,selected=sel)
        if not mode:
            obs = cost(b[0])
            order = Counter(cost(b[0],p) for p in permutations(ORDER))
    rng = Random(46004)
    null = Counter()
    pairs = Counter()
    for _ in range(399):
        draw = [euler(v,rng) for v in packet]
        b,n = evaluate(draw)
        null[cost(b[0])]+=1
        pairs[len(b[0])]+=1
    result.update(observed=obs,order=order,null=null,null_pairs=pairs,
                  order_p=sum(v for c,v in order.items() if c<=obs)/362880,
                  euler_p=(1+sum(v for c,v in null.items() if c<=obs))/400,
                  seconds=perf_counter()-start)
    save('displace.json',result)
    print(pos,order,null,pairs,result['seconds'])


if __name__=='__main__':
    main()
