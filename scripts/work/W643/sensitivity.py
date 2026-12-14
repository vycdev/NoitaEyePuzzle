"""Lower bounds from exact support and constructive single-swap upper bounds."""
from run import *
from itertools import combinations
from collections import defaultdict
from trimcheck import compute
P=83
SQ={x*x%P:x for x in range(P)}
INV=[0]+[pow(i,-1,P) for i in range(1,P)]

def product(w,b,c):
    a,d,u,v=1,0,0,1
    for x in w:
        a,d,u,v=((x+b)*a+c*u)%P,((x+b)*d+c*v)%P,a,d
    return a,d,u,v

def value(m,h):
    a,d,u,v=m
    n,k=(a,u) if h==P else (a*h+d,(u*h+v)%P)
    return n*INV[k]%P if k else P

def intersections(m,n):
    a,b,c,d=m
    e,f,g,h=n
    A=(a*g-c*e)%P
    B=(a*h+b*g-c*f-d*e)%P
    C=(b*h-d*f)%P
    if not A:
        if B:return [P,-C*INV[B]%P]
        return [P] if C else range(P+1)
    delta=(B*B-4*A*C)%P
    if delta not in SQ:return []
    return {(-B+x)*INV[2*A%P]%P for x in (SQ[delta],-SQ[delta])}

def groups(s):
    for c in range(1,P):
        goal=4 if c in SQ else 5
        for b in range(P):
            maps=[product(w,b,c) for w in s]
            counts=Counter()
            for u,v in combinations(maps,2):
                for h in intersections(u,v):
                    counts[h,value(u,h)]+=1
            for (h,y),n in sorted(counts.items()):
                assert n<=goal*(goal-1)//2
                if n==goal*(goal-1)//2:yield b,c,h,y

def edits(s,mask,key):
    b,c,h,y=key
    witness=[]
    for j,w in enumerate(s):
        if compute(w,h,b,c,P)==y:continue
        for l,r in combinations([i for i in range(len(w)) if i not in mask[j]],2):
            if w[l]==w[r]:continue
            u=w.copy()
            u[l],u[r]=u[r],u[l]
            if common.clean(u) and value(product(u,b,c),h)==y:
                witness.append((j,l,r))
                break
        else:return None
    return witness

def certify(s,mask,key,swaps):
    b,c,h,y=key
    assert len({j for j,_,_ in swaps})==len(swaps)==(5 if c in SQ else 4)
    t=[w[:] for w in s]
    for j,l,r in swaps:
        w=t[j]
        assert l<r and w[l]!=w[r] and not {l,r}&mask[j]
        w[l],w[r]=w[r],w[l]
        assert common.clean(w) and Counter(w)==Counter(s[j])
    for w in t:
        assert compute(w,h,b,c,P)==y
        u=y
        for x in reversed(w):
            if u==P:u=0
            elif (u-b-x)%P==0:u=P
            else:u=c*pow(u-b-x,-1,P)%P
        assert u==h
        if c in SQ:
            a=INV[SQ[c]]
            scaled=lambda z:P if z==P else a*z%P
            assert trace(w,scaled(h),a,a*b%P)[-1]==scaled(y)

def main():
    t=time.monotonic()
    s=common.data()
    fixed=masks()
    counts=Counter()
    solutions=defaultdict(list)
    for key in groups(s):
        name='square' if key[1] in SQ else 'nonsquare'
        counts[name]+=1
        swaps=edits(s,fixed,key)
        if swaps:
            certify(s,fixed,key,swaps)
            solutions[name].append([key,swaps])
    assert counts=={'square':60,'nonsquare':1}
    out=dict(counts=counts,solutions=solutions,seconds=time.monotonic()-t)
    print(counts,{k:len(v) for k,v in solutions.items()},out['seconds'])
    (OUT/'sensitivity.json').write_text(json.dumps(out,indent=1)+'\n')
if __name__=='__main__':main()
