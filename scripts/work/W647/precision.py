"""Fresh M comparison by direct permutation and rejection."""
from trial import old, rng, score, save
from collections import Counter
import time

def ordinary(x,mask,g):
    out = []
    for m,h in zip(x,mask):
        ix = sorted(set(range(len(m))) - h)
        vals = [m[i] for i in ix]
        y = m[:]
        while True:
            for i,z in zip(ix,g.sample(vals,len(vals))):
                y[i] = z
            if all(y[j-1] != y[j] for j in range(1,len(y))):
                break
        assert sorted(y)==sorted(m)
        out.append(y)
    return out


if __name__ == '__main__':
    start = time.monotonic()
    x,mask,runs = old.load()
    hist = Counter()
    panels = [Counter() for m in x]
    for i in range(19999):
        y = ordinary(x,mask,rng('precision',i))
        t = [0]*len(x)
        for p,a,b in runs:
            t[p] += score(y[p][a:b])
        hist[sum(t)] += 1
        for h,z in zip(panels,t):
            h[z] += 1
    save('precision',dict(hist=sorted(hist.items()),panels=[sorted(h.items()) for h in panels],
                          seconds=time.monotonic()-start))
