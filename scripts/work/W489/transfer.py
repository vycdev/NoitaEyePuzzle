"""Empirical transfer test across cyclic half-book splits. No model selection."""
import json
import math
import numpy as np
from calibrate import OUT, MAX, COEF, LABELS, save, describe, estimates, top, q
from order import rolling, g
from replay import read_source, ranked

N = 1027


def interval_mean(x,width):
    # Each occurrence is present on [position-width+1, position] of starts.
    last = len(x)-width+1
    pos = np.arange(len(x))
    at = np.concatenate((np.maximum(0,pos-width+1),np.minimum(last,pos+1)))
    perm = np.lexsort((at,np.tile(x,2)))
    times = at[perm]
    kinds = np.tile(x,2)[perm]
    occupancy = np.cumsum(np.where(perm<len(x),1,-1))
    duration = np.diff(times,append=last)
    duration[:-1][kinds[1:]!=kinds[:-1]]=0
    assert min(occupancy)>=0 and duration @ occupancy == width*last
    return (math.log2(width)-(duration @ g(occupancy))/(width*last),
            (duration @ (occupancy>0))/last)


def check_mean(x):
    h,w = interval_mean(x,N)
    p,a = interval_mean(x[:-1],N-1)
    j,b = interval_mean(41*x[:-1]+x[1:],N-1)
    return np.array([h,h+COEF*(w-1)/N,j-p,j-p+COEF*(b-a)/(N-1)])


def metrics(row,target):
    info = describe(row,target)
    den = MAX-row
    ratio = (MAX-target)/np.where(den>0,den,np.inf)
    within = float(np.mean(abs(ratio-1)<=.1))
    summary = {k:info.get(k) for k in ("nonpositive","mean_error","shift","factor")}
    summary.update(within=within,passed=bool(not info.get("material",True)
                                           and info["nonpositive"]==0 and within>=.90))
    return summary


def main():
    out = {}
    primary = json.loads((OUT/"order.json").read_text())
    for lang in ("EN","FI"):
        book = read_source(lang)[1]
        runes = [[] for _ in range(50)]
        for w,r,a,b in book:
            runes[r-1].append(w)
        rows = []
        errors = []
        for offset in range(50):
            rr = runes[offset:]+runes[:offset]
            train = [w for rune in rr[:25] for w in rune]
            test = [w for rune in rr[25:] for w in rune]
            vocab = top(train)
            assert vocab == ranked(train)
            code = {w:i for i,w in enumerate(vocab)}
            x,y = [np.array([code[w] for w in t if w in code]) for t in (train,test)]
            tx,ty = [np.repeat(estimates(z)[::2],2) for z in (x,y)]
            mean = rolling(x,N).mean(0)
            errors.append(float(max(abs(mean-check_mean(x)))))
            assert errors[-1]<1e-10
            bias = mean-tx
            estimates_y = rolling(y,N)
            fold = dict(first=offset+1,train=len(x),test=len(y),bias=bias.tolist(),ref=ty[::2].tolist())
            for j,k in enumerate(LABELS):
                raw = metrics(estimates_y[:,j],ty[j])
                adjusted = metrics(estimates_y[:,j]-bias[j],ty[j])
                if offset==0:
                    old = primary[lang+"_split"]["all"][k]
                    assert max(abs(raw[a]-old[a]) for a in ("mean_error","shift","factor"))<1e-10
                fold[k] = dict(raw=raw,adjusted=adjusted)
            rows.append(fold)
        result = dict(max_error=max(errors),folds=rows)
        for k in LABELS:
            result[k] = {field:sum(r[k][field]["passed"] for r in rows) for field in ("raw","adjusted")}
            print(lang,k,result[k],rows[0][k]["adjusted"],flush=True)
        out[lang]=result
    save("transfer",out)


if __name__=="__main__":
    main()
