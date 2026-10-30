"""Independent literal transcription of the shared step 426 scaled geometry."""
from math import gcd
FAMILIES = ('DS','FL','IC','GS','ZW','OR','AP','NT','DB','SA')

def inv(p):
    q=[0]*len(p)
    for i,x in enumerate(p): q[x]=i
    return q

def repaired(seq,m):
    out=[]
    for x in seq:
        x%=m
        while x in out: x=(x+1)%m
        out.append(x)
    return out

def geometry(f,n,a,hi,b):
    m=(n-1)//2; h=5*a % m
    p=list(range(n))
    def turn(indices,reverse=False):
        if reverse: indices=indices[::-1]
        before=[p[i] for i in indices]
        for j,i in enumerate(indices): p[i]=before[(j+1)%len(indices)]
    def tri(v,rail,reverse=False):
        turn([2*x+rail for x in repaired(v,m)],reverse)
    modules=min(2 if hi else 1,m//3)
    if f=='DS':
        for j in range(modules):
            for r in range(2): tri([h+11*j,h+11*j+1,h+11*j+4],r)
    elif f=='FL':
        lines=((0,1,3),(1,2,4),(2,3,5),(3,4,6),(4,5,0),(5,6,1),(6,0,2))
        for j in range(2 if hi else 1):
            for r in range(2): tri([x+7*(h//7) for x in lines[(a+j)%7]],r,r==1)
    elif f=='IC':
        for r in range(2):
            vs=[[h,h+1,h+2],[h+2,h+3,h+4]]
            if r: vs.reverse()
            for v in vs[:2 if hi else 1]: tri(v,r,r==1)
    elif f in ('GS','DB'):
        offsets=[0,1,4,9,15,22,32,34] if f=='GS' else list(range(8))
        v=repaired([h+x for x in offsets[:min(8 if hi else 4,2*(m//2))]],m)
        for r in range(2):
            for j in range(0,len(v),2):
                x,y=2*v[j]+r,2*v[j+1]+r; p[x],p[y]=p[y],p[x]
    elif f=='ZW':
        for j in range(modules):
            x=(a*a+3*a+13*j)%m
            tri([x,2*x+1,-3*x-1],0)
            tri([-x,-2*x-1,3*x+1],1,True)
    elif f in ('OR','AP','SA'):
        size=min(5 if hi else 3,m); at=h if f=='SA' else 0
        for r in range(2): turn([2*((at+j)%m)+r for j in range(size)],f=='OR' and r==1)
    elif f=='NT':
        for j in range(modules):
            for r in range(2): tri([h+3*j,h+3*j+1,h+3*j+2],r)
    else: raise ValueError(f)
    d=m-1 if b else 1
    while d>1 and gcd(d,m)!=1: d-=1
    order=[]
    for i in range(m): order.extend((2*i,2*((d*i)%m)+1))
    order.extend(range(2*m,n))
    q=[0]*n
    for i,x in enumerate(order): q[x]=order[(i+1)%n]
    return p,q

def bank(f,n,hi,b):
    actions=[]
    for a in range(3):
        g,q=geometry(f,n,a,hi,b)
        t=list(range(n)) if a==0 else g if a==1 else inv(g)
        actions.append([q[t[x]] for x in range(n)])
    return actions

if __name__=='__main__':
    bad=[]
    for f in FAMILIES:
        for hi in range(2):
            for b in range(2):
                for n in (7,8,9):
                    u=bank(f,n,hi,b)
                    for a in range(3):
                        if sorted(u[a])!=list(range(n)): bad.append((f,n,hi,b,a,'permutation'))
                        if 2*a in [u[a][r] for r in (0,2,4)]: bad.append((f,n,hi,b,a,'no-double'))
    print('cells=120 bad=',bad)
