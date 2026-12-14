"""Two independent order checks for arbitrarily spaced printed tokens."""
from source import *
from capacity import demand
from itertools import permutations, combinations
from functools import lru_cache
import skip

def spacing(a,b,x,y,strict=False):
    # For each repeated token, every compatible choice of occurrences is one
    # value. Its skipped-cell offsets must be nondecreasing along either tape.
    def side(t,row,c):
        sites=[i for i,v in enumerate(t) if v==c]
        if not sites:return None
        h=defaultdict(list)
        for v in set(row):
            for loc in combinations([i for i,z in enumerate(row) if z==v],len(sites)):
                gaps=tuple(j-i for i,j in zip(sites,loc))
                if 0<=gaps[0] and gaps[-1]<=len(row)-len(t) and list(gaps)==sorted(gaps):
                    h[v].append(tuple(zip(sites,gaps)))
        return h
    def compatible(u,v):
        if strict and u[0]==v[0]:return False
        for left,right in zip(u[1:],v[1:]):
            for i,g in left:
                for j,h in right:
                    if (i-j)*(g-h)<0:return False
        return True
    def solve(opts):
        if not opts:return True
        c=min(opts,key=lambda k:len(opts[k]))
        for z in opts[c]:
            new={}
            for u,domain in opts.items():
                if u==c:continue
                new[u]=[w for w in domain if compatible(z,w)]
                if not new[u]:break
            else:
                if solve(new):return True
        return False
    opts={}
    for c,n in Counter(a+b).most_common():
        if n<2 and not strict:continue
        L=side(a,x,c)
        if L is not None and not L:return False
        R=side(b,y,c)
        if R is not None and not R:return False
        opts[c]=[(v,l,r) for v in (L if L is not None else R)
                 for l in (L.get(v,[]) if L is not None else [()])
                 for r in (R.get(v,[]) if R is not None else [()])]
        if not opts[c]:return False
    return solve(opts)

def replay(a,b,x,y):
    # W621: fix a rank at all copies, independently greedily place known cells.
    t=[(s,list(range(len(s)))) for s in (a,b)]
    return skip.earliest(t,[x,y],skip.demands(t),False)

def brute(a,b,x,y,strict):
    for l in combinations(x,len(a)):
        for r in combinations(y,len(b)):
            d=dict(zip(a+b,l+r))
            if [d[c] for c in a+b]==list(l+r) and (not strict or len(set(d.values()))==len(d)):return True
    return False

def tests():
    for k in range(1,151):
        r=rng('order',k)
        a,b=[''.join(r.choices('ABCD',k=4)) for _ in range(2)]
        x,y=[r.choices(range(5),k=7) for _ in range(2)]
        assert brute(a,b,x,y,False)==spacing(a,b,x,y)==replay(a,b,x,y)
        assert brute(a,b,x,y,True)==spacing(a,b,x,y,True)
    for k in range(1,25):
        r=rng('spaced',k)
        a,b=[''.join(r.choices('ABCDEFG',k=21)) for _ in range(2)]
        x,y=[[ord(c)-65 for c in t] for t in (a,b)]
        for row in (x,y):
            for _ in range(7):row.insert(r.randrange(len(row)+1),r.randrange(15))
        assert spacing(a,b,x,y) and spacing(a,b,x,y,True) and replay(a,b,x,y)

def run():
    t0=time.perf_counter()
    tests()
    arms,lines,_,_=roster()
    seq=encode(lines)
    X=physical()[0]
    rs={(p,q):[(X[p].count(c),X[q].count(c)) for c in range(83)] for p,q in permutations(range(9),2)}
    @lru_cache(None)
    def possibilities(ds):
        return [(p,q) for (p,q),r in rs.items() if all(any(a<=m and b<=n for m,n in r) for a,b in ds)]
    @lru_cache(None)
    def test(a,b,p,q):
        ok=spacing(a,b,X[p],X[q])
        assert ok==replay(a,b,X[p],X[q])
        return int(ok)+int(ok and spacing(a,b,X[p],X[q],True))
    out={}
    for n in (2,1):
        for arm,ps in arms.items():
            h=Counter();hits=[]
            for i,j in ps:
                a,b=[''.join(seq[k][:n]) for k in (i,j)]
                for p,q in possibilities(demand(a,b)):
                    k=test(a,b,p,q)
                    h[k]+=1
                    if k:hits.append([i,j,p,q,k])
            out[arm+str(n)]=dict(counts=h,hits=hits)
            print(arm,n,h,test.cache_info(),time.perf_counter()-t0,flush=True)
    out['seconds']=time.perf_counter()-t0
    save('spaced',out)
if __name__=='__main__':run()
