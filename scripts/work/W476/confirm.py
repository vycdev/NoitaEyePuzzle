"""Finite simulation test of the simple supplied-digit LR threshold."""
import math
from time import perf_counter
from likelihood import LR,inputs,seed,draw,json,OUT


def independent2(b,j):
    rng=seed("independent2",j)
    pools=[list(range(83))+sorted(rng.sample(range(83),41))*2 for _ in b]
    x=[]
    for row,pool in zip(b,pools):
        y=row[:24]
        while len(y)<len(row):
            a=rng.choice(pool)
            if a!=y[-1]:
                y.append(a)
        x.append(y)
    return x


def tail(k,n,a,m):
    # Inclusive lower tail for success probability a/m by integer sums and
    # a completely separate floating recurrence away from the mode.
    num=sum(math.comb(n,i)*a**i*(m-a)**(n-i) for i in range(k+1))
    den=m**n
    value=num/den
    mode=(n+1)*a//m
    def mass(i):
        return math.comb(n,i)*a**i*(m-a)**(n-i)/den
    p=mass(mode)
    terms=[p] if mode<=k else []
    for i in range(mode,0,-1):
        p*=i*(m-a)/((n-i+1)*a)
        if i<=k+1: terms.append(p)
    p=mass(mode)
    for i in range(mode,k):
        p*=(n-i)*a/((i+1)*(m-a))
        terms.append(p)
    assert abs(math.fsum(terms)-value) <= max(1e-300,1e-11*value)
    return dict(p=value,log10p=math.log10(num)-math.log10(den),qualified=600*num<den)


if __name__=="__main__":
    start=perf_counter()
    f,b,w=inputs()
    engine=LR(f)
    cut=math.log(4)
    null=[engine.evaluate(independent2(b,j),w,3) for j in range(4096)]
    out=[]
    for d in range(3):
        alt=[engine.evaluate(draw(f,b,d,3*j+d,"confirm"),w,d) for j in range(2048)]
        a=sum(x>cut for x in alt)
        z=sum(x[d]>cut for x in null)
        assert all(abs(x-cut)>1e-10 for x in alt+[r[d] for r in null])
        v=dict(alt=a,null=z,size=tail(z,4096,1,20),power=tail(2048-a,2048,1,4))
        print(d,v,flush=True)
        out.append(v)
    (OUT/"confirm.json").write_text(json.dumps(dict(rows=out,seconds=perf_counter()-start),indent=2)+"\n")
