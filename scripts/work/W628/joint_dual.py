"""Recompute the grouped inequality with independent-set enumeration."""
from joint_bound import *
from packing import maximal

def independent_check(f,part,weights):
    pos=iter(weights)
    fixed=[next(pos) for _ in range(83)]
    for v,z in enumerate(fixed):
        if not (f.m>>v&1):assert z<=0
    e={v:next(pos) for v in bits(f.l)}
    w={v:next(pos) for v in bits(f.r)}
    groups=[]
    for mask in part:
        g,_=graph([f.x[j] for j in bits(mask)])
        index=1 if mask&16 else 2 if mask&32 else 0
        skip=f.m|[0,f.l,f.r][index]
        local={v:next(pos) for v in sorted(g) if not skip>>v&1}
        # Only positive optional weights can improve the maximum.
        vs=sum(1<<v for v,z in local.items() if z>0)
        covers=maximal({v:g[v]&vs for v in bits(vs)})
        groups.append((g,index,local,covers))
    assert next(pos,None) is None
    best=None
    for row in f.rows:
        c,u,v=row
        value=sum(fixed[j] for j in bits(c))+sum(e[j] for j in bits(u))+sum(w[j] for j in bits(v))
        for g,index,local,covers in groups:
            compulsory=c|row[index]
            forbidden=0
            for j in bits(compulsory):forbidden|=g.get(j,0)
            if forbidden&compulsory:break
            value+=sum(local.get(j,0) for j in bits(compulsory))
            value+=max(sum(local[j] for j in support if not (forbidden|compulsory)>>j&1) for support in covers)
        else:
            best=value if best is None else max(best,value)
    margin=sum(weights)-f.k*best
    assert margin>0
    return margin
