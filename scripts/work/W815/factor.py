"""Simultaneous cuts. Enforce one common, optional template exchange."""
from itertools import product,combinations
from functools import lru_cache
from data815 import L, CORE, EDGES
from run import Timer, save
from charts import complete,minimum,distance
from search import positions,extract,direct_pair,cap
from coincident import feasible

# A symbol 0 is unchanged. Other classes are numbered by first appearance.
OPTIONS=[]
for v in product(range(4),repeat=4):
    if 0 not in v:
        continue
    ids={0:0}
    if all(ids.setdefault(x,len(ids))==x for x in v):
        OPTIONS.append(v)


def candidates(rows,left):
    n=len(rows[0])
    @lru_cache(None)
    def good(i,j,diffs):
        return direct_pair(rows[i],rows[j],*((diffs+(-1,-1))[:2]))==2
    outside=[t for t in range(n) if t<left or t>=left+28]

    def go(t,events,used):
        if t==len(outside):
            for i,j in EDGES:
                diffs=tuple(pos for pos,v in events if v[i]!=v[j])
                if not good(i,j,diffs):
                    return
            yield tuple(next((pos for pos,v in events if v[i]),-1) for i in range(4)),tuple(
                next((v[i]-1 for pos,v in events if v[i]),-1) for i in range(4))
            return
        for v in OPTIONS:
            if any(v[i] for i in used):
                continue
            if not any(v):
                yield from go(t+1,events,used)
            else:
                yield from go(t+1,events+[(outside[t],v)],used|{i for i,x in enumerate(v) if x})
    yield from go(0,[],set())


IDENT=tuple(range(83))
SWAPS=[(),*combinations(IDENT,2)]


def perm(t):
    a=list(IDENT)
    if t:
        x,y=t
        a[x]=y
        a[y]=x
    return tuple(a)


def after(a,b):
    return tuple(a[x] for x in b)


def proposal(a,b,base,strict):
    # Latent map pre^-1 post = alternative * base. Move b's domain by
    # base first, then compare the two partial bijections by one swap.
    moved={base[v]:x for v,x in b.items()}
    cost=minimum(a.items(),moved.items())
    if cost>1:
        return None
    from charts import permutation_pair
    (pre,post),d=permutation_pair(a,moved)
    inv={x:z for z,x in pre.items()}
    diff=tuple(z for z in IDENT if inv[post[z]]!=z)
    assert len(diff)==2*d
    if strict and not diff:
        diff=tuple(sorted(set(IDENT)-moved.keys())[:2])
    return diff


def witness(rows,cuts,types,state,part,strict=False):
    charts,ineq,size=state
    m=[{part[z]:x for z,x in q.items()} for q in charts]
    assert all(len(x)==len(y) for x,y in zip(m,charts)) and all(part[x]!=part[y] for x,y in ineq)
    assignments={}
    for t in sorted(set(cuts)-{-1}):
        roles=[r for r in range(4) if cuts[r]==t]
        assert len({types[r] for r in roles})==len(roles)
        for common in SWAPS[int(strict):]:
            base=perm(common)
            moves={}
            for r in roles:
                move=proposal(m[2*r],m[2*r+1],base,strict)
                if move is None:
                    break
                moves[r]=move
            else:
                assignments[t]=(common,moves)
                break
        else:
            return None,t
    maps=[]
    for r,t in enumerate(cuts):
        a,b=m[2*r:2*r+2]
        common,moves=assignments.get(t,((),{r:()}))
        delta=after(perm(moves[r]),perm(common))
        pre=a.copy()
        for v,x in b.items():
            assert pre.setdefault(delta[v],x)==x
        assert len(set(pre.values()))==len(pre)
        pre.update(zip(sorted(set(IDENT)-pre.keys()),sorted(set(IDENT)-set(pre.values()))))
        first=tuple(pre[v] for v in IDENT)
        second=after(first,delta)
        assert sorted(second)==sorted(first)==list(IDENT)
        maps.append((first,second))
        assert distance(dict(enumerate(delta)))<=2
        # Apply the same two exchanges by editing physical table columns.
        z=list(first)
        for tr in (moves[r],common):
            if tr:
                x,y=tr
                z[x],z[y]=z[y],z[x]
        assert tuple(z)==second
    for j,col in enumerate(zip(*rows)):
        coords=[maps[r][int(0<=cuts[r]<j)].index(x) for r,x in enumerate(col)]
        for i,k in EDGES:
            a=types[i] if j==cuts[i] else -1
            b=types[k] if j==cuts[k] else -1
            assert (coords[i]==coords[k])==(a==b)
    return dict(moves=assignments,part=part),None


def run():
    t=Timer()
    results=[]
    for n in (35,36):
        for where in positions(L.EYES,CORE,n):
            rows=extract(L.EYES,where,n)
            for cuts,types in candidates(rows,CORE[0][1]-where[0][1]):
                assert n==35 and CORE==where
                state=feasible(rows,cuts,types,True)
                part=complete(state)
                assert part==tuple(range(state[2]))
                on,y=witness(rows,cuts,types,state,part,True)
                merged=False
                proof=None
                if on is None:
                    # Restrict to two shared output components after the common
                    # change. Test if their latent names really are forced.
                    ch=state[0]
                    pre0,post0,pre3,post3=ch[0],ch[1],ch[6],ch[7]
                    v=next(z for z in post0 if post0[z]==64)
                    w=next(z for z in post0 if post0[z]==46)
                    assert post3[v]==42 and post3[w]==51
                    assert pre0.keys()==pre3.keys() and w in pre0
                    a=next(z for z in pre0 if pre0[z]==64)
                    b=next(z for z in pre3 if pre3[z]==42)
                    c=next(z for z in pre3 if pre3[z]==51)
                    if v not in pre0:
                        # Try preserving the old name on E3 at this observation.
                        part=tuple(a if z==v else z for z in part)
                        on,y=witness(rows,cuts,types,state,part,True)
                        assert on
                        merged=True
                    else:
                        # All five names lie in the same injective pre chart.
                        assert len({v,w,a,b,c})==5 and 46 not in pre0.values()
                        # On E3 the targets are a and an unseen name. On E5
                        # they are b and c. Force the two disjoint exchanges.
                        proof=dict(sources=[v,w],E3=[a,None],E5=[b,c])
                        # Independent finite test of every possible common move.
                        for base in map(perm,SWAPS):
                            def can(x,y):
                                # A single exchange must correct the two images.
                                req=[]
                                if base[v]!=x: req.append(set([base[v],x]))
                                if base[w]!=y: req.append(set([base[w],y]))
                                return not req or (all(q==req[0] for q in req) and
                                    (base[v]!=x or x not in req[0]) and (base[w]!=y or y not in req[0]))
                            if can(b,c):
                                assert not any(can(a,u) for u in set(IDENT)-pre0.keys())
                assert bool(on)!=bool(proof)
                results.append(dict(cuts=cuts,types=types,merged=merged,always=on,proof=proof))
    assert len(results)==24
    save('factor',dict(records=results,timing=t.end()))


if __name__=='__main__':
    cap()
    run()
