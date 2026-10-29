"""Step140 sole primary shape statistic; no target arrays or source reads."""
import math

EYE_COUNTS = [4, 11, 17, 34, 17]
EYE_OPPORTUNITIES = [144, 144, 288, 576, 1152]
EARLY_RATIO = (4 / 144) / (62 / 1008)  # 14/31
REGION = 7.814727903251179  # fixed chi-square(3) .95 geometric cutoff
EMPTY = 1000000.0

def calculate(counts, opportunities):
    """66-return-normalized multinomial profile deviance, four primary bins.

    Template rates are (14/31*h,h,h,h); h is profiled out conditional on
    the total. A fixed 66 pseudo-return scale prevents sparse packets from
    receiving an automatic compatibility advantage. The cutoff is a geometry,
    not an independence claim about the correlated pairs or a goodness-of-fit p.
    """
    c, n = list(counts[:4]), list(opportunities[:4])
    assert len(c) == len(n) == 4 and all(0 <= x <= y for x,y in zip(c,n))
    total = sum(c)
    weights = [n[0] * EARLY_RATIO, *n[1:]]
    assert all(x > 0 for x in weights)
    probs = [x / sum(weights) for x in weights]
    score = 132 * math.fsum((x / total) * math.log((x / total) / p)
                          for x,p in zip(c,probs) if x) if total else EMPTY
    early, middle, late = c[0]/n[0], sum(c[1:])/sum(n[1:]), c[3]/n[3]
    near = sum(c[1:3])/sum(n[1:3])
    return dict(shape=max(0.,score), inside=bool(total and score <= REGION),
                R_early=early/middle if middle else None,
                R_flat=late/near if near else None,
                counts=c, opportunities=n, template_probabilities=probs,
                primary_returns=total)

def from_lags(lag, opportunities):
    edges=[(0,4),(4,8),(8,16),(16,32),(32,64)]
    return calculate([sum(lag[a:b]) for a,b in edges],
                     [sum(opportunities[a:b]) for a,b in edges])

EYE = calculate(EYE_COUNTS,EYE_OPPORTUNITIES)

def fixtures():
    # A hand-exact template at h=7/144: counts 14,31,62,124, n=144,...
    # normalized probabilities are 14/231,31/231,62/231,124/231.
    exact = calculate([14,31,62,124],[144,144,288,576])
    assert abs(exact['shape']) < 1e-12
    assert abs(exact['R_early'] - 14/31) < 1e-12
    assert exact['R_flat'] == 1
    eye_manual = 2 * (11*math.log(77/62) + 17*math.log(119/124)
                      + 34*math.log(119/124))
    assert abs(EYE['shape']-eye_manual) < 1e-12
    assert abs(EYE['R_flat']-51/56) < 1e-12
    assert not calculate([0]*4,[144,144,288,576])['inside']
    return dict(exact_template=exact,eye=EYE,eye_hand_deviance=eye_manual,
                empty_fails=True)
