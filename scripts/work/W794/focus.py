"""Last precision check of the D9-shaped subset of the SD visible event."""
import json
import sys
import time
import numpy as np
from base import rng,gen,OUT,dump,DEPTH
from visible import trial


def run(lang,m):
    t = time.perf_counter()
    labels = ('D9 precision',lang,m)
    g = rng(*labels,'source')
    bg,tg = gen(*labels,'bits'),gen(*labels,'tables')
    vals = np.array([trial(lang,m,g,tg,bg,500,i<20,focus=True) for i in range(6000)])
    v = vals.reshape(20,-1,6).sum(1)
    broad = json.loads((OUT/f'visible_{lang}{m}.json').read_text())
    assert broad['n']==3_000_000
    base = np.array(broad['batches'])[:,0]
    a = v.sum(0).reshape(2,3)
    p = a[:,0]/base.sum()
    var = v[:,[0,3]].var(0,ddof=1)+p*p*base.var(ddof=1)
    se = np.sqrt(var*20)/base.sum()
    eff = a[:,0]**2/np.maximum(a[:,1],1e-200)
    print(lang,m,time.perf_counter()-t,p,eff,a[:,2],flush=True)
    return dict(n=len(vals)*500,prob=p,se=se,eff=eff,contributing=a[:,2].astype(int),
                batches=v,seconds=time.perf_counter()-t)


if __name__ == '__main__':
    lang = sys.argv[1]
    dump('focus_'+lang,{m:run(lang,m) for m in DEPTH})
