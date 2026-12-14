"""Small exact LLL on the row basis for six successive PM states.
No floating point is involved. The search only needs a compact basis, so
reducedness affects speed but never completeness.
"""
from fractions import Fraction as Q

def dot(a,b):
    return sum(x*y for x,y in zip(a,b))

def subtract(a,b,m):
    return [x-y*m for x,y in zip(a,b)]

def gram(b):
    stars=[]
    mu=[]
    norms=[]
    for row in b:
        v=row[:]
        m=[]
        for r,q in zip(stars,norms):
            t=Q(dot(row,r),q)
            m.append(t)
            v=subtract(v,r,t)
        stars.append(v)
        mu.append(m)
        norms.append(dot(v,v))
    return mu,norms

def reduce_basis(b):
    k=1
    while k<len(b):
        mu,norms=gram(b)
        for i in reversed(range(k)):
            t=round(mu[k][i])
            if t:
                b[k]=subtract(b[k],b[i],t)
                mu,norms=gram(b)
        if norms[k]>=(Q(99,100)-mu[k][k-1]**2)*norms[k-1]:
            k+=1
        else:
            b[k],b[k-1]=b[k-1],b[k]
            k=max(1,k-1)
    return b

def lattice(a=16807,p=2147483647,n=6,offsets=None):
    if offsets is None:
        offsets=range(n)
    multiples=[pow(a,i,p) for i in offsets[:n]]
    assert len(multiples)==n and multiples[0]==1
    b=[multiples[:]]
    b+=[[p*(i==j) for i in range(n)] for j in range(1,n)]
    b=reduce_basis(b)
    # Right half becomes p * B^{-1}. Certify both determinant and inverse.
    m=[r+[p*(j==i) for j in range(n)] for i,r in enumerate(b)]
    det=1
    for i in range(n):
        k=next(k for k in range(i,n) if m[k][i])
        if i!=k:
            det*=-1
            m[i],m[k]=m[k],m[i]
        det*=m[i][i]
        m[i]=[Q(x,m[i][i]) for x in m[i]]
        for k in range(n):
            if k!=i:
                m[k]=subtract(m[k],m[i],m[k][i])
    assert abs(det)==p**(n-1)
    c=[[int(x) for x in r[n:]] for r in m]
    for i,r in enumerate(b):
        assert all((r[0]*mu-v)%p==0 for mu,v in zip(multiples,r))
        assert [dot(r,col) for col in zip(*c)]==[p*(i==j) for j in range(n)]
    return b,c

if __name__=='__main__':print(lattice())
