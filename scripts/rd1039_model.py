"""A4 plus explicit common, one-time initial bank/reserve rotations.

The pinned A4 adapter uses only x,k. Its last two keyword fields are zero
placeholders. The extension below gives the proposed initial offsets a precise
meaning; it does not add a rotation at every plaintext character.
"""
from rd1039_common import *
@functools.lru_cache(maxsize=8192)
def geometry(n,a,x,k):
    bank=list(range(0,2*a,2));reserve=[p for p in range(n) if p not in bank]
    rs=[bank[(z+k)%a] for z in range(a)]
    h=[-1]*n
    for z,r in enumerate(rs):h[3*z]=r
    rest=iter(v for v in range(n) if v not in h)
    for p in range(n):
        if h[p]<0:h[p]=next(rest)
    moves=[]
    for z in range(a):
        b=(z+k)%a;back=list(range(n))
        if b:
            for route,shift in [(bank,b+x),(reserve,3*b+x)]:
                for rank,p in enumerate(route):back[p]=route[(rank-shift)%len(route)]
        moves.append(tuple((back[p]-1)%n for p in range(n)))
    return tuple(rs),tuple(h),tuple(moves)
def start_rotation(n,a,u,v,mutant=None):
    assert 0<=u<a and 0<=v<n-a
    bank=list(range(0,2*a,2));reserve=[p for p in range(n) if p not in bank]
    out=list(range(n))
    shifts=[u,v]
    if mutant=='drop_bank':shifts[0]=0
    if mutant=='wrong_group':shifts=[0,(u+v)%(n-a)]
    for route,shift in zip([bank,reserve],shifts):
        for j,p in enumerate(route):out[p]=route[(j+shift)%len(route)]
    return out
def canonical_q(n,a,w,q):
    """Bijection from an offset key to its identical zero-offset physical key."""
    _,h,_=geometry(n,a,*w[:2]);hi=[h.index(p) for p in range(n)]
    r=start_rotation(n,a,*w[2:])
    return [hi[r[h[p]]] for p in q]
def physical(n,a,w,q,text=None,ct=None,mutant=None):
    assert sorted(q)==list(range(n)) and len(w)==4
    assert all(0<=p<a for p in w[:2])
    assert (text is None)!=(ct is None)
    rs,h,moves=geometry(n,a,*w[:2]);r=start_rotation(n,a,*w[2:],mutant)
    decoded=[];cipher=[]
    for body in text if text is not None else ct:
        pos=[r[h[p]] for p in q];pt=[];enc=[]
        for val in body:
            if text is None:
                if pos[val] not in rs:raise ValueError('card outside reader bank')
                z=rs.index(pos[val])
            else:z=val
            pt.append(z);enc.append(pos.index(rs[z]));pos=[moves[z][p] for p in pos]
        decoded.append(pt);cipher.append(enc)
    return decoded,cipher
def table(n=83,a=27):
    data=bytearray()
    for x,k in itertools.product(range(a),repeat=2):
        rs,h,moves=geometry(n,a,x,k);hi=[h.index(p) for p in range(n)]
        for move in moves:
            inv=[move.index(p) for p in range(n)]
            data.extend(hi[inv[h[p]]] for p in range(n))
    path=G/f'tables/A4_N{n}_A{a}.actions';path.write_bytes(data);return path
