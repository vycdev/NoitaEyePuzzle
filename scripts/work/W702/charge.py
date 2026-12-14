"""Simultaneous additive upper bounds for arbitrary group widths. No decoding."""
from collections import Counter
import json
from itertools import combinations
from math import lcm
from random import Random
import sys
import time

import numpy as np
from screen import ALPHA, OUT, REF, decks_checked, eye, holm, inverse, write
from selector import streams
from width import (pairs, forced, infeasible, graph, replay_source)


def profile(a):
    # W672 G allocation sizes from raw uppercase counts, without reading any
    # historical outputs. Compare to running that module's allocation alone.
    text=REF[int(a==30)].read_text().upper()
    f=[text.count(c) for c in ALPHA[a]]
    total=sum(f)
    nums=[v*(83-a) for v in f]
    sizes=[1+x//total for x in nums]
    ranking=sorted(range(a),key=lambda j:(-int(nums[j]%total),j))
    for j in ranking[:83-sum(sizes)]:
        sizes[j]+=1
    assert sum(sizes)==83 and max(sizes)==10
    return Counter(sizes)


def compute(rows,n,h,archive=None):
    all_masks=forced(rows,n)
    ids=[i for i,m in enumerate(all_masks) if m and not infeasible(m,h,n)]
    masks=[all_masks[i] for i in ids]
    adj=graph(masks,n,h)
    # Opposed coordinate with largest length in links. Identify first slot on
    # the clockwise arc, using length in vertices including both endpoints.
    groups=[[] for _ in range(n)]
    for j,i in enumerate(ids):
        a,b=rows[i].tolist()
        u,v=max(zip(a,b),key=lambda q:min((q[1]-q[0])%n,(q[0]-q[1])%n))
        if (v-u)%n>n//2:
            u,v=v,u
        groups[u].append((1+(v-u)%n,j))
    # Preserve the three fixed first-fit orders, restricted to each interval.
    weight=np.zeros((h,n),dtype=np.int32)
    checks=0
    degrees=[b.bit_count() for b in adj]
    for size in range(2,h+1):
        for start in range(n):
            forbidden=(1<<((start-1)%n)) | (1<<((start+size-1)%n))
            vertices=sorted(j for off in range(size)
                            for k,j in groups[(start+off)%n]
                            if off+k<=size and not (forbidden&masks[j]))
            def first_fit(order):
                classes=[]
                for j in order:
                    for part in classes:
                        if (part[0]>>j)&1:
                            part[1].append(j)
                            part[0]&=adj[j]
                            break
                    else:
                        classes.append([adj[j],[j]])
                return [part[1] for part in classes]
            best=min((first_fit(order) for order in
                      (vertices,sorted(vertices,key=degrees.__getitem__),
                       sorted(vertices,key=degrees.__getitem__,reverse=True))),key=len)
            assert sorted(i for c in best for i in c)==vertices
            for c in best:
                for u,v in combinations(c,2):
                    # Independent circular string test on union of forced links.
                    s=format(masks[u]|masks[v],f'0{n}b')
                    assert '1'*h in s+s
                    checks+=1
            weight[size-1,start]=len(best)
            if archive is not None:
                archive[f"{size},{start}"]=[[ids[j] for j in c] for c in best]
    return all_masks.count(0),weight,checks


def bounds(w,a,stock=None):
    h,n=w.shape
    permitted=sorted(stock) if stock else list(range(1,h+1))
    # For each slot, only the maximum weight of covering intervals at
    # each length matters. Use a common integer denominator.
    common=lcm(*permitted)
    lam=np.arange(-500,1,dtype=np.int64)
    prices=np.full((501,n),-10**10,dtype=np.int64)
    for k in permitted:
        hi=np.maximum.reduce([np.roll(w[k-1],s) for s in range(k)])
        prices=np.maximum(prices,(hi[None,:]-lam[:,None])*(common//k))
    value=prices.sum(1)+common*a*lam
    best=int(value.argmin())
    price=int(value[best])//common
    # Check every interval constraint by explicitly summing its slot prices.
    for k in permitted:
        for i in range(n):
            got=common*int(lam[best])+sum(int(prices[best,(i+j)%n]) for j in range(k))
            assert got>=common*int(w[k-1,i])
    if stock:
        by_length=sum(sum(sorted(map(int,w[k-1]),reverse=True)[:num])
                      for k,num in stock.items())
    else:
        dp={0:0}
        for _ in range(a):
            dp={j:max(dp[j-k]+int(w[k-1].max()) for k in permitted if j-k in dp)
                for j in set(b+k for b in dp for k in permitted if b+k<=n)}
        by_length=dp[n]
    return dict(price=price,lam=int(lam[best]),size=by_length,upper=min(price,by_length))


def check(rows,n,fixed,w,sizes,rng,limit,reps):
    scores=[]
    assert sum(sizes)==n
    for _ in range(reps):
        rng.shuffle(sizes)
        first=start=rng.randrange(n)
        lab=np.empty(n,dtype=int)
        cost=0
        for name,k in enumerate(sizes):
            cost+=int(w[k-1,start])
            for i in range(k):
                lab[(start+i)%n]=name
            start=(start+k)%n
        assert first==start
        total=int((lab[rows[:,0]]==lab[rows[:,1]]).all(axis=1).sum())
        assert total<=cost+fixed<=limit+fixed
        scores.append(total)
    return max(scores)


def small():
    n,h=9,4
    rng=Random(702)
    rows=np.array([[[rng.randrange(n) for _ in range(3)] for side in range(2)]
                   for _ in range(500)])
    fixed,w,_=compute(rows,n,h)
    seen=0
    for mask in range(1,1<<n):
        cuts=[i for i in range(n) if (mask>>i)&1]
        sizes=np.diff(cuts+[cuts[0]+n]).tolist()
        if max(sizes)>h:
            continue
        lab=np.searchsorted(cuts,np.arange(n),side='right')%len(cuts)
        actual=int((lab[rows[:,0]]==lab[rows[:,1]]).all(axis=1).sum())
        value=sum(int(w[k-1,j]) for k,j in zip(sizes,cuts))
        for stock in (None,Counter(sizes)):
            result=bounds(w,len(cuts),stock)
            assert actual<=fixed+value<=fixed+result['upper']
        seen+=1
    return seen


def run(tag):
    t=time.perf_counter()
    d,d9=decks_checked()
    inv=inverse([d,d9])[int(tag=='D9')].astype(int)
    original=pairs(eye(d))
    old=json.loads((OUT/f'width_{tag}.json').read_text())['settings']
    rng=Random(702)
    records=[]
    tables={}
    for step in (1,27,30):
        rows=(inv*pow(step,-1,83)%83)[original]
        for h in (8,10,12):
            fixed,w,checks=compute(rows,83,h)
            assert fixed==15
            tables[f'{step}_{h}']=dict(checked=checks,w=w.tolist())
            for a in ((27,30) if step==1 else (step,)):
                for prof in ([False,True] if h==10 and step==1 else [False]):
                    stock=profile(a) if prof else None
                    if stock:
                        sizes=list(stock.elements())
                    else:
                        # Stress cases: pack the maximum number of wide intervals.
                        sizes=[1]*a
                        for j in range(83-a):
                            sizes[j//(h-1)]+=1
                    r=bounds(w,a,stock)
                    high=check(rows,83,fixed,w,sizes,rng,r['upper'],32)
                    prev=old[str(step)][str(h)]['upper']
                    r.update(step=step,h=h,a=a,profile=prof,fixed=fixed,stress=high,
                             previous=prev,final=min(prev,r['upper']+fixed))
                    records.append(r)
                    print(tag,step,h,a,prof,r['price'],r['size'],r['final'],high,flush=True)
    write(f'charge_{tag}.json',dict(seconds=time.perf_counter()-t,settings=records,tables=tables))


def finish():
    t=time.perf_counter()
    info=json.loads((OUT/'inclusive.json').read_text())['book']
    src={a:replay_source(a,seed,info[str(a)]) for a,seed in zip(ALPHA,streams()[1])}
    records=[]
    for tag in ('D','D9'):
        for r in json.loads((OUT/f'charge_{tag}.json').read_text())['settings']:
            le=int((src[r['a']]<=r['final']).sum())
            records.append(dict(b=tag,**r,le=le,p=(1+le)/16385))
    assert len(records)==28
    for r,p in zip(records,holm([r['p'] for r in records])):
        r['holm28']=p
        print(r['b'],r['step'],r['a'],r['h'],r['profile'],r['final'],r['le'],p)
    write('charge_summary.json',dict(tiny=small(),settings=records,profiles={a:profile(a) for a in ALPHA},
                                     seconds=time.perf_counter()-t))


if __name__=='__main__':
    if sys.argv[1]=='tiny':
        print(small())
    elif sys.argv[1]=='finish':
        finish()
    else:
        run(sys.argv[1])
