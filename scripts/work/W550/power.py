"""Exact hub control audit via weighted perfect matchings."""
from main import *
from itertools import permutations
from functools import lru_cache

@lru_cache(None)
def match(q):
    # Score 6*nest+cross for leaf arcs alone. "h" counts open arcs.
    states={(0,0):1}
    for t in range(2*q):
        new=Counter()
        for (h,v),m in states.items():
            if t+h<2*q: new[h+1,v]+=m
            for older in range(h):
                new[h-1,v+6*older+(h-1-older)]+=m
        states=new
    hist={v:m for (h,v),m in states.items() if h==0}
    assert sum(hist.values())==math.prod(range(1,2*q,2))
    return hist

def combine(groups):
    f=Counter({0:1})
    for q in groups:
        g=Counter()
        for i,k in f.items():
            for j,l in match(q).items(): g[i+j]+=k*l
        f=g
    # S >= 1/5 iff 6*leaf_nest+leaf_cross >= 6*q.
    num=sum(m for v,m in f.items() if v>=6*sum(groups))
    den=sum(f.values())
    return dict(numerator=num,denominator=den,p=num/den)

def check():
    for q in range(1,5):
        h=Counter()
        for seq in set(permutations(list(range(q))*2)):
            s=[83]
            for t in seq: s.extend((t,83))
            n,c=quad(s)
            u,v=quad(seq)
            assert n==3*u+2*v and c==v+2*q
            h[6*u+v]+=1
        assert h=={v:k*math.factorial(q) for v,k in match(q).items()}

if __name__=='__main__':
    start=time.monotonic()
    check()
    x,_,runs=load()
    groups=[3*((b-a-1)//12) for _,a,b in runs]
    Q=sum(groups)
    for i in range(24):
        y=plant(x,runs,'pos',i)
        assert [quad(y[p][a:b]) for p,a,b in runs]==[(3*q,2*q) for q in groups]
    # Maximum attainable nesting and minimum crossing simultaneously require
    # exactly one matching in each run, all leaves mutually nested.
    den=math.prod(sum(match(q).values()) for q in groups)
    top=3*sum(math.comb(q,2) for q in groups)
    out=dict(leaves=groups,blocks=Q//3,nc=[3*Q,2*Q],D=combine(groups),
             blockwise=combine([3]*(Q//3)),
             global_stack=dict(nc=[top,2*Q],S=score(top,2*Q),p=1/den),
             seconds=time.monotonic()-start)
    print(out)
    (OUT/'power.json').write_text(json.dumps(out,indent=2)+'\n')
