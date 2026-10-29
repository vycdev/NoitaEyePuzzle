"""Step125: frozen count-profile statistic. No historical scorer imports."""
import os
for _v in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS',
           'VECLIB_MAXIMUM_THREADS', 'NUMEXPR_NUM_THREADS', 'UV_THREADPOOL_SIZE'):
    os.environ[_v] = '1'
import collections
import math
import numpy as np

OPEN = [24, 24, 24, 5, 9, 5, 20, 20, 20]
LENGTHS = [98, 102, 117, 101, 136, 123, 118, 119, 113]
NAMES = ['east1', 'west1', 'east2', 'west2', 'east3', 'west3',
         'east4', 'west4', 'east5']


def counts(bodies):
    assert list(map(len, bodies)) == LENGTHS
    assert all(type(x) is int and 0 <= x < 83 for s in bodies for x in s)
    c = collections.Counter(x for s, o in zip(bodies, OPEN) for x in s[o:])
    out = [c[a] for a in range(83)]
    assert sum(out) == 876
    return out


def b_value(c):
    n = sum(c)
    return (83 * sum(x*x for x in c) - n*n) / n


def statistic(c):
    """2 log profile likelihood gain; Gaussian approximation, empirically calibrated.

    Means and total variance are standardized out. For p=41/83, q=42/83,
    a two-level mixture has means -p*d and q*d and shared variance 1-r^2,
    where d=r/sqrt(p*q). The high component has weight p. The sole search
    is the predeclared 200-point r grid; it is part of this statistic.
    """
    a = np.asarray(c, dtype=np.float64)
    v = np.mean((a - a.mean())**2)
    if v == 0:
        return 0.0
    z = (a - a.mean()) / np.sqrt(v)
    p, q = 41/83, 42/83
    r = np.arange(1, 200, dtype=np.float64)[:, None] / 200
    d = r / math.sqrt(p*q)
    variance = 1-r*r
    low = math.log(q) - (z[None, :] + p*d)**2/(2*variance)
    high = math.log(p) - (z[None, :] - q*d)**2/(2*variance)
    ll = np.logaddexp(low, high).sum(axis=1) - 41.5*np.log(variance[:, 0])
    return max(0.0, float(2*(ll.max() + .5*np.dot(z, z))))


def quantile(xs, p):
    a = sorted(xs)
    assert a
    return a[max(0, math.ceil(p*len(a))-1)]


def distribution(xs, eye=None):
    a = list(xs)
    if not a:
        return {'n': 0}
    out = {'n': len(a), 'median': quantile(a, .5),
           'central90': [quantile(a, .05), quantile(a, .95)],
           'central95': [quantile(a, .025), quantile(a, .975)],
           'tenth_percentile': quantile(a, .1)}
    if eye is not None:
        le, ge = sum(x <= eye for x in a), sum(x >= eye for x in a)
        out.update(le=le, ge=ge, lower_add_one=(1+le)/(1+len(a)),
                   upper_add_one=(1+ge)/(1+len(a)))
    return out
