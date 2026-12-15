"""Follow-up 2. Unconditional search for compatible template locations."""
from collections import defaultdict, Counter
from concurrent.futures import ProcessPoolExecutor
from itertools import permutations
import time
from base import (L,ROLES,CELLS,START,WIDTH,CUTS,model,practice,alignment,save)
from main import load

PAIRS=((0,1),(0,2),(1,2))
LOCS=[[(p,c) for p,n in enumerate(L.LENS)
       for c in range(50-s,n-w-s+1)] for s,w in zip(START,WIDTH)]


def bounds(i,j):
    return max(START[i],START[j]),min(START[i]+WIDTH[i],START[j]+WIDTH[j])


def segments(i,j,edited):
    lo,hi=bounds(i,j)
    for t in (10,14,45) if edited else ():
        if t in (CUTS[i],CUTS[j]) and lo<=t<hi:
            yield lo,t,True
            lo=t+1
    yield lo,hi,False


SEG={(i,j,k):list(segments(i,j,k)) for i,j in PAIRS for k in (0,1)}


def reject(rows,loc,edited):
    for i,j in PAIRS:
        p,a=loc[i]
        q,b=loc[j]
        for lo,hi,cut in SEG[i,j,edited]:
            left,right={},{}
            for t in range(lo,hi):
                x,y=rows[p][a+t],rows[q][b+t]
                if left.get(x)!=right.get(y):
                    return (p,q,a,b,t,left.get(x),right.get(y),'conflict')
                left[x]=right[y]=t
            if cut:
                u,v=left.get(rows[p][a+hi]),right.get(rows[q][b+hi])
                if u is not None and u==v:
                    return (p,q,a,b,hi,u,v,'repeated at change')
    return None


def candidates(rows):
    # All three agree at indices 15 through 42. A window is specified
    # completely by distances to previous occurrences within the window.
    index=defaultdict(list)
    for p,row in enumerate(rows):
        last={}
        gap=[]
        for i,x in enumerate(row):
            gap.append(i-last.get(x,-200))
            last[x]=i
        for c in range(42,len(row)-42):
            index[bytes(d if d<=j else 0 for j,d in enumerate(gap[c+15:c+43]))].append((p,c))
    for same in index.values():
        if len(same)<3:
            continue
        for loc in permutations(same,3):
            (p,a),(q,b),(r,c)=loc
            if a<50 or c<50 or a+50>=len(rows[p]) or b+50>=len(rows[q]):
                continue
            if p==q or p==r or q==r or a==b or a==c or b==c:
                continue
            yield loc


def shapes(rows):
    solutions=[set(),set()]
    n=0
    for loc in candidates(rows):
        n+=1
        for k in (0,1):
            if reject(rows,loc,k) is None:
                solutions[k].add(loc)
    return solutions,n


def independent(rows,edited):
    # Compare each role-pair separately with first-occurrence codes.
    # No common-middle filter and no predecessor distances.
    edges={}
    for i,j in PAIRS:
        def key(p,c):
            code=[]
            forbidden=0
            for a,b,cut in SEG[i,j,edited]:
                dic={}
                for x in rows[p][c+a:c+b]:
                    code.append(dic.setdefault(x,len(dic)))
                if cut:
                    forbidden=(forbidden<<6)+dic.get(rows[p][c+b],63)
            return bytes(code),forbidden
        def ok(u,v):
            for a,b,cut in reversed(SEG[i,j,edited]):
                if cut:
                    if (u&63)==(v&63)!=63:
                        return False
                    u>>=6
                    v>>=6
            return True
        d=defaultdict(list)
        for loc in LOCS[j]:
            k,v=key(*loc)
            d[k].append((loc,v))
        pair=defaultdict(set)
        for x in LOCS[i]:
            k,u=key(*x)
            for y,v in d[k]:
                if x[0]!=y[0] and x[1]!=y[1] and ok(u,v):
                    pair[x].add(y)
        edges[i,j]=pair
    return {(x,y,z) for x,vs in edges[0,1].items() for y in vs
            for z in edges[0,2][x] & edges[1,2][y]}


def menu():
    # Inclusion/exclusion of three coordinate equalities.
    pools=[defaultdict(set) for _ in range(3)]
    for pool,locs in zip(pools,LOCS):
        for p,c in locs:
            pool[p].add(c)
    n=orders=0
    for p,q,r in permutations(range(9),3):
        a,b,c=pools[0][p],pools[1][q],pools[2][r]
        if not a:
            continue
        orders+=1
        n+=len(a)*len(b)*len(c)-len(a&b)*len(c)-len(b&c)*len(a)-len(a&c)*len(b)+2*len(a&b&c)
    assert orders==448
    return n


def evaluate(cell):
    res={}
    for role in ROLES:
        counts=Counter()
        for i,v in enumerate(load(*cell,role)):
            tx,org,key,count=practice(*cell,role,i)
            ct=model.encode(tx,key)
            sets,n=shapes(ct)
            counts['middle_candidates']+=n
            truth=tuple(org.items())
            if role!='absent':
                assert truth in sets[int(role!='uninterrupted')]
            counts['both']+=int(all(sets))
            for k,z in enumerate(sets):
                if i<20:
                    assert independent(ct,k)==z
                same=[u for u in z if list(alignment(dict(u)))==v['winner']]
                tag=('clean','edited')[k]
                counts[tag+'_any']+=bool(z)
                counts[tag+'_unique']+=len(z)==1
                counts[tag+'_winner']+=bool(same)
                counts[tag+'_winner_unique']+=len(same)==1
                counts[tag+'_placements']+=len(z)
                if role!='absent':
                    counts[tag+'_truth']+=truth in z
                    counts[tag+'_actual_alignment']+=any(alignment(dict(u))==alignment(org) for u in z)
        res[role]=counts
        print(cell,role,dict(counts),flush=True)
    return cell[0]+str(cell[1]),res


if __name__=='__main__':
    t=time.monotonic()
    with ProcessPoolExecutor(max_workers=2) as pool:
        cells=dict(pool.map(evaluate,CELLS))
    sets,n=shapes(L.EYES)
    for k,z in enumerate(sets):
        assert independent(L.EYES,k)==z
    witness=[(loc,reject(L.EYES,loc,0)) for loc in sorted(sets[1])]
    print('eye',menu(),n,len(sets[0]),len(sets[1]),witness[:8])
    save('placement',dict(menu=menu(),candidates=n,clean=sorted(sets[0]),edited=sorted(sets[1]),
                          clean_failures_at_edited=witness,cells=cells,seconds=round(time.monotonic()-t,3)))
