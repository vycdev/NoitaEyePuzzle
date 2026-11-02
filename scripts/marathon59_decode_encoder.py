"""Forward constructors only. Native inverse and replay do not import these."""
from marathon59_decode_common import *

def trits(phase):
    return [(phase//(3**i)) % 3 for i in range(9)]

def loom_step(x, a, fault=False):
    x = x.copy()
    for i in range(3):
        x[3*i+i if not fault else (3*i+i+1)%9] = (
            x[3*i+i if not fault else (3*i+i+1)%9]+(a//3**i)%3)%3
    for j in [0,3,6]:
        x[j] = (x[j]+x[j+1])%3
        x[j+1] = (x[j+1]+x[j+2])%3
        x[j+2] = (x[j+2]+x[j])%3
    return [x[3*c+r] for r in range(3) for c in range(3)]

def internal_body(model, key, body, fault=False):
    prev = 82
    out = []
    if model == 'C1':
        u,v,carry,_,_ = key
        for i,a in enumerate(body):
            total = u*a+v+carry
            prev = (prev+1+total%27)%83
            out.append(prev)
            carry = total//27
            if fault and i == 1:
                carry = (carry+1)%27
    else:
        phase,_,_ = key
        x = trits(phase)
        for i,a in enumerate(body):
            digits = [((a//(3**j))%3+x[j])%3 for j in range(3)]
            b = sum(d*3**j for j,d in enumerate(digits))
            q = 3*b+(x[3]+2*x[4]+x[5])%3
            rotate = x[6]+3*x[7]+9*x[8]
            rank = (q+rotate)%82
            prev = rank+int(rank>=prev)
            out.append(prev)
            x = loom_step(x,a,fault and i==1)
    return out

def encode(model, key, plaintext, fault=False):
    m,h = key[-2:]
    return [[(m*y+h)%83 for y in internal_body(model,key,body,fault)]
            for body in plaintext]

def draw_key(model, rng):
    if model == 'C1':
        return [rng.choice([u for u in range(1,27) if math.gcd(u,27)==1]),
                rng.randrange(27),rng.randrange(27),rng.randrange(1,83),rng.randrange(83)]
    return [rng.randrange(3**9),rng.randrange(1,83),rng.randrange(83)]
