"""Finite conditional word-order null at fixed tokens and fixed lengths."""
import json
from collections import Counter
from math import comb
from source import BOOK, OUT, rng, top, verse
from math import sqrt

def summary(lengths):
    last = -100
    i = adj = band = 0
    for v in lengths:
        if v==0:
            adj+=i-last==1
            band+=3<=i-last<=9
            last=i
        i += v or 1
    return adj,band

def prediction(lengths):
    n,m = len(lengths),lengths.count(0)
    # coefficients [x^k y^t] of product (1 + y x^length)
    z = Counter({(0,0):1})
    for length,count in Counter(lengths).items():
        if not 1<=length<=8:
            continue
        a = Counter()
        for (k,t),v in z.items():
            for j in range((8-k)//length+1):
                a[k+j*length,t+j]+=v*comb(count,j)
        z = a
    p = m/n
    b = 0
    for t in range(1,min(8,n-m)+1):
        p *= (n-m-t+1)/(n-t)
        b += p*sum(z[k,t] for k in range(2,9))/comb(n-m,t)
    return (m-1)*m/n,(m-1)*b

def analyze(lang):
    runs = verse(lang)
    special = top(sum(runs[:16],[]))
    test = sum(runs[16:],[])
    lengths = [0 if w in special else len(w) for w in test]
    breaks = set()
    j=0
    for run in runs[16:]:
        breaks.add(j)
        j+=len(run)
    at = [i for i,v in enumerate(lengths) if not v]
    adj = Counter()
    grid = [[0]*4 for _ in range(4)]
    across = [0]*4
    for x,y in zip(at,at[1:]):
        d = 1+sum(lengths[x+1:y])
        col = 0 if d==1 else 1 if d==2 else 2 if d<=9 else 3
        grid[min(y-x-1,3)][col]+=1
        if y==x+1:
            adj[test[x]+' '+test[y]]+=1
        if any(x<t<=y for t in breaks):
            across[col]+=1
    obs = summary(lengths)
    assert obs==(sum(adj.values()),sum(row[2] for row in grid))
    pred = prediction(lengths)
    sims = []
    for i in range(999):
        a = lengths.copy()
        rng(lang+'order',i).shuffle(a)
        sims.append(summary(a))
    stats = []
    for x,mu,draws in zip(obs,pred,zip(*sims)):
        mean = sum(draws)/999
        sd = sqrt(sum((v-mean)**2 for v in draws)/998)
        p = min(1,2*(1+min(sum(v>=x for v in draws),sum(v<=x for v in draws)))/1000)
        stats.append(dict(x=x,pred=mu,mean=mean,sd=sd,p=p,zcheck=(mean-mu)*sqrt(999)/sd))
    return dict(gaps=len(at)-1,grid=grid,cross=across,adjacent=adj.most_common(10),tests=stats)

if __name__=='__main__':
    from itertools import permutations
    for seq in ([0,0,1,1,2,3,8,0],[0,2,3,0,0,8,9,0]):
        obs = list(map(summary,permutations(seq)))
        for v,mu in zip(zip(*obs),prediction(seq)):
            assert abs(sum(v)/len(v)-mu)<1e-12
    res = {lang:analyze(lang) for lang in BOOK}
    prev = 0
    for i,z in enumerate(sorted([t for v in res.values() for t in v['tests']],key=lambda t:t['p'])):
        prev = z['holm']=min(1,max(prev,(4-i)*z['p']))
    (OUT/'order.json').write_text(json.dumps(res,ensure_ascii=False,indent=2)+'\n')
    print(res)
