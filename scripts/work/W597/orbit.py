"""Reversal orbit. One bit per reversible nonpalindromic run."""
from screen import *
from itertools import combinations
from math import prod

def orbit(p):
    flips=[]
    edge=defaultdict(list)
    for j,(v,rs) in enumerate(zip(p,runs)):
        for l,h in rs:
            r=v[l:h][::-1]
            f=None
            if r!=v[l:h] and clean(v[:l]+r+v[h:]):
                f=len(flips)
                flips.append((j,l,h))
            for a,b in zip(v[l:h-1],v[l+1:h]):
                edge[a,b].append((j,f,0))
                if f is not None: edge[b,a].append((j,f,1))
    n=2**len(flips)
    full=(1<<n)-1
    # Bit i of each word corresponds to an entire packet.
    words=[full//((1<<(1<<k))+1)<<(1<<k) for k in range(len(flips))]
    def mask(f,s):
        if f is None: return full
        return words[f] if s else words[f]^full
    und=set()
    adj=defaultdict(set)
    for (a,b),ls in edge.items():
        adj[a,b].update(j for j,_,_ in ls)
        adj[b,a].update(j for j,_,_ in ls)
    for x,y,z in combinations(range(83),3):
        if any(len({i,j,k})==3 for i,j,k in product(adj.get((x,y),()),adj.get((y,z),()),adj.get((z,x),()))):
            und.add((x,y,z))
    traces=[]
    possible=set()
    change=[[] for _ in flips]
    for x,y,z in sorted(und):
        for t in [(x,y,z),(x,z,y)]:
            es=list(zip(t,t[1:]+t[:1]))
            choices=[edge[e] for e in es]
            hit=bad=0
            for a,b,c in product(*choices):
                if len({a[0],b[0],c[0]})==3:
                    hit|=mask(*a[1:])&mask(*b[1:])&mask(*c[1:])
            if not hit: continue
            possible.add((x,y,z))
            for l,r in combinations(choices,2):
                for a,b in product(l,r):
                    if a[0]==b[0]:bad|=mask(*a[1:])&mask(*b[1:])
            for f in {f for w in choices for _,f,_ in w if f!=None}:
                change[f].append(es)
            traces.append((hit,hit&~bad))
    # Add indicators using bit-sliced binary addition.
    def add(values):
        planes=[]
        for value in values:
            i=0
            while value:
                if i==len(planes):planes.append(0)
                c=value&planes[i]
                planes[i]^=value
                value=c
                i+=1
        return [v.to_bytes((n+7)//8,'little') for v in planes]
    planes=[add(v) for v in zip(*traces)]
    def at(i):
        return tuple(sum(((v[i//8]>>(i%8))&1)<<j for j,v in enumerate(ws)) for ws in planes)
    # Independent route, build actual directed contacts. Gray order permits
    # rescoring just triangles touching the flipped run.
    by_run={}
    for j,rs in enumerate(runs):
        for l,h in rs:
            by_run[j,l,h]=set(zip(p[j][l:h-1],p[j][l+1:h]))
    support=defaultdict(set)
    def rebuild(j):
        for w in support.values(): w.discard(j)
        for (k,l,h),s in by_run.items():
            if k==j:
                for e in s:support[e].add(j)
    for j in range(9):rebuild(j)
    def score(sub):
        total=strict=0
        for es in sub:
            a,b,c=(support[e] for e in es)
            if any(i!=j and j!=k and k!=i for i,j,k in product(a,b,c)):
                total+=1
                strict+=a.isdisjoint(b) and a.isdisjoint(c) and b.isdisjoint(c)
        return total,strict
    # Include any cycle missed by truth-table generation in replay.
    todo=[[] for _ in flips]
    for x,y,z in und:
        for t in [(x,y,z),(x,z,y)]:
            es=list(zip(t,t[1:]+t[:1]))
            for f,r in enumerate(flips):
                if any((u,v) in by_run[r] or (v,u) in by_run[r] for u,v in es):
                    todo[f].append(es)
    base=measure(p)
    assert base==at(0)
    a,b=base
    hist=Counter([base])
    for i in range(1,n):
        f=(i&-i).bit_length()-1
        key=flips[f]
        x,y=score(todo[f])
        by_run[key]={(v,u) for u,v in by_run[key]}
        rebuild(key[0])
        u,v=score(todo[f])
        a+=u-x
        b+=v-y
        assert (a,b)==at(i^(i>>1))
        hist[a,b]+=1
    return dict(flips=flips,n=n,und=len(und),never=sorted(und-possible),oriented=len(traces),
                distribution=sorted(hist.items()),observed=base,
                ge=[sum(c for t,c in hist.items() if t[i]>=base[i]) for i in range(2)],
                le=[sum(c for t,c in hist.items() if t[i]<=base[i]) for i in range(2)],
                means=[sum(c*t[i] for t,c in hist.items())/n for i in range(2)])
if __name__=='__main__':
    st=time.perf_counter()
    res=orbit(load())
    res['seconds']=time.perf_counter()-st
    (out/'orbit.json').write_text(json.dumps(res)+'\n')
    print({k:v for k,v in res.items() if k!='distribution'})
