"""TC2 puzzle endpoints; original pull encoder plus independent physical cards."""
from tc2_1165_common import *

# Reuse only these pure definitions. Importing historical task runtimes is forbidden.
defs('scripts/kc1152_models.py', ['readers','banks','encode','decode'], globals())

def defect(p):
    unseen=set(range(len(p))); cycles=0
    while unseen:
        j=next(iter(unseen));cycles+=1
        while j in unseen:unseen.remove(j);j=p[j]
    return len(p)-cycles

def endpoint(tape,n):
    p=list(range(n))
    for u,v in tape:p[u],p[v]=p[v],p[u]
    return p

def canonical_tape(p):
    """Unique ascending-maximum insertion factorization; no endpoint aliases."""
    q=list(p);out=[]
    for v in range(len(q)-1,0,-1):
        if q[v]==v:continue
        u=q.index(v);assert u<v
        q[u],q[v]=q[v],q[u];out.append([u,v])
    assert q==list(range(len(q)))
    out.reverse();assert endpoint(out,len(p))==list(p)
    return out

def legal(T,n=83,a=27,radius=2,disabled=False):
    if len(T)!=a or T[0]!=list(range(n)):return False
    Rb=banks(n,a)
    for x,p in enumerate(T):
        if sorted(p)!=list(range(n)):return False
        d=defect(p)
        if d>radius or d%2:return False
        if not disabled and any((p[r]+1)%n==Rb[x] for r in Rb):return False
    return True

def pulls(T,n=83):return [tuple((j+1)%n for j in p) for p in T]

def physical(pt,T,q,n=83,a=27):
    """Literal rotate, then swap cards; independent of the pulled table encoder."""
    result=[];rs=banks(n,a);tapes=[canonical_tape(p) for p in T]
    for row in pt:
        deck=[q.index(i) for i in range(n)];out=[]
        for x in row:
            out.append(deck[rs[x]])
            deck=deck[1:]+deck[:1]
            for u,v in tapes[x]:deck[u],deck[v]=deck[v],deck[u]
        result.append(out)
    return result

def uniform_key(seed,n=83,a=27,radius=2):
    rng=random.Random(seed);rs=banks(n,a)
    # Polynomial product prod(1+j*z). A chosen maximum j has j equiprobable
    # smaller endpoints. This samples endpoints uniformly, rather than swap tapes.
    dp=[[0]*(radius+1) for _ in range(n)];dp[0][0]=1
    for j in range(1,n):
        dp[j]=[dp[j-1][d]+(j*dp[j-1][d-1] if d else 0) for d in range(radius+1)]
    def weighted(items):
        z=rng.randrange(sum(w for _,w in items))
        for v,w in items:
            if z<w:return v
            z-=w
        raise AssertionError('weighted choice')
    T=[list(range(n))];attempts=[]
    for x in range(1,a):
        count=0
        while True:
            count+=1;d=weighted([(d,dp[n-1][d]) for d in range(0,radius+1,2)])
            todo=d;tape=[]
            for j in range(n-1,0,-1):
                if todo and rng.randrange(dp[j][todo])<j*dp[j-1][todo-1]:
                    tape.append([rng.randrange(j),j]);todo-=1
            assert not todo
            p=endpoint(tape[::-1],n)
            if all((p[r]+1)%n!=rs[x] for r in rs):break
        T.append(p);attempts.append(count)
    q=list(range(n));rng.shuffle(q);assert legal(T,n,a,radius)
    return dict(T=T,q=q,rejection_attempts=attempts)
