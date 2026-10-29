"""Step155 spec-written return counter; no historical statistic imports."""
import math
from itertools import combinations

EDGES = ((0, 4), (4, 8), (8, 16), (16, 32), (32, 64))
NAMES = ('E1', 'W1', 'E2', 'W2', 'E3', 'W3', 'E4', 'W4', 'E5')
PAIRS = tuple(combinations(range(9), 2))


def bins(values):
    return [sum(values[a:b]) for a, b in EDGES]


def count_pair(left, right):
    """A positive common prefix is required. Lag1 follows first mismatch."""
    stop = min(len(left), len(right))
    d = 0
    while d < stop and left[d] == right[d]:
        d += 1
    hits, opp = [0] * 64, [0] * 64
    if 0 < d < stop:
        for pos in range(d + 1, min(stop, d + 65)):
            lag = pos - d - 1
            opp[lag] = 1
            hits[lag] = int(left[pos] == right[pos])
    return dict(first_mismatch=d, lag_counts=hits, lag_opportunities=opp,
                counts=bins(hits), opportunities=bins(opp), S2=sum(hits[:32]))


def count_packet(bodies):
    assert len(bodies) == 9
    return [dict(i=i, j=j, pair=NAMES[i] + '/' + NAMES[j],
                 **count_pair(bodies[i], bodies[j])) for i, j in PAIRS]


def pool(rows):
    return ([sum(r['counts'][k] for r in rows) for k in range(5)],
            [sum(r['opportunities'][k] for r in rows) for k in range(5)])


def deviance(counts, opportunities, early_ratio=14/31, scale=66):
    total = sum(counts[:4])
    if not total:
        return 1000000.0
    weights = [opportunities[0]*early_ratio, *opportunities[1:4]]
    denom = sum(weights)
    if denom == 0:
        return math.inf
    result = 0.
    for c, weight in zip(counts[:4], weights):
        if c:
            if weight == 0:
                return math.inf
            result += (c / total)*math.log((c / total)/(weight / denom))
    return max(0., 2*scale*result)


def stats(c, o):
    total = sum(c[:4])
    if not total or not all(o[:4]):
        return [None]*4
    # Half-count convention is frozen before ranks; opportunity weights only.
    x = [2.5, 6.5, 12.5, 24.5]
    y = [math.log((a+.5)/b) for a, b in zip(c[:4], o[:4])]
    xm = sum(a*b for a, b in zip(x, o))/sum(o[:4])
    ym = sum(a*b for a, b in zip(y, o))/sum(o[:4])
    slope = sum(w*(a-xm)*(b-ym) for w, a, b in zip(o, x, y))/sum(w*(a-xm)**2 for w, a in zip(o, x))
    plateau = sum(c[1:4])/sum(o[1:4])
    near = sum(c[1:3])/sum(o[1:3])
    early = (c[0]/o[0])/plateau if plateau else None
    flat = (c[3]/o[3])/near if near else None
    ratio = early/flat if early is not None and flat else (math.inf if early and flat == 0 else None)
    return [c[0]/total, c[3]/total, slope, ratio]


def fixtures():
    a = count_pair([1, 2, 3, 4, 5], [1, 9, 3, 8, 5])
    assert a['lag_counts'][:4] == [1, 0, 1, 0]
    assert a['lag_opportunities'][:4] == [1, 1, 1, 0]
    assert count_pair([1, 2], [9, 2])['S2'] == 0
    assert count_pair([1, 2], [1, 2])['S2'] == 0
    assert count_pair([1, 2], [1, 9])['S2'] == 0
    assert bins([1]*64) == [4, 4, 8, 16, 32]
    assert deviance([14, 31, 62, 124], [144, 144, 288, 576]) < 1e-12
    eye = deviance([4, 11, 17, 34, 17], [144, 144, 288, 576, 1152])
    hand = 2*(11*math.log(77/62)+51*math.log(119/124))
    assert abs(eye-hand) < 1e-12
    return dict(status='PASS', eye_D66=eye, eye_hand=hand,
                eye_S2=66, eye_counts=[4, 11, 17, 34, 17],
                eye_opportunities=[144, 144, 288, 576, 1152])
