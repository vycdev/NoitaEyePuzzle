"""Average exact calls over partially supplied and corrupted sign lists."""
from collections import Counter
from fractions import Fraction as Q
from itertools import combinations
from math import comb
from time import perf_counter
from run import LANG,ARMS,MID,vowel_set,dump
from transfer import cohort,corpus


def subsets(weights,check):
    hist = Counter(weights)
    dist = [Counter({0:1})]+[Counter() for _ in range(4)]
    for x,n in hist.items():
        for j in reversed(range(4)):
            for u,count in dist[j].items():
                for m in range(1,min(n,4-j)+1):
                    dist[j+m][u+x*m]+=count*comb(n,m)
    # Independent route using Newton's identities for elementary symmetric polynomials.
    out = [{0:1}]
    for k in range(1,5):
        d = Counter()
        for i in range(1,k+1):
            for a,x in out[k-i].items():
                for b,y in hist.items():
                    d[a+b*i] += (-1)**(i-1)*x*y
        assert all(x>=0 and x%k==0 for x in d.values())
        out.append({a:x//k for a,x in d.items() if x})
        assert out[-1]==dist[k] and sum(dist[k].values())==comb(len(weights),k)
        if check:
            assert dist[k]==Counter(map(sum,combinations(weights,k)))
    return dist


def rate(a,b):
    if not b:
        return None
    return Q(sum(x*y for u,x in a.items() for v,y in b.items() if u+v>0),
             sum(a.values())*sum(b.values()))


def sample(rows,k,vs,check):
    counts,hits = Counter(),Counter()
    for row,g in zip(rows,MID):
        for i in g:
            counts[row[i]]+=1
            if row[i-1] in vs and row[i+1] in vs:
                hits[row[i]]+=1
    def weight(x):
        return 3*hits[x]-2*counts[x]
    actual = subsets([weight(x) for x in k],True)
    options = [x for x in counts if x not in k and 2<=counts[x]<=8]
    high = [x for x in options if hits[x]*sum(counts.values())>counts[x]*sum(hits.values())]
    lists = [subsets([weight(x) for x in g],check) for g in [options,high]]
    result = [[rate(actual[j],{0:1}) for j in range(5)]]
    result.extend([[rate(actual[j],other[4-j]) for j in range(5)] for other in lists])
    both = [r[i-1] in vs and r[i+1] in vs for r,idx in zip(rows,MID) for i in idx if r[i] in k]
    assert all(t[-1]==(sum(both)/max(1,len(both))>2/3) for t in result)
    return result


def experiment(lang):
    top,(_,src) = corpus(lang)
    samples = {a:[] for a in ARMS}
    for i,m,p,reject in cohort(lang,'blind',src,top,512,'list'):
        for a,rows,key in zip(ARMS,p,m['keys']):
            samples[a].append(sample(rows,m['reserved'],vowel_set(key,lang),i<4))
    out = {}
    for j,name in enumerate(['alone','uniform','biased']):
        res = []
        for k in range(5):
            arm = []
            for a,g in samples.items():
                values = [row[j][k] for row in g]
                total = sum(v for v in values if v is not None)
                arm.append([float(total),values.count(None)])
            res.append(arm)
        out[name] = res
        print(lang,name,res,flush=True)
    return dict(result=out,draws=reject)


if __name__=='__main__':
    start = perf_counter()
    dump('partial.json',{l:experiment(l) for l in LANG})
    print(perf_counter()-start)
