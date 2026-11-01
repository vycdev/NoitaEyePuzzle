"""Exact rational one-card reference. All denominators are powers of two."""
from decimal import Decimal,localcontext,ROUND_FLOOR,ROUND_CEILING
B=2**32;D=B**3;DEN=D**8
def ceildiv(a,b):return (a+b-1)//b
def buckets(n):
    assert 1<=n<=83
    return [ceildiv((i+1)*B,n)-ceildiv(i*B,n) for i in range(n)]
def threshold():
    # Binary64 comparison on the integer output of below(1e9), retained exactly.
    lo,hi=0,10**9
    while lo<hi:
        k=(lo+hi)//2
        if k/10**9 < .015673386:lo=k+1
        else:hi=k
    # Below at this boundary; independently confirm actual JS binary64 below.
    k=lo;h=ceildiv(k*B,10**9)
    assert int(((h-1)/B)*10**9)/10**9 < .015673386
    assert not int((h/B)*10**9)/10**9 < .015673386
    return h,k
H,KTH=threshold()
def valid(n,wf,wn,w):
    return (len(wf)>=2 and len(wn)>=2 and len(set(wf+wn))==len(wf+wn)
       and len(w)==len(set(w)) and set(w)==set(wf+wn)
       and all(type(v) is int and 0<=v<n for v in w))
def pair_matrix(n,wf,wn,w,h=H):
    if not valid(n,wf,wn,w):raise ValueError('INVALID_DOMAIN')
    q=[[0]*n for _ in range(n)];bx=buckets(len(w))
    for i,x in enumerate(w):
        same,other=(wf,wn) if x in wf else (wn,wf)
        for pool,mass in ((same,B-h),(other,h)):
            ys=[y for y in pool if y!=x]
            for y,by in zip(ys,buckets(len(ys))):q[x][y]+=bx[i]*mass*by
    assert sum(map(sum,q))==D
    return q
def matrix(n,wf,wn,w,h=H):
    q=pair_matrix(n,wf,wn,w,h);m=[[0]*n for _ in range(n)]
    for x in range(n):
        for y in range(n):
            if x!=y:m[x][y]=q[x][y]+q[y][x]
        m[x][x]=D-sum(m[x])
    assert all(sum(row)==D and min(row)>=0 for row in m)
    assert all(m[x][y]==m[y][x] for x in range(n) for y in range(n))
    return m
def probabilities(n,wf,wn,w,read,h=H):
    m=matrix(n,wf,wn,w,h)
    v=[int(z not in read) for z in range(n)]
    # Use sparsity only; untouched sites keep exactly identity rows.
    sparse=[[(j,k) for j,k in enumerate(row) if k] for row in m]
    for _ in range(8):v=[sum(k*v[j] for j,k in row) for row in sparse]
    return v
def bounds(num,den=DEN,cap=100000,prec=100):
    assert 0<=num<=den
    def calc(rounding):
        with localcontext() as c:
            c.prec=prec;c.rounding=rounding;c.Emin=-999999999;c.Emax=999999999
            return Decimal(num)/Decimal(den)
    pl,pu=calc(ROUND_FLOOR),calc(ROUND_CEILING)
    with localcontext() as c:
        c.prec=prec;c.Emin=-999999999;c.Emax=999999999
        c.rounding=ROUND_FLOOR;fl=(1-pu)**cap
        c.rounding=ROUND_CEILING;fu=(1-pl)**cap
        c.rounding=ROUND_FLOOR;cl=1-fu
        c.rounding=ROUND_CEILING;cu=1-fl
    return {'p':[str(pl),str(pu)],'cap_failure':[str(fl),str(fu)],'cap':[str(cl),str(cu)]}
def product_interval(xs,field,prec=100):
    out=[]
    for endpoint,rounding in [(0,ROUND_FLOOR),(1,ROUND_CEILING)]:
        with localcontext() as c:
            c.prec=prec;c.rounding=rounding;c.Emin=-999999999;c.Emax=999999999
            v=Decimal(1)
            for x in xs:v*=Decimal(x[field][endpoint])
            out.append(str(v))
    return out
