"""Existence of clean intervals. No route traceback or key recovery."""
from collections import defaultdict
from itertools import combinations,groupby,permutations,product
from pillar import *


def groups(words,mode):
    weights=[len(w) if mode=='len' else sum(ord(c)-64 for c in w) for w in words]
    order=sorted(range(len(words)),key=weights.__getitem__)
    return [(v,len(words[jj[0]]),len(jj)) for v,g in groupby(order,key=weights.__getitem__)
            for jj in [list(g)]]


def masks(w,words,mode,free,k):
    n,m=len(w),len(words)
    q,r=divmod(n,m)
    heights=[len(range(j,n,m)) for j in range(m)]
    all_starts=(1<<(n-k+1))-1
    # Bit s of safe[i] means no requirement at plaintext cell i.
    safe=[all_starts^(((1<<(i+1))-1)^((1<<max(0,i-k+1))-1))&all_starts
          for i in range(n)]
    dp={0:all_starts}
    t=0
    for v,l,count in groups(words,mode):
        def allowed(j,start):
            h=heights[j]
            bad=[i for i in range(h) if not TABLE[(w[start+i]-l)%83]]
            a=0
            for b in (range(h) if free else [v]):
                bits=all_starts
                for i in bad:
                    bits &= safe[j+m*((b+i)%h)]
                a |= bits
            return a
        for g in range(count):
            nxt=defaultdict(int)
            permit=[[allowed(j,q*t+y) if q*t+y+heights[j]<=n else 0
                     for j in range(m)] for y in range(min(r,t)+1)]
            for state,bits in dp.items():
                taken=state&((1<<m)-1)
                lower=state>>m
                row=permit[bin(taken&((1<<r)-1)).count('1')]
                for j in range(lower,m):
                    if taken>>j&1:
                        continue
                    ok=bits&row[j]
                    if ok:
                        key=taken|(1<<j)
                        if g+1<count:
                            key|=(j+1)<<m
                        nxt[key]|=ok
            t+=1
            dp=nxt
            if not dp:
                return 0
    return dp[(1<<m)-1]


def optimum(w,mode,free):
    lo,hi=0,len(w)+1
    starts=0
    while hi-lo>1:
        k=(hi+lo)//2
        a=masks(w,WORDS,mode,free,k)
        if a:
            lo,starts=k,a
        else:
            hi=k
    return [lo,hex(starts)]


def tiny(w,words,mode,free):
    n,m=len(w),len(words)
    out=[0]*(n+1)
    for perm in set(permutations(words)):
        key=[len(x) if mode=='len' else sum(A.index(c)+1 for c in x) for x in perm]
        order=sorted(range(m),key=key.__getitem__)
        cols=[list(range(j,n,m)) for j in order]
        for rot in product(*(range(len(col)) if free else [key[j]] for j,col in zip(order,cols))):
            marks=[False]*n
            wire=iter(w)
            for j,col,shift in zip(order,cols,rot):
                h=shift%len(col)
                for pos in col[h:]+col[:h]:
                    marks[pos]=bool(TABLE[(next(wire)-len(perm[j]))%83])
            for i in range(n):
                for b in range(i,n):
                    if not marks[b]:
                        break
                    out[b-i+1]|=1<<i
    return out


def controls():
    checks=0
    for i in range(24):
        g=rng('small',i)
        words=['A','BB','BB','D','AB'][:3+i%3]
        n=2*len(words)+i%len(words)
        w=bytes(g.randrange(83) for _ in range(n))
        for mode,free in product(('sum','len'),(False,True)):
            b=tiny(w,words,mode,free)
            for k in range(1,n+1):
                assert masks(w,words,mode,free,k)==b[k]
                checks+=1
    for mode,free in product(('sum','len'),(False,True)):
        for n in SIZES:
            p=bytes(i%29 for i in range(n))
            assert masks(encode(p,(mode,-1,7)),WORDS,mode,free,n)==1
            assert masks(bytes([55])*n,WORDS,mode,free,1)==0
    return checks


if __name__=='__main__':
    start=time.monotonic()
    checks=controls()
    print(checks,time.monotonic()-start)
    rows=[]
    for i,w in enumerate(load()[2]):
        row=[optimum(w,mode,free) for mode,free in product(('len','sum'),(False,True))]
        rows.append(row)
        print(i,row,time.monotonic()-start)
    (OUT/'bounds.json').write_text(json.dumps(dict(rows=rows,checks=checks,seconds=time.monotonic()-start))+'\n')
