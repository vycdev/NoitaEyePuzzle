"""Step200 frozen rank depths; serial numerical pools must be set by caller."""
import itertools
import numpy as np
from scipy.stats import rankdata

NAMES = ('b', 'S2', 'C6', 'E8', 'F_early', 'F_late',
         'log_rate_slope', 'R_early_over_R_flat')
EYE = np.array([110.9041095890411, 66, 32.5091324, 15/66,
                .06060606060606061, .5151515151515151,
                .010473108393564188, .4958886780518659])


def ranks(reference, queries):
    m = len(reference)
    u = rankdata(reference, axis=0, method='average')/(m+1)
    v = np.empty_like(np.asarray(queries, dtype=float))
    for j in range(reference.shape[1]):
        a = np.sort(reference[:, j])
        low = np.searchsorted(a, queries[:, j], side='left')
        high = np.searchsorted(a, queries[:, j], side='right')
        v[:, j] = (.5*(low+high)+.5)/(m+1)
    return u, v


def covariance(u):
    c = np.atleast_2d(np.cov(u, rowvar=False, ddof=1))
    diag = np.maximum(np.diag(c), 1e-12)
    return .95*c + .05*np.diag(diag)


def directions(d):
    ds = list(np.eye(d))
    for i, j in itertools.combinations(range(d), 2):
        for sign in (-1, 1):
            v = np.zeros(d); v[i] = 1; v[j] = sign; ds.append(v)
    ds.extend(np.random.default_rng(20020261029).normal(size=(256, d)))
    a = np.array(ds)
    return a/np.linalg.norm(a, axis=1)[:, None]


def evaluate(reference, queries, halfspace=False):
    u, v = ranks(reference, queries)
    mean = u.mean(axis=0); cov = covariance(u)
    delta = v-mean
    q = np.einsum('ij,ji->i', delta, np.linalg.solve(cov, delta.T))
    out = {'mahalanobis': 1/(1+q)}
    if halfspace:
        ds = directions(u.shape[1]); ref = u@ds.T; query = v@ds.T
        h = []
        for a in query:
            lower = (ref <= a+1e-12).mean(axis=0)
            upper = (ref >= a-1e-12).mean(axis=0)
            h.append(float(np.minimum(lower, upper).min()))
        out['halfspace'] = np.array(h)
    return out


def leave_one_out(x, halfspace=False):
    ans = {k: np.empty(len(x)) for k in
           (('mahalanobis', 'halfspace') if halfspace else ('mahalanobis',))}
    for i in range(len(x)):
        r = evaluate(np.delete(x, i, axis=0), x[i:i+1], halfspace)
        for k in ans: ans[k][i] = r[k][0]
    return ans


def pvalues(depths, loo):
    return np.array([(1+np.count_nonzero(loo <= t))/(len(loo)+1) for t in depths])


def analyze(x, query=EYE, halfspace=True):
    loo = leave_one_out(x, halfspace)
    point = evaluate(x, np.atleast_2d(query), halfspace)
    result = {}
    for k in loo:
        d = float(point[k][0]); lower = int(np.count_nonzero(loo[k] <= d))
        result[k] = dict(depth=d, at_most=lower, numerator=1+lower,
                         denominator=len(x)+1, p=(1+lower)/(len(x)+1),
                         loo_zero=int(np.count_nonzero(loo[k] == 0)),
                         loo_depth_range=[float(loo[k].min()), float(loo[k].max())])
    return result, loo


def holm(ps):
    order = np.argsort(ps); out = np.ones(len(ps)); previous = 0.
    for j, i in enumerate(order):
        previous = max(previous, min(1., (len(ps)-j)*ps[i])); out[i] = previous
    return out.tolist()
