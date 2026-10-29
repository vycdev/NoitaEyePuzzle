"""Step206 primary scorer: explicit ranks and full leave-one-out recomputation."""
import numpy as np
from scipy.stats import rankdata


def ranks(reference, queries):
    n = len(reference)
    u = rankdata(reference, axis=0, method='average')/(n+1)
    v = np.empty_like(np.atleast_2d(queries), dtype=float)
    for j in range(reference.shape[1]):
        a = np.sort(reference[:,j])
        low = np.searchsorted(a, queries[:,j], side='left')
        high = np.searchsorted(a, queries[:,j], side='right')
        v[:,j] = (.5*(low+high)+.5)/(n+1)
    return u,v


def score(reference, queries):
    u,v = ranks(reference,np.atleast_2d(queries))
    median = np.median(u,axis=0)
    signs = np.sign(v-median).astype(int)
    counts = []
    for q,s in zip(v,signs):
        good = ((s==0) | ((s>0) & (u>=q)) | ((s<0) & (u<=q)))
        counts.append(np.count_nonzero(np.all(good,axis=1)))
    return dict(counts=np.asarray(counts,dtype=np.int64),denominator=len(u),
                signs=signs,query_ranks=v,reference_rank_median=median)


def loo(reference):
    return np.asarray([score(np.delete(reference,i,axis=0),reference[i:i+1])['counts'][0]
                       for i in range(len(reference))],dtype=np.int64)


def pvalues(scores, calibration):
    n = len(calibration)
    assert scores['denominator']==n
    at_most = np.asarray([np.count_nonzero(calibration*n<=int(c)*(n-1))
                          for c in scores['counts']],dtype=np.int64)
    return (at_most+1)/(n+1)


def analyze(reference, query):
    calibration = loo(reference)
    s = score(reference,np.atleast_2d(query))
    n=len(reference); c=int(s['counts'][0])
    k=int(np.count_nonzero(calibration*n<=c*(n-1)))
    return dict(T_numerator=c,T_denominator=n,T=c/n,
                at_most=k,numerator=1+k,denominator=n+1,p=(1+k)/(n+1),
                signs=s['signs'][0],query_ranks=s['query_ranks'][0],
                reference_rank_median=s['reference_rank_median'],
                loo_zero=int(np.count_nonzero(calibration==0)),
                attainable_p_at_T_zero=(1+int(np.count_nonzero(calibration==0)))/(n+1)),calibration
