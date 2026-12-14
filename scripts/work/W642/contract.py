"""Remove a marked triple leaving one sign, then expand at any copy of that rank."""
from primary import *
from math import comb, factorial
from functools import lru_cache
from itertools import permutations

def hist(C):
    H=Counter(C.values())
    return tuple(H[i] for i in range(1,5))

@lru_cache(None)
def ways(h,left):
    if not any(h): return 1
    val=0
    for i,k in enumerate(h):
        if k<=int(i+1==left): continue
        r=list(h)
        r[i]-=1
        if i: r[i-1]+=1
        val+=(k-int(i+1==left))*ways(tuple(r),i)
    return val

def compositions(n,m):
    if m==1:
        yield (n,),1
    else:
        for i in range(n+1):
            for tail,w in compositions(n-i,m-1):
                yield (i,)+tail,w*comb(n,i)

@lru_cache(None)
def allocations(n,m):
    # n colors of multiplicity m. Group by numbers entering each part.
    return [(g[1:]+(0,)*(4-m),g[-2::-1]+(0,)*(4-m),w)
            for g,w in compositions(n,m+1)]

@lru_cache(None)
def combined(c,d):
    counts=Counter()
    for a,b,w in allocations(c,3):
        for e,f,z in allocations(d,4):
            counts[tuple(x+y for x,y in zip(a,e)),tuple(x+y for x,y in zip(b,f))]+=w*z
    return [(a,b,w) for (a,b),w in counts.items()]

def outer(C,v,left):
    # v's copies cannot enter either open gap
    freq=C.copy()
    k=freq.pop(v)-2
    q=freq.pop(left,0)
    a,b,c,d=hist(freq)
    out=defaultdict(int)
    # choose use of the distinguished boundary rank in both interiors combined
    for used in range(q+1):
        ban=k if left==v else q-used
        L=[0]*4
        R=[0]*4
        R[k-1]+=1
        if used: L[used-1]+=1
        if q-used: R[q-used-1]+=1
        for A,B,w in combined(c,d):
            s,t,u,z=[i+j for i,j in zip(A,L)]
            S,T,U,Z=[i+j for i,j in zip(B,R)]
            for (f,g,_,_),(j,h,_,_),m in allocations(b,2):
                for i in range(a+1):
                    out[s+f+i,t+g,u,z]+=k*w*m*comb(a,i)*ways((S+j+a-i,T+h,U,Z),ban)
    return out

@lru_cache(None)
def larger(b,c,d):
    # Use only one representative under swapping the two gaps
    D=Counter()
    for A,B,w in combined(c,d):
        for X,Y,z in allocations(b,2):
            l=tuple(i+j for i,j in zip(A,X))
            r=tuple(i+j for i,j in zip(B,Y))
            if l>=r: D[l,r]+=w*z*(1+(l!=r))
    rows=[]
    for (l,r),w in D.items():
        dl,dr=sum(l),sum(r)
        eq=sum(i*(x-y) for i,(x,y) in enumerate(zip(l,r)))==0
        rows.append((l,r,w,dl,dr,int(eq)))
    return rows

def calc(C,left):
    numer=Counter()
    kinds=Counter((k,v==left) for v,k in C.items() if k>=3)
    for (k,flag),cnt in kinds.items():
        v=next(v for v in C if C[v]==k and (v==left)==flag)
        for H,w in outer(C,v,left).items():
            if w: numer[H]+=w*cnt
    counts=Counter()
    for (a,b,c,d),factor in sorted(numer.items(),key=lambda row:row[0][1:]):
        if not b+c+d and not a: continue
        for l,r,w,dl,dr,e in larger(b,c,d):
            n=a+dl+dr
            if n%2: continue
            h=n//2
            i=h-dl
            if not (0<=i<=a): continue
            count=factor*w*comb(a,i)*ways((l[0]+i,)+l[1:],0)*ways((r[0]+a-i,)+r[1:],0)
            if count: counts[h,e]+=count
    return ways(hist(C),C[left]),counts

def check():
    examples=['aaabbccd','aaaabbcd','aaabbbcd','aaabcbcdc','aaaabbbcd','aaaabbccd']
    for s in examples:
        allwords=set(permutations(s))
        for left in 'abcz':
            n=0
            H=Counter()
            for word in allwords:
                if word[0]==left or not prev.legal(word): continue
                n+=1
                for _,v,i,j,k,d,e in direct([word],[(0,0,len(s))])[0]:
                    if d==e: H[d,int(j-i==k-j)]+=1
            assert calc(Counter(s),left)==(n,H),(s,left)
    return 4*len(examples)

def main():
    start=time.perf_counter()
    x,R=prev.load()
    result=dict(toys=check())
    for p,a,b in R:
        if p not in (3,5): continue
        den,H=calc(Counter(x[p][a:b]),x[p][a-1])
        def profile(e):
            return {k:v for (k,j),v in sorted(H.items()) if j==e}
        result[names[p]]=dict(den=den,unequal=profile(0),equal=profile(1))
        print(names[p],[sum(profile(e).values())/den for e in (0,1)],time.perf_counter()-start,flush=True)
    result['seconds']=time.perf_counter()-start
    (OUT/'contract.json').write_text(json.dumps(result,indent=1)+'\n')

if __name__=='__main__': main()
