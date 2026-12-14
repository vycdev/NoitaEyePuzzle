"""Independent meet-in-the-middle replay of exact bit counts on full-size cases."""
import time

import numpy as np
from common import L, X, LANG, TMP, output
from joint import gen, sample


def independent(x,st,m,n):
    # No graph component reduction. A bit vector has a column for each prior comparison.
    # An event fires iff all its m columns have even parity.
    code = [0]*n
    j = 0
    for p in range(9):
        for q in range(p+1,9):
            a,b = x[p],x[q]
            for c in range(X.FD[p][q],min(X.LENS[p],X.LENS[q])-1):
                if (p==0 and q==1 and 24<=c<=55) or (p>=6 and 20<=c<=42):
                    continue
                if a[c:c+2] != b[c:c+2]:
                    continue
                for d in range(1,min(c-st,m)+1):
                    code[a[c-d]] ^= 1<<(j*m+d-1)
                    code[b[c-d]] ^= 1<<(j*m+d-1)
                j+=1
    active = [k for k in code if k]
    # Wholly free variables including letters cancelling in all columns.
    def all_sums(z):
        out = [0]
        for v in z:
            out.extend([a^v for a in out])
        return out
    cut = len(active)//2
    left = all_sums(active[:cut])
    right = all_sums(active[cut:])
    mask = (1<<m)-1
    columns = []
    for pos in range(j):
        shift = m*pos
        buckets = [0]*(1<<m)
        for i,k in enumerate(right):
            buckets[(k>>shift)&mask] |= 1<<i
        columns.append((shift,buckets))
    both = one_or_less = 0
    for a in left:
        once = twice = 0
        for shift,buckets in columns:
            same = buckets[(a>>shift)&mask]
            twice |= once & same
            once |= same
        both += len(right)-once.bit_count()
        one_or_less += len(right)-twice.bit_count()
    return [v<<(n-len(active)) for v in (both,one_or_less)]


if __name__ == '__main__':
    t0 = time.perf_counter()
    saved = np.load(TMP/'bitspace.npz')
    reps = {}
    for lang in LANG:
        for st in (1,3):
            x = sample(gen('bitspace',lang,st),lang,st,2000)
            for m in (2,3,4):
                key = f'{lang}/{st}/Hb{m}'
                result = saved[key]
                ids = sorted(set(range(0,len(x),100)) | {int(result[:,i].argmax()) for i in range(3)})
                for i in ids:
                    assert independent(x[i].tolist(),st,m,len(L.ALPHA[lang])) == result[i,:2].tolist()
                reps[key] = ids
            print(lang,st,time.perf_counter()-t0,flush=True)
    output('verify_bits',dict(ids=reps,n=sum(map(len,reps.values())),seconds=time.perf_counter()-t0))
