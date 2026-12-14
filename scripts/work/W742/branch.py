"""Find the first feasible size and a set of additional free entries.
For a fixed m the compressed prefix graph has integral edge costs.
Shortest potentials give a witness. This also supplies a branching bit.
"""
from assign import pop


def fill(n,req,arcs,own,free,sizes):
    lo=pop(own)
    hi=lo+pop(free)
    points={0,n}
    rows=[]
    for a,b,q in req:
        points.update((a,b))
        diff=pop(((1<<b)-1)&own)-pop(((1<<a)-1)&own)
        rows.append((a,b,q,diff))
    loc=sorted(points)
    pairs=list(zip(loc,loc[1:]))
    seg={(a,b):free&((1<<b)-(1<<a)) for a,b in pairs}
    chain=[(a,b,pop(seg[a,b])) for a,b in pairs]+[(b,a,0) for a,b in reversed(pairs)]
    limits=[(pop(mask&own),pop(mask&free),q) for mask,q in arcs]
    for m in sizes:
        if m<lo or m>hi or not all(c<=q[m]<=c+u for c,u,q in limits):continue
        if m==lo:return 0
        edges=[(0,n,m-lo),(n,0,lo-m)]
        for a,b,q,diff in rows:
            goal=q[m]-diff-m*(a>b)
            edges.extend(((a,b,goal),(b,a,-goal)))
        edges.extend(chain)
        d=[0]*(n+1)
        for _ in loc:
            changed=False
            for u,v,c in edges:
                if d[v]>d[u]+c:
                    d[v]=d[u]+c
                    changed=True
            if not changed:break
        else:continue
        mask=0
        for a,b in pairs:
            slots=seg[a,b]
            for _ in range(d[b]-d[a]):
                mask|=slots&-slots
                slots&=slots-1
        assert pop(mask)==m-lo and all(pop((own|mask)&z)==q[m] for z,q in arcs)
        return mask
    return None


def with_unseen(n,A,req,arcs,own,observed,unseen,opts,lim):
    allbits=(1<<n)-1
    def search(fixed,allowed):
        lim.visit()
        free=allbits^sum(fixed)
        spare=pop(free)-len(unseen)
        if spare<0:return
        best=None
        for x in observed:
            z=fill(n,req[x],arcs[x],fixed[x],free&allowed[x],opts[x])
            if z is None:return
            if not z:continue
            spare-=pop(z)
            if spare<0:return
            key=(-len(req[x]),len(opts[x]),-pop(z),x)
            if best is None or key<best[0]:best=key,x,z
        if best is None:
            result=[-1]*n
            for x in observed:
                for i in range(n):
                    if fixed[x]>>i&1:result[i]=x
            holes=[i for i,v in enumerate(result) if v<0]
            for j,i in enumerate(holes):result[i]=unseen[j%len(unseen)]
            return result
        _,x,z=best
        b=z&-z
        yea=fixed.copy();yea[x]|=b
        r=search(yea,allowed.copy())
        if r is not None:return r
        allowed[x]&=~b
        return search(fixed,allowed)
    return search(own,[allbits]*A)
