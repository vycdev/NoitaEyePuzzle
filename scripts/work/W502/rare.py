"""Exploratory pair packing. A rule can be supported by just two panels."""
from run import *
from itertools import combinations
from functools import lru_cache

def groups(rows):
    out=[]
    for row,free in zip(rows,FREE):
        cls=defaultdict(list)
        for t,n in Counter(row[i] for i in free).items():
            cls[n].append(t)
        out.append(list(cls.values()))
    return out

def freq(rows,r,classes):
    result=[]
    for row,free,cls in zip(rows,FREE,classes):
        q=bytearray(row)
        while True:
            table={}
            for g in cls:
                table.update(zip(g,r.sample(g,len(g))))
            for i in free: q[i]=table[row[i]]
            if no_doubles(q): break
        result.append(bytes(q))
    return result

def interval(pairs):
    by=defaultdict(list)
    for x,y in pairs:
        by[x].append(3<<y)
    @lru_cache(None)
    def dp(i,used):
        while i<=top and i not in by: i+=1
        if i>top: return 0
        best=dp(i+1,used)
        for bits in by[i]:
            if not bits&used: best=max(best,1+dp(i+2,used|bits))
        return best
    top=max(by,default=-1)
    n=dp(0,0)
    dp.cache_clear()
    return n

def solve(pairs):
    if len(pairs)<=1: return len(pairs)
    # Identical panels may offer long chains of redundant off-diagonal
    # options. A diagonal packing attaining the cell bound is already exact.
    if len(pairs)>24:
        from itertools import groupby
        def bound(k):
            loc=sorted({z for p in pairs for z in (p[k],p[k]+1)})
            return sum(len(list(g))//2 for _,g in groupby(enumerate(loc),lambda t:t[1]-t[0]))
        upper=min(bound(0),bound(1))
        diag=sorted(x for x,y in pairs if x==y)
        last=-2
        n=0
        for x in diag:
            if x>last+1:
                last=x
                n+=1
        if n==upper:
            # Independent path DP for the diagonal witness.
            a=b=0
            for i in range(max(diag,default=-1)+1):
                a,b=b,max(b,a+int(i in diag))
            assert b==n
            return n
    nb=[{i for i,(a,b) in enumerate(pairs) if abs(a-x)<=1 or abs(b-y)<=1}
        for x,y in pairs]
    def branch(v):
        if not v: return 0
        i=max(v,key=lambda i:len(nb[i]&v))
        if len(nb[i]&v)==1: return len(v)
        return max(1+branch(v-nb[i]),branch(v-{i}))
    left=set(range(len(nb)))
    total=0
    while left:
        comp={next(iter(left))}
        old=0
        while len(comp)>old:
            old=len(comp)
            comp=set.union(*(nb[i] for i in comp))
        val=branch(comp)
        assert val==interval([pairs[i] for i in comp])
        total+=val
        left-=comp
    return total

def scores(rows,control=False,detail=False):
    bins=defaultdict(list)
    for j,(row,edges) in enumerate(zip(rows,EDGES)):
        for i in edges:
            x,y=row[i],row[i+1]
            key=(x,y) if control or x<y else (y,x)
            bins[key].append((j,i,x))
    cand=defaultdict(list)
    for pool in bins.values():
        for (j,a,x),(k,b,y) in combinations(pool,2):
            if k!=j and (not control or (j<6<=k and a!=b)):
                cand[j,k].append((a,b,x==y))
    if control:
        return sum(solve([(a,b) for a,b,_ in v]) for v in cand.values())
    result=[]
    for rev in (False,True):
        for unequal in (False,True):
            vals={p:solve([(a,b) for a,b,same in v if (rev or same) and (not unequal or a!=b)])
                  for p,v in cand.items()}
            result.extend([sum(vals.values()),sum(n for (j,k),n in vals.items() if j<6<=k)])
    if detail: return result,sorted(cand.items())
    return result

def support(rows,edges):
    occ=defaultdict(list)
    for j,(r,es) in enumerate(zip(rows,edges)):
        for i in es:
            occ[tuple(sorted(r[i:i+2]))].append((j,i))
    return sorted((w,v) for w,v in occ.items() if len(set(j for j,i in v))>=4)

def checks():
    opts=list(product(range(3),repeat=2))
    for mask in range(512):
        v=[p for i,p in enumerate(opts) if mask>>i&1]
        assert solve(v)==interval(v)
    # Identical panels give the maximum count allowed by run lengths.
    words=[bytes(range(83))+bytes(range(n-83)) for n in LENS]
    for j in range(9):
        v=[(a,b) for a in EDGES[j] for b in EDGES[j] if words[j][a:a+2]==words[j][b:b+2]]
        assert solve(v)==sum((b-a)//2 for a,b in RUNS[j])
    return 521

def draws(rows,name,control):
    cls=groups(rows)
    for arm,fn in [('N',shuffle),('R',rename),('F',lambda rows,r:freq(rows,r,cls))]:
        dist=Counter()
        for i in range(999):
            q=fn(rows,rng(name+'-'+arm,i))
            if arm=='F':
                audit(rows,q,'N')
                for r,t,free in zip(rows,q,FREE):
                    assert len({(r[i],t[i]) for i in free})==len({r[i] for i in free})
            v=scores(q,control)
            dist[v if control else tuple(v)]+=1
        yield arm,dist

def assess(rows,name):
    v=scores(rows,True)
    p=[]
    for arm,dist in draws(rows,name,True):
        p.append((1+sum(n for w,n in dist.items() if w>=v))/1000)
    return dict(name=name,obs=v,p=p,call=max(p)<=.05/24)

def main():
    start=time.monotonic()
    chart,rows=load()
    info={'tiny':checks()}
    records=[]
    for arm in ['pos','neg']:
        for i in range(24):
            plant,_=plants(rng(arm,i),chart.index(66),arm=='pos')
            records.append(assess(plant,arm+str(i)))
        info[arm]=sum(rec['call'] for rec in records[-24:])
        print(arm,info[arm],time.monotonic()-start,flush=True)
    info['controls']=records
    obs,matches=scores(rows,detail=True)
    assert obs[3]==scores(rows,True)
    info.update(obs=obs,matches=matches,masked=support(rows,EDGES),
                suffix=support(rows,[range(24,n-1) for n in LENS]))
    p=[]
    for arm,dist in draws(rows,'eye',False):
        info[arm]=sorted(dist.items())
        p.extend((1+sum(n for w,n in dist.items() if w[j]>=v))/1000 for j,v in enumerate(obs))
    info.update(p=p,holm=holm(p),seconds=time.monotonic()-start)
    print(obs,p,holm(p),info['masked'],info['suffix'],info['seconds'])
    save('rare.json',info)

if __name__=='__main__': main()
