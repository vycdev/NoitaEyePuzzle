"""One interval per copy. The earliest still-uncovered conflict forces a choice."""
from itertools import combinations, product
from random import Random
from time import perf_counter
from screen import load, dump

def consistent(b,starts,w,m):
    return all(len({v[i] for k,v in b.items() if not starts[k]<=i<starts[k]+w})<=1 for i in range(m))

def feasible(b,m,w):
    # m is a sentinel for unused starts. No erasure needs to start earlier
    # than its first required conflict, since right overhang is harmless.
    starts=dict.fromkeys(b,m)
    def visit(i):
        while i<m:
            first=None
            for k,v in b.items():
                if starts[k]<=i<starts[k]+w:continue
                if first is None:first=k
                elif b[first][i]!=v[i]:
                    if w:
                        for leg in (first,k):
                            if starts[leg]==m:
                                starts[leg]=i
                                result=visit(i)
                                starts[leg]=m
                                if result is not None:return result
                    return None
            i+=1
        return starts.copy()
    result=visit(0)
    if result is not None:assert consistent(b,result,w,m)
    return result

def optimum(b,m):
    lo,hi=-1,m
    while lo+1<hi:
        mid=(lo+hi)//2
        if feasible(b,m,mid) is None:lo=mid
        else:hi=mid
    s=feasible(b,m,hi)
    assert s is not None and (hi==0 or feasible(b,m,hi-1) is None)
    return hi,s

def shifts(x,y,d,m):
    out=[]
    best=-1
    sites=[]
    for a,c in product(range(9),repeat=2):
        if not (a or c):continue
        i,j=d+a,d+c
        r=0
        while max(i,j)+r<m and x[i+r]==y[j+r]:r+=1
        if r>=8 and max(i,j)+r==m:out.append([a,c,r])
        if r>best:best=r; sites=[]
        if r==best:sites.append([a,c])
    return dict(witnesses=out,longest=best,first_best=sites[0],ties=len(sites))

def controls():
    rng=Random(45702)
    for _ in range(120):
        n=rng.randrange(2,5)
        m=rng.randrange(2,8)
        b={k:[rng.randrange(3) for _ in range(m)] for k in range(n)}
        for w in range(m+1):
            brute=any(consistent(b,dict(enumerate(t)),w,m) for t in product(range(m-w+1),repeat=n))
            assert brute==(feasible(b,m,w) is not None)
    for d in (2,5,9,20,24):
        for a,c in product(range(9),repeat=2):
            if not (a or c):continue
            u=list(range(48))
            x=(u[:d]+list(range(50,50+a))+u[d:])[:48]
            y=(u[:d]+list(range(62,62+c))+u[d:])[:48]
            assert x[d]!=y[d]
            assert [a,c,48-d-max(a,c)] in shifts(x,y,d,48)['witnesses']
            x[36]=82
            assert not shifts(x,y,d,48)['witnesses']

def main():
    start=perf_counter()
    controls()
    b=load()
    rows=[]
    for a,c in combinations(b,2):
        x,y=b[a],b[c]
        for m in (48,min(len(x),len(y))):
            bad=[i for i in range(m) if x[i]!=y[i]]
            d=bad[0]
            w,s=optimum({a:x,c:y},m)
            rows.append(dict(pair=[a,c],m=m,d=d,count=len(bad),span=bad[-1]-d+1,
                             width=w,starts=s,**shifts(x,y,d,m)))
    groups=[]
    for keys in [list(b),*[[k for k in b if b[k][:n]==b[p][:n]] for p,n in [('W2',5),('E3',9),('E4',20),('E1',24)]]]:
        bb={k:b[k] for k in keys}
        for m in (48,min(map(len,bb.values()))):
            w,s=optimum(bb,m)
            for size in range(len(bb),0,-1):
                fits=[t for t in combinations(bb,size) if feasible({k:b[k] for k in t},m,8) is not None]
                if fits:break
            groups.append(dict(group=keys,m=m,width=w,starts=s,largest=fits))
            print(keys,m,w,fits)
    dump('address.json',dict(pairs=rows,groups=groups))
    for part in [rows[::2],rows[1::2]]:
        print('min width',min(r['width'] for r in part),'fits',[(r['pair'],r['width']) for r in part if r['width']<=8],
              'shifted',sum(len(r['witnesses']) for r in part),'max run',max(r['longest'] for r in part))
        print(part[0])
    print('seconds',perf_counter()-start)
if __name__=='__main__':main()
