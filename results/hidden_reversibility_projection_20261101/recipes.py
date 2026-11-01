"""Frozen exhaustive core and eight literal boundary recipes; no research inputs."""
from fractions import Fraction as F
from itertools import product

def fs(x):
    x=F(x); return str(x.numerator)+'/'+str(x.denominator)

def model(mid,P,rho,g=None,e=None,pi=None,theta=None):
    n=len(P)
    return dict(id=mid,P=[[fs(v) for v in row] for row in P],
                rho=[fs(v) for v in rho],pi=[fs(v) for v in (pi or rho)],
                kind='state' if e is None else 'edge',g=g,e=e,
                theta=list(range(n)) if theta is None else theta)

def core():
    for n in (2,3):
        upper=[(i,j) for i in range(n) for j in range(i,n)]
        for mask in product((0,1),repeat=len(upper)):
            W=[[0]*n for _ in range(n)]
            for (i,j),v in zip(upper,mask): W[i][j]=W[j][i]=v
            d=[sum(row) for row in W]
            if not all(d): continue
            P=[[F(v,d[i]) for v in row] for i,row in enumerate(W)]
            pi=[F(v,sum(d)) for v in d]
            for g in product((0,1),repeat=n):
                mid='C'+str(n)+'_'+''.join(map(str,mask))+'_'+''.join(map(str,g))
                yield model(mid,P,pi,list(g))

def boundaries():
    P=[[F(1,2)]*2 for _ in range(2)]; pi=[F(1,2)]*2
    yield model('R1_reset',P,[1,0],[0,1],pi=pi)
    yield model('R2_reset_hidden',P,[1,0],[0,0],pi=pi)
    P=[[0,F(1,3),F(1,3),F(1,3)],[1,0,0,0],[1,0,0,0],[1,0,0,0]]
    pi=[F(1,2)]+[F(1,6)]*3
    e=[[0]*4 for _ in range(4)]
    for j,a,b in ((1,0,0),(2,0,1),(3,1,1)): e[0][j]=a; e[j][0]=b
    yield model('R3_edge',P,pi,e=e)
    e=[[0]*4 for _ in range(4)]
    for j,a in ((1,0),(2,0),(3,1)): e[0][j]=e[j][0]=a
    yield model('R4_edge_even',P,pi,e=e)
    c=[0,0,1,0,1,1]; P=[[int(j==(i+1)%6) for j in range(6)] for i in range(6)]
    yield model('R5_odd',P,[F(1,6)]*6,c,theta=[(-i)%6 for i in range(6)])
    yield model('R6_directed',P,[F(1,6)]*6,c)
    P=[[0]*12 for _ in range(12)]; rho=[0]*12; g=[]
    for r in range(6):
        for x in range(2):
            i=2*r+x; P[i][2*((r+1)%6)+(x^c[(r+1)%6]^c[r])]=1
            rho[i]=F(int(x==c[r]),6); g.append(x)
    yield model('R7_correlated',P,rho,g)
    P=[[0]*12 for _ in range(12)]; g=[]
    for k in range(2):
        for x in range(6):
            P[6*k+x][6*k+(x+(1 if k==0 else -1))%6]=1
            g.append(c[x if k==0 else (-x)%6])
    yield model('R8_persistent',P,[F(1,12)]*12,g)

def words():
    for length in range(5):
        for w in product('01',repeat=length): yield ''.join(w) or '~'

def reverse(w): return w[::-1] if w!='~' else '~'
