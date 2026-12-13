"""Follow-up A. Simultaneous fixed-book bands for all thresholds."""
from bisect import bisect_left
import hashlib
import math
import time
import prose as p
from contrast578 import judge


def frontier(rows):
    cols = list(map(sorted,zip(*rows)))
    n = len(rows)
    e = math.sqrt(math.log(5000)/(2*n))
    result = []
    for y in cols[1:]:
        def minfalse(target):
            # Descending order, last acceptable threshold with at least target retained.
            cut = cols[0][-math.ceil(target*n)]
            return n-bisect_left(y,cut)
        counts = [minfalse(z) for z in (.8-e,.8,.8+e)]
        status = ('excluded' if counts[0]/n-e>.1 else
                  'exists' if counts[2]/n+e<=.1 else 'unresolved')
        result.append(dict(min_false=counts,status=status))
    return dict(n=n,epsilon=e,calls=[n-bisect_left(c,p.CUT) for c in cols],
                means=[math.fsum(c)/n for c in cols],
                wins=[sum(r[0]>r[k] for r in rows) for k in range(1,5)],
                frontier=result)


def run(v,score,arm,n,q):
    rows = []
    mask = bytearray()
    for i in range(n):
        rng = p.seed(arm,i)
        _,cuts = p.draw(v,rng,q)
        arms = [[w for w,a,b in cuts],p.j.permute(cuts,rng),p.pairs(cuts,rng),
                p.j.permute(cuts,None),p.d.blocks(cuts,rng)]
        row = list(map(score,arms))
        rows.append(row)
        mask.append(sum((x>=p.CUT)<<k for k,x in enumerate(row)))
    out = frontier(rows)
    out['digest'] = hashlib.sha256(mask).hexdigest()
    # Persist compact fixed-point scores separately for independent comparisons.
    p.save(arm, [[round(x*10**12) for x in r] for r in rows])
    return out


if __name__=='__main__':
    t = time.monotonic()
    v = p.source()
    _,(_,a,b) = p.train()
    score = judge('FI',a,b)
    result = {}
    for q in [None,0,1,2,3]:
        label = 'global' if q is None else 'local'+str(q)
        result[label] = run(v,score,label,8192 if q is None else 4096,q)
        print(label,result[label],flush=True)
    p.save('frontier',dict(cells=result,seconds=time.monotonic()-t))
