"""Count no-double words with every ordered pair used at most once.

Mark j uses of an ordered pair by coefficient [z^j]exp(-z)(1+z)
in an exponential (labelled-arc) generating function. For a loop use exp(-z).
Euler circuits at a break hub count orders of the marked paths.
Optional series supplies weights for directed edges used 2, 3 or 4 times.
All terms above degree 4 vanish under the multiplicity constraints.
"""
from collections import Counter, defaultdict
from functools import lru_cache
from itertools import product
from math import factorial as fac, perm, prod
from fractions import Fraction


@lru_cache(None)
def options(c):
    return [(a,b,d,2*a+3*b+4*d,fac(a))
            for a in range(c//2+1) for b in range(c//3+1)
            for d in range(c//4+1) if 2*a+3*b+4*d<=c]


@lru_cache(None)
def weights(series):
    # P = 1+z+a*z**2+b*z**3+c*z**4.
    # Return coefficients of 1/P and z*P'/P through degree four.
    a,b,c=series
    return ((1,-1,1-a,2*a-b-1,1-3*a+a*a+2*b-c),
            (0,1,2*a-1,3*b-3*a+1,4*c-4*b-2*a*a+4*a-1))


@lru_cache(None)
def vertex(c,mode,L,R,series):
    inv,log=weights(series)
    # Modes: all, start, both, saturated. In both, close last to first
    # with a special fixed arc R->L, adding a fourth outer product (q=1).
    # In saturated there's no remaining hub. Delete row+column of L.
    ans=Counter()
    closing=mode in ('both','saturated')
    x=int(R and closing)
    y=int(L and closing)
    delete=L and mode=='saturated'
    def choices(special):
        return [0]+([1] if special and mode=='both' else [])+list(range(2,c+1))
    for i,j in product(choices(R),choices(L)):
        if bool(i)!=bool(j) or (delete and i):continue
        rowbit=(1<<i) if i else 0
        colbit=(1<<j) if j else 0
        sign=-log[i] if i else 1
        for a,b,d,o,p in options(c):
            for e,f,g,h,q in options(c):
                out=o+(i if i>1 else 0)
                inc=h+(j if j>1 else 0)
                for l in range(1+min(c-out-x,c-inc-y)):
                    # Diagonal factor (c + zP'/P)/P or 1/P
                    coeff=sign*inv[l]*(1 if i or delete else c-l)
                    coeff*=perm(c,out+l+x)*perm(c,inc+l+y)
                    if mode=='start' and L:
                        coeff*=c-inc-l
                    if not coeff: continue
                    assert coeff%(c*p*q)==0
                    ans[a,e,b,f,d,g,rowbit,colbit,c-out-l]+=coeff//(c*p*q)
    return [(z,v) for z,v in ans.items() if v]


@lru_cache(None)
def nextmask(m,b):
    if b&m: return 0,0
    return m|b,(-1)**bin(m//b).count('1') if b else 1


def step(dp,opts,remaining):
    # Unmatched column/row types of too large a degree cannot be filled.
    lim=(1<<(remaining+1))-1 if remaining else 0
    ns=defaultdict(int)
    for (a,e,b,f,d,g,i,j,m),v in opts:
        for (u,w,t,y,r,s,p,q,n),value in dp.items():
            if (i&p) or (j&q):continue
            if remaining<4 and r+d!=s+g:continue
            if remaining<3 and t+b!=y+f:continue
            if remaining<2 and u+a!=w+e:continue
            if ((p|i)^(q|j))&~lim:continue
            h,c=nextmask(p,i)
            k,z=nextmask(q,j)
            ns[u+a,w+e,t+b,y+f,r+d,s+g,h,k,n+m]+=v*value*c*z
    return {k:v for k,v in ns.items() if v}


def reduce_high(dp,c,remaining,limits,series):
    log=weights(series)[1]
    # Once all higher-power rows/columns are paired they contribute only
    # their scalar exponential weight. Scale by q**limits[q] for integrality.
    keep=(1<<(remaining+1))-1
    result=Counter()
    for (a,e,b,f,d,g,i,j,m),v in dp.items():
        if remaining<4<=c:
            assert d==g
            v*=log[4]**d*fac(d)*4**(limits[4]-d)
            d=g=0
        if remaining<3<=c:
            assert b==f
            v*=log[3]**b*fac(b)*3**(limits[3]-b)
            b=f=0
        result[a,e,b,f,d,g,i&keep,j&keep,m]+=v
    return {k:v for k,v in result.items() if v}


@lru_cache(40)
def high_part(entries,mode,after,series):
    dp={(0,)*9:1}
    limits={q:sum(c>=q for c,_,_ in entries) for q in (3,4)}
    for l,(c,L,R) in enumerate(entries):
        remaining=entries[l+1][0] if l+1<len(entries) else after
        dp=step(dp,vertex(c,mode,L,R,series),remaining)
        if c>remaining:
            dp=reduce_high(dp,c,remaining,limits,series)
    return dp,3**limits[3]*4**limits[4]


@lru_cache(24)
def prefix(entries,mode,after,series):
    if not entries or entries[-1][0]>2:
        return high_part(entries,mode,after,series)
    c,L,R=entries[-1]
    dp,scale=prefix(entries[:-1],mode,c,series)
    return step(dp,vertex(c,mode,L,R,series),after),scale


@lru_cache(None)
def component(profile,mode,left=0,right=0,same=False,series=(0,0,0)):
    # profile is a tuple of multiplicities in descending order.
    entries=[(x,False,False) for x in profile]
    if left:
        entries.remove((left,False,False))
        entries.append((left,True,same))
    if right and not same:
        entries.remove((right,False,False))
        entries.append((right,False,True))
    ones=entries.count((1,False,False))
    if mode=='saturated' and ones:return 0
    entries=sorted((z for z in entries if z!=(1,False,False)),reverse=True)
    dp,scale=prefix(tuple(entries),mode,0,series)
    total=Fraction(0)
    for (a,e,b,f,d,g,i,j,B),v in dp.items():
        B+=ones
        assert (a,b,d,i)==(e,f,g,j)
        if mode=='saturated':
            if B!=1:continue
            factor=1
        else:
            breaks=B-{'all':0,'start':1,'both':2}[mode]
            if breaks<0 or B==0:continue
            factor=fac(breaks)
        assert b==d==0
        total+=Fraction(v*factor*fac(a)*weights(series)[1][2]**a,2**a)
    total/=scale*prod(map(fac,profile))
    assert total.denominator==1 and (mode in ('both','saturated') or total>=0),(profile,mode,left,right,same,total)
    return int(total)


def clean(profile,L,R,same=False,series=(0,0,0)):
    assert profile and max(profile)<=4
    if R>L:L,R=R,L
    ans=component(profile,'all',series=series)
    if L: ans-=component(profile,'start',L,series=series)
    if R:
        ans-=component(profile,'start',R,series=series)
        ans+=component(profile,'both',L,R,same,series=series)
        ans+=component(profile,'saturated',L,R,same,series=series)
    assert ans>=0
    return ans


def audit():
    from fragments663 import literal
    from itertools import combinations_with_replacement
    checks=0
    for n in range(1,5):
        for p in combinations_with_replacement(range(1,5),n):
            if sum(p)>8:continue
            seq=tuple(i for i,c in enumerate(p) for _ in range(c))
            for i,j in product(range(-1,n),repeat=2):
                profile=tuple(reversed(p))
                pred=clean(profile,p[i] if i>=0 else 0,p[j] if j>=0 else 0,i==j and i>=0)
                exact=literal(seq,[(len(seq),i,j)])[0]
                assert pred==exact,(p,i,j,pred,exact)
                checks+=1
    return checks


if __name__=='__main__':
    print(audit(),flush=True)
