"""Count no-double words with a panel multiset and fixed seams by signed tiles."""
from collections import Counter
from functools import lru_cache
from itertools import product, permutations
from math import factorial as fac, prod, perm
from fractions import Fraction


def profile(counts):
    return tuple(sorted(x for x in counts if x))


@lru_cache(None)
def slots(c):
    # Assign ranks to prescribed 2,3,4-cell blocks. Coefficients scaled by
    # product c_i!, and by inverse factorials for each type of block.
    A={(0,0,0):1}
    for n in c:
        assert 1<=n<=4
        B=Counter(A)
        for k,m in A.items():
            for j in range(2,n+1):
                key=list(k)
                key[j-2]+=1
                B[tuple(key)]+=m*perm(n,j)
            if n==4:
                B[k[0]+2,k[1],k[2]]+=12*m
        A=B
    return {k:v*(-1)**(k[0]+k[2])*prod(map(fac,k))*fac(sum(c)-sum(
        j*t for j,t in enumerate(k,2))) for k,v in A.items()}


@lru_cache(None)
def words(c,lens):
    # Consecutive selected equality constraints form a tile. An unmarked
    # join separates consecutive tiles, even if they end up the same color.
    n=sum(c)
    assert sum(lens)<=n
    table=slots(c)
    start={(0,0,0):1}
    for length in lens:
        f=[start]
        for j in range(1,length+1):
            row=Counter(f[-1])
            for t in range(2,min(4,j)+1):
                for key,m in f[j-t].items():
                    b=list(key)
                    b[t-2]+=1
                    b=tuple(b)
                    if b in table: row[b]+=m
            f.append(row)
        start=f[-1]
    result=sum(v*table[k] for k,v in start.items())
    den=prod(map(fac,c))
    assert result>=0 and result%den==0
    return result//den


def denominator(counts,runs):
    # Each marked seam equality extends a forced prefix/suffix until an
    # unmarked adjacency. Coincident full runs have one extra joined case.
    c=Counter(counts)
    ans=0
    def visit(i,lengths,sign):
        nonlocal ans
        if i==len(runs):
            ans+=sign*words(profile(c.values()),profile(lengths))
            return
        n,a,b=runs[i]
        assert n>0 and None not in counts
        for l in range(min(c[a],n)+1):
            c[a]-=l
            for r in range(min(c[b],n-l)+1):
                c[b]-=r
                visit(i+1,lengths+[n-l-r],sign*(-1)**(l+r))
                c[b]+=r
            c[a]+=l
        if a==b and c[a]>=n:
            c[a]-=n
            visit(i+1,lengths,sign*(-1)**(n+1))
            c[a]+=n
    visit(0,[],1)
    return ans


def multispan(counts,runs):
    # Count pairs of equal disjoint transitions. Pinned neighbors and seam
    # inequalities are dropped only for the numerator.
    den=denominator(counts,runs)
    reduced=Counter()
    for a,b in product(counts,repeat=2):
        if a!=b and min(counts[a],counts[b])>=2:
            reduced[profile((counts-Counter({a:2,b:2})).values())]+=1
    shapes=Counter()
    lengths=[n for n,_,_ in runs]
    for k,n in enumerate(lengths):
        for i in range(n-1):
            for j in range(i+2,n-1):
                shapes[profile(lengths[:k]+lengths[k+1:]+[i,j-i-2,n-j-2])]+=1
    num=sum(a*b*words(c,lens) for c,a in reduced.items() for lens,b in shapes.items())
    return num,den


def literal(s,runs):
    h=Counter()
    for t in set(permutations(s)):
        k=0
        events=0
        for n,a,b in runs:
            u=t[k:k+n]
            k+=n
            if u[0]==a or u[-1]==b or any(x==y for x,y in zip(u,u[1:])):
                break
            events+=sum(m>=2 for m in Counter(zip(u,u[1:])).values())
        else:
            assert k==len(t)
            h[events]+=1
    return h


def audit():
    checks=0
    for s in ('001122','0000112','00112233','00011122'):
        for split in range(1,len(s)):
            for a,b in ((None,None),('0','1'),('1','1'),('2','0')):
                r=[(split,a,b),(len(s)-split,b,None)]
                h=literal(s,r)
                num,den=multispan(Counter(s),r)
                assert den==sum(h.values()) and den-h[0]<=num
                checks+=1
    return checks
