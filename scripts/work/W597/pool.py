from sensitivity import *
from deletions import graph
from itertools import combinations

def extras(q):
    directed=defaultdict(set)
    unordered=defaultdict(list)
    nbr=defaultdict(set)
    for j,(v,rs) in enumerate(zip(q,runs)):
        for l,h in rs:
            for a,b in zip(v[l:h-1],v[l+1:h]):
                directed[a,b].add(j)
                unordered[min(a,b),max(a,b)].append((j,a<b))
                nbr[a].add(b);nbr[b].add(a)
    span=[0]*9
    h=s=0
    for a,b in unordered:
        for c in nbr[a]&nbr[b]:
            if c<=b:continue
            for t in [(a,b,c),(a,c,b)]:
                sizes=[len(set(w)) for w in product(*(directed.get((x,y),()) for x,y in zip(t,t[1:]+t[:1])))]
                if sizes:span[(min(sizes)-1)*3+max(sizes)-1]+=1
            cases=[(x,y,z) for (i,x),(j,y),(k,z) in product(unordered[a,b],unordered[b,c],unordered[a,c]) if len({i,j,k})==3]
            if len(cases)==1:
                h+=1
                x,y,z=cases[0]
                s+=x==y!=z
    return [sum(span),h,s,len(directed)-len(unordered),len(directed),*span]

def constrained(p):
    flips,adj=graph(p)
    n=len(flips)
    root=list(range(n))
    def find(i):
        while root[i]!=i:i=root[i]
        return i
    checks=[]
    for (x,y),v in adj.items():
        if x>=y:continue
        for (_,a,b),(_,c,d) in combinations(v,2):
            root[find(a)]=find(c)
            checks.append((a,b,c,d))
    groups=sorted({find(i) for i in range(n)})
    masks={sum(1<<j for j in range(n) if t[groups.index(find(j))]) for t in product(range(2),repeat=len(groups))}
    brute={i for i in range(1<<n) if all(((i>>a&1)^b)==((i>>c&1)^d) if b==d else ((i>>a&1)^b)!=((i>>c&1)^d) for a,b,c,d in checks)}
    assert masks==brute
    v=[]
    for i in sorted(masks):
        q=[w.copy() for w in p]
        for j,(k,l,h) in enumerate(flips):
            if i>>j&1:q[k][l:h]=q[k][l:h][::-1]
        assert extras(q)[3:5]==extras(p)[3:5]
        v.append(measure(q)[0])
    return dict(checks=len(checks),components=[[i for i in range(n) if find(i)==g] for g in groups],
                n=len(masks),hist=sorted(Counter(v).items()),p=sum(x<=v[0] for x in v)/len(v))

def scores(r):
    t,_,u=r[:3]
    pooled,h,s,rec,typ=r[15:20]
    return [(pooled,()),(t,pooled),(t,u),(4*s-h,()),(t,rec),(t,(rec,typ))]
if __name__=='__main__':
    st=time.perf_counter()
    p=load()
    observed=verify(p,p,0)+extras(p)
    z=dict(eye=observed,orbit=constrained(p))
    print(z,flush=True)
    stats=scores(observed)
    samples=[[] for _ in stats]
    classes=[0]*9
    n=299999
    for a in range(0,n,20000):
        for r in generate(p,15,'pool',min(n-a,20000),128 if not a else 0,extras,a):
            for i,(v,c) in enumerate(scores(r)):
                if c==stats[i][1]:samples[i].append(v)
            for i,x in enumerate(r[20:]):classes[i]+=x
    z['spanMeans']=[v/n for v in classes]
    ps={'orbit':z['orbit']['p']}
    for k,(x,c),s in zip(['P','givenP','givenU','simple','givenRec','givenBoth'],stats,samples):
        z[k]=r=tail(x,s)
        ps[k]=r['p']
        print(k,x,len(s),r['mean'],r['p'])
    z['adjusted']=holm(ps)
    z['seconds']=time.perf_counter()-st
    (out/'pool.json').write_text(json.dumps(z)+'\n')
    print(z['spanMeans'],z['adjusted'],z['seconds'])
