"""Fixed sparse nonlinear embedding. No access to reserved identities."""
from collections import Counter,defaultdict
from itertools import combinations
from math import comb
from time import perf_counter
from run import LANG,ARMS,rng,observed,dump
from matched import models
from transfer import cohort,corpus,win_test


def vector(obs):
    freq,sites = obs
    groups = defaultdict(list)
    for x,y,z in sites:
        groups[y].append((x,z))
    bins = [[0.]*13 for _ in range(10)]
    for pairs in groups.values():
        n = len(pairs)
        h = bins[min(n-1,8) if n<=12 else 9]
        h[0] += 1
        h[1] += n
        a,b,c = (sum(x==u for x,u in combinations(col,2))
                 for col in (*zip(*pairs),pairs))
        for j,t in enumerate((a,b,c)):
            h[2+j] += t/max(1,comb(n,2))
        left,right = zip(*pairs)
        h[5] += len(set(left))/n
        h[6] += len(set(right))/n
        h[7] += sum(freq[r] for r in left+right)/(2*n)
        f = [83*min(freq[x],freq[z]) for x,z in pairs]
        h[8] += sum(v>448 for v in f)/n
        h[9] += sum(v>896 for v in f)/n
        h[10] += a+b>0
        h[11] += c>0
        h[12] += min(f)>448
    return sum(bins,[])


def verify(obs,vec):
    freq,sites = obs
    t = defaultdict(Counter)
    assert sum(freq)==448
    for x,y,z in sites:
        t[y][x,z] += 1
    out = [0.]*130
    for y,h in sorted(t.items()):
        n = sum(h.values())
        j = next(q*13 for q,m in enumerate([1,2,3,4,5,6,7,8,12,411]) if n<=m)
        l,r = Counter(),Counter()
        high = very = 0
        for (u,v),m in h.items():
            l[u]+=m
            r[v]+=m
            high += m*(freq[u]>=6 and freq[v]>=6)
            very += m*(freq[u]>=11 and freq[v]>=11)
        f = sum(m*freq[x] for x,m in (l+r).items())
        coll = [(sum(v*v for v in g.values())-n)/max(n*n-n,1) for g in [l,r,h]]
        values = [1,n,*coll,len(l)/n,len(r)/n,f/(2*n),high/n,very/n,
                  min(len(l),len(r))<n,len(h)<n,high==n]
        for q,x in enumerate(values):
            out[j+q] += x
    assert max(abs(x-y) for x,y in zip(vec,out))<1e-10


def batch(lang):
    top,srcs = corpus(lang)
    stats,sets = [],[]
    tries = []
    for part,size,src in zip(['train','blind'],[1024,512],srcs):
        items = []
        for i,_,arms,reject in cohort(lang,part,src,top,size,'sparse'):
            items.extend((i,a,rows) for a,rows in zip(ARMS,arms))
        rng(lang+'-sparse-'+part,'order').shuffle(items)
        block = []
        for j,(i,a,rows) in enumerate(items):
            obs = observed(rows)
            x = vector(obs)
            verify(obs,x)
            z = []
            if part=='blind':
                twin = observed(rows,rng(lang+'-sparse-twin',j),tries)
                z = vector(twin)
                verify(twin,z)
                assert z[::13]==x[::13] and z[1::13]==x[1::13]
            block.append((a,i,x,z))
        sets.append(block)
        stats.append(reject)
    return sets,stats,max(tries)


def predict(train,test,cols):
    def take(x):
        return [x[j] for j in cols]
    score,delta,w = models([('S' if a=='D' else 'C',take(x)) for a,i,x,z in train])
    cut = max(sorted((score(take(x))[1] for a,i,x,z in train if a==b),reverse=True)[80]
              for b in 'OA')
    scores = [[score(take(x))[1] for x in pair] for pair in test]
    return cut,scores,[[int(x>cut) for x in pair] for pair in scores]


def experiment(lang):
    (train,te),stats,tries = batch(lang)
    report = dict(stats=stats,tries=tries,ids=[(i,a) for a,i,x,z in te])
    predictions = {}
    for name,bins in [('eligible',range(1,8)),('all',range(10))]:
        for tag,width in [('rich',13),('support',2)]:
            cols = [13*j+k for j in bins for k in range(width)]
            predictions[name+'_'+tag] = predict(train,[(x,z) for a,i,x,z in te],cols)
    report['seal'] = dump('sparse_'+lang+'.json',predictions)
    for name,(cut,scores,calls) in predictions.items():
        joined = {(i,a):s[0] for (a,i,x,z),s in zip(te,scores)}
        counts = [[sum(p[j] for p,(a,i,x,z) in zip(calls,te) if a==b) for b in ARMS]
                  for j in [0,1]]
        wins = [win_test([joined[i,'D']-joined[i,b] for i in range(512)]) for b in 'OA']
        report[name] = dict(cut=cut,counts=counts,wins=wins)
        print(lang,name,counts,wins,flush=True)
    return report


if __name__=='__main__':
    start = perf_counter()
    dump('sparse.json',{lang:experiment(lang) for lang in LANG})
    print(perf_counter()-start)
