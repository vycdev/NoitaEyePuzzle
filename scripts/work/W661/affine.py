"""Generate Bézout certificates including the noninvertible part."""
import json
from time import perf_counter
from binary import deg,mul,rem
from packet import load,menu,rng
from run import OUT


def bezout(v):
    g = 0
    coeff = [0]*len(v)
    for i,x in enumerate(v):
        a,b,c,d = 1,0,0,1
        while x:
            if deg(g)<deg(x):
                g,x = x,g
                a,c = c,a
                b,d = d,b
            if not x:
                break
            j = deg(g)-deg(x)
            g ^= x<<j
            a ^= c<<j
            b ^= d<<j
        coeff = [mul(a,y) for y in coeff]
        coeff[i] = b
        if g==1:
            break
    ans = 0
    for p,q in zip(v,coeff):
        ans ^= mul(p,q)
        assert not rem(p,g)
    assert ans==g
    return g,coeff


def certificate(bits,w):
    n = min(map(len,bits))
    dif = {(len(b)-n)//w:int(b,2) for b in bits}
    u = dif[0]
    h = (dif[4]^u)^((dif[3]^u)<<w)
    res = [v^u^mul(h,sum(1<<(w*j) for j in range(delta))) for delta,v in dif.items()]
    g,coeff = bezout(res)
    return g,coeff,h


def trace(bits,dim,u,b,s=0):
    mask = (1<<dim)-1
    for z in bits:
        s = ((s<<1)&mask)^b^(u if z=='1' else 0)
    return s


def witness(bits,k,w,h):
    if not k:
        return None
    # In a short shift register every input eventually erases the bias-free
    # initial state. If only the shortest record differs, use a longer delay.
    if len({x[-k:] for x in bits})==1:
        dim,u,b = k,1,0
    else:
        n = min(map(len,bits))
        dim,u,b = n+k,1<<n,0
        for j in range(k):
            if (h^mul(b,(1<<w)-1))>>j&1:
                b ^= 1<<j
    ends = {trace(x,dim,u,b) for x in bits}
    assert len(ends)==1 and (u<<k)>=(1<<dim) and (u<<(k-1))<(1<<dim)
    return dict(dim=dim,input=hex(u),bias=hex(b),end=hex(ends.pop()))


def controls():
    for k in range(1,17):
        R = rng('affine',k)
        w = [7,9][k%2]
        lens = [w*i for i in [8,12,27,11,46,33,28,29,23]]
        dim = k+3
        u,b,s = 8,R.randrange(1,1<<dim),R.randrange(1,1<<dim)
        suffix = format(R.getrandbits(k),f'0{k}b')
        bits = [format(R.getrandbits(n-k),f'0{n-k}b')+suffix for n in lens]
        # Ensure a disagreement at the next bit among two longer panels.
        for i in (1,2):
            bits[i] = bits[i][:-(k+1)]+str(i%2)+suffix
        assert len({trace(x,dim,u,b,s) for x in bits})==1
        g,_,h = certificate(bits,w)
        assert g%(1<<k)==0 and g%(2<<k)!=0
        assert witness(bits,k,w,h)
    return 16


if __name__=='__main__':
    start = perf_counter()
    out = {'controls':controls(),'arms':{}}
    _,rows = load()
    for name,bits in menu(rows):
        if 'rank' in name:
            continue
        w = 9 if 'digits' in name else 7
        g,coef,h = certificate(bits,w)
        assert g==1<<deg(g)
        out['arms'][name] = dict(k=deg(g),weights=[hex(x) for x in coef],
                                witness=witness(bits,deg(g),w,h))
        print(name,deg(g),out['arms'][name]['witness'])
    out['seconds'] = perf_counter()-start
    (OUT/'affine.json').write_text(json.dumps(out,indent=2)+'\n')
