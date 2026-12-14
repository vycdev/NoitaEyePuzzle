"""Directed interval test with the missing ID known and every reader old."""
from collections import Counter
from itertools import product, permutations
from common654 import data, cpu, allmoves, solve, save, restore
from audit654 import read
from residual654 import reduced, schedules
from join654 import index
from functools import lru_cache

def row_masks(original,j,g,fixed):
    n=len(original)
    old=tuple(t==26 for t in original)
    for a in ([old] if fixed else product([False,True],repeat=n)):
        if any(s and t for s,t in zip(a,a[1:])): continue
        b=tuple(restore(a[:j]+a[j+1:],g,a[j]))
        if fixed and b!=old: continue
        if any(s and t for s,t in zip(b,b[1:])): continue
        if any(a[i] and b[i] for i in range(min(j,g),max(j,g)+1)): continue
        yield a,b

def legs(p,i,m,rev):
    q=reduced(p,i,[])
    tab=schedules(m,rev)
    d=index(q,m,rev)
    (code,values),=d.items()
    (s,free,b),=values
    assert set(s)==set(range(20))|{26}
    @lru_cache(None)
    def readings(mask):
        boards=tab(b,[26 if z else 0 for z in mask])
        return [{t:y[x] for t,x in s.items() if (t==26)==is_space} for y,is_space in zip(boards,mask)]
    return code,readings

def cycles(edges,rev):
    # At internal positions t_i pairs with t_{i+1}, at the final with t_0.
    if not rev:
        paths={(x,y) for x,y in edges[0]}
        for nxt in edges[1:]: paths={(x,z) for x,y in paths for a,z in nxt if a==y}
        return any(x==y for x,y in paths)
    d={i:1<<i for i in range(27)}
    for nxt in edges[::-1]:
        rel=[0]*27
        for a,b in nxt: rel[a]|=d[b]
        d=rel
    return any(d[i]&(1<<i) for i in range(27))

def masks(p,i,m,n,rev):
    code,A=legs(p,i,m,rev)
    same,B=legs(p,i,n,rev)
    assert code==same
    original=p['crib'][i][30:]
    out=[]
    stats=Counter()
    for j,g in permutations(range(6),2):
        l,h=sorted((j,g))
        for a,b in row_masks(original,j,g,False):
            fixed=a==b==tuple(t==26 for t in original)
            stats['fixed' if fixed else 'other']+=1
            L,R=A(a),B(b)
            if any(not any(min(t,170)==min(R[k][u],170) for u,t in L[k].items()) for k in range(6) if k<l or k>h): continue
            edges=[]
            for k in range(l,h+1):
                allow=[(u,v) for u,t in L[k].items() for v,y in R[k].items() if u!=v and min(t,170)==min(y,170)]
                if not allow: break
                edges.append(allow if j<g else [(v,u) for u,v in allow])
            else:
                stats['paths']+=1
                if cycles(edges,rev): out.append((j,g,a,b,fixed))
    return stats,out

def run():
    start=cpu()
    p,r=data()[1]
    moves,_=allmoves(2,r)
    pairs=read('project')['rows']['2']['pairs']
    obj=[]
    times=Counter()
    counts=Counter()
    for i,a,b in pairs:
        for x,y in ((a,b),(b,a)):
            args=p,i,moves[x-1],moves[y-1]
            f,t=solve.timed(masks,*args,False,limit=30)
            h,u=solve.timed(masks,*args,True,limit=30)
            assert f==h
            times[x,0]+=t
            times[x,1]+=u
            counts.update(f[0])
            obj.append((i,x,y,f[1],t,u))
            if len(obj)%30==0: print(len(obj),counts,sum(len(q[3]) for q in obj),cpu()-start,flush=True)
    assert max(times.values())<30
    print(counts,sum(len(q[3]) for q in obj),max(times.values()),cpu()-start)
    save('anchored.json',dict(cpu=cpu()-start,counts=counts,rows=obj))
if __name__=='__main__': run()
