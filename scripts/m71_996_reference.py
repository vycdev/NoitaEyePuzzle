"""Separate arithmetic re-encrypter/legality oracle; imports no model or census.

For QR this uses multiplication in F167, rather than the production logarithm
register. Other rules compute literal powers/bit circuits from their specs.
"""
from m71_996_common import *
SCALAR=[0,1,3,4,7,8,9]
def params(key): return 1+key//6889,(key//83)%83,key%83
def circuit():
    bits=[0,0,0,0,0,0,1]; values=[]
    for _ in range(127):
        x=int(''.join(map(str,bits)),2)
        if x<=83: values.append(x-1)
        bits=bits[1:]+[bits[0]^bits[1]]
    assert len(values)==83 and len(set(values))==83
    return values
def setup(j,key):
    m,q,b=params(key); amax=30 if j in (3,4,9) else 27
    if j==9:
        pool=sorted({v*v%167 for v in range(1,167)})
        assert len(pool)==83
        init=pow(4,q,167)
        def advance(x,a): return x*pow((a+2)*(a+2)%167,m,167)%167
        def name(x): return (pool.index(x)+b)%83
        def unname(y): return pool[(y-b)%83]
    else:
        wheel=circuit() if j==7 else None
        order=sorted(range(83),key=lambda x:sum(((x>>i)&1)<<(6-i) for i in range(7))) if j==8 else None
        def impulse(a):
            n=a+1
            if j==0: return n*n%83
            if j==1: return sum(range(1,n+1))%83
            if j==3: return (a//2+1)*(1 if a%2==0 else -1)%83
            if j==4: return pow(n,81,83)
            if j==7: return n
            if j==8: return (n^(n>>1))+1
            raise ValueError(j)
        init=q
        def advance(x,a): return (x+m*impulse(a))%83
        def name(x):
            value=pow(x,3,83) if j in (0,4) else pow(x,81,83) if j==1 else pow(x,5,83) if j==3 else wheel[x] if j==7 else order.index(x)
            return (value+b)%83
        def unname(y):
            v=(y-b)%83
            return pow(v,55,83) if j in (0,4) else pow(v,81,83) if j==1 else pow(v,33,83) if j==3 else wheel.index(v) if j==7 else order[v]
    return amax,init,advance,name,unname
def encode(j,key,plaintext):
    _,initial,advance,name,_=setup(j,key); out=[]
    for row in plaintext:
        state=initial; body=[]
        for a in row:
            state=advance(state,a); body.append(name(state))
        out.append(body)
    return out
def decode(j,key,cipher):
    size,initial,advance,name,unname=setup(j,key); out=[]
    for row in cipher:
        state=initial; body=[]
        for y in row:
            nxt=unname(y)
            admitted=[a for a in range(size) if advance(state,a)==nxt]
            if len(admitted)!=1: return None
            a=admitted[0]; body.append(a); state=nxt
        out.append(body)
    return out
def source_replay(src):
    path=G/'books'/f'{src["alphabet"]}_{src["book"]}.txt'
    book=path.read_text(); bodies=[[None]*n for n in L]
    for w in src['windows']:
        part=book[w['offset']:w['offset']+w['length']]
        assert len(part)==w['length']
        for k,c in enumerate(part):
            body=w['body']; at=w['start']+k
            assert bodies[body][at] in (None,c)
            bodies[body][at]=c
    assert [''.join(b) for b in bodies]==src['text']
    numbers=[[ALPH[src['alphabet']].index(c) for c in b] for b in src['text']]
    assert numbers==src['plaintext']; validate_framing(numbers)
    for i,s,j,t,n in src['pairs']: assert numbers[i][s:s+n]==numbers[j][t:t+n]
    return 1027
