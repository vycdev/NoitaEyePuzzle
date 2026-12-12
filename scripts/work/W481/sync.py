"""Complete column-product randomization with exact minimum-p correction."""
import itertools, json, math, time
from collections import Counter
import screen as sc
import replay
from conditional import convolve

REFS = ('whole','suffix','collapsed')


def reference(X,ref):
    if ref=='whole':
        return sc.refs(X)
    d = sc.refs([x[24:] for x in X])
    if ref=='collapsed':
        for i,c in enumerate(d):
            for j in range(24):
                c.update({x[j] for h,x in enumerate(X) if h!=i})
    return d


def geometry(groups):
    by_clock = {}
    for i,spans in enumerate(groups):
        for a,b in spans:
            by_clock.setdefault(a,[]).append((i,b-a))
    assert sorted(by_clock)==[25,51,77,103]
    return [[[(i,a+s) for i,width in panels] for s in range(min(n for i,n in panels))]
            for a,panels in sorted(by_clock.items())]


def columns(X,geo,ref):
    D = reference(X,ref)
    ranks = []
    for c in D:
        freq = Counter(c[v] for v in sc.K)
        ranks.append([(sum(n for a,n in freq.items() if a<c[v]),freq[c[v]],c[v]+1) for v in sc.K])
    grid = [[ [ranks[i][X[i][j]] for i,j in cells] for cells in col] for col in geo]
    scale = math.lcm(*(n for col in grid for cells in col for _,n,_ in cells))
    for k in range(1,21):
        yield k,[[sum(max(0,min(k-a,n))*scale//n for a,n,d in cells) for cells in col]
                 for col in grid]
    # Other-body denominators are invariant. Smaller product gives higher rarity.
    yield 'log',[[math.prod(d for a,n,d in cells) for cells in col] for col in grid]


def rank_table(cols,log):
    a,b,c,d = cols
    if log:
        left = [x*y for x in a for y in b]
        right = [x*y for x in c for y in d]
        dist = Counter()
        rc = Counter(right)
        for x,m in Counter(left).items():
            for y,n in rc.items():
                dist[x*y]+=m*n
    else:
        left = [x+y for x in a for y in b]
        right = [x+y for x in c for y in d]
        dist = convolve(Counter(left),Counter(right))
    hits = 0
    ranks = {}
    for z in sorted(dist,reverse=not log):
        hits+=dist[z]
        ranks[z] = hits
    return left,right,ranks


def evaluate(X,geo):
    N = math.prod(map(len,geo))
    best = [N]*N
    marginals = {}
    for ref in REFS:
        for k,cols in columns(X,geo,ref):
            log = k=='log'
            left,right,ranks = rank_table(cols,log)
            marginals[ref+'-'+str(k)] = ranks[left[0]*right[0] if log else left[0]+right[0]]
            pos = 0
            cache = {}
            for x in left:
                if x not in cache:
                    cache[x] = [ranks[x*y] for y in right] if log else [ranks[x+y] for y in right]
                for val in cache[x]:
                    if val<best[pos]:
                        best[pos] = val
                    pos+=1
            assert pos==N
    cum = {}
    hits = 0
    freq = Counter(best)
    for z in sorted(set(freq)|set(marginals.values())):
        hits+=freq[z]
        cum[z] = hits
    assert min(marginals.values())==best[0]
    return dict(N=N,raw=marginals,adj={key:cum[z] for key,z in marginals.items()},
                uniform_false=sum(n for z,n in freq.items() if 20*cum[z]<=N))


def verify(res):
    X,G,_ = replay.inputs()
    for ref in REFS:
        dist = {0:1}
        obs = 0
        for clock in (25,51,77,103):
            part = []
            for i,spans in enumerate(G[0]):
                for a,b in spans:
                    if a!=clock:
                        continue
                    others = X[:i]+X[i+1:]
                    pool = sum([y[24:] for y in others],[])
                    for col in zip(*(y[:24] for y in others)):
                        if ref=='whole':
                            pool.extend(col)
                        if ref=='collapsed':
                            pool.extend(set(col))
                    counts = [pool.count(v) for v in sc.K]
                    limit = sorted(counts)[8]
                    from fractions import Fraction
                    tie = Fraction(9-sum(n<limit for n in counts),counts.count(limit))
                    part.append([tie if counts[v]==limit else int(counts[v]<limit) for v in X[i][a:b]])
            sums = list(map(sum,zip(*part)))
            obs+=sums[0]
            dist = convolve(dist,Counter(sums))
        assert res['N']==sum(dist.values())
        assert res['raw'][ref+'-9']==sum(n for z,n in dist.items() if z>=obs)


def main():
    start = time.perf_counter()
    X,G,_ = sc.load()
    geo = geometry(G[0])
    eye = evaluate(X,geo)
    verify(eye)
    N = eye['N']
    print([len(g) for g in geo],N,eye['uniform_false']/N,flush=True)
    for ref in REFS:
        best = min((z,key) for key,z in eye['raw'].items() if key.startswith(ref))[1]
        for key in [best,ref+'-9',ref+'-log']:
            print(key,eye['raw'][key],eye['adj'][key],eye['adj'][key]/N,flush=True)
    masks = [sc.roles(g)[1::-1] for g in G[0]]
    pairs = []
    for i in range(96):
        r = sc.rng('sync',i)
        pair = []
        for Y,sites in sc.plant(sc.background(X,r),masks,r):
            d = evaluate(Y,geo)
            pair.append([d['adj']['whole-9'],min(d['adj'].values())])
        pairs.append(pair)
        if i%12==11:
            print(i+1,time.perf_counter()-start,flush=True)
    power = sum(a[0]*20<=N for a,b in pairs)
    false = sum(b[1]*20<=N for a,b in pairs)
    sec = time.perf_counter()-start
    print(power,false,sec)
    data = dict(eye=eye,pairs=pairs,power=power,false=false,seconds=sec)
    (sc.OUT/'sync.json').write_text(json.dumps(data)+'\n')

if __name__=='__main__':
    main()
