"""Minimum erasures to make two partitions compatible."""
import json
from itertools import combinations
from collections import Counter, defaultdict, deque
import time
from log import OUT, data, cases, tags, coords, read, places, pattern, rng


def hungarian(x,y):
    # Rectangular assignment padded with zero-weight cells.
    a,b=sorted(set(x)),sorted(set(y))
    if len(a)>len(b):
        return hungarian(y,x)
    n,m=len(a),len(b)
    freq=Counter(zip(x,y))
    cost=[[0]*(m+1)]+[[0]+[-freq[i,j] for j in b] for i in a]
    u,v,p=[0]*(n+1),[0]*(m+1),[0]*(m+1)
    for i in range(1,n+1):
        p[0]=i
        via=[0]*(m+1)
        dist=[10**6]*(m+1)
        seen=set()
        j=0
        while p[j]:
            seen.add(j)
            h=p[j]
            best=10**6
            for k in range(1,m+1):
                if k in seen:
                    continue
                z=cost[h][k]-u[h]-v[k]
                if z<dist[k]:
                    dist[k],via[k]=z,j
                if dist[k]<best:
                    best,where=dist[k],k
            for k in range(m+1):
                if k in seen:
                    u[p[k]]+=best
                    v[k]-=best
                else:
                    dist[k]-=best
            j=where
        while j:
            p[j],j=p[via[j]],via[j]
    assert all(u[i]+v[j]<=cost[i][j] for i in range(1,n+1) for j in range(1,m+1))
    assert -v[0]==sum(u)+sum(v[1:])==sum(cost[i][j] for j,i in enumerate(p) if j)
    return len(x)-v[0]


def flow(x,y):
    # Only observed intersections. Augment along negative-cost paths.
    g=defaultdict(dict)
    for (i,j),n in Counter(zip(pattern(x),pattern(y))).items():
        g['start'][i]=0
        g[i][~j]=-n
        g[~j]['end']=0
    ans=len(x)
    while True:
        q=deque(['start'])
        d={'start':0}
        prev={}
        while q:
            i=q.popleft()
            for j,c in g[i].items():
                if d.get(j,10000)>d[i]+c:
                    d[j]=d[i]+c
                    prev[j]=i
                    q.append(j)
        if d.get('end',0)>=0:
            return ans
        ans+=d['end']
        j='end'
        while j!='start':
            i=prev[j]
            g[j][i]=-g[i].pop(j)
            j=i


def one(x,y):
    # x equal implies y equal.
    groups=defaultdict(Counter)
    for a,b in zip(x,y):
        groups[a][b]+=1
    val=len(x)-sum(max(c.values()) for c in groups.values())
    cost=0
    for a in set(x):
        z=[b for i,b in zip(x,y) if i==a]
        cost+=min(sum(j!=b for j in z) for b in z)
    assert cost==val
    return val


def audit():
    for k in range(160):
        r=rng('tiny',k)
        x,y=[[r.randrange(5) for _ in range(k%11+1)] for _ in range(2)]
        best=next(i for i in range(len(x)+1) if any(
            pattern([x[j] for j in s])==pattern([y[j] for j in s])
            for s in combinations(range(len(x)),len(x)-i)))
        assert best==flow(x,y)==hungarian(x,y)
        assert max(one(x,y),one(y,x))<=best


def main():
    start=time.monotonic()
    audit()
    d=data()
    out=[]
    for name,(a,b) in cases().items():
        t=tags(a+b)
        m,n=map(lambda z:len(''.join(z)),(a,b))
        letters=''.join(a+b)
        for site in places(m,n):
            v=read(d,site,m,n)
            strict=hungarian(t,v)
            assert flow(t,v)==strict
            panel=[(p,x) for (p,_),x in zip(coords(site,m,n),v)]
            row=dict(exact=strict,token_to_rank=one(t,v),rank_to_token=one(v,t),
                     rank_to_letter=one(v,letters),local=one(panel,letters))
            assert strict>=row['rank_to_token']>=row['rank_to_letter']>=row['local']
            assert strict>=row['token_to_rank']
            out.append(dict(text=name,site=site,dist=row))
    for k in sorted(set((r['text'],r['site'][0]) for r in out)):
        subset=[r['dist'] for r in out if (r['text'],r['site'][0])==k]
        print(k,{c:(min(z[c] for z in subset),max(z[c] for z in subset)) for c in row})
    elapsed=time.monotonic()-start
    (OUT/'distance.json').write_text(json.dumps(dict(seconds=elapsed,rows=out),indent=2)+'\n')
    print(elapsed)


if __name__=='__main__':
    main()
