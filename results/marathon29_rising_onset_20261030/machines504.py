"""Frozen concrete menu. These functions construct actions, never plaintext."""
import math
import numpy as np

DECK_IDS=('PN41','JUG3','BRAID','THROAT','WARD40','HUNT41','CREASE','COR30')
REGISTER_IDS=('D41','Q80','ADD83','AFF83')
IDS=DECK_IDS+REGISTER_IDS

def identity(n):return np.arange(n,dtype=np.int64)
def compose(p,q):return p[q]
def power(p,k):
    if k<0:p=np.argsort(p);k=-k
    q=identity(len(p))
    while k:
        if k&1:q=q[p]
        p=p[p];k//=2
    return q

def cycle(n,sites):
    p=identity(n)
    for a,b in zip(sites,sites[1:]+sites[:1]):p[a]=b
    return p

def rail_action(name,a,m=41):
    """Permutations of one rail; the other rail is the inverse."""
    p=identity(m)
    if name=='PN41':
        # Three ternary place digits; twelve alternating matching layers.
        for t in range(12):
            digit=(a//(3**(t%3)))%3
            q=identity(m)
            for j in range(t%2,m-1,2):
                if (j//2)%3!=digit:q[j],q[j+1]=q[j+1],q[j]
            p=p[q]
    elif name=='JUG3':
        # Unequal piles: a three-pile cut (11 sites), plus a 17-site throw.
        P=cycle(m,list(range(m)));Q=cycle(m,list(range(m-17,m)))
        p=compose(power(P,11*(a%3)),power(Q,a//3))
    elif name=='BRAID':
        # Two return heights overlap at exactly one landing berth.
        h=(m+1)//2;P=cycle(m,list(range(h)));Q=cycle(m,list(range(h-1,m)))
        p=compose(power(P,a+1),power(Q,(a+1)**2))
    elif name=='THROAT':
        # Nested throat rotations, followed by their inverse return strokes.
        P=cycle(m,list(range(max(3,m-10))));Q=cycle(m,list(range(max(4,m-4))))
        p=compose(compose(compose(power(P,a+1),power(Q,a+1)),power(P,-a-1)),power(Q,-a-1))
    elif name=='WARD40':
        # 5 by 8 three-shear fence; terminal rail site is fixed.
        if m!=41: # declared toy analogue: 2 by floor(m/2), remainder fixed
            L=2;R=m//2
        else:L=5;R=8
        for x in range(L):
            for y in range(R):
                xx=(x+(a+1)*y*y+a)%L
                yy=(y+(a+3)*xx*xx+a)%R
                xxx=(xx+(a+5)*yy+a*a)%L
                p[x*R+y]=xxx*R+yy
    elif name=='HUNT41':
        order=list(range(0,m,2))+list(range(1,m,2))[::-1]
        p=power(cycle(m,order),a+1)
    elif name=='CREASE':
        # Three different overlapping folds, crease positions carry base-3 digits.
        for t in range(3):
            digit=(a//3**t)%3
            lo=(t*m)//7;hi=m-((2-t)*m)//7
            q=identity(m);width=hi-lo
            hinge=(digit*(width//3))%width
            for x in range(width):q[lo+x]=lo+(hinge-x)%width
            p=p[q]
    elif name=='COR30':
        w=min(30,m)
        p=power(cycle(m,list(range(w))),a)
    else:raise ValueError(name)
    assert sorted(p.tolist())==list(range(m))
    return p

def quaternion(q,r):
    # Codes 0..3 = 1,i,j,k; 4..7 = their negatives.
    table=((0,1,2,3),(1,4,3,6),(2,7,4,1),(3,2,5,4))
    z=table[q%4][r%4]
    return z^((q//4^r//4)*4)

def multiply(name,g,h):
    if name=='D41':
        x,p=g%41,g//41;y,q=h%41,h//41
        return (x+(-1 if p else 1)*y)%41+41*(p^q)
    if name=='Q80':
        q,c=g%8,g//8;r,d=h%8,h//8
        return quaternion(q,r)+8*((c+d)%10)
    raise ValueError(name)

def key(name,A,N=83):
    if name in DECK_IDS:
        m=(N-1)//2
        r=np.arange(A,dtype=int)*2
        assert r[-1]<2*m
        U=[]
        for a in range(A):
            q=rail_action(name,a,m);z=identity(N)
            z[0:2*m:2]=2*q;z[1:2*m:2]=2*np.argsort(q)+1
            U.append((z+1)%N)
        return dict(id=name,N=N,A=A,read=r.tolist(),actions=np.array(U).tolist(),implementation='deck')
    assert N==83
    if name in ('D41','Q80'):
        order=82 if name=='D41' else 80
        readers=list(range(A)) if name=='D41' else [a%8+16*(a//8) for a in range(A)]
        updates=[a+41 for a in range(A)] if name=='D41' else [((a%4)+4*((a//4)%2))+8*(1+2*(a//8)) for a in range(A)]
        U=[]
        for u in updates:
            z=identity(N)
            for g in range(order):z[g]=multiply(name,u,g)
            U.append(z.tolist())
        return dict(id=name,N=N,A=A,read=readers,actions=U,updates=updates,group_order=order,implementation='register')
    r=list(range(A));U=[]
    for a in range(A):
        if name=='ADD83':alpha=1;beta=1+(a+1)**3%82
        elif name=='AFF83':
            alpha=pow(2,a+1,83)
            banned={(x-alpha*b)%83 for x in [a] for b in range(A)}
            beta=next(z for z in ((a+1)**3+j for j in range(83)) if z%83 not in banned)%83
        else:raise ValueError(name)
        U.append(((alpha*identity(N)+beta)%N).tolist())
    if name=='ADD83':r=[1+(a+1)**3%82 for a in range(A)]
    return dict(id=name,N=N,A=A,read=r,actions=U,implementation='register')

def validate(k):
    U=np.array(k['actions']);r=np.array(k['read']);N=k['N'];A=k['A']
    assert len(set(r))==A,'injective reader bank'
    assert all(sorted(u)==list(range(N)) for u in U)
    doubles=[(a,b) for a in range(A) for b in range(A) if U[a,r[b]]==r[a]]
    return dict(injective=True,permutations=True,universal_doubles=len(doubles),double_witnesses=doubles[:3])
