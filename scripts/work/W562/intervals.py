"""Private cells between consecutive bound signs obey Hall's condition."""
from itertools import product

def windows(r,anchor):
    # anchor contains (column, sign). Each block of unbound cells is private.
    def visit(k,left,j,blocks):
        if k==len(anchor):
            if j<4:
                blocks = blocks+[(left,len(r),4-j)]
            yield blocks
            return
        pos,x = anchor[k]
        n = pos-j-1
        for h in range(left+n,len(r)-(4-pos)):
            if r[h]==x:
                yield from visit(k+1,h+1,pos,blocks+([(left,h,n)] if n else []))
                if n==0:
                    break
    yield from visit(0,0,-1,[])

def full(blocks):
    unions = [(set(),0)]
    for pool,n in blocks:
        new = []
        for before,k in unions:
            u = before|pool
            if len(u)<k+n:
                return False
            new.append((u,k+n))
        unions+=new
    return True

def suffix(v,a,banned):
    for p in (set(v[0])&set(v[1]))-banned:
        u = list(windows(v[0],[(1,p),(4,a[4])]))
        if not u:
            continue
        t = list(windows(v[1],[(2,a[4]),(3,p),(4,a[6])]))
        if not t:
            continue
        common = (set(v[2])&set(v[3]))-banned-{p}
        for s,e in product(common,common):
            if s==e:
                continue
            y = windows(v[2],[(0,s),(1,a[4]),(2,a[2]),(3,a[3]),(4,e)])
            z = windows(v[3],[(0,s),(3,e)])
            for opt in product(u,t,y,z):
                blocks = [(set(r[l:h])-banned-{p,s,e},n) for r,group in zip(v,opt) for l,h,n in group]
                if not full(blocks):
                    continue
                def take(i,seen):
                    if i==len(blocks):
                        return []
                    pool,n = blocks[i]
                    for x in pool-seen:
                        remain = [(q-seen-{x},m) for q,m in blocks[i+1:]]
                        if n>1:
                            remain.append((pool-seen-{x},n-1))
                        if full(remain):
                            if n>1:
                                blocks[i] = pool,n-1
                                rest = take(i,seen|{x})
                                rest[0].add(x)
                                return rest
                            return [{x}]+take(i+1,seen|{x})
                    raise AssertionError
                picks = iter(take(0,set()))
                out = []
                for r,group in zip(v,opt):
                    idx = []
                    for l,h,n in group:
                        selected = next(picks)
                        idx.extend(sorted(r.index(x,l,h) for x in selected))
                    out.append(idx)
                # Reinsert the earliest possible bound signs into the private blocks.
                for i,plan in enumerate([[None,p,None,None,a[4]],[None,None,a[4],p,a[6]],
                                         [s,a[4],a[2],a[3],e],[s,None,None,e,None]]):
                    private = iter(out[i])
                    j = -1
                    out[i] = []
                    for c in plan:
                        j = next(private) if c is None else v[i].index(c,j+1)
                        out[i].append(j)
                return out
