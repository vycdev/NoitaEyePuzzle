"""Minimum breaks in the A/B/C shifted template. Necessary conditions only."""
from collections import Counter
from functools import lru_cache
from itertools import combinations,permutations,product
import time

from audit import kernel
from model import L,save,stream,nc_key,encode

WINDOWS=[(65,107),(57,99),(65,99)]
PRESERVE=[(68,101),(72,99),(72,99)]
COLUMNS=[(6,0,7,3),(6,0,8,1),(7,3,8,1)]
MIDDLE=sum(1<<j for j in range(65,100))
TRIM=[sum(1<<j for j in range(a,b+1)) for a,b in PRESERVE]
MAX=4


def minimum(f,g):
    # Alternating paths and cycles of two partial bijections.
    left,right=dict(f),{y:x for x,y in g}
    # Follow x --f--> y --g^-1--> z. Interior vertices are counted once.
    # Start with endpoints lacking an incoming edge, then close cycles.
    incoming={x for x,y in g}
    images=set(left.values())
    cost=0
    for x in set(left)-incoming:
        y=left.pop(x)
        while y in right:
            x=right.pop(y)
            cost+=1
            if x not in left:
                break
            y=left.pop(x)
    for y in set(right)-images:
        x=right.pop(y)
        while x in left:
            y=left.pop(x)
            cost+=1
            if y not in right:
                break
            x=right.pop(y)
    while left:
        x,y=left.popitem()
        z=right.pop(y)
        while z!=x:
            z=right.pop(left.pop(z))
            cost+=1
    assert not right
    return cost


def tiny():
    n=4
    perms=list(permutations(range(n)))
    sub={}
    for f in perms:
        for i in range(1<<n):
            v=tuple((a,f[a]) for a in range(n) if i>>a&1)
            sub.setdefault(v,[]).append(f)
    # Independent distances via direct swaps of full arrangements.
    d={}
    for f in perms:
        d[f,f]=0
        q=[f]
        for g in q:
            for a,b in combinations(range(n),2):
                h=list(g)
                h[a],h[b]=h[b],h[a]
                h=tuple(h)
                if (f,h) not in d:
                    q.append(h)
                    d[f,h]=d[f,g]+1
    for f,g in product(sub,repeat=2):
        assert minimum(f,g)==min(d[x,y] for x in sub[f] for y in sub[g]), (f,g)
    return len(sub)**2


def tester(A,B,a,b):
    @lru_cache(None)
    def block(i,j):
        x,y=A[i:j],B[i:j]
        consistent=kernel(x)==kernel(y)
        f=dict(zip(x,y))
        assert consistent==(len(f)==len(set(y))==len(set(f.values()))
                            and all(f[t]==z for t,z in zip(x,y)))
        forced=j<=b and f.get(A[j])==B[j]
        return consistent,forced,tuple(f.items())
    @lru_cache(maxsize=40000)
    def cost(u,v):
        return minimum(u,v)
    def test(breaks):
        cuts=(a-1,)+breaks+(b+1,)
        blocks=[]
        strong=True
        for num,(i,j) in enumerate(zip(cuts,cuts[1:])):
            if j==i+1:
                continue
            ok,forced,partial=block(i+1,j)
            if not ok:
                return 0
            strong &= not forced
            blocks.append((num,partial))
        if strong:
            for (i,u),(j,v) in combinations(blocks,2):
                if cost(u,v)>2*(j-i):
                    return 1
        return 2 if strong else 1
    return test


def positive():
    count=0
    for lang,a in product(('EN','FI'),[50,75,100]):
        rng=stream('breaks',lang,a)
        n=len(L.TEXT[lang][1])
        for i in range(100):
            x=[rng.randrange(n) for _ in range(51)]
            y=x[:]
            cuts=tuple(sorted(rng.sample(range(51),i%5)))
            for t in cuts:
                y[t]=(x[t]+rng.randrange(1,n))%n
            start=[[rng.randrange(n) for _ in range(w)] for w in [13,20]]
            u,v=encode([start[0]+x,start[1]+y],nc_key(n,rng,a/100))
            assert tester(u[-51:],v[-51:],0,50)(cuts)==2
            count+=1
    return count


