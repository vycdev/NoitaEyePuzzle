"""Alphabet-parametric puzzle action adapter; no Eye or source access."""
import sys;sys.dont_write_bytecode=True
from m75_1018_common import *

ORDER=['M61_A4','M61_A1','CL']
def readers(A,N=83):
    # Preserve the exact 981 chart at A27; A30 uses the established 936 chart.
    return [3*a for a in range(A)] if A<=27 else [N*a//A for a in range(A)]
def catalog(A=30):
    return [dict(id='M61_A4',keys=A*A,domains=[list(range(A)),list(range(A)),[0],[0]]),
            dict(id='M61_A1',keys=(42-A)*A,domains=[list(range(42-A)),list(range(A)),[0],[0]]),
            dict(id='CL',keys=A**4,domains=[list(range(A)) for _ in range(4)])]
CATALOG=catalog()
def chart(rs,A):
    H=[None]*83
    for p,r in zip(readers(A),rs):H[p]=r
    rest=iter(p for p in range(83) if p not in rs)
    for p in range(83):
        if H[p] is None:H[p]=next(rest)
    assert sorted(H)==list(range(83));return H
@functools.lru_cache(None)
def pull(model,w,a,A=30):
    if model=='CL':
        bank=readers(A);other=[p for p in range(83) if p not in bank];P=list(range(83));v=w[a%4]
        for group in [bank,other]:
            n=len(group);route=sorted(range(n),key=lambda r:((r+a+3*v)%5,(r+2*v+a//3)%n))
            for i in range(n):P[group[route[i]]]=group[route[(i+1+a%3)%n]]
        return tuple(P[(p+1)%83] for p in range(83))
    x,k=w[:2];b=(a+k)%A;H=chart([2*((c+k)%A) for c in range(A)],A)
    if b==0:old=[(p+1)%83 for p in range(83)]
    elif model=='M61_A1':
        slope=1 if b%2==0 else -1
        v=2*((b+x)%(42-A))+(1 if slope==1 else 2*A-1)
        old=[(slope*p+v)%83 for p in range(83)]
    elif model=='M61_A4':
        bank=list(range(0,2*A,2));P=list(range(83))
        for group in [bank,[p for p in range(83) if p not in bank]]:
            z=(b+x)%len(group) if group==bank else (3*b+x)%len(group)
            for i,p in enumerate(group):P[p]=group[(i+z)%len(group)]
        old=[P[(p+1)%83] for p in range(83)]
    else:raise ValueError(model)
    inv=[H.index(p) for p in range(83)]
    out=tuple(inv[old[H[p]]] for p in range(83));assert sorted(out)==list(range(83));return out
def encode(model,w,q,pt,A=30):
    out=[];rs=readers(A)
    for text in pt:
        d=[q.index(p) for p in range(83)];row=[]
        for a in text:
            row.append(d[rs[a]]);d=[d[p] for p in pull(model,tuple(w),a,A)]
        out.append(row)
    return out
def replay(model,w,q,pt,ct,A=30):
    assert sorted(q)==list(range(83)) and encode(model,w,q,pt,A)==ct
    return sum(map(len,pt))
def write_table(model,path,A=30):
    spec=next(s for s in catalog(A) if s['id']==model);buf=bytearray()
    if model=='CL':return dict(model=model,keywords=A**4,native=True)
    for w in itertools.product(*spec['domains']):
        for a in range(A):buf.extend(pull(model,w,a,A))
    Path(path).write_bytes(buf)
    return dict(model=model,keywords=spec['keys'],bytes=len(buf),sha256=sha(path))
