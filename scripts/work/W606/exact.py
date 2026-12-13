"""Exact first moment on legal paths with colored boundary restrictions.

A rod of length j fixes j-1 equalities. Its factor is (-1)^(j-1) p_j,
where p_j = sum_v x_v**j. At fixed length the number of singleton
rods is implicit. Keys store the counts of length 2,3,4 rods.
"""
from main import *
from math import factorial
from functools import lru_cache
from itertools import product, permutations

@lru_cache(None)
def paths(n,slots,positive,caps):
    # Split an ordered rod string across slots, with positive nonempty.
    out={}
    if n<positive: return out
    for z in range(min(caps[2],n//4)+1):
        for y in range(min(caps[1],(n-4*z)//3)+1):
            for x in range(min(caps[0],(n-4*z-3*y)//2)+1):
                m=n-x-2*y-3*z
                if m<positive: continue
                ways=comb(m-positive+slots-1,slots-1)
                out[x,y,z]=ways*comb(m,z)*comb(m-z,y)*comb(m-z-y,x)*(-1)**(x+z)
    return out

@lru_cache(None)
def multiply(A,B,caps):
    f=Counter()
    for (x,y,z),u in paths(*A,caps).items():
        for (i,j,k),v in paths(*B,caps).items():
            if x+i<=caps[0] and y+j<=caps[1] and z+k<=caps[2]:
                f[x+i,y+j,z+k]+=u*v
    return f

@lru_cache(None)
def fillers(hist):
    # Distribute distinguishable rods among signs. For each sign,
    # enumerate partitions of its count into parts 1..4 and interleave
    # positions of its rods with earlier rods of the same size.
    f={(0,0,0):1}
    n=0
    for k,num in enumerate(hist,1):
        for _ in range(num):
            g=Counter()
            for (x,y,z),w in f.items():
                a=n-2*x-3*y-4*z
                g[x,y,z]+=w*comb(a+k,k)
                if k>=2: g[x+1,y,z]+=w*(x+1)*comb(a+k-2,k-2)
                if k>=3: g[x,y+1,z]+=w*(y+1)*comb(a+k-3,k-3)
                if k==4:
                    g[x,y,z+1]+=w*(z+1)
                    g[x+2,y,z]+=w*comb(x+2,2)
            n+=k
            f=g
    return f

@lru_cache(None)
def integral(hist,specs):
    caps=tuple(sum((i//j)*h for i,h in enumerate(hist,1)) for j in (2,3,4))
    f=fillers(hist)
    assert sum(s[0] for s in specs)==sum(i*h for i,h in enumerate(hist,1))
    if len(specs)==1:
        return sum(f.get(k,0)*v for k,v in paths(*specs[0],caps).items())
    if len(specs)==2:
        return sum(f.get(k,0)*v for k,v in multiply(*specs,caps).items())
    if len(specs)==4:
        A,B,C,D=specs
        if B==C: B,D=D,B
        return sum(u*v*f.get((x+i,y+j,z+k),0)
                   for (x,y,z),u in multiply(A,B,caps).items()
                   for (i,j,k),v in multiply(C,D,caps).items()
                   if x+i<=caps[0] and y+j<=caps[1] and z+k<=caps[2])
    assert len(specs)==3
    # For equal-length pair multiply it first, otherwise use shortest paths.
    A,B,C=specs
    if B==C: A,B,C=B,C,A
    return sum(u*v*f.get((x+i,y+j,z+k),0)
               for (x,y,z),u in multiply(A,B,caps).items()
               for (i,j,k),v in paths(*C,caps).items()
               if x+i<=caps[0] and y+j<=caps[1] and z+k<=caps[2])

def weight(c,frames,target,alloc,mark=-1,d=0):
    # Each marked sign is removed entirely. All remaining path pieces
    # are ordinary nonnegative lengths except internal and banned joins.
    terms=[]
    boundaries=[]
    for i,((n,L,R),k) in enumerate(zip(frames,alloc)):
        if not k:
            assert L!=R or not c[L]
            terms.append([n,1,0])
        else:
            h=2 if i==mark else 0
            terms.append([n-k-h*(d-1),k+1-h,k-1-h+(L==target)+(R==target)])
        for v in (L,R):
            if c[v]: boundaries.append((i,v))
    total=0
    for prefix in product(*(range(c[v]+1) for i,v in boundaries)):
        residual=c.copy()
        specs=[s[:] for s in terms]
        for (i,v),j in zip(boundaries,prefix):
            residual[v]-=j
            specs[i][0]-=j
        if any(k<0 for k in residual.values()) or any(n<q for n,r,q in specs): continue
        if d: specs.extend([[d-1,1,0]]*2)
        hist=Counter(residual.values())
        total+=(-1)**sum(prefix)*integral(tuple(hist[k] for k in range(1,5)),tuple(sorted(map(tuple,specs))))
    return total

def compute(c,frames):
    assert max(c.values())<=4 and len(frames)<=2
    D=weight(c,frames,None,[0]*len(frames))
    assert D>0
    totals=Counter()
    for v,k in c.items():
        if k<3: continue
        rest=c.copy()
        del rest[v]
        for j,(n,L,R) in enumerate(frames):
            for alloc in product(range(k+1),repeat=len(frames)):
                if sum(alloc)!=k or alloc[j]<3: continue
                for d in range(2,(n+1)//2):
                    w=weight(rest,frames,v,alloc,j,d)
                    assert w>=0
                    totals[j,d]+=w*(alloc[j]-2)
    return D,totals

def check():
    checks=0
    for s,cut in [('aaaabbc',0),('aaabbcde',0),('aaabbbcd',0),('aaaabbcd',5),('aaabbccd',5),('aaabbbcd',3)]:
        words=set(permutations(s))
        for edges in [('a','b','a','c'),('c','z','b','z'),('d','a','b','d'),('z','y','x','w')]:
            n=len(s)
            F=[(cut,*edges[:2]),(n-cut,*edges[2:])] if cut else [(n,*edges[:2])]
            truth=Counter()
            den=0
            for w in words:
                X=[w[:cut],w[cut:]] if cut else [w]
                if not all(legal((l,)+m+(r,)) for m,(_,l,r) in zip(X,F)): continue
                den+=1
                for j,v,i,d in expand(X,[(p,0,len(m)) for p,m in enumerate(X)]):
                    truth[j,d]+=1
            if den:
                D,g=compute(Counter(s),F)
                assert D==den and +g==truth,(s,F,den,D,g,truth)
                checks+=1
    return checks

def analyze(x,runs,law):
    from bound import legal_total
    out=[]
    total=Fraction()
    for p,I in blocks(runs,law):
        c=Counter(x[p][i] for i in I)
        if max(c.values())<3: continue
        intervals=[(a,b) for j,a,b in runs if j==p and a in I]
        F=[(b-a,x[p][a-1],next(iter(x[p][b:b+1]),None)) for a,b in intervals]
        D,T=compute(c,F)
        if len(F)==1 and F[0][2] is None: assert D==legal_total(c,F[0][1])
        for j,(a,b) in enumerate(intervals):
            H={d:w for (q,d),w in T.items() if q==j and w}
            mean=Fraction(sum(H.values()),D)
            print(law,names[p],a,float(mean),flush=True)
            out.append(dict(panel=names[p],start=a,end=b,den=D,by_gap=H,mean=str(mean)))
            total+=mean
    return dict(blocks=out,mean=str(total),decimal=float(total))

if __name__=='__main__':
    start=time.perf_counter()
    x,runs=load()
    result=dict(checks=check())
    print(result,flush=True)
    for law in 'SM':
        result[law]=analyze(x,runs,law)
        print(law,result[law]['decimal'],flush=True)
    result['seconds']=time.perf_counter()-start
    (OUT/'exact.json').write_text(json.dumps(result,indent=1)+'\n')