def classify(rows,h):
    p,i,q,j=COLUMNS[h]
    a,b=WINDOWS[h]
    x,y=rows[p][i:],rows[q][j:]
    test=tester(x,y,a,b)
    forbidden=[sum(1<<t for t in range(m,n+1))
               for m,n in combinations(range(a,b+1),2) if (x[m]==x[n])!=(y[m]==y[n])]
    out=[set(),set()]
    for size in range(MAX+1):
        for cuts in combinations(range(a,b+1),size):
            mask=sum(1<<j for j in cuts)
            z=test(cuts)
            assert bool(z)==all(mask&edge for edge in forbidden)
            for k in range(z):
                out[k].add(mask)
    return out


def subsets(mask):
    s=mask
    while True:
        yield s
        if not s:
            break
        s=(s-1)&mask


def count(mask):
    return bin(mask).count('1')


def join(legal,limit):
    ab,ac,bc=legal
    # Start with the positions AB differs, then add all possible AC
    # differences outside them. B and C must differ on their XOR.
    groups=Counter()
    for x in ab:
        budget=limit-count(x)
        if budget<0:
            continue
        overlap=list(subsets(x&MIDDLE))
        for d in range(budget+1):
            for extra in combinations([i for i in range(57,100) if not x>>i&1],d):
                tail=sum(1<<t for t in extra)
                for h in overlap:
                    y=h|tail
                    if y not in ac:
                        continue
                    forced=(x^y)&MIDDLE
                    for all3 in subsets(h):
                        if forced|all3 in bc:
                            c=limit-budget+d+count(all3)
                            if c<=limit:
                                groups[c]+=1
    return groups


def sites(legal,limit):
    # Independent route, choose exceptional columns first, then partitions.
    bits=[1<<t for t in range(57,108)]
    options=[]
    for j in range(57,108):
        v=1<<j
        if j<65:
            options.append([(0,v,0,1)])
        elif j>99:
            options.append([(v,0,0,1)])
        else:
            options.append([(v,v,0,1),(v,0,v,1),(0,v,v,1),(v,v,v,2)])
    ab,ac,bc=legal
    totals=Counter()
    for size in range(limit+1):
        for loc in combinations(range(len(bits)),size):
            possible=sum(bits[t] for t in loc)
            # If no allowed mask for a pair is contained, this column set fails.
            if not all(any(v in law for v in subsets(possible)) for law in legal):
                continue
            for pattern in product(*(options[t] for t in loc)):
                x=y=z=c=0
                for a,b,d,w in pattern:
                    x|=a; y|=b; z|=d; c+=w
                if c<=limit and x in ab and y in ac and z in bc:
                    totals[c]+=1
    return totals


if __name__=='__main__':
    start=time.monotonic()
    checks=tiny()
    ok=positive()
    assert checks==43681 and ok==600
    print('oracle checks',checks,ok,flush=True)
    table=[classify(L.EYES,i) for i in range(3)]
    result={}
    for h,mode in enumerate(('kernel','action')):
        for fixed in (False,True):
            legal=[{v for v in masks[h] if not fixed or not v&ban}
                   for masks,ban in zip(table,TRIM)]
            tally=join(legal,MAX)
            replay=sites(legal,min(tally,default=MAX))
            assert replay==Counter({i:n for i,n in tally.items() if i<=min(tally,default=MAX)})
            result[mode+('_keep' if fixed else '')]=dict(
                pair_counts=[Counter(count(v) for v in law) for law in legal],
                joint=tally,minimum_check=replay)
            print(mode,fixed,result[mode+('_keep' if fixed else '')],flush=True)
    save('local',dict(oracle=checks,positive=ok,results=result,seconds=round(time.monotonic()-start,3)))
