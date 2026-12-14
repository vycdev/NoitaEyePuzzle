"""Finite conjugacy audit, synthetic pencil controls and nilpotent replay."""
from itertools import product
from run import *

def mul(m,n,p):
    a,b,c,d=m
    e,f,g,h=n
    return ((a*e+b*g)%p,(a*f+b*h)%p,(c*e+d*g)%p,(c*f+d*h)%p)

def adj(m):
    a,b,c,d=m
    return d,-b,-c,a

def norm(m,p):
    k=pow(next(x for x in m if x%p),-1,p)
    return tuple(x*k%p for x in m)

def det(m,p):
    a,b,c,d=m
    return (a*d-b*c)%p

def reps(p,ext=True):
    for c in range(1,p):
        for b in range(p):
            if c==1 or not b:yield 0,(c,b,0,0,0,0),(c,b,0,1),(0,1,0,0)
            yield 1,(c,b,0,0,0,0),(b,c,1,0),(0,1,0,0)
    if not ext:return
    v={(r*r+s*s)%p:(r,s) for r,s in product(range(p),repeat=2)}
    for d,e in product(range(p),range(1,p//2+1)):
        for r,s in [(j,1) for j in range(p)]+[(1,0),(0,0)]:
            for n,(f,g) in v.items():
                if n==(r*r+s*s)%p or (not(r or s) and n not in (1,p-1)):continue
                yield 2,(d,e,r,s,f,g),((r+f)%p,(g-s)%p,(s+g)%p,(r-f)%p),(d,-e,e,d)

def exhaustive(p):
    mats=list(product(range(p),repeat=4))
    group=[m for m in mats if det(m,p) and norm(m,p)==m]
    allowed={m for m in mats if any(m) and all(det(((1+x*m[0]),x*m[1],x*m[2],1+x*m[3]),p) for x in range(p))}
    seen=set()
    for _,_,a,d in reps(p):
        for g in group:
            scale=pow(det(g,p),-1,p)
            t=tuple(k*scale%p for k in mul(mul(g,d,p),adj(g),p))
            assert t in allowed
            seen.add((norm(mul(mul(g,a,p),adj(g),p),p),t))
    assert len(seen)==len(group)*len(allowed)
    return len(seen)

def table(p,a,d):
    def val(m,h):
        u,v,w,z=m
        n,k=(u,w) if h==p else (u*h+v,w*h+z)
        return n*pow(k,-1,p)%p if k%p else p
    b=mul(d,a,p)
    return [[val([u+x*v for u,v in zip(a,b)],h) for h in range(p+1)] for x in range(p)]

def direct(w,t,h):
    for x in w:h=t[x][h]
    return h

def controls(i,p=7):
    r=rng('pencil',i)
    options=list(reps(p))
    branch=i%3
    k,param,a,d=r.choice([v for v in options if v[0]==branch])
    start=r.randrange(p+(k!=0))
    y=r.randrange(p+(k!=0))
    tab=table(p,a,d)
    words=[]
    for j in range(9):
        for _ in range(500):
            w=[r.randrange(p) for _ in range(j+3)]
            if direct(w,tab,start)==y:break
        else:raise ValueError
        words.append(w)
    expected=set()
    for k,arg,a,d in options:
        t=table(p,a,d)
        for flip in range(2):
            for h in range(p+(k!=0)):
                ends={direct(w[::1-2*flip],t,h) for w in words}
                if len(ends)==1:expected.add((k,flip,*arg,h,ends.pop()))
    assert (branch,0,*param,start,y) in expected
    lines=subprocess.check_output([TMP/'tiny'],input=common.wire(words),text=True).splitlines()
    actual=[tuple(map(int,l.split()[1:])) for l in lines if l.startswith('hit')]
    assert len(actual)==len(expected) and set(actual)==expected
    return len(expected)

def nilpotent(s):
    # Recover starts from ends using a separate fractional recurrence.
    counts=[[[0]*9 for _ in range(2)] for _ in range(2)]
    inverse=[0]+[pow(i,-1,83) for i in range(1,83)]
    for k,(c,b,*_),_,_ in reps(83,False):
        for flip in range(2):
            ends=set(range(83+k))
            for j,w in enumerate(s):
                a0,b0,c0,d0=1,0,0,1
                for x in w[::2*flip-1]:
                    if k:
                        a0,b0,c0,d0=c*c0%83,c*d0%83,(a0-(x+b)*c0)%83,(b0-(x+b)*d0)%83
                    else:
                        a0,b0=a0*inverse[c]%83,(b0-x-b)*inverse[c]%83
                def pre(y):
                    u,v=(a0,c0) if y==83 else (a0*y+b0,(c0*y+d0)%83)
                    return u*inverse[v]%83 if v else 83
                if not j:initial={y:pre(y) for y in ends}
                else:ends={y for y in ends if pre(y)==initial[y]}
                counts[k][flip][j]+=len(ends)
                if not ends:break
    return counts

def check():
    t=time.monotonic()
    sizes={p:exhaustive(p) for p in (3,7)}
    positives=[controls(i) for i in range(24)]
    s=frame(common.data(),2)
    small=nilpotent(s)
    print(sizes,positives,small,flush=True)
    lines=(TMP/'count').read_text().splitlines()
    assert len(lines)==6 and all(l.startswith('count') for l in lines)
    large=list(map(int,(TMP/'back').read_text().split()))
    for l in lines:
        k,d,n,*vals=map(int,l.split()[1:])
        assert vals==(small[k][d] if k<2 else large)
        assert n==[164,6806,83*41*(84*82+2)][k]
    out=dict(seconds=time.monotonic()-t,small_fields=sizes,synthetic=positives,forward_reverse=lines,
             backward_nilpotent=small,backward_irreducible=large)
    print(out)
    (OUT/'pencil.json').write_text(json.dumps(out,indent=2)+'\n')
if __name__=='__main__':check()
