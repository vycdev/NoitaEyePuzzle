"""SD check using uniform rank relabellings within a clock."""
import json
import time
import numpy as np
from base import OUT, CELLS, dump


def ceiling():
    # Physical lists of available outputs for each previous card, in deck order.
    lists = []
    for z in range(83):
        row = list(range(83))
        row.remove(z)
        lists.append(row)
    hist = np.zeros(82,int)
    for i,a in enumerate(lists):
        for j,b in enumerate(lists):
            pos = {k:v for v,k in enumerate(b)}
            count = sum(x in pos and u!=pos[x] for u,x in enumerate(a))
            assert count==max(abs(i-j)-1,0)
            hist[count]+=1
    assert sum(hist)==83**2 and hist[-1]==2
    return hist, int(np.flatnonzero(hist)[-1])/(82*81)


def data(name):
    return json.loads((OUT/(name+'.json')).read_text())


def estimate(lang,m,fraction):
    rank = data('condition_'+lang)['data'][str(m)+'-D9.SD']
    glyph = data('visible_'+lang+str(m))
    # Work with unconditional mass of rank pattern and its subset with R=0.
    a = np.array(rank['batches'])[:,[0,2]]*20/rank['n']
    b = np.array(glyph['batches'])[:,0]*20/glyph['n']
    p = a.mean(0)/b.mean()
    assert np.isclose(p[0],rank['mass']/glyph['mass'])
    assert np.isclose(p[1]/p[0],rank['conditional'][0])
    sd = np.hypot(a.std(0,ddof=1),p*b.std(ddof=1))/b.mean()
    return dict(rhs=p*fraction**2,se=sd*fraction**2/np.sqrt(20),
                support=rank['contributing'][:2])


if __name__ == '__main__':
    t = time.perf_counter()
    hist,f = ceiling()
    out = {l+str(m):estimate(l,m,f) for l,m in CELLS}
    for key,v in out.items():
        print(key,v)
    dump('sd_bound',dict(ordered_pairs=hist,maximum=f,cells=out,seconds=time.perf_counter()-t))
