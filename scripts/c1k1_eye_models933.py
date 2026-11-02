"""Stage4 synthetic-only M1/A3 literal forward machines and inverse controls."""
from c1k1_eye_common933 import *
import itertools
MATRICES=[x for x in itertools.product(range(3),repeat=4) if (x[0]*x[3]-x[1]*x[2])%3==1]
PAIRS=[(p,q) for p in range(29) for q in range(29) if (p,q)!=(0,0)]
def draw_key(model,rng):
    if model=='M1':return [rng.randrange(24),rng.randrange(3),rng.randrange(1,83),rng.randrange(83)]
    return [*rng.choice(PAIRS),rng.randrange(1,83),rng.randrange(83)]
def initial(model,key):
    if model=='M1':
        assert key[0] in range(24) and key[1] in range(3)
        return (*MATRICES[key[0]],key[1])
    assert tuple(key[:2]) in PAIRS
    return tuple(key[:2])
def forward_step(model,state,previous,a):
    assert 0<=a<27
    if model=='M1':
        A,B,C,D,H=state;x,y,z=a%3,a//3%3,a//9
        b=(A*x+B*y)%3+3*((C*x+D*y)%3)+9*((z+H)%3)
        tag=(A+D)%3;rotation=A+3*B+9*C+27*D
        # V(y)M, then U(x) times the result.
        C1,D1=(y*A+C)%3,(y*B+D)%3
        state=((A+x*C1)%3,(B+x*D1)%3,C1,D1,(H+z)%3)
    else:
        p,q=state;b=(a+(p+q)%27)%27;tag=p%3;rotation=q
        state=(q,(p+(a+1)*q)%29)
        assert state!=(0,0)
    rank=(3*b+tag+rotation)%82
    return rank+int(rank>=previous),state
def encode(model,key,plaintext):
    m,h=key[-2:];assert 1<=m<83 and 0<=h<83
    out=[]
    for body in plaintext:
        state=initial(model,key);previous=82;wire=[]
        for a in body:
            previous,state=forward_step(model,state,previous,a);wire.append((m*previous+h)%83)
        out.append(wire)
    return out
def inverse(model,key,cipher,literal=False):
    """Literal mode tries27next symbols; algebraic mode independently undoes tags/state."""
    m,h=key[-2:];mi=pow(m,-1,83);out=[]
    for body in cipher:
        state=initial(model,key);previous=82;plain=[]
        for c in body:
            y=(c-h)*mi%83
            if y==previous:return None
            if literal:
                hits=[]
                for a in range(27):
                    emitted,nxt=forward_step(model,state,previous,a)
                    if emitted==y:hits.append((a,nxt))
                if len(hits)!=1:return None
                a,state=hits[0]
            elif model=='M1':
                A,B,C,D,H=state
                code=(y-int(y>previous)-(A+3*B+9*C+27*D))%82
                if code>80 or code%3!=(A+D)%3:return None
                b=code//3;s,t,z=b%3,b//3%3,b//9
                x=(D*s-B*t)%3;y0=(-C*s+A*t)%3;z=(z-H)%3
                a=x+3*y0+9*z
                # Explicit left multiplication by [[1+xy,x],[y,1]].
                state=(((1+x*y0)*A+x*C)%3,((1+x*y0)*B+x*D)%3,
                       (y0*A+C)%3,(y0*B+D)%3,(H+z)%3)
            else:
                p,q=state;code=(y-int(y>previous)-q)%82
                if code>80 or code%3!=p%3:return None
                a=(code//3-(p+q)%27)%27
                state=(q,(p+(a+1)*q)%29)
                if state==(0,0):raise AssertionError('nonzero pair invariant')
            plain.append(a);previous=y
        out.append(plain)
    return out
