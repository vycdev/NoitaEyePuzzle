"""Minimum residual disagreement after two independent variable-width edits."""
from collections import deque,Counter
from itertools import product,combinations
from random import Random
from time import perf_counter
from replay import physical
from screen import dump

def smooth(row,w):
    q=deque()
    out=[]
    for i,x in enumerate(row):
        while q and row[q[-1]]>=x:q.pop()
        q.append(i)
        if q[0]<i-w:q.popleft()
        out.append(row[q[0]])
    return out

def distance(x,y,w):
    # DP for each jump count. Two sliding minima give the best previous
    # state inside a w by w square. Zero jumps are allowed.
    m=len(x)
    inf=m+1
    d=[[inf]*(m+1) for _ in range(m+1)]
    d[0][0]=0
    for level in range(3):
        if level:
            tmp=[smooth(row,w) for row in d]
            d=[smooth(col,w) for col in zip(*tmp)]
            d=list(map(list,zip(*d)))
        for i,u in enumerate(x):
            prev,now=d[i],d[i+1]
            for j,v in enumerate(y):
                cost=prev[j]+(u!=v)
                if cost<now[j+1]:now[j+1]=cost
    return min(min(d[-1]),min(r[-1] for r in d))

def independent(x,y,w,want_path=False):
    # Forward/backward split. One jump after a coindexed prefix, one
    # before an arbitrary diagonal suffix. For any gap (i,j) the possible
    # first jump starts form an interval; take its leftmost point.
    m=len(x)
    pref=[0]
    for u,v in zip(x,y):pref.append(pref[-1]+(u!=v))
    suffix=[[0]*(m+1) for _ in range(m+1)]
    for i in reversed(range(m)):
        for j in reversed(range(m)):
            suffix[i][j]=(x[i]!=y[j])+suffix[i+1][j+1]
    best=m+1
    certificate=None
    for shift in range(-w,w+1):
        active=m+1
        for i in range(max(0,-shift),min(m,m-shift)+1):
            j=i+shift
            p=max(0,max(i,j)-w)
            if pref[p]<=active:
                active=pref[p]
                start=(p,i,j)
            if active<best:
                # Any exits with cost strictly below the current best?
                # Test exact suffix counts on each rectangle, no DP queues.
                for k in range(i,min(i+w,m)+1):
                    end=suffix[k][j:j+w+1]
                    s=min(end)
                    if active+s<best:
                        best=active+s
                        certificate=(*start,i,j,k,j+end.index(s))
                        if not best:return best,certificate
            if i<m and j<m:active+=x[i]!=y[j]
    return best,certificate

def check(x,y,w,path):
    p,i,j,u,v,k,l=path
    assert 0<=p<=min(i,j) and max(i,j)<=p+w
    assert u-i==v-j>=0 and 0<=k-u<=w and 0<=l-v<=w
    return sum(a!=b for lhs,rhs in [(x[:p],y[:p]),(x[i:u],y[j:v]),(x[k:],y[l:])] for a,b in zip(lhs,rhs))

def tiny(x,y,w):
    from functools import lru_cache
    @lru_cache(None)
    def visit(i,j,budget):
        if max(i,j)==len(x):return 0
        cost=(x[i]!=y[j])+visit(i+1,j+1,budget)
        if budget:
            for a in range(i,min(len(x),i+w)+1):
                for b in range(j,min(len(y),j+w)+1):
                    cost=min(cost,visit(a,b,budget-1))
        return cost
    return visit(0,0,2)

def controls():
    n=0
    for m in range(1,5):
        seq=list(product(range(2),repeat=m))
        for x,y in product(seq,repeat=2):
            for w in range(3):
                c,path=independent(x,y,w)
                assert c==tiny(x,y,w)==distance(x,y,w)==check(x,y,w,path)
                n+=1
    rng=Random(45704)
    kinds=Counter()
    for _ in range(240):
        t=[rng.randrange(83) for _ in range(72)]
        edits=[]
        seq=[]
        for i in range(2):
            p=rng.choice([2,5,9,20,24])+rng.randrange(5)
            a=rng.randrange(9)
            h=rng.choice([k for k in range(9) if k!=a])
            edits.append((p,p+a))
            seq.append((t[:p]+[rng.randrange(83) for _ in range(h)]+t[p+a:])[:48])
        kinds['overlap' if max(p for p,q in edits)<min(q for p,q in edits) else 'other']+=1
        assert distance(*seq,8)==independent(*seq,8)[0]==0
    return n,kinds

def main():
    start=perf_counter()
    n,kinds=controls()
    b=physical()
    rows=[]
    for a,c in combinations(b,2):
        for m in [48,min(len(b[a]),len(b[c]))]:
            x,y=b[a][:m],b[c][:m]
            err,path=independent(x,y,8)
            assert err==distance(x,y,8)==check(x,y,8,path)
            lo,hi=0,(m+1)//2
            while lo+1<hi:
                mid=(lo+hi)//2
                if distance(x,y,mid):lo=mid
                else:hi=mid
            cost,wit=independent(x,y,hi)
            assert cost==check(x,y,hi,wit)==0 and independent(x,y,lo)[0]>0
            rows.append(dict(pair=[a,c],m=m,width=hi,best_path=wit,errors8=err,path8=path))
    dump('jumps.json',dict(tiny=n,plants=kinds,rows=rows))
    print(n,kinds)
    for p in (rows[::2],rows[1::2]):
        print(Counter(r['width'] for r in p),Counter(r['errors8'] for r in p),min(p,key=lambda r:r['errors8']))
    print('seconds',perf_counter()-start)
if __name__=='__main__':main()
