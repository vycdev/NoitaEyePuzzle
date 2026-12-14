"""Independent checks for the two nonintegral charts at 257."""
from check import *
from collections import defaultdict
P=257

def offset(s,i):
    q=P**22
    a,b=1+i%5,2+2*(i//5)
    d=P**a*(2*i+1)
    t=P**b*(i+3)**2
    alpha=1
    for _ in range(22):alpha=(1+t*pow(alpha,-1,q))%q
    beta=(1-alpha)%q
    assert (alpha*beta+t)%q==0
    lam=beta*pow(alpha,-1,q)%q
    k=d*pow(alpha-beta,-1,q)%q
    L=(1,-alpha,1,-beta)
    scale=pow(alpha*(alpha-beta),-1,q)
    def step(x):
        raw=mul(mul(L,(1+d*x,t,1,0),q),adj(L),q)
        # adj(L) sends z to (alpha-beta*z)/(1-z).
        got=tuple(y*scale%q for y in raw)
        assert got==tuple(y%q for y in (lam*(1-k*x),k*x,-lam*k*x,1+k*x))
        assert det(got,q)==lam
        return got
    steps=[step(x) for x in range(83)]
    for w in s:
        m=(1,0,0,1)
        for x in w:m=mul(steps[x],m,q)
        A,B,C,D=m
        assert A%P==0 and D%P==1
        assert (B-w[-1]*k)%P**(a+1)==0
        assert (C+w[0]*lam*k)%P**(a+b+1)==0
        assert det(m,q)==pow(lam,len(w),q)

def representative(w,r,v):
    # Evaluate a different lift. Multiply in chronological order with
    # integers, using only the final common content known in advance.
    t=4*P**4
    if r>=83:
        u=3*P
        scale=1
    elif v<0:
        u=5*P**2
        scale=P**2
    else:
        u=(v+7*P)*t
        scale=t
    g=scale**sum(x==r for x in w[1:-1])
    q=P*g
    a,b,c,d=1,w[0]-r+u,0,1
    for x in w[1:]:
        z=x-r+u
        a,b,c,d=(a*z+t*c)%q,(b*z+t*d)%q,a,b
    assert all(x%g==0 for x in (a,b,c,d))
    a,b,c,d=[x//g%P for x in (a,b,c,d)]
    if not any((a,b,c,d)) or (a*d-b*c)%P:return None
    return ((a,b) if a or b else (c,d)),((a,c) if a or c else (b,d))

def same(u,v):
    return (u[0]*v[1]-u[1]*v[0])%P==0

def obstruct(rows):
    # All kernel/image conditions must lie in a row plus a column.
    # First condition supplies either that row or that column.
    if not rows:return False
    for side in (0,1):
        rest=[z[1-side] for z in rows if not same(z[side],rows[0][side])]
        if not rest or all(same(rest[0],x) for x in rest):return False
    return True

def main():
    start=time.monotonic()
    s=frame(common.data(),2)
    assert all(w[0]==5 for w in s)
    shortened=[w[1:] for w in s]
    assert len(set(map(len,shortened)))==9
    assert [w[0] for w in shortened]==[48]*3+[49]*6
    assert [w[-1] for w in shortened]==[48,18,34,16,24,70,19,30,41]
    for i in range(24):offset(shortened,i)
    groups=[(1,range(9)),(4,range(3,9)),(8,[4,6,7,8]),(23,range(3)),(19,range(6,9))]
    for n,I in groups:
        assert len({tuple(s[j][:n]) for j in I})==1
    freq=[0]*len(groups)
    for r in range(P):
        for v in range(-1,P if r<83 else 0):
            for k,(n,I) in enumerate(groups):
                rows=[representative(s[j][n:],r,v) for j in I]
                if obstruct([z for z in rows if z]):
                    freq[k]+=1
                    break
            else:raise ValueError((r,v))
    saved=json.loads((OUT/'local.json').read_text())
    assert [v for v in freq if v]==[x[-1] for x in sorted(saved['used'],key=lambda x:-len(x[1]))]
    assert sum(freq)==21588
    out=dict(large_offset=24,large_slope=freq,seconds=time.monotonic()-start)
    print(out)
    (OUT/'audit.json').write_text(json.dumps(out,indent=2)+'\n')
if __name__=='__main__':main()
