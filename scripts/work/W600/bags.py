"""Follow-up F. Uniform lower bounds even with bag-specific thresholds."""
import json
import math
from pathlib import Path
import time

OUT = Path('results/work/W600')


def bound(counts,eps):
    n = len(counts)
    # Integrate empirical survival then subtract simultaneous error and loss allowance.
    curve = [sum(min(h,k) for h in counts)/(n*199)-(.2+eps)*k/199 for k in range(200)]
    best = max(curve)
    # Independent trimmed-sum identity. Drop the largest (.2+eps) fraction,
    # including a fractional weight at the split when necessary.
    ordered = sorted(counts)
    keep = (.8-eps)*n
    k = int(keep)
    check = (sum(ordered[:k])+(keep-k)*ordered[k])/(n*199)
    assert abs(best-check)<1e-12
    return dict(bound=best,split=curve.index(best),excluded=best>.1,
                mean=sum(counts)/(n*199),hist=[counts.count(k) for k in range(200)])


if __name__=='__main__':
    t = time.monotonic()
    rows = [r for k in range(4) for r in json.loads((OUT/('choose%d.json'%k)).read_text())]
    assert len(rows)==1024
    eps = math.sqrt(math.log(1200)/(2*len(rows)))
    results = [[bound([r[a][2][k] for r in rows],eps) for k in range(3)] for a in range(2)]
    print([[r['bound'] for r in v] for v in results])
    (OUT/'bags.json').write_text(json.dumps(dict(results=results,epsilon=eps,
                                                seconds=time.monotonic()-t))+'\n')
