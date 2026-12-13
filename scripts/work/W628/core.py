from packing import *

def eligible(g):
    allv=sum(1<<v for v in g)
    comp={v:allv^g[v]^(1<<v) for v in g}
    target=len(clique(g))
    # Enumerate only maximum cliques, color bound.
    def gen(m,s,k):
        if not k:
            yield s
            return
        if size(m)<k:return
        a=m
        order=[]
        j=0
        while a:
            j+=1
            r=a
            while r:
                v=(r&-r).bit_length()-1
                order.append((v,j))
                a^=1<<v
                r&=a&~g[v]
        for v,j in reversed(order):
            if j<k:return
            m^=1<<v
            yield from gen(m&g[v],s|1<<v,k-1)
    qs=list(gen(allv,0,target))
    core=allv
    for q in qs:core&=q
    classes={sum(1<<v for v in c) for s in maximal(g) for k in range(1,len(s)+1) for c in itertools.combinations(s,k)}
    return qs,core,sorted(c for c in classes if all(q&c for q in qs))
