#!/usr/bin/env python3
"""Independently translate the published menu into fixed right actions."""
from controls543 import comp, inv

def identity(n):return tuple(range(n))
def power(p,k):
    if k<0:return power(inv(p),-k)
    out=identity(len(p))
    for _ in range(k):out=comp(out,p)
    return out

def cycle(n,seq):
    p=list(range(n))
    for a,b in zip(seq,seq[1:]+seq[:1]):p[a]=b
    return tuple(p)

def rail(name,a):
    n=41; ident=identity(n)
    if name=='PN41':
        p=ident
        for t in range(12):
            q=list(ident)
            for j in range(t%2,40,2):
                if (j//2)%3 != (a//(3**(t%3)))%3:q[j],q[j+1]=q[j+1],q[j]
            p=comp(p,tuple(q))
        return p
    if name=='JUG3':return comp(power(cycle(n,list(range(41))),11*(a%3)),power(cycle(n,list(range(24,41))),a//3))
    if name=='BRAID':return comp(power(cycle(n,list(range(21))),a+1),power(cycle(n,list(range(20,41))),(a+1)**2))
    if name=='THROAT':
        p=cycle(n,list(range(31)));q=cycle(n,list(range(37)));k=a+1
        return comp(comp(comp(power(p,k),power(q,k)),power(p,-k)),power(q,-k))
    if name=='WARD40':
        out=[]
        for i in range(41):
            if i==40:out.append(i);continue
            x,y=divmod(i,8);x=(x+(a+1)*y*y+a)%5;y=(y+(a+3)*x*x+a)%8;x=(x+(a+5)*y+a*a)%5
            out.append(8*x+y)
        return tuple(out)
    if name=='HUNT41':return power(cycle(n,list(range(0,41,2))+list(range(39,0,-2))),a+1)
    if name=='CREASE':
        p=ident
        for t in range(3):
            lo=41*t//7;hi=41-41*(2-t)//7;width=hi-lo;hinge=((a//3**t)%3)*(width//3)%width
            q=list(ident)
            for i in range(lo,hi):q[i]=lo+(hinge-(i-lo))%width
            p=comp(p,tuple(q))
        return p
    if name=='COR30':return power(cycle(n,list(range(30))),a)
    raise ValueError(name)

def qmul(a,b):
    # q encoded 0..3 as +1,+i,+j,+k, 4..7 their negatives
    x=a%4;y=b%4; sign=(a//4)^(b//4)
    table=((0,1,2,3),(1,4,3,6),(2,7,4,1),(3,2,5,4))
    z=table[x][y];return (z%4)+4*(sign^(z//4))

def actions(name,A):
    n=83
    if name in ('PN41','JUG3','BRAID','THROAT','WARD40','HUNT41','CREASE','COR30'):
        us=[]
        for a in range(A):
            t=rail(name,a);ti=inv(t);p=list(range(n))
            for i in range(41):p[2*i]=2*t[i];p[2*i+1]=2*ti[i]+1
            us.append(tuple((x+1)%83 for x in p))
        return us,tuple(2*a for a in range(A))
    if name=='D41':
        us=[]
        for a in range(A):
            us.append(tuple([2*((x+((-1)**p)*a)%41)+(p^1) for x in range(41) for p in range(2)]+[82]))
        return us,tuple(2*a for a in range(A))
    if name=='Q80':
        us=[];readers=[]
        for a in range(A):
            q=(a%4)+4*((a//4)%2);c=1+2*(a//8)
            us.append(tuple([10*qmul(x,q)+(y+c)%10 for x in range(8) for y in range(10)]+[80,81,82]));readers.append(10*(a%8)+2*(a//8))
        return us,tuple(readers)
    if name=='ADD83':
        steps=[1+(a+1)**3%82 for a in range(A)]
        return [tuple((i+s)%83 for i in range(83)) for s in steps],tuple(steps)
    if name=='AFF83':
        us=[]
        for a in range(A):
            alpha=pow(2,a+1,83); banned={(a-alpha*b)%83 for b in range(A)}; beta=(a+1)**3%83
            while beta in banned:beta=(beta+1)%83
            us.append(tuple((alpha*i+beta)%83 for i in range(83)))
        return us,tuple(range(A))
    raise ValueError(name)

def validate(u,r):
    n=len(u[0]);assert len(set(r))==len(r)
    for a,p in enumerate(u):
        assert sorted(p)==list(range(n))
        assert all(p[x]!=r[a] for x in r)

if __name__=='__main__':
    for name in ('PN41','JUG3','BRAID','THROAT','WARD40','HUNT41','CREASE','COR30','D41','Q80','ADD83','AFF83'):
        for A in (27,30):
            u,r=actions(name,A);validate(u,r)
    print('24 menu action/reader legality checks pass')
