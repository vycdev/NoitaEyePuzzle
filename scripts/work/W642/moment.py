"""Exact expectation by cutting at the three marked occurrences."""
from primary import *
import exact as paths   # scripts/work/W606/exact.py
from math import comb
from fractions import Fraction
from functools import lru_cache

Z=(0,0,0,0)

def add(h,i,delta=1):
    if not i: return h
    return h[:i-1]+(h[i-1]+delta,)+h[i:]

def size(h):
    return sum(i*f for i,f in enumerate(h,1))

@lru_cache(None)
def legal(h,ban=0):
    # All words minus those starting with one specified sign of multiplicity ban
    if ban:
        return legal(h)-legal(add(add(h,ban,-1),ban-1),ban-1)
    if not any(h): return 1
    return sum(k*legal(add(add(h,i,-1),i-1),i-1) for i,k in enumerate(h,1) if k)

@lru_cache(None)
def cuts(b,c,d):
    # Split non-singleton ranks between two gaps, aggregate symmetric orbits
    if not b+c+d: return [(0,0,0,0,0,0,0,0,0,1,1)]
    if b: m,small=2,(b-1,c,d)
    elif c: m,small=3,(0,c-1,d)
    else: m,small=4,(0,0,d-1)
    H=Counter()
    for r in cuts(*small):
        for j in range(m+1):
            H[add(r[:4],j)+add(r[4:8],m-j)]+=r[-1]
    result=[]
    for key,v in H.items():
        L,R=key[:4],key[4:]
        diff=sum(R)-sum(L)
        even=int(size(L)-size(R)+diff==0)
        if L<R: continue
        result.append(key+(diff,even,v))
        if L!=R: result.append(R+L+(-diff,even,v))
    return result

@lru_cache(None)
def inside(h):
    a,b,c,d=h
    sums=[0,0]
    for s,t,u,v,w,x,y,z,diff,equal,n in cuts(b,c,d):
        if (a+diff)%2 or abs(diff)>a: continue
        j=(a+diff)//2
        sums[equal]+=n*comb(a,j)*legal((s+j,t,u,v))*legal((w+a-j,x,y,z))
    return tuple(sums)

def histogram(C):
    H=Counter(C.values())
    return tuple(H[i] for i in range(1,5))

def partition(h,limit):
    # Group labeled choices by the histograms left inside and outside.
    A={(Z,Z,0):1}
    for m in (4,3,2,1):
        for _ in range(h[m-1]):
            B=defaultdict(int)
            for (L,R,s),v in A.items():
                for j in range(min(limit-s,m)+1):
                    B[add(L,j),add(R,m-j),s+j]+=v
            A=B
    return A

def evaluate(C,frames,verbose=False):
    denom=paths.weight(C,frames,None,[0]*len(frames))
    assert denom>0
    totals=[]
    for j,(n,L,R) in enumerate(frames):
        specs=Counter()
        for v,k in C.items():
            if k<3: continue
            rest=C.copy()
            del rest[v]
            for alloc in product(range(k+1),repeat=len(frames)):
                if sum(alloc)!=k or alloc[j]<3: continue
                ext=[]
                joins=[]
                for idx,((length,l,r),a) in enumerate(zip(frames,alloc)):
                    if not a:
                        assert l!=r or not rest[l]
                        ext.append([length,1,0])
                    else:
                        assert idx==j
                        ext.append([length-a,a-1,a-3+(l==v)+(r==v)])
                    joins.extend((idx,w) for w in (l,r) if rest[w])
                for prefix in product(*(range(rest[w]+1) for idx,w in joins)):
                    outside=[s[:] for s in ext]
                    c=rest.copy()
                    for (idx,w),t in zip(joins,prefix):
                        outside[idx][0]-=t
                        c[w]-=t
                    if min(c.values())<0 or any(l<q for l,p,q in outside): continue
                    specs[histogram(c),tuple(outside[j]),tuple(tuple(s) for i,s in enumerate(outside) if i!=j)]+=(-1)**sum(prefix)*(alloc[j]-2)
        weights=Counter()
        for h in sorted(set(k[0] for k in specs)):
            configs=[(A,B,v) for (H,A,B),v in specs.items() if h==H and v]
            if not configs: continue
            limit=max(l-q for (l,p,q),B,v in configs)
            H=partition(h,limit)
            for (l,p,q),B,v in configs:
                for (u,r,s),c in H.items():
                    if 2<=s<=l-q:
                        weights[u]+=v*c*paths.integral(r,((l-s,p,q),)+B)
            del H
        if verbose: print('span',j,len(weights),'inventories',len(specs),'prefix types',paths.integral.cache_info(),flush=True)
        assert min(weights.values(),default=0)>=0
        totals.append([sum(v*inside(u)[e] for u,v in weights.items() if v) for e in range(2)])
    return denom,totals

def check():
    from itertools import permutations
    nc=0
    for s,cut in [('aaabbcd',0),('aaaabbcd',0),('aaabbcde',0),('aaabbccde',7),('aaabbbccd',6),('aabbbcccd',0)]:
        words=set(permutations(s))
        for l,r,w,t in [('a','b','a','c'),('c','z','b','z'),('d','a','b','d'),('z','y','x','w')]:
            n=len(s)
            F=[(cut,l,r),(n-cut,w,t)] if cut else [(n,l,r)]
            V=[[0,0] for _ in F]
            D=0
            for seq in words:
                X=[seq[:cut],seq[cut:]] if cut else [seq]
                if not all(prev.legal((l,)+m+(r,)) for m,(_,l,r) in zip(X,F)): continue
                D+=1
                for p,rank,i,j,k,d,e in direct(X,[(p,0,len(m)) for p,m in enumerate(X)])[0]:
                    if d==e: V[p][int(j-i==k-j)]+=1
            if D:
                assert evaluate(Counter(s),F)==(D,V),(s,F,D,V,evaluate(Counter(s),F))
                nc+=1
    return nc

def main():
    start=time.perf_counter()
    x,R=prev.load()
    law=sys.argv[1]
    p=int(sys.argv[2])
    if law=='check':
        print('toy',check())
        return
    ref=json.loads(Path('results/work/W606/exact.json').read_text())[law]['blocks']
    rows=[]
    for panel,I in prev.blocks(R,law):
        if p!=panel: continue
        C=Counter(x[p][i] for i in I)
        intervals=[(a,b) for q,a,b in R if q==p and a in I]
        F=[(b-a,x[p][a-1],next(iter(x[p][b:b+1]),None)) for a,b in intervals]
        if max(C.values())<3: continue
        D,H=evaluate(C,F,True)
        for (a,b),V in zip(intervals,H):
            row=next(r for r in ref if r['panel']==names[p] and r['start']==a)
            assert D==row['den'] and V[1]<=sum(row['by_gap'].values())
            rows.append(dict(start=a,end=b,den=D,distinct_wait=V[0],same_wait=V[1],means=[v/D for v in V]))
            print(law,names[p],a,rows[-1]['means'],time.perf_counter()-start,flush=True)
    (OUT/f'moment{law}{names[p]}.json').write_text(json.dumps(dict(rows=rows,seconds=time.perf_counter()-start),indent=1)+'\n')

if __name__=='__main__': main()
