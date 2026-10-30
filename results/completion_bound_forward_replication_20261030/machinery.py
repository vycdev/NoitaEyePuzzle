"""Independent indexed-word and protected-placement machinery."""
import collections, functools, itertools, math
from fractions import Fraction as F
from boundary import dp

def bins(n,M):
    return [F(((j+1)*M+n-1)//n-(j*M+n-1)//n,M) for j in range(n)]

def protected(spec):
    B=[set() for _ in spec['S']]
    for x in spec['H']:
        B[x['i']].update(range(x['start'],x['start']+x['length']))
        B[x['j']].update(range(x['other_start'],x['other_start']+x['length']))
    A={row[t] for i,(row,o) in enumerate(zip(spec['S'],spec['OPEN'])) for t in B[i] if t<=o}
    U={spec['S'][i][t] for i,b in enumerate(B) for t in b}
    return B,A,U

def base(spec,q,B):
    return tuple(tuple(v if t<=spec['OPEN'][i] else q[v] if t in B[i] else None for t,v in enumerate(row)) for i,row in enumerate(spec['S']))

def feasible(spec,rows):
    for source,row in zip(spec['S'],rows):
        hist=collections.Counter(source); known=collections.Counter(x for x in row if x is not None)
        if any(count>hist[x] for x,count in known.items()): return False
        if any(x is not None and x==y for x,y in zip(row,row[1:])): return False
    return True

def count(source,row,M):
    rem=collections.Counter(source); rem.subtract(x for x in row if x is not None)
    m=sum(rem.values()); D=math.factorial(m)
    for v in rem.values(): D//=math.factorial(v)
    K=dp(source,row); u=F(K,D)
    rho=math.prod((F(n*(M//n),M) for n in range(2,m+1)),start=F(1))
    eta=math.prod((F(n*((M+n-1)//n),M) for n in range(2,m+1)),start=F(1))
    loss=sum((F((M%n)*(n-M%n),n*M) for n in range(2,m+1)),F(0))
    ell=max(F(0),rho*u,1-eta*(1-u),u-loss)
    return K,D,u,ell,m

def paths(source,row,M,ideal):
    rem=collections.Counter(source); rem.subtract(x for x in row if x is not None)
    initial=tuple(sorted(rem.elements())); result=collections.defaultdict(F)
    def enumerate_path(arr,n,mass):
        if n<=1:
            it=iter(arr); word=tuple(next(it) if x is None else x for x in row)
            if all(a!=b for a,b in zip(word,word[1:])): result[word]+=mass
            return
        weights=[F(1,n)]*n if ideal else bins(n,M)
        for j,w in enumerate(weights):
            if not w: continue
            a=list(arr); a[n-1],a[j]=a[j],a[n-1]
            enumerate_path(a,n-1,mass*w)
    enumerate_path(initial,len(initial),F(1))
    return dict(result)

def packet(rows,sources,M,C,ideal):
    packets={():F(1)}
    for row,source in zip(rows,sources):
        words=paths(source,row,M,ideal); p=sum(words.values(),F(0)); multiplier=sum(((1-p)**i for i in range(C)),F(0))
        nxt=collections.defaultdict(F)
        for prev,mass in packets.items():
            for word,w in words.items(): nxt[prev+(word,)]+=mass*w*multiplier
        packets=nxt
    packets['FAIL']=1-sum(packets.values(),F(0))
    return dict(packets)

def tv(a,b): return sum((abs(a.get(k,F(0))-b.get(k,F(0))) for k in a.keys()|b.keys()),F(0))/2

_transition_cache={}
def endpoint(spec,ideal):
    N,M=spec['N'],spec['M']; B,A,U=protected(spec)
    numer=[1]*N if ideal else [((j+1)*M+N-1)//N-(j*M+N-1)//N for j in range(N)]
    denominator=N if ideal else M
    ident=tuple(range(N)); dist={ident:1}; out={0:{ident:F(1)}}
    cache=_transition_cache.setdefault(spec['name'],{})
    def destinations(P):
        if P not in cache:
            dest=[]
            for a in range(N):
                for b in range(N):
                    Q=list(P)
                    if a!=b and a not in A and b not in A:
                        Q[a],Q[b]=Q[b],Q[a]
                        if not feasible(spec,base(spec,Q,B)): Q=list(P)
                    dest.append(tuple(Q))
            cache[P]=dest
        return cache[P]
    weights=[numer[a]*numer[b] for a in range(N) for b in range(N)]
    for tick in range(1,max(spec['h'])+1):
        nxt=collections.defaultdict(int)
        for P,mass in dist.items():
            for Q,w in zip(destinations(P),weights): nxt[Q]+=mass*w
        dist=dict(nxt)
        if tick in spec['h']:
            denom=denominator**(2*tick)
            out[tick]={p:F(v,denom) for p,v in dist.items() if v}
    return out

def boundB(spec,h,C):
    N,M=spec['N'],spec['M']; w=bins(N,M)
    eps=sum((abs(w[i]*w[j]-F(1,N*N)) for i in range(N) for j in range(N)),F(0))/2
    B,_,_=protected(spec)
    m=[sum(t>spec['OPEN'][i] and t not in B[i] for t in range(len(row))) for i,row in enumerate(spec['S'])]
    delta=sum((F((M%n)*(n-M%n),n*M) for length in m for n in range(2,length+1)),F(0))
    return min(F(1),h*eps+C*delta)

def certify(spec,rows,C):
    values=[count(s,r,spec['M']) for s,r in zip(spec['S'],rows)]
    ideal=math.prod((1-(1-x[2])**C for x in values),start=F(1))
    floor=math.prod((1-(1-x[3])**C for x in values),start=F(1))
    return floor,ideal
