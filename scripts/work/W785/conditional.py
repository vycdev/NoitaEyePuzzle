"""Simultaneous upper limits for the short return given the necessary swaps."""
from decimal import Decimal, localcontext
from itertools import product
from pathlib import Path
import subprocess
import time

from inputs import TMP,V,digest,rng_for,save
from return_slot import exact
from fractions import Fraction


N=1000000
ALPHA=.01/(674*4)


def decimal_cdf(k,n,p):
    with localcontext() as ctx:
        ctx.prec=40
        q=Decimal(str(p))
        term=(1-q)**n
        total=term
        ratio=q/(1-q)
        for i in range(1,k+1):
            term=term*(n-i+1)/i*ratio
            total+=term
        return float(total)


def bound(k):
    u=V.cp_upper(k,N,ALPHA)
    assert decimal_cdf(k,N,u-1e-10)>ALPHA>decimal_cdf(k,N,u+1e-10)
    return u+1e-10


def run(A,activity):
    seed=rng_for("conditional",A,activity).getrandbits(64)
    txt=subprocess.check_output([str(TMP/"conditional"),str(A),str(activity),str(N),str(seed)])
    path=TMP/f"conditional-{A}-{activity}.txt"
    path.write_bytes(txt)
    data={a:(int(b),int(c)) for a,b,c in (line.split() for line in txt.decode().splitlines())}
    assert set(data)=={"".join(map(str,p)) for p in product(range(7),repeat=5)
                       if all(x<=1+max((1,)+p[:i]) for i,x in enumerate(p))}
    assert all(0<=c<=b<=N for b,c in data.values())
    rate=exact(A,Fraction(activity,100))["disjoint_prob"]
    high=max(b for b,c in data.values())
    order=max(c for b,c in data.values())
    upper=bound(high)
    return dict(seed=seed,n=N,patterns=len(data),sha=digest(path),bytes=len(txt),name=path.name,
                any_max=high,example=max(data,key=lambda x:data[x][0]),conditional_upper=upper,
                observed_order_max=order,prior=rate,worst=rate*high/N,upper=rate*upper,
                return_only_diagnostic=rate*order/N)


if __name__=="__main__":
    start=time.perf_counter()
    report={}
    for A,act in product((27,30),(50,100)):
        result=run(A,act)
        report[f"{A}-{act}"]=result
        print(A,act,result,flush=True)
    report["seconds"]=time.perf_counter()-start
    save("conditional.json",report)
    print(report["seconds"])
