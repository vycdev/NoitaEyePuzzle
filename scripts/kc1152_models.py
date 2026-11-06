"""Exact A4 puzzle pulls and predeclared structured naming subgroups."""
from kc1152_common import *
def readers(n=83,a=27): return [n*i//a for i in range(a)]
@functools.lru_cache(None)
def actions(model,w,n=83,a=27):
    if n==83 and a==27: rs=list(range(0,81,3))
    else: rs=readers(n,a)
    if model=='CL':
        out=[]
        for letter in range(a):
            P=list(range(n));v=w[letter%4]
            for group in (rs,[s for s in range(n) if s not in rs]):
                size=len(group)
                route=sorted(range(size),key=lambda r:((r+letter+3*v)%5,(r+2*v+letter//3)%size))
                for j,r in enumerate(route):P[group[r]]=group[route[(j+1+letter%3)%size]]
            out.append(tuple(P[(p+1)%n] for p in range(n)))
        return tuple(out)
    # Same canonical chart as n1x995_models.pull at N83/A27.
    x,k=w[:2]
    if model in ('G1','K1'):
        order=list(dict.fromkeys([x,k]+list(range(a)))) if model=='K1' else list(range(a))
        rr=[order.index(b)+1 for b in range(a)]
    else: rr=[2*((b+k)%a) for b in range(a)]
    H=[None]*n
    for p,r in zip(rs,rr):H[p]=r
    rest=iter(p for p in range(n) if p not in rr)
    for p in range(n):
        if H[p] is None:H[p]=next(rest)
    inv=[H.index(p) for p in range(n)];result=[]
    for letter in range(a):
        b=(letter+k)%a
        if model in ('G1','K1'): old=[(p+rr[letter])%n for p in range(n)]
        elif b==0:old=[(p+1)%n for p in range(n)]
        elif model=='A1':
            sign=1 if b%2==0 else -1;shift=2*((b+x)%(42-a))+(1 if sign==1 else 2*a-1)
            old=[(sign*p+shift)%n for p in range(n)]
        elif model=='A4':
            P=list(range(n));bank=list(range(0,2*a,2))
            for group in (bank,[p for p in range(n) if p not in bank]):
                z=(b+x)%len(group) if group==bank else (3*b+x)%len(group)
                for i,p in enumerate(group):P[p]=group[(i+z)%len(group)]
            old=[P[(p+1)%n] for p in range(n)]
        else:raise ValueError(model)
        result.append(tuple(inv[old[H[p]]] for p in range(n)))
    return tuple(result)
def banks(n=83,a=27):return list(range(0,81,3)) if (n,a)==(83,27) else readers(n,a)
def color(rule,p,n=83):
    if rule=='FREE':return 0
    if rule=='BASE5_UNITS':return p%5
    if rule=='BASE5_HIGH':return p//25
    if rule=='BLOCK10':return p//10
    if rule=='BLOCK3':return p//3
    if rule=='IDENTITY':return p
    raise ValueError(rule)
def name_count(rule,n=83):
    return math.prod(math.factorial(s) for s in collections.Counter(color(rule,p,n) for p in range(n)).values())
def canonical(acts,rule,n=83,a=27):
    # Canonical traversal rooted at named reader0. All labels on edges are source letters.
    order=[banks(n,a)[0]];index={order[0]:0}
    for p in order:
        for P in acts:
            if P[p] not in index:index[P[p]]=len(order);order.append(P[p])
    assert len(order)==n, 'INCOMPLETE_READER_ORBIT'
    signature=(tuple(index[p] for p in banks(n,a)),tuple(color(rule,p,n) for p in order),tuple(index[P[p]] for p in order for P in acts))
    return signature
def encode(pt,acts,q,n=83,a=27):
    initial=[q.index(p) for p in range(n)];rs=banks(n,a);out=[]
    for text in pt:
        deck=initial[:];row=[]
        for x in text:row.append(deck[rs[x]]);deck=[deck[p] for p in acts[x]]
        out.append(row)
    return out
def decode(ct,acts,q,n=83,a=27):
    initial=[q.index(p) for p in range(n)];rs=banks(n,a);out=[]
    for row in ct:
        deck=initial[:];text=[]
        for y in row:
            p=deck.index(y)
            if p not in rs:return None
            x=rs.index(p);text.append(x);deck=[deck[p] for p in acts[x]]
        out.append(text)
    return out
def declarations():
    # Frozen before counts. No observed Eye numeric labels influence these groups.
    return [dict(id='A4_'+r,model='A4',naming=r,words=[[x,k] for x in range(27) for k in range(27)]) for r in ('FREE','BASE5_UNITS','BASE5_HIGH','BLOCK10','IDENTITY')]+[
        dict(id='A1_FREE',model='A1',naming='FREE',words=[[x,k] for x in range(15) for k in range(27)]),
        dict(id='G1_FREE',model='G1',naming='FREE',words=[[0,0]]),
        dict(id='K1_FREE',model='K1',naming='FREE',words=[[x,k] for x in range(27) for k in range(27)]),
        dict(id='CL_ZERO_FREE',model='CL',naming='FREE',words=[[0,0,0,0]])]
