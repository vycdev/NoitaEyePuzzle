"""Independent lifetime audit with sums instead of clean trajectory entries."""
import json,time
from functools import lru_cache
from trial import OUT


@lru_cache(None)
def branch(p,q,m,v):
    # At zero coefficient and consistent equation, next sum is free.
    return 1+max(trace(q,0,s,v,(p+s*v)%83) for s in range(83))


def trace(p,q,m,u,v):
    life = 0
    while u:
        s = (-2*q-m*v)*inverse[u]%83
        p,q,m,u,v = q,u,s,v,(p+s*v)%83
        life+=1
    if (2*q+m*v)%83:
        return life
    return life+branch(p,q,m,v)


inverse = [pow(i,81,83) for i in range(83)]


if __name__=='__main__':
    start = time.perf_counter()
    prev = json.loads((OUT/'contract.json').read_text())
    lengths = [2+trace(0,0,(2*d+t)%83,t,t*(2*d+t)%83)
               for d in range(83) for t in range(1,83)]
    assert lengths==prev['lifetimes']
    print(len(lengths),max(lengths),branch.cache_info(),time.perf_counter()-start)
