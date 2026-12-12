"""Analytic expectation under permutations of each panel side separately."""
from collections import Counter
from itertools import combinations, permutations,product
from math import comb,fsum,isclose
from statistics import mean,pstdev
from time import perf_counter
from run import LANG,ARMS,FREE,MID,rng,observed,features,dump
from transfer import cohort,corpus,FULL,INTERIOR,win_test
from transferfit import fit
from ceilings import margin


def expectation(freq,blocks,check=False):
    sizes = list(map(len,blocks))
    centers = [Counter(y for x,y,z in block) for block in blocks]
    sides = [[Counter(t[d] for t in block) for block in blocks] for d in [0,2]]
    labels = sorted(set.union(*(set(c) for side in sides for c in side)))
    pairs,avg,avoid = [],[],[]
    for side in sides:
        pairs.append([[sum(x*(side[j][k]-(j==i)) for k,x in h.items())/
                       max(1,sizes[i]*(sizes[j]-(i==j))) for j in range(len(side))]
                      for i,h in enumerate(side)])
        avg.append([sum(x*freq[k] for k,x in h.items())/sizes[i] for i,h in enumerate(side)])
        avoid.append([[[comb(n-h[x],m)/comb(n,m) for x in labels]
                       for m in range(min(n,8)+1)] for h,n in zip(side,sizes)])
    out = []
    for lo,hi in [(2,4),(5,8)]:
        rows = []
        sites = 0
        for y in range(len(freq)):
            counts = [(i,c[y]) for i,c in enumerate(centers) if c[y]]
            n = sum(m for i,m in counts)
            if not lo<=n<=hi:
                continue
            sites += n
            row = [0.]*6
            for i,m in counts:
                for j,q in counts:
                    mult = m*(q-(i==j))/2
                    l,r = pairs[0][i][j],pairs[1][i][j]
                    row[0] += mult*l
                    row[1] += mult*r
                    row[2] += mult*l*r
                row[5] += m*(avg[0][i]+avg[1][i])/(2*n)
            for d in range(2):
                unseen = [1.]*len(labels)
                for i,m in counts:
                    unseen = [a*b for a,b in zip(unseen,avoid[d][i][m])]
                row[3+d] = (len(labels)-fsum(unseen))/n
            if check:
                seq = [i for i,m in counts for _ in range(m)]
                audit = [0.]*6
                for i,j in combinations(seq,2):
                    a,b = pairs[0][j][i],pairs[1][j][i]
                    audit[0]+=a
                    audit[1]+=b
                    audit[2]+=a*b
                for d,h in enumerate(sides):
                    seen = Counter()
                    for i,m in counts:
                        for x,t in h[i].items():
                            p = seen[x]
                            for u in range(m):
                                p += (1-p)*t/(sizes[i]-u)
                            seen[x] = p
                    audit[3+d] = sum(seen.values())/n
                    audit[5] += sum(avg[d][i] for i in seq)/(2*n)
                assert max(abs(x-y) for x,y in zip(row,audit))<1e-10
            rows.append(row)
        out.extend([len(rows),sites])
        out.extend(list(map(mean,zip(*rows))) if rows else [0]*6)
    return out


def checks():
    # 3!^2 x 2!^2 draws per case including duplicate symbols
    worst = 0
    for i in range(30):
        g = rng('tiny',i)
        freq = [g.randrange(1,10) for _ in range(5)]
        blocks = [[tuple(g.randrange(5) for _ in range(3)) for j in range(n)] for n in [3,2]]
        def perm(block):
            l,y,r = zip(*block)
            return [list(zip(x,y,z)) for x,z in product(permutations(l),permutations(r))]
        actual = list(map(mean,zip(*(features((freq,b+c)) for b,c in product(*map(perm,blocks))))))
        pred = expectation(freq,blocks,True)
        worst = max(worst,max(abs(x-y) for x,y in zip(actual,pred)))
    assert worst<1e-12
    return worst


def simulation(freq,blocks,pred,gen):
    draws = []
    for j in range(1999):
        ts = []
        for b in blocks:
            l,y,r = map(list,zip(*b))
            gen.shuffle(l)
            gen.shuffle(r)
            ts.extend(zip(l,y,r))
        draws.append(features((freq,ts)))
    return max(abs(mean(c)-v)*len(c)**.5/pstdev(c) for c,v in zip(zip(*draws),pred) if pstdev(c))


def dataset(lang):
    top,srcs = corpus(lang)
    views = {'masked':[],'full':[]}
    diag = []
    for part,src in zip(['train','blind'],srcs):
        group = {n:[] for n in views}
        for i,m,p,_ in cohort(lang,part,src,top):
            for name,free,mid in [('masked',FREE,MID),('full',FULL,INTERIOR)]:
                for a,rows in zip(ARMS,p):
                    obs = observed(rows,free=free,mid=mid)
                    v = features(obs)
                    blocks = [[tuple(row[j-1:j+2]) for j in indices] for row,indices in zip(rows,mid)]
                    e = expectation(obs[0],blocks,True)
                    if i==0 and a=='D' and part=='train':
                        diag.append(simulation(obs[0],blocks,e,rng(lang+'-moment',name)))
                    r = [x-y if j%8>=2 else x for j,(x,y) in enumerate(zip(v,e))]
                    group[name].append((a,i,[v,e,r,[x for j,x in enumerate(r) if j%8>=2]]))
        for name,g in group.items():
            rng(lang+'-transfer-'+part,'order').shuffle(g)
            views[name].append(g)
    return views,diag


def study(lang,name,data):
    results = {}
    sd = [pstdev(col) or 1 for col in zip(*(v[0] for _,_,v in data[0]))]
    for j,label in enumerate(['observed','expected','combined','residual']):
        tr = [(a,v[j]) for a,i,v in data[0]]
        f = fit(tr,range(len(tr[0][1])))
        other = margin(tr)
        cut = max(sorted((f(v) for a,v in tr if a==b),reverse=True)[20] for b in 'OA')
        scores = [f(v[j]) for _,_,v in data[1]]
        assert all(isclose(s,other(v[j]),abs_tol=1e-9) for s,(_,_,v) in zip(scores,data[1]))
        calls = [[int(s>=0),int(s>cut)] for s in scores]
        seal = dump('moments_'+lang+'_'+name+'_'+label+'.json',calls)
        values = {(i,a):s for (a,i,v),s in zip(data[1],scores)}
        counts = [[sum(c[t] for c,(a,i,v) in zip(calls,data[1]) if a==b) for b in ARMS]
                  for t in range(2)]
        wins = [win_test([values[i,'D']-values[i,b] for i in range(256)]) for b in 'OA']
        effects = []
        if j<3:
            for b in 'OA':
                centers = [list(map(mean,zip(*(v[j] for a,i,v in data[1] if a==t)))) for t in ['D',b]]
                effects.append([(x-y)/s for x,y,s in zip(*centers,sd)])
        results[label] = dict(counts=counts,wins=wins,effects=effects,seal=seal,cut=cut)
        print(lang,name,label,counts,wins,flush=True)
    for t in range(2):
        for j in range(16):
            if j%8>=2:
                x,y,z = [results[n]['effects'][t][j] for n in ['observed','expected','combined']]
                assert abs(x-y-z)<1e-10
    return results


if __name__=='__main__':
    start = perf_counter()
    res = dict(max_error=checks())
    for lang in LANG:
        views,diag = dataset(lang)
        res[lang] = dict(diag=diag,**{name:study(lang,name,data) for name,data in views.items()})
    dump('moments.json',res)
    print(res['max_error'],perf_counter()-start)
