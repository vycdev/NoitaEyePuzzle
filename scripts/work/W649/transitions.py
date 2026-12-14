"""Finite transition guarantees over the W649 switch alphabet."""
from functools import lru_cache
from capacity import rng_for
from screen import R,KEYS,WORD,OUT,books,cycles,it,json,time,walk

WORDVAL=[ord(c)-64 for c in WORD]
INF=10000


def best(options):
    cost,n=INF,0
    for v,m in options:
        if v<cost:
            cost,n=v,m
        elif v==cost:
            n+=m
    return cost,n


def hamilton(w):
    n=len(w)
    @lru_cache(None)
    def visit(i,unused):
        if not unused:
            return w[i][0],1
        return best((w[i][j]+v,c) for j in range(1,n) if unused>>j&1
                    for v,c in [visit(j,unused^(1<<j))])
    return visit(0,(1<<n)-2)


def mul(a,b):
    return [[best((x+y,c*d) for (x,c),(y,d) in zip(row,col)) for col in zip(*b)]
            for row in a]


def arbitrary(w,n):
    base=[[(x,1) for x in row] for row in w]
    def power(k):
        if k==1:
            return base
        half=power(k//2)
        square=mul(half,half)
        return mul(square,base) if k%2 else square
    table=power(n)
    v=best(row[i] for i,row in enumerate(table))
    results=[]
    for i,first in enumerate(base):
        prev=first
        for s in range(n-1):
            prev=[best((x+y,c) for (x,c),y in zip(prev,col)) for col in zip(*w)]
        results.append(prev[i])
    assert v==best(results)
    return v


def exhaustive(w,n,distinct):
    choices=((0,)+s for s in it.permutations(range(1,n))) if distinct else it.product(range(len(w)),repeat=n)
    return best((sum(w[i][j] for i,j in zip(seq,seq[1:]+seq[:1])),1) for seq in choices)


def threshold(limit,distinct):
    # Largest minimum capacity along a closed walk / Hamiltonian cycle.
    n=len(limit)
    def exists(k):
        nbr=[{j for j,x in enumerate(row) if x>=k} for row in limit]
        if distinct:
            @lru_cache(None)
            def path(v,mask):
                if not mask:
                    return 0 in nbr[v]
                return any(path(j,mask^(1<<j)) for j in nbr[v] if mask>>j&1)
            return path(0,(1<<n)-2)
        for i in range(n):
            seen={i}
            for _ in range(10):
                seen={y for x in seen for y in nbr[x]}
            if i in seen:
                return True
        return False

    lo,hi=0,42
    while lo+1<hi:
        mid=(lo+hi)//2
        if exists(mid):
            lo=mid
        else:
            hi=mid
    for k in (lo,lo+1):
        if k>41:
            continue
        w=[[int(x<k) for x in row] for row in limit]
        v=hamilton(w) if distinct else arbitrary(w,10)
        assert (v[0]==0)==(k==lo)
    return lo


def transitions(key,palettes):
    b,r,s=key
    values=[]
    actions=[]
    for m in range(32):
        mask=f'{m:05b}'[::1 if b=='P' else -1]
        f=cycles(int(mask,2),r)[0]
        g=[walk(y,mask,r,True) for y in R]
        assert [g[y] for y in f]==list(R)
        actions.append((f,g))
        values.append(int(mask,2) if b=='V' else m)
    grids=[[[0]*32 for i in range(32)] for _ in range(5)]
    for i,(f,_) in enumerate(actions):
        for j,(g,inv) in enumerate(actions):
            left=values[i] if s=='C' else 0
            pairs={(x,inv[(f[x]+left-values[j])%83]) for x in R}
            shift=values[i]+2*sum(values[k] for k in WORDVAL)
            a=values[i] if s=='C' else shift
            c=values[j] if s=='C' else shift+values[j]
            direct={(f[x]+a)%83:x for x in R}
            assert pairs=={(direct[(g[y]+c)%83],y) for y in R}
            for grid,pal in zip(grids,palettes):
                grid[i][j]=len(pairs&pal)
            k=min(41,min(max(pair) for pair in pairs))
            grids[-1][i][j]=k
            assert not ({(v+a)%83 for v in f[:k]} & {(v+c)%83 for v in g[:k]})
            assert k==41 or ({(v+a)%83 for v in f[:k+1]} & {(v+c)%83 for v in g[:k+1]})
    return grids


def main():
    start=time.perf_counter()
    rng=rng_for('transitions')
    for test in range(60):
        n=2+test%4
        w=[[rng.randrange(4) for _ in range(n)] for _ in range(n)]
        assert hamilton(w)==exhaustive(w,n,True)
        assert arbitrary(w,n)==exhaustive(w,n,False)
    pals=[]
    for lang,poems in books():
        alphabet=list(range(26 if lang=='EN' else 29))+[29]
        pals.append(set(it.product(alphabet,repeat=2)))
        pals.append({pair for poem in poems for pair in zip(poem,poem[1:])})
        assert pals[-1]<=pals[-2]
    print(list(map(len,pals)),flush=True)
    results={}
    for key in [k[1:] for k in KEYS if k[0]=='F']:
        result=[]
        for i,w in enumerate(transitions(key,pals)):
            m=[[w[x][y] for y in WORDVAL] for x in WORDVAL]
            fn=min if i==4 else sum
            f=fn(m[j][(j+1)%10] for j in range(10))
            b=fn(m[j][(j-1)%10] for j in range(10))
            if i<4:
                h=hamilton(m)
                assert h==exhaustive(m,10,True)
                a=arbitrary(w,10)
                assert a[0]<=h[0]<=min(f,b)
            else:
                h=threshold(m,True)
                a=threshold(w,False)
                assert a>=h>=max(f,b)
            result.append([f,b,h,a])
        results[key]=result
        print(key,result,flush=True)
    elapsed=time.perf_counter()-start
    print(elapsed)
    (OUT/'transitions.json').write_text(json.dumps(dict(pairs=list(map(len,pals)),
                                         results=results,seconds=elapsed))+'\n')

if __name__=='__main__':
    main()
