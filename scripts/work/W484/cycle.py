"""Conditional alternatives preserving every ordinary cycle."""
from collections import Counter
from itertools import combinations,product
from math import comb,prod,isclose,fsum
from statistics import median
from time import perf_counter
from run import (LANG,ARMS,rng,FREE,MID,observed,features,dump,vowel_set)
from transfer import FULL,INTERIOR,cohort,corpus
from exchange import model,exact,tail,expectation
from replay import tables


def get_runs(rows,k,key,mid,vs):
    par = {x:c.lower() for c,g in key.items() for x in g}
    for panel,(row,idx) in enumerate(zip(rows,mid)):
        ok = set(idx)
        for rank in k:
            letter = par[rank]
            sites = []
            for i in [i for i,x in enumerate(row) if par[x]==letter]+[None]:
                if i in ok and par[row[i-1]]!=letter and par[row[i+1]]!=letter:
                    sites.append(i)
                else:
                    n = sum(row[t]==rank for t in sites)
                    if 0<n<len(sites):
                        yield (panel,sites,rank,[row[t-1] in vs and row[t+1] in vs for t in sites])
                    sites = []


def movement(rows,groups):
    return [(p,sites,rank,[rows[p][i] for i in sites if rows[p][i]!=rank])
            for p,sites,rank,bits in groups]


def apply(rows,moves,choices):
    new = [r[:] for r in rows]
    for (p,sites,rank,values),choice in zip(moves,choices):
        stream = iter(values)
        for i in sites:
            new[p][i] = rank if i in choice else next(stream)
    return new


def check(rows,new,key,k,indices):
    par = {r:c.lower() for c,p in key.items() for r in p}
    for a,b,g in zip(rows,new,indices):
        assert sorted(a)==sorted(b)
        assert [par[x] for x in a]==[par[x] for x in b]
        assert all(a[i]==b[i] for i in range(len(a)) if i not in g)
        assert all(x!=y for x,y in zip([66]+b,b))
        for rank in k:
            def ordered(row):
                return [x for x in row if par[x]==par[rank] and x!=rank]
            assert ordered(a)==ordered(b)


def local(rows,moves,obs,mid,score):
    # Only triples touching a movable site can change. Cache contributions by rank.
    freq,sites = obs
    groups = [[] for _ in range(83)]
    affected = set()
    for p,indices,rank,values in moves:
        for i in indices:
            affected.update((p,t) for t in (i-1,i,i+1) if t in mid[p])
    touched = set()
    for p,g in enumerate(mid):
        for i in g:
            if (p,i) not in affected:
                groups[rows[p][i]].append((rows[p][i-1],rows[p][i+1]))
            else:
                touched.add(rows[p][i])
    counts = Counter(y for x,y,z in sites)
    eligible = {x for x,n in counts.items() if 2<=n<=8}
    touched &= eligible

    def contribution(pairs):
        n = len(pairs)
        l,r = zip(*pairs)
        a=b=c=0
        for (u,v),(x,y) in combinations(pairs,2):
            a += u==x
            b += v==y
            c += u==x and v==y
        return (a,b,c,len(set(l))/n,len(set(r))/n,sum(freq[x] for x in l+r)/(2*n))
    fixed = []
    for lo,hi in [(2,4),(5,8)]:
        pool = {x for x in eligible if lo<=counts[x]<=hi}
        base = [contribution(groups[x]) for x in sorted(pool-touched)]
        fixed.append(([len(pool),sum(counts[x] for x in pool)],base,sorted(pool&touched)))
    cache = {x:{} for x in touched}

    def value(new):
        extra = {x:[] for x in touched}
        for p,i in affected:
            row = new[p]
            x = row[i]
            if x in touched:
                extra[x].append((row[i-1],row[i+1]))
        v = []
        for support,base,targets in fixed:
            v.extend(support)
            dynamic = []
            for x in targets:
                t = tuple(extra[x])
                if t not in cache[x]:
                    pairs = groups[x]+extra[x]
                    assert len(pairs)==counts[x]
                    cache[x][t] = contribution(pairs)
                dynamic.append(cache[x][t])
            v.extend([fsum(col)/support[0] for col in zip(*(base+dynamic))]
                     if support[0] else [0]*6)
        return score(v)
    return value


def packet(rows,k,key,vs,free,mid,score,gen):
    obs = observed(rows,free=free,mid=mid)
    target = score(features(obs))
    groups = list(get_runs(rows,k,key,mid,vs))
    moves = movement(rows,groups)
    size = prod(comb(len(s),len(v)) for p,s,r,v in moves)
    d,h = exact(rows,groups)
    assert sum(d.values())==size
    fixed = sum(y in k and x in vs and z in vs for x,y,z in obs[1])-h
    fast = local(rows,moves,obs,mid,score)
    assert isclose(fast(rows),target,abs_tol=1e-10)
    if size<=999:
        draws = product(*(combinations(s,len(s)-len(v)) for p,s,r,v in moves))
    else:
        draws = ([gen.sample(s,len(s)-len(v)) for p,s,r,v in moves] for _ in range(999))
    hist = Counter()
    seen = set()
    samples = []
    for j,choice in enumerate(draws):
        new = apply(rows,moves,choice)
        z = fast(new)
        if j==0 or size<=64:
            check(rows,new,key,k,mid)
            ts = observed(new,free=free,mid=mid)
            assert isclose(z,score(list(map(float,tables(ts)))),abs_tol=1e-9)
        if size<=999:
            seen.add(tuple(new[p][i] for p,s,r,v in moves for i in s))
            hits = sum(new[p][i]==r and b for p,s,r,bits in groups for i,b in zip(s,bits))
            hist[hits] += 1
        samples.append(z)
    if size<=999:
        assert len(seen)==size and hist==d
        rank = sum(x>=target-1e-10 for x in samples)/size
        samples = gen.choices(samples,k=999)
    else:
        rank = (1+sum(x>=target-1e-10 for x in samples))/1000
    return dict(size=size,v=h+fixed,expect=expectation(d)+fixed,p=tail(d,h),
                margin=target,rank=rank,calls=sum(x>=0 for x in samples))


def experiment(lang):
    top,(train,held) = corpus(lang)
    views = [('masked',FREE,MID),('full',FULL,INTERIOR)]
    tr = {name:[] for name,_,_ in views}
    for i,m,p,_ in cohort(lang,'train',train,top):
        for name,f,g in views:
            tr[name].extend((a,observed(rows,free=f,mid=g)) for a,rows in zip(ARMS,p))
    models = {n:model(z) for n,z in tr.items()}
    result = {n:[] for n in tr}
    for i,m,p,reject in cohort(lang,'blind',held,top,128,'cycle'):
        k,key = m['reserved'],m['keys'][0]
        for name,f,g in views:
            rec = packet(p[0],k,key,vowel_set(key,lang),f,g,models[name],rng(lang+'-cycle-'+name,i))
            result[name].append(rec)
    for n,z in result.items():
        print(lang,n,'sizes',median(t['size'] for t in z),sum(t['size']>=11 for t in z),
              sum(t['size']<=999 for t in z),'calls',sum(t['margin']>=0 for t in z),
              sum(t['calls'] for t in z)/999,'ranks',sum(t['rank']<=6/64 for t in z),
              sum(t['p']<=6/64 for t in z),flush=True)
    return dict(cases=result,draws=reject)


if __name__=='__main__':
    start = perf_counter()
    dump('cycle.json',{l:experiment(l) for l in LANG})
    print(perf_counter()-start)
