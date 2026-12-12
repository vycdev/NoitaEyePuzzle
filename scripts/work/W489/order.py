"""Finite population of windows and conditional random-order expectation."""
import json
import itertools
from collections import Counter
import math
import numpy as np
from scipy.special import gammaln

from calibrate import OUT, report, save, estimates, q, SEED, COEF
from replay import replay


def g(k):
    return k*np.log2(np.maximum(1,k))


def expected_g(n,a,b):
    # E[X log X], X ~ Hypergeometric(N=n, K=a, draws=b).
    # Hypergeometric support truncated only at its mathematical upper bound.
    v = np.zeros(len(a))
    logfact = gammaln(np.arange(n+1)+1)
    def logchoose(m,k):
        valid = (k>=0) & (k<=m)
        k = np.clip(k,0,m)
        return np.where(valid,logfact[m]-logfact[k]-logfact[m-k],-np.inf)
    for j in range(0,len(a),128):
        sl = slice(j,j+128)
        k = np.arange(1+max(np.minimum(a[sl],b[sl])))
        if k.size:
            aa,bb = a[sl,None],b[sl,None]
            weight = np.exp(logchoose(aa,k)+logchoose(n-aa,bb-k)-logchoose(n,bb))
            assert abs(weight.sum(1)-1).max()<1e-8
            v[sl] = (weight @ g(k))/weight.sum(1)
    return v


def permuted(counts):
    """Rows are histograms of the same size, not necessarily same support."""
    n = int(counts[0].sum())
    assert np.all(counts.sum(1)==n)
    values, ids = np.unique(counts,return_inverse=True)
    ids = ids.reshape(counts.shape)
    a,b = np.triu_indices(len(values))
    pair = np.zeros((len(values),len(values)))
    pair[a,b] = pair[b,a] = expected_g(n,values[a],values[b])
    diag = expected_g(n,values,np.maximum(values-1,0))
    pred = (values/n)*g(values-1)+(1-values/n)*g(values)
    single = pred-diag+np.diag(pair)
    # Condition on all counts. A random final symbol is removed from predecessors.
    # Subtract sum over ordered unequal types with equal frequencies allowed.
    result = np.empty(len(counts))
    for start in range(0,len(counts),512):
        sl = slice(start,start+512)
        ix = ids[sl]
        result[sl] = (single[ix].sum(1)-pair[ix[:,:,None],ix[:,None,:]].sum((1,2)))/(n-1)
    return result


def tiny():
    err = 0
    cases = 0
    for n in range(2,9):
        groups = {}
        for x in itertools.product(range(3),repeat=n):
            groups.setdefault(tuple(np.bincount(x,minlength=3)),[]).append(estimates(x)[2])
        ex = permuted(np.array(list(groups)))
        err = max(err,max(abs(ex-np.array([np.mean(row) for row in groups.values()]))))
        cases += len(groups)
    assert err < 1e-12
    return dict(cases=cases,error=err)


def rolling(x,n):
    # Count bins change by at most one as each endpoint moves.
    counts = [Counter(x[:n]),Counter(x[:n-1]),Counter(zip(x[:n-1],x[1:n]))]
    table = g(np.arange(n+1))
    v = [math.fsum(table[i] for i in c.values()) for c in counts]
    rows = []
    for i in range(len(x)-n+1):
        if i:
            changes = ((x[i-1],x[i+n-1]),(x[i-1],x[i+n-2]),
                       ((x[i-1],x[i]),(x[i+n-2],x[i+n-1])))
            for j,(a,b) in enumerate(changes):
                c = counts[j]
                v[j] += table[c[a]-1]-table[c[a]]
                c[a] -= 1
                if c[a]==0:
                    del c[a]
                v[j] += table[c[b]+1]-table[c[b]]
                c[b] += 1
        h0 = math.log2(n)-v[0]/n
        h1 = (v[1]-v[2])/(n-1)
        rows.append((h0,h0+COEF*(len(counts[0])-1)/n,h1,
                     h1+COEF*(len(counts[2])-len(counts[1]))/(n-1)))
    return np.array(rows)


def main():
    out = {"tiny":tiny()}
    meta = json.loads((OUT/"calibration.json").read_text())
    iid = json.loads((OUT/"replay.json").read_text())
    rng = np.random.default_rng(SEED+1)
    n = 1027
    for tag in ("EN_split","EN_historical","FI_split","FI_historical"):
        x = np.loadtxt(OUT/(tag+".tsv"),skiprows=1,usecols=0,dtype=int)
        windows = np.lib.stride_tricks.sliding_window_view(x,n)
        local = permuted(np.array([np.bincount(y,minlength=41) for y in windows]))
        full = float(permuted(np.bincount(x,minlength=41)[None,:])[0])
        theory = iid[tag+"_1027"]["expected"][2]
        rolls = rolling(x,n)
        err = float(abs(rolls-np.array([replay(y) for y in windows])).max())
        assert err < 1e-10
        shuffled = np.array([replay(rng.permutation(y))[2] for y in windows])
        diff = shuffled-local
        z = diff.mean()/diff.std(ddof=1)*math.sqrt(len(diff))
        assert abs(z)<6
        m = meta[tag]
        parts = [m["H1"]-full,full-theory,theory-local.mean(),local.mean()-rolls[:,2].mean()]
        assert abs(sum(parts)-m["H1"]+rolls[:,2].mean())<1e-11
        out[tag] = dict(starts=len(rolls),all=report(rolls,m),
                        disjoint=report(rolls[::n],m),blocks=len(rolls[::n]),
                        max_error=err,shuffle_z=z,full_shuffled=full,
                        local_shuffled=float(local.mean()),local_effect=q(local-rolls[:,2]),
                        parts=parts)
        print(tag, len(rolls),np.round(parts,5),z,err,flush=True)
    save("order",out)


if __name__=="__main__":
    main()
