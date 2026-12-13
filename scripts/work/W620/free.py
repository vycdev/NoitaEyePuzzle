"""Sharp bounds for the same length multiset, without either sorting rule."""
from collections import Counter
from itertools import permutations,product
from pillar import *


def clean(x,l):
    return TABLE[(x-l)%83]


def append(prev,c,t):
    # At t cells (columns) already consumed, one new column joins.
    a,b=prev
    if c<a:
        return (c,t)
    return (a,b+int(c>a))


def solve(w,lengths):
    m=len(lengths)
    q,r=divmod(len(w),m)
    keys,counts=zip(*sorted(Counter(lengths).items()))

    @lru_cache(None)
    def segment(start,h,l):
        marks=bytes(clean(x,l) for x in w[start:start+h])
        longest=min(h,max(map(len,(marks*2).split(b'\0'))))
        return longest,sum(marks)

    @lru_cache(None)
    def dp(rem,tall):
        t=m-sum(rem)
        if t==m:
            return ((q+2,0),(q+2,0),0)
        start=q*t+r-tall
        best_rot=best_perm=(-1,0)
        bad=len(w)
        for i,k in enumerate(rem):
            if k:
                nxt=rem[:i]+(k-1,)+rem[i+1:]
                for y in range(int(tall==m-t),int(tall>0)+1):
                    h=q+y
                    a,b=segment(start,h,keys[i])
                    rot,perm,z=dp(nxt,tall-y)
                    best_rot=max(best_rot,append(rot,a,m-t-1))
                    best_perm=max(best_perm,append(perm,b,m-t-1))
                    bad=min(bad,h-b+z)
        return best_rot,best_perm,bad

    a,b,z=dp(counts,r)
    ans=[m*a[0]+a[1],m*b[0]+b[1],z]
    dp.cache_clear()
    return ans


def brute(w,lengths):
    m=len(lengths)
    cols=[list(range(i,len(w),m)) for i in range(m)]
    best=[0,0,len(w)]
    for ord_ in permutations(cols):
        for ls in set(permutations(lengths)):
            src=iter(w)
            marks=[[clean(next(src),l) for _ in col] for l,col in zip(ls,ord_)]
            best[2]=min(best[2],len(w)-sum(map(sum,marks)))
            for typ in (0,1):
                variants=[set(permutations(v)) if typ else
                          [v[j:]+v[:j] for j in range(len(v))] for v in marks]
                for rows in product(*variants):
                    seq=bytearray(len(w))
                    for col,row in zip(ord_,rows):
                        for pos,x in zip(col,row):
                            seq[pos]=x
                    best[typ]=max(best[typ],max(map(len,seq.split(b'\0'))))
    return best


def main():
    before=time.monotonic()
    for i in range(24):
        g=rng('segment',i)
        ls=[5,9,9] if i<18 else [7,10,10,16]
        w=[g.randrange(83) for _ in range(6+i%4)]
        assert solve(w,ls)==brute(w,ls)
    rows=[]
    for w in load()[2]:
        lengths=list(map(len,WORDS))
        result=solve(w,lengths)
        forced=sum(not any(clean(x,l) for l in lengths) for x in w)
        printed=[sum(not TABLE[p] for p in decode(w,(mode,1,0))) for mode in ('len','sum')]
        assert forced<=result[2]<=min(printed)
        rows.append(result+[forced]+printed)
        print(rows[-1],time.monotonic()-before)
    (OUT/'free.json').write_text(json.dumps(dict(rows=rows,seconds=time.monotonic()-before))+'\n')


if __name__=='__main__':
    main()
