"""Minimum fresh readings on any old-token displacement interval."""
from collections import Counter
from common654 import data, cpu, allmoves, solve, save
from audit654 import read
from anchored654 import legs
from filter654 import agree
from math import inf

def minplus(a,b,j,g):
    edges=[]
    for k in range(min(j,g),max(j,g)+1):
        layer=[]
        for t,x in a[k].items():
            for u,y in b[k].items():
                if t==u or min(x,170)!=min(y,170): continue
                layer.append((t,u,int(x>=83)) if j<g else (u,t,int(x>=83)))
        edges.append(layer)
    def compute(edges):
        dist={(s,s):0 for s in range(27)}
        for layer in edges:
            nxt={}
            for (s,x),d in dist.items():
                for u,v,cost in layer:
                    if x==u: nxt[s,v]=min(nxt.get((s,v),inf),d+cost)
            dist=nxt
        return min(d for (s,t),d in dist.items() if s==t)
    d=compute(edges)
    assert d==compute([[(y,x,c) for x,y,c in layer] for layer in edges[::-1]])
    return d

def direct(a,b,j,g):
    lo,hi=sorted((j,g))
    # Enumerate original interval from left to right with the independent
    # shifted read as soon as its token becomes available.
    best=inf
    exact=inf
    def search(w):
        nonlocal best,exact
        k=lo+len(w)
        if k>hi:
            other=w[1:]+w[:1] if j<g else w[-1:]+w[:-1]
            if any(z not in b[i] for i,z in enumerate(other,lo)): return
            x=[a[i][z] for i,z in enumerate(w,lo)]
            y=[b[i][z] for i,z in enumerate(other,lo)]
            if any(u==v for u,v in zip(w,other)): return
            if any(min(u,170)!=min(v,170) for u,v in zip(x,y)): return
            cost=sum(v>=83 for v in x)
            best=min(best,cost)
            if agree(x,y,True): exact=min(exact,cost)
            return
        for t,h in a[k].items():
            if w:
                if t==w[-1]: continue
                if j<g:
                    if t not in b[k-1] or min(a[k-1][w[-1]],170)!=min(b[k-1][t],170): continue
                elif w[-1] not in b[k] or min(h,170)!=min(b[k][w[-1]],170): continue
            search(w+[t])
    search([])
    return best,exact

def analyze(p,i,m,n,options,rev):
    code,A=legs(p,i,m,rev)
    other,B=legs(p,i,n,rev)
    assert code==other
    out=[]
    for j,g,u,v,fixed in options:
        a,b=A(tuple(u)),B(tuple(v))
        d,e=direct(a,b,j,g)
        assert d==minplus(a,b,j,g)
        out.append((d,e if e!=inf else -1))
    return out

def run():
    start=cpu()
    p,r=data()[1]
    moves,_=allmoves(2,r)
    counts=Counter()
    times=Counter()
    rows=[]
    for i,x,y,options,*_ in read('anchored')['rows']:
        if not options: continue
        args=p,i,moves[x-1],moves[y-1],options
        a,t=solve.timed(analyze,*args,False,limit=30)
        b,u=solve.timed(analyze,*args,True,limit=30)
        assert a==b
        times[x,0]+=t
        times[x,1]+=u
        counts.update(a)
        rows.append([i,x,y,a,t,u])
    assert max(times.values())<30
    print(counts,cpu()-start)
    save('fresh.json',dict(cpu=cpu()-start,counts=sorted([d,e,c] for (d,e),c in counts.items()),rows=rows))
if __name__=='__main__': run()
