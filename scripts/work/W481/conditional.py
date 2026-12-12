"""Exact rare-hit law conditional on within-panel equality and marginal counts."""
import json, math, time
from collections import Counter, defaultdict
from functools import lru_cache
import screen as sc
import replay

KEYS = [f+'-'+r for f in sc.F for r in ('tail','head','both')]


def classes(X,G):
    for i,(x,d) in enumerate(zip(X,sc.refs(X))):
        rare = set(sorted(sc.K,key=lambda v:(d[v],v))[:9])
        masks = []
        for g in G:
            h,t,_ = sc.roles(g[i])
            masks.extend((set(t),set(h),set(t+h)))
        free = defaultdict(list)
        for v,m in sorted(Counter(x).items()):
            # Fixed singleton class for each pinned identity
            free[-1-v if v in x[:24] else m].append(v)
        for names in free.values():
            weights = [[sum(x[j]==v for j in mask) for v in names] for mask in masks]
            yield i,names,[v in rare for v in names],weights


def convolve(a,b):
    if b=={0:1}:
        return a
    z = Counter()
    for x,n in a.items():
        for y,m in b.items():
            z[x+y]+=n*m
    return z


@lru_cache(None)
def law(weights,k):
    if not k or len(set(weights))==1 or k==len(weights):
        return {sum(weights[:k]):1}
    polys = [Counter() for _ in range(k+1)]
    polys[0][0] = 1
    for w in weights:
        for i in range(k,0,-1):
            for j,n in polys[i-1].items():
                polys[i][j+w] += n
    assert sum(polys[k].values())==math.comb(len(weights),k)
    return polys[k]


def evaluate(C):
    result = {}
    for j,key in enumerate(KEYS):
        obs = movable = 0
        dist = {0:1}
        for _,names,rare,W in C:
            w = W[j]
            if not any(w):
                continue
            obs += sum(z for z,s in zip(w,rare) if s)
            if 0<sum(rare)<len(names) and len(set(w))>1:
                movable += sum(w)
            dist = convolve(dist,law(tuple(sorted(w)),sum(rare)))
        total = sum(dist.values())
        num = sum(v for a,v in dist.items() if a>=obs)
        result[key] = dict(obs=obs,movable=movable,mu=sum(a*v for a,v in dist.items())/total,
                           p=num/total,floor=dist[max(dist)]/total,lo=min(dist),hi=max(dist),
                           distribution=dist)
    q = sc.holm([z['p'] for z in result.values()])
    for k,a in zip(KEYS,q):
        result[k]['holm'] = a
    return result


def independent(X,G):
    # Reverse coordinates and enumerate selections by weight bins, accounting for
    # every permutation, even those invisible to the count.
    from itertools import product
    ans = []
    for fam in G:
        for mode in range(3):
            observed = 0
            dist = {0:1}
            for i,x in enumerate(X):
                y = sum(X[:i]+X[i+1:],[])
                rare = sorted(range(83),key=lambda v:(y.count(v),v))[:9]
                end = {len(x)-b for a,b in fam[i]}
                start = {len(x)-a-1 for a,b in fam[i]}
                hits = Counter(x[::-1][j] for j in [end,start,end|start][mode])
                observed += sum(hits[v] for v in rare)
                locked = set(x[:24])
                add = sum(hits[v] for v in locked if v in rare)
                dist = {z+add:h for z,h in dist.items()}
                for count in range(1,len(x)+1):
                    pool = [v for v in set(x)-locked if x.count(v)==count]
                    k = len(set(pool)&set(rare))
                    if not k:
                        continue
                    bins = Counter(hits[v] for v in pool)
                    tmp = Counter()
                    for picks in product(*(range(min(k,n)+1) for n in bins.values())):
                        if sum(picks)!=k:
                            continue
                        delta = sum(a*b for a,b in zip(bins,picks))
                        factor = math.prod(math.comb(n,b) for n,b in zip(bins.values(),picks))
                        for z,h in dist.items():
                            tmp[z+delta] += h*factor
                    dist = tmp
            ans.append((observed,dist))
    return ans


def simulate(C,eye):
    r = sc.rng('conditional-mc')
    hits = [0]*6
    for _ in range(19999):
        score = [0]*6
        for _,names,rare,W in C:
            if any(rare) and any(map(any,W)):
                order = list(range(len(names)))
                r.shuffle(order)
                for pos,j in enumerate(order):
                    if rare[j]:
                        for u,w in enumerate(W):
                            score[u]+=w[pos]
        for j,k in enumerate(KEYS):
            hits[j]+=score[j]>=eye[k]['obs']
    return [(v+1)/20000 for v in hits]


def relabel(X,C,idx,r):
    Y = [x[:] for x in X]
    Z = [x[:] for x in X]
    for i,names,rare,W in C:
        shuffled = names[:]
        r.shuffle(shuffled)
        ranks = list(range(len(names)))
        r.shuffle(ranks)
        ranks.sort(key=W[idx].__getitem__,reverse=True)
        low = {v for v,b in zip(names,rare) if b}
        opt = sorted(shuffled,key=lambda v:v not in low)
        mp = {names[a]:v for a,v in zip(ranks,opt)}
        null = dict(zip(names,shuffled))
        for j,v in enumerate(X[i]):
            if v in mp:
                Y[i][j],Z[i][j] = mp[v],null[v]
    assert all(Counter(x)==Counter(y)==Counter(z) and x[:24]==y[:24]==z[:24]
               for x,y,z in zip(X,Y,Z))
    return Y,Z


def main():
    start = time.perf_counter()
    X,G,_ = sc.load()
    C = list(classes(X,G))
    eye = evaluate(C)
    for k,(obs,dist) in zip(KEYS,independent(*replay.inputs()[:2])):
        z = eye[k]
        other = z['distribution']
        assert obs==z['obs'] and set(dist)==set(other)
        assert all(v*sum(other.values())==other[j]*sum(dist.values()) for j,v in dist.items())
    mc = simulate(C,eye)
    for k,p in zip(KEYS,mc):
        assert abs(eye[k]['p']-p)<.02
        print(k,{j:v for j,v in eye[k].items() if j!='distribution'},p,flush=True)
    data = dict(eye=eye,mc=mc)
    for i,f in enumerate(sc.F):
        for mode in ('cond','ceiling'):
            records = []
            for k in range(96):
                r = sc.rng(mode+'-'+f,k)
                if mode=='cond':
                    Y,Z = [y for y,_ in sc.plant(sc.background(X,r),list(map(sc.roles,G[i])),r)]
                else:
                    Y,Z = relabel(X,C,3*i,r)
                pair = []
                for A in (Y,Z):
                    d = evaluate(list(classes(A,G)))
                    if mode=='ceiling':
                        assert all(d[a]['distribution']==eye[a]['distribution'] for a in KEYS)
                        if A is Y:
                            assert d[f+'-tail']['obs']==eye[f+'-tail']['hi']
                    pair.append([d[a]['holm'] for a in KEYS])
                records.append(pair)
            power = sum(a[3*i]<=.05 for a,b in records)
            false = sum(min(b)<=.05 for a,b in records)
            print(f,mode,power,false,flush=True)
            data[mode+'-'+f] = dict(power=power,false=false,q=records)
    data['seconds'] = time.perf_counter()-start
    print(data['seconds'])
    (sc.OUT/'conditional.json').write_text(json.dumps(data)+'\n')

if __name__=='__main__':
    main()
