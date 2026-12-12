"""Enumerate held transitions exactly and integrate out the training selection."""
from novel import *
from calibration import pop

def routes(w):
    if len(w)<=2: return [(w,1)]
    graph={x:Counter() for x in set(w)}
    for x,y in zip(w,w[1:]): graph[x][y]+=1
    path=[w[0]]
    states={}
    def dfs(x,h,k,l):
        if len(path)==len(w):
            assert x==w[-1]
            key=path[1],path[-2],h,k,l
            if key not in states: states[key]=[tuple(path),0]
            states[key][1]+=1
            return
        edges=graph[x]
        for y in edges:
            if not edges[y]: continue
            edges[y]-=1
            path.append(y)
            if len(path)>2 and ZERO[y][1]:
                a,b,c=ZERO[path[-3]]
                dfs(y,h+a,k+b,l+c)
            else: dfs(y,h,k,l)
            path.pop()
            edges[y]+=1
    dfs(w[0],0,0,0)
    assert sum(v for u,v in states.values())==count(w)
    return list(states.values())

def upper(k,n):
    if k==n: return 1.
    lo,hi=k/n,1.
    for _ in range(60):
        p=(lo+hi)/2
        if p==1: return 1.
        cdf=sum(math.exp(math.lgamma(n+1)-math.lgamma(j+1)-math.lgamma(n-j+1)+j*math.log(p)+(n-j)*math.log1p(-p)) for j in range(k+1))
        if cdf>.0025: lo=p
        else: hi=p
    return hi

def run(i,rr,ref):
    L=[routes(w) for j,a,w in rr[-7:]]
    totals=Counter()
    n=0
    for setting in product(*L):
        vals=score(u for u,v in setting)
        weight=math.prod(v for u,v in setting)
        for d,s in product(range(3),(1,-1)):
            if vals[d]['z']*s>=ref['t']-EPS: totals[d,s]+=weight
        n+=weight
    assert n==math.prod(count(w) for j,a,w in rr[-7:])
    R=rng('novel-audit',i)
    C=Counter()
    for _ in range(9999):
        z=[v['z'] for v in score(pop(w,R) for j,a,w in rr[:-7])]
        d=next(k for k in range(3) if abs(z[k])>=max(map(abs,z))-EPS)
        C[d,1 if z[d]>=-EPS else -1]+=1
    obs=ref['d'],ref['sign']
    q=totals[obs]/n
    bound=upper(9999-C[obs],9999)
    est=sum(v*totals[k] for k,v in C.items())/(9999*n)
    allq=[totals[k]/n for k in product(range(3),(1,-1))]
    return dict(case=i,orders=n,states=list(map(len,L)),conditional=q,estimate=est,
                limits=[q+bound*(fn(allq)-q) for fn in (min,max)],
                rows=[[d,s,C[d,s],totals[d,s]] for d,s in product(range(3),(1,-1))])

if __name__=='__main__':
    start=time.monotonic()
    chart,runs=inputs()
    s=json.load(open(OUT/'novel.json'))
    results=[]
    for i in [6,10,19,23]:
        rr=novel(chart,runs,i)[0]
        if i!=19: rr=euler(rr,rng('novel-blank',i))
        ref=s['rows'][i]['positive' if i==19 else 'blank']
        check(rr,ref)
        results.append(run(i,rr,ref))
        print(results[-1],flush=True)
    (OUT/'conditional.json').write_text(json.dumps(dict(rows=results,seconds=time.monotonic()-start))+'\n')
