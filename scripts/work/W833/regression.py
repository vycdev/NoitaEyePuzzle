"""A modulus-41 final direction must survive unpacking and the affine join."""
from model import *
import decision as D
from holes import solve

def test(i):
    r=rng(f'regression/{i}')
    M=((41,42,2,41),(0,1,1,0),(41,1,1,2))[i%3]
    assert M[0]%41==0 and M[1]%41==1 and math.gcd(det(M),82)==1
    N=tuple(r.randrange(82) for _ in range(4))
    b=tuple(r.randrange(82) for _ in range(2))
    X=r.sample(range(0,82,2),18)+r.sample(range(1,82,2),19)
    new=next(v for v in range(1,82,2) if v not in X)
    rows=[[r.choice(X) for _ in range(n)] for n in (98,102,117,101,136,123,118,119,113)]
    for j in (0,1): rows[4][j:74:2]=r.sample(X,37)
    out=[]
    for limit in (37,38):
        if limit==38:
            for z in rows:
                for t in range(1,len(z),2):
                    if z[t]==X[0]: z[t]=new
        zs=[forward(x,M,N,b) for x in rows]
        header,hits,_=D.both(zs)
        expected={D.row_index(header,M[j:j+2],N[j:j+2]) for j in [0,2]}
        assert set(np.flatnonzero(hits[:,2]==0))==expected
        bank=list(D.candidates(zs,header,hits))
        assert all(len(s)==37 for a,c,d,e,s in bank)
        assert any(a%41==0 and c%41==1 for a,c,d,e,s in bank)
        w=D.restore(bank,endpoints(zs),82,37)
        assert bool(w)==(limit==37)
        if w: D.replay(zs,w,82,37)
        verified,_=solve(zs)
        assert verified['minimum']==limit
        out.append(limit)
    return dict(M=M,minima=out)

if __name__=='__main__':
    start=time.perf_counter()
    cases=[test(i) for i in range(12)]
    save('regression.json',dict(cases=cases,child_s=D.child(),**timed(start)))
