"""Independent site actions. compose(p,q)(i)=p(q(i)); updates D <- D U."""
import numpy as np
from functools import lru_cache

N=83
IDS=['PN41','JUG3','BRAID','THROAT','WARD40','HUNT41','CREASE','COR30','D41','Q80','ADD83','AFF83']
def compose(p,q): return [p[x] for x in q]
def inv(p):
    q=[0]*len(p)
    for i,x in enumerate(p): q[x]=i
    return q
def power(p,n):
    if n<0: return power(inv(p),-n)
    z=list(range(len(p)))
    while n:
        if n&1: z=compose(z,p)
        p=compose(p,p); n//=2
    return z
def cycle(indices,n=41):
    p=list(range(n))
    for i,x in enumerate(indices): p[x]=indices[(i+1)%len(indices)]
    return p

def rail(name,a):
    ident=list(range(41))
    if name=='PN41':
        z=ident
        for t in range(12):
            p=ident.copy()
            for j in range(t%2,40,2):
                if (j//2)%3 != (a//(3**(t%3)))%3: p[j],p[j+1]=p[j+1],p[j]
            z=compose(z,p)
        return z
    if name=='WARD40':
        p=[]
        for i in range(41):
            if i==40: p.append(i); continue
            x,y=divmod(i,8)
            x=(x+(a+1)*y*y+a)%5
            y=(y+(a+3)*x*x+a)%8
            x=(x+(a+5)*y+a*a)%5
            p.append(8*x+y)
        return p
    if name=='CREASE':
        z=ident
        for t in range(3):
            lo=41*t//7; hi=41-41*(2-t)//7; w=hi-lo
            hinge=((a//(3**t))%3)*(w//3)%w
            p=ident.copy()
            for i in range(lo,hi): p[i]=lo+(hinge-(i-lo))%w
            z=compose(z,p)
        return z
    if name=='COR30': return power(cycle(list(range(30))),a)
    if name=='HUNT41': return power(cycle(list(range(0,41,2))+list(range(39,0,-2))),a+1)
    if name=='JUG3':
        p=cycle(list(range(41)));q=cycle(list(range(24,41)))
        return compose(power(p,11*(a%3)),power(q,a//3))
    if name=='BRAID':
        p=cycle(list(range(21)));q=cycle(list(range(20,41)))
        return compose(power(p,a+1),power(q,(a+1)**2))
    if name=='THROAT':
        p=cycle(list(range(31)));q=cycle(list(range(37)));n=a+1
        return compose(compose(compose(power(p,n),power(q,n)),power(p,-n)),power(q,-n))
    raise ValueError(name)

def qmul(x,y):
    sx=-1 if x>=4 else 1; sy=-1 if y>=4 else 1
    x%=4;y%=4
    if x==0: z=y
    elif y==0: z=x
    elif x==y: z=0; sx=-sx
    else:
        z=6-x-y
        if (x,y) not in [(1,2),(2,3),(3,1)]: sx=-sx
    return z+(4 if sx*sy<0 else 0)

@lru_cache(None)
def build(name,A):
    if name in IDS[:8]:
        readers=[2*a for a in range(A)]; actions=[]
        for a in range(A):
            t=rail(name,a); ti=inv(t); lift=list(range(83))
            for i in range(41): lift[2*i]=2*t[i];lift[2*i+1]=2*ti[i]+1
            actions.append([(x+1)%83 for x in lift])
    elif name=='D41':
        readers=[2*a for a in range(A)];actions=[]
        for a in range(A):
            actions.append([2*((a-x)%41)+(1-p) for x in range(41) for p in range(2)]+[82])
    elif name=='Q80':
        readers=[10*(a%8)+2*(a//8) for a in range(A)];actions=[]
        for a in range(A):
            uq=a%4+4*((a//4)%2);uc=1+2*(a//8)
            actions.append([10*qmul(uq,q)+(uc+c)%10 for q in range(8) for c in range(10)]+[80,81,82])
    elif name=='ADD83':
        # Reindex emission after increment as a reader offset before the update.
        readers=[1+(a+1)**3%82 for a in range(A)]
        actions=[[(i+1+(a+1)**3%82)%83 for i in range(83)] for a in range(A)]
    elif name=='AFF83':
        readers=list(range(A));actions=[]
        for a in range(A):
            alpha=pow(2,a+1,83); forbidden={(a-alpha*b)%83 for b in range(A)}
            beta=next(((a+1)**3+j)%83 for j in range(83) if ((a+1)**3+j)%83 not in forbidden)
            actions.append([(alpha*i+beta)%83 for i in range(83)])
    else: raise ValueError(name)
    assert all(sorted(u)==list(range(83)) for u in actions)
    return np.array(actions,dtype=np.intp),np.array(readers,dtype=np.intp)
