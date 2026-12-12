"""Balanced conditional parent controls. Training sees labels but no pair IDs."""
from math import fsum,sqrt
from statistics import mean,pstdev
from time import perf_counter
from run import (LANG,FREE,MID,rng,observed,features,dump,vowel_set)
from transfer import cohort,corpus,FULL,INTERIOR,win_test
from replay import tables


def twins(rows,k,key,mid,gen):
    parent = {x:c.lower() for c,p in key.items() for x in p}
    s,c = [[r[:] for r in rows] for _ in range(2)]
    for j,(row,indices) in enumerate(zip(rows,mid)):
        for rank in k:
            letter = parent[rank]
            sites = [i for i in indices if parent[row[i]]==letter and
                     parent[row[i-1]]!=letter and parent[row[i+1]]!=letter]
            other = [row[i] for i in sites if row[i]!=rank]
            n = len(sites)-len(other)
            if n==0:
                continue
            gen.shuffle(other)
            for out,hold in [(s,{i for i in sites if row[i]==rank}),(c,set(gen.sample(sites,n)))]:
                it = iter(other)
                for i in sites:
                    out[j][i] = rank if i in hold else next(it)
        for t in (s[j],c[j]):
            assert sorted(t)==sorted(row)
            assert all(x!=y for x,y in zip([66]+t,t))
            assert sorted(t[i] for i in indices)==sorted(row[i] for i in indices)
            assert all(parent[x]==parent[y] for x,y in zip(row,t))
        assert all((x in k)==(y in k) for x,y in zip(row,s[j]))
    return s,c,rows


def solve(a,b):
    # Cholesky solve
    n = len(b)
    l = [[0.]*n for _ in b]
    y = []
    for i in range(n):
        for j in range(i+1):
            d = a[i][j]-fsum(l[i][k]*l[j][k] for k in range(j))
            l[i][j] = sqrt(d) if i==j else d/l[j][j]
        y.append((b[i]-fsum(l[i][j]*y[j] for j in range(i)))/l[i][i])
    x = [0.]*n
    for i in reversed(range(n)):
        x[i] = (y[i]-sum(l[j][i]*x[j] for j in range(i+1,n)))/l[i][i]
    # independent Gauss-Jordan
    h = [row[:]+[v] for row,v in zip(a,b)]
    for i in range(n):
        h[i] = [v/h[i][i] for v in h[i]]
        for j in range(n):
            if j!=i:
                h[j] = [u-h[j][i]*v for u,v in zip(h[j],h[i])]
    assert all(abs(r[-1]-v)<1e-10 for r,v in zip(h,x))
    return x


def models(train):
    mu = [list(map(mean,zip(*[v for a,v in train if a==b]))) for b in 'SC']
    sd = [x or 1 for x in map(pstdev,zip(*(v for a,v in train)))]
    delta = [(m-n)/s for m,n,s in zip(*mu,sd)]
    mid = [(m+n)/2 for m,n in zip(*mu)]
    u = [[(x-m)/s for x,m,s in zip(v,mu[a=='C'],sd)] for a,v in train]
    cols = list(zip(*u))
    cov = [[fsum(x*y for x,y in zip(r,c))/len(u)+.1*(i==j)
            for j,c in enumerate(cols)] for i,r in enumerate(cols)]
    w = solve(cov,delta)
    def score(v):
        z = [(x-m)/s for x,m,s in zip(v,mid,sd)]
        d = fsum(x*y for x,y in zip(z,delta))
        ds = [sum(((x-m)/s)**2 for x,m,s in zip(v,mus,sd)) for mus in mu]
        assert abs(ds[1]-ds[0]-2*d)<1e-9
        return d,fsum(x*y for x,y in zip(z,w))
    return score,delta,w


def dataset(lang):
    top,sources = corpus(lang)
    views = {'masked':[],'full':[]}
    stats = []
    for part,size,src in zip(['train','blind'],[512,1024],sources):
        pack = {name:[] for name in views}
        for i,m,p,reject in cohort(lang,part,src,top,size,'matched'):
            k,key = m['reserved'],m['keys'][0]
            vs = vowel_set(key,lang)
            for name,free,mid in [('masked',FREE,MID),('full',FULL,INTERIOR)]:
                gen = rng(lang+'-matched-'+part+'-'+name,i)
                samples = twins(p[0],k,key,mid,gen)
                for a,rows in zip('SCD',samples):
                    if part=='train' and a=='D':
                        continue
                    obs = observed(rows,free=free,mid=mid)
                    v = features(obs)
                    tables(obs)
                    hits = [x in vs and z in vs for x,y,z in obs[1] if y in k]
                    pack[name].append((a,v,sum(hits)/max(len(hits),1),i))
        stats.append(reject)
        for name,group in pack.items():
            rng(lang+'-matched-'+part+'-'+name,'order').shuffle(group)
            views[name].append(group)
    return views,stats


def classify(train,blind):
    score,delta,w = models([(a,v) for a,v,r,i in train])
    cuts = [sorted(col,reverse=True)[40] for col in
            zip(*(score(v)+(r,) for a,v,r,i in train if a=='C'))]
    scores = [score(v)+(r,) for v,r in blind]
    calls = [''.join(str(int(x>c)) for x,c in zip(s,cuts)) for s in scores]
    return calls,scores,cuts,delta,w


def study(lang,name,view):
    tr,te = view
    calls,scores,cuts,d,w = classify(tr,[(v,r) for a,v,r,i in te])
    seal = dump('matched_'+lang+'_'+name+'.json',[calls,scores])
    out = {(i,a):(c,s) for (a,v,r,i),c,s in zip(te,calls,scores)}
    counts = [[sum(out[i,a][0][j]=='1' for i in range(1024)) for a in 'SCD'] for j in range(3)]
    wins = [[win_test([out[i,a][1][j]-out[i,b][1][j] for i in range(1024)])
             for a,b in ['SC','DS']] for j in range(3)]
    print(lang,name,counts,wins,flush=True)
    return dict(counts=counts,wins=wins,cuts=cuts,delta=d,weights=w,seal=seal,
                ids=[(i,a) for a,v,r,i in te])


if __name__=='__main__':
    start = perf_counter()
    res = {}
    for lang in LANG:
        views,stats = dataset(lang)
        res[lang] = dict(stats=stats,**{n:study(lang,n,v) for n,v in views.items()})
    dump('matched.json',res)
    print(perf_counter()-start)
