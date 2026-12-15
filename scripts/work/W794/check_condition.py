"""Finite conditional-sampling checks and unweighted mask frequencies."""
from itertools import product
from collections import Counter
import json
import time
import numpy as np
from base import gen, OUT, dump, CP, CC, LANG
from condition import enforce, conditioned, options, EP, EQ, EC, OBS
from large_decide import large


def toy_graph():
    # Compare every assignment on a six-letter toy to parity masses.
    g = gen('verify','parities')
    n,d = 480,6
    v = g.integers(d,size=(n,9,50))
    bind = g.choice([-1,0,1],p=[.72,.14,.14],size=(n,len(EP)))
    b,w = enforce(g,v,d,bind)
    for x,requirements,ans,p in zip(v,bind,b,w):
        def ok(bits):
            for a,c,i,z in zip(EP,EQ,EC,requirements):
                if z>=0 and int(bits[x[a,i]]!=bits[x[c,i]])!=z:
                    return False
            return True
        assert sum(ok(vec) for vec in product(range(2),repeat=d))==p*2**d
        assert not p or ok(ans)
    return n


def toy_rank():
    # Enumerate four relevant panel calls at one shared clock, with four ranks.
    # Check exact constrained masses by summing likelihood-weighted paths.
    g = gen('verify','small')
    raw = [(0,0),(0,1),(1,0),(1,1),(2,0),(2,1)]
    designs = [[raw[i] for i in v] for v in [(0,0,1,1),(0,2,0,2),(0,2,1,3),
              (0,2,0,3),(0,2,1,2),(0,1,2,0),(0,4,1,2),(1,2,3,5),(0,3,2,1)]]
    q = 4
    ids = [0,1,6,8]
    sites = (np.array([0,6]),np.array([1,8]),np.array([1,1]))
    runs = 25000
    maxerr = 0.
    for design in designs:
        mass = Counter()
        for vals in product(range(q),repeat=4):
            if all(a[0]!=b[0] or ((a==b)==(vals[i]==vals[j]))
                   for i,a in enumerate(design) for j,b in enumerate(design)):
                mass[vals[0]!=vals[1],vals[2]!=vals[3]]+=1
        exact = Counter()
        def step(prev,weight):
            if len(prev)==4:
                exact[prev[0]!=prev[1],prev[2]!=prev[3]]+=weight
                return
            i = len(prev)
            avail = [z for z in range(q) if all(design[j][0]!=design[i][0] or
                        ((design[i]==design[j])==(z==v)) for j,v in enumerate(prev))]
            for z in avail:
                step(prev+[z],weight/len(avail))
        step([],1.)
        assert all(abs(exact[k]-v/sum(mass.values()))<1e-12 for k,v in mass.items())
        x,h = np.zeros((runs,9,2),np.int16),np.zeros((runs,9,2),np.int16)
        h[:]=np.arange(9)[None,:,None]+4
        for i,(u,v) in zip(ids,design):
            h[:,i,1],x[:,i,1]=u,v
        for key in product([False,True],repeat=2):
            y,w = conditioned(g,x,h,np.array(key),q,sites)
            err = abs(w.mean()-exact[key])
            assert err < .018
            maxerr = max(maxerr,err)
            for i,a in enumerate(ids):
                for j,b in enumerate(ids):
                    if design[i][0]==design[j][0]:
                        assert ((y[:,a,1]==y[:,b,1])==(design[i]==design[j])).all()
    return dict(designs=len(designs),masks=4,n=runs,maxerr=maxerr)


def full():
    # Unpack the stored edit intervals by literal clock numbers.
    results = {}
    seen = 0
    for lang in LANG:
        data = json.loads((OUT/('condition_'+lang+'.json')).read_text())['data']
        for m in (2,3,4):
            arrays = [large(lang+str(m),role) for role in ('train','cal','own')]
            d = np.concatenate([a[:,7:9] for a in arrays])
            for s,mask in OBS.items():
                opt = options(m,s)
                if opt is None:
                    continue
                ok = np.ones(len(d),bool)
                for p,c,neq in zip(CP,CC,mask):
                    j = 0 if p==0 else 1
                    ok &= ((d[:,j]>>(c-(25,21)[j]))&1)==neq
                k = int(ok.sum())
                row = data[f'{m}-{s}']
                q = row['mass']
                z = (k-len(d)*q)/np.sqrt(len(d)*q*(1-q)+(len(d)*row['mass_se'])**2)
                if len(d)*q>=20:
                    assert abs(z)<5
                    seen+=1
                results[f'{lang}{m}-{s}'] = dict(n=len(d),hits=k,expected=len(d)*q,standardized=z)
    return dict(checked_common=seen,cells=results)


if __name__ == '__main__':
    t = time.perf_counter()
    res = dict(parity=toy_graph(),rank=toy_rank(),checks=full(),seconds=time.perf_counter()-t)
    dump('verify_condition',res)
    print(res)
