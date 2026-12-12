"""Finite-edge sampling and passage fragmentation, W489 C."""
import itertools
import json
import math
import numpy as np
from scipy.stats import hypergeom
from calibrate import OUT, SEED, SIZES, COEF, LABELS, report, describe, save
from replay import occupancy
from order import rolling

WIDTHS = np.array([98,102,117,101,136,123,118,119,113])
CUT = WIDTHS.cumsum()[:-1]
assert WIDTHS.sum()==1027


def finite(counts,m):
    """Mean entropy and occupied cells for m positions drawn without replacement."""
    a,weights = np.unique(counts[counts>0],return_counts=True)
    k = np.arange(1,min(max(a),m)+1)
    probs = hypergeom.pmf(k,int(counts.sum()),a[:,None],m)
    mix = weights @ probs
    present = weights @ (1-hypergeom.pmf(0,int(counts.sum()),a,m))
    assert abs(mix.sum()-present)<1e-8 and abs(mix @ k-m)<1e-8
    return (mix @ (k/m*np.log2(m/k)),present)


def exact(x,n):
    h,w = finite(np.bincount(x),n)
    hp,p = finite(np.bincount(x[:-1]),n-1)
    hj,j = finite(np.bincount(41*x[:-1]+x[1:]),n-1)
    return np.array([h,h+(w-1)*COEF/n,hj-hp,hj-hp+(j-p)*COEF/(n-1)])


def pair_est(edges):
    hp,p = occupancy(np.bincount(edges//41))
    hj,j = occupancy(np.bincount(edges))
    return np.array([hj-hp,hj-hp+(j-p)*COEF/len(edges)])


def independent(edges):
    mat = np.bincount(edges,minlength=1681).reshape(41,41)
    pred = mat.sum(1)
    rows,cols = np.nonzero(mat)
    cell = mat[rows,cols]
    h = (cell @ np.log2(pred[rows]/cell))/len(edges)
    corrections = (np.maximum((mat>0).sum(axis=1)-1,0)).sum()
    return np.array([h,h+COEF*corrections/len(edges)])


def tiny():
    x = np.array([1,1,2,1,2,2,0,1,2])
    edges = 41*x[:-1]+x[1:]
    maxerr = 0
    for n in range(2,len(x)+1):
        a,b = [],[]
        for ix in itertools.combinations(x,n):
            h,w = occupancy(np.bincount(ix))
            a.append([h,h+COEF*(w-1)/n])
        for ix in itertools.combinations(edges,n-1):
            b.append(independent(np.array(ix)))
        maxerr = max(maxerr,max(abs(np.r_[np.mean(a,0),np.mean(b,0)]-exact(x,n))))
    assert maxerr < 1e-12
    return maxerr


def subsets(rng,x,edges,n):
    words = rng.choice(x,size=n,replace=False)
    h,w = occupancy(np.bincount(words))
    return [h,h+COEF*(w-1)/n,*pair_est(rng.choice(edges,size=n-1,replace=False))]


def pieces(rng,x,edges):
    # Uniform weak composition of free positions into ten gaps by stars and bars.
    free = len(x)-1027
    bars = np.sort(rng.choice(free+9,9,replace=False))
    gaps = np.diff(np.r_[-1,bars,free+9])-1
    assert min(gaps)>=0 and gaps.sum()==free
    starts = np.r_[0,CUT]+np.cumsum(gaps[:-1])
    assert np.all(starts[1:]>=starts[:-1]+WIDTHS[:-1])
    assert starts[-1]+WIDTHS[-1]+gaps[-1]==len(x)
    block = np.concatenate([edges[i:i+n-1] for i,n in zip(starts,WIDTHS)])
    s = rng.integers(free+1)
    cut = np.delete(edges[s:s+1026],CUT-1)
    subset = rng.choice(edges,size=1018,replace=False)
    assert len(cut)==len(block)==1018
    checks = np.array([pair_est(e) for e in (block,cut,subset)])
    alt = np.array([independent(e) for e in (block,cut,subset)])
    return checks,abs(checks-alt).max()


def main():
    data = json.loads((OUT/"calibration.json").read_text())
    out = dict(tiny=tiny())
    rng = np.random.default_rng(SEED+3)
    for tag in ("EN_split","EN_historical","FI_split","FI_historical"):
        x = np.loadtxt(OUT/(tag+".tsv"),skiprows=1,usecols=0,dtype=int)
        edges = 41*x[:-1]+x[1:]
        meta = data[tag]
        result = {}
        ref = np.repeat([meta["H0"],meta["H1"]],2)
        for n in SIZES:
            val = exact(x,n)
            samples = np.array([subsets(rng,x,edges,n) for _ in range(1000)])
            z = (samples.mean(0)-val)/samples.std(0,ddof=1)*math.sqrt(len(samples))
            assert abs(z).max()<6
            census = rolling(x,n)
            residual = census.mean(0)-val
            result[n] = dict(expected=val.tolist(),bias=(val-ref).tolist(),z=z.tolist(),
                             residual=residual.tolist(),random=report(samples,meta),
                             contiguous=report(census,meta))
            print(tag,n,np.round(val-ref,4),np.round(residual,4),flush=True)
        draws,errors = zip(*(pieces(rng,x,edges) for _ in range(1000)))
        result["max_error"] = float(max(errors))
        assert max(errors)<1e-11
        for i,k in enumerate(("dispersed","cut","edge1018")):
            result[k] = {label:describe(np.array(draws)[:,i,j],meta["H1"])
                         for j,label in enumerate(LABELS[2:])}
        out[tag] = result
    save("pairs",out)


if __name__=="__main__":
    main()
