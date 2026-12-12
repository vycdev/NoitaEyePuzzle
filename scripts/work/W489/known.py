"""Known-rate controls at the same sample lengths, W489 B."""
import json
import math
import numpy as np

from calibrate import OUT, SEED, SIZES, LABELS, MAX, BITS, estimates, report, save
from replay import read_source, replay

GRID = [110,300]+[1027*2**i for i in range(6)]


def chain(x, alpha):
    counts = np.bincount(41*x+np.roll(x,-1),minlength=41**2).reshape(41,41)+alpha
    assert np.array_equal(counts.sum(0),counts.sum(1)) and counts.min()>=0
    p = counts.sum(1)/counts.sum()
    transition = counts/counts.sum(1)[:,None]
    assert np.max(abs(p @ transition-p))<1e-14
    loss = -np.log2(transition,where=transition>0,out=np.zeros_like(transition))
    target = dict(H0=float(-p@np.log2(p)),H1=float(p@(loss*transition).sum(1)))
    assert abs(target["H1"]-sum(-v/counts.sum()*math.log2(v/row.sum())
                                  for row in counts for v in row if v)) < 1e-11
    return p,transition,loss,target


def simulate(rng,p,transition,loss):
    size = 1000
    paths = np.empty((max(GRID),size),dtype=np.int16)
    paths[0] = rng.choice(41,size=size,p=p)
    cdf = transition.cumsum(1)
    cdf[:,-1] = 1.
    flat = (cdf+np.arange(41)[:,None]).ravel()
    total = np.zeros(size)
    for i in range(1,len(paths)):
        prev = paths[i-1]
        u = rng.random(size)
        paths[i] = np.searchsorted(flat,prev+u,side="right")-41*prev
        if i<=10:
            assert np.array_equal(paths[i],(cdf[prev]<=u[:,None]).sum(1))
        assert np.all(transition[prev,paths[i]]>0)
        total += loss[prev,paths[i]]
    return paths.T.copy(),total/(len(paths)-1)


def main():
    data = json.loads((OUT/"calibration.json").read_text())
    out = {}
    rng = np.random.default_rng(SEED+2)
    for lang in ("EN","FI"):
        m = data[lang+"_split"]
        codes = {w:i for i,w in enumerate(m["vocabulary"])}
        x = np.array([codes[w] for w,r,a,b in read_source(lang)[1] if r<26 and w in codes])
        for alpha in (0,.5):
            p,t,loss,target = chain(x,alpha)
            paths,rates = simulate(rng,p,t,loss)
            z = (np.mean(rates)-target["H1"])/np.std(rates,ddof=1)*math.sqrt(len(rates))
            assert abs(z)<6
            tag = f"{lang}_{alpha}"
            entry = dict(true=target, training=len(x), support=int((t>0).sum()), z=z,grid={})
            for n in sorted(GRID+[m["retained"]]):
                est = np.array([replay(y[:n]) for y in paths])
                for i in (0,499,999):
                    assert max(abs(est[i]-estimates(paths[i,:n].tolist())))<1e-10
                rows = report(est,target)
                for j,k in enumerate(LABELS):
                    den = MAX-est[:,j]
                    ratio = (MAX-rows[k]["ref"])/np.where(den>0,den,np.inf)
                    rows[k]["within"] = float(np.mean(abs(ratio-1)<=.1))
                entry["grid"][n] = rows
            entry["stable"] = {k:next((n for n in GRID[2:] if all(
                not entry["grid"][s][k]["material"] for s in GRID if s>=n)),None) for k in LABELS}
            out[tag] = entry
            print(tag,target,entry["stable"],z,flush=True)
    save("known",out)


if __name__=="__main__":
    main()
