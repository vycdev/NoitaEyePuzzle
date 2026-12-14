"""Specificity calculations. No additional Eye decoding."""
from screen import KEY, SIZE, OUT, MENU, score, decode, encode, load_books
from itertools import permutations
from collections import Counter, defaultdict
from functools import lru_cache
import time, json, math

def cells(j,n,rot,mask):
    indices=list(range(j,n,10))
    if not indices: return []
    for z in rot:
        d=ord(z)%len(indices)
        indices=indices[-d:]+indices[:-d]
    return list(zip(indices,(ord(mask[y%len(mask)])%83 for y in range(len(indices)))))

def counts():
    old,new,_=zip(*KEY)
    # Pairing operator in reverse uses new to rotate, old for the mask.
    mat=[]
    for j in range(10):
        row=[]
        for k in range(10):
            mask=0;changes=0
            for i,n in enumerate(SIZE):
                a,b=old[j],new[j]
                assert cells(j,n,a,b)==cells(j,n,a,a)==cells(j,n,a,new[k])
                assert cells(j,n,b,a)==cells(j,n,b,b)
                c=cells(j,n,new[k],a)
                mismatch=sum(l!=r for l,r in zip(c,cells(j,n,b,a)))
                h=len(c)
                assert mismatch==h*bool((sum(new[k].encode())-sum(b.encode()))%h)
                mask|=int(mismatch>0)<<i
                changes+=mismatch
            row.append((mask,changes))
        mat.append(row)
    hist=Counter()
    for perm in permutations(range(10)):
        mask=cost=0
        for row,k in zip(mat,perm):
            a,b=row[k];mask|=a;cost+=b
        hist[mask,cost]+=1
    # Second count using the assignment recurrence and closed sum differences.
    dp={0:Counter({(0,0):1})}
    for j in range(10):
        step=defaultdict(Counter)
        for used,states in dp.items():
            for k in range(10):
                if used>>k&1: continue
                delta=(k if k<9 else 335)-(j if j<9 else 335)
                m=w=0
                for i,n in enumerate(SIZE):
                    q,r=divmod(n,10)
                    if delta%(q+(j<r)): m|=1<<i;w+=q+(j<r)
                to=step[used|1<<k]
                for (u,v),num in states.items(): to[u|m,v+w]+=num
        dp=step
    assert dp[1023]==hist and sum(hist.values())==math.factorial(10)
    dist=Counter()
    for (m,w),num in hist.items(): dist[9-bin(m).count('1')]+=num
    return dict(panels=[sum(num for (m,w),num in hist.items() if not (m>>j&1)) for j in range(9)],
                unchanged=dict(dist),min_changed=min(w for m,w in hist if m),max_changed=max(w for m,w in hist))

def thresholds():
    old,new,_=zip(*KEY)
    ambiguous=[]
    for n in range(401):
        allowed=[]
        for j in range(10):
            h=len(range(j,n,10))
            possible=[k for k in range(10) if new[j][:h]==new[k][:h]]
            assert possible==[k for k in range(10) if cells(j,n,old[j],new[j])==cells(j,n,old[j],new[k])]
            allowed.append(possible)
        @lru_cache(None)
        def rec(j,mask):
            if j==10: return 1
            return sum(rec(j+1,mask|1<<k) for k in allowed[j] if not mask>>k&1)
        nmatch=rec(0,0)
        # Sorted from tallest to shortest, any used name belongs to the
        # remaining admissible block of j iff it matches that prefix.
        assert nmatch==math.prod(len([k for k in cand if k>=j]) for j,cand in enumerate(allowed))
        rename=any(cells(j,n,old[j],new[j])!=cells(j,n,old[j],old[j]) for j in range(10))
        assert rename==(n>=211)
        if not ambiguous or ambiguous[-1][1]!=nmatch: ambiguous.append([n,nmatch])
    return ambiguous

def plants():
    out={}
    books=load_books()
    for k in MENU[:4]:
        opposite='F'+('N' if k[1]=='O' else 'O')+k[-1]
        stats=Counter()
        for lang,book in books.items():
            for l in range(50):
                p=[book[1+(l+i)%50][:n] for i,n in enumerate(SIZE)]
                c=[encode(x,k) for x in p]
                scores={m:score([decode(row,m) for row in c])[0] for m in MENU}
                r=[decode(x,opposite) for x in c]
                assert scores[k]==max(SIZE)==scores[opposite]
                stats['ties']+=1
                stats['paired']+=scores[k]>scores['B'+k[1:]]
                stats['best']+=scores[k]>max(scores[m] for m in MENU[4:])
                for x,y in zip(p,r):
                    stats['equal_panels']+=x==y
                    stats['equal_chars']+=sum(a==b for a,b in zip(x,y))
                    for j in range(10):
                        a=x[j::10]; b=y[j::10]
                        d=(48 if k[1]=='O' else -48)%len(a)
                        assert b==a[-d:]+a[:-d]
                        if not d: stats['same_coord']+=len(a)
        out[k]=dict(stats)
    return out
if __name__=='__main__':
    start=time.monotonic()
    obj=dict(reverse=counts(),thresholds=thresholds(),plants=plants(),seconds=time.monotonic()-start)
    print(obj)
    (OUT/'identity.json').write_text(json.dumps(obj)+'\n')
