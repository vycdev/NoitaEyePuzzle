"""Fresh structure-matched shuffles and checks against all observed comparisons."""
import ast
from collections import Counter
import itertools
from types import SimpleNamespace
import time
import numpy as np
from compare import measures
from shared import B, C, TMP, rng


def matched():
    context = dict(ast=ast,WORK=B.WORK,X=B.X,SimpleNamespace=SimpleNamespace,np=np,
                   selected=B.selected,rng=rng,itertools=itertools,Counter=Counter)
    lib = B.selected('W794/matched.py',['null_lib'],context)
    N,w = lib['null_lib']()
    toy = w['toy']()
    s = N.Structure(B.E,maxlag=0)
    out = []
    for a in w['draw'](s,19999,'W811-condition-on-returns'):
        assert not N.violations(s,a).any()
        v = np.full((len(a),9,B.NCLK),-1,np.int16)
        for i,n in enumerate(B.LEN):
            v[:,i,:n] = a[:,s.slot[i]]
            assert (np.sort(v[:,i,:n],axis=-1)==sorted(B.E[i])).all()
            assert (v[:,i,:3]==B.E[i][:3]).all()
            assert (v[:,i,1:n]!=v[:,i,:n-1]).all()
        for (i,j),l in B.L.SPRE.items():
            assert (v[:,i,1:l+1]==v[:,j,1:l+1]).all()
            assert (v[:,i,l+1]!=v[:,j,l+1]).all()
        for (i,j),(c,d) in B.X.L.WINDOWS.items():
            eq = np.array(B.E[i][c:d+1])==B.E[j][c:d+1]
            assert ((v[:,i,c:d+1]==v[:,j,c:d+1])==eq).all()
        batch = []
        for spec in B.SPEC.values():
            y,ok = B.C['reader'](v,spec)
            assert ok.all()
            stats = measures(y)
            assert B.slow(y[0])==stats[0,:3].tolist()
            pack = [row[:n].tolist() for row,n in zip(v[0],B.LEN)]
            assert np.array_equal(B.C['ref_trace'](pack,spec),y[0])
            batch.append(stats)
        assert np.array_equal(batch[1],batch[4])
        out.append(np.stack(batch,axis=1))
    arr = np.concatenate(out)
    assert arr.shape==(19999,6,5)
    path = TMP/'matched.npy'
    np.save(path,arr)
    return dict(toy=toy,slots=s.ns,units=len(s.units),draw=w['draw'].info,
                receipt=B.receipt(path),ranges=np.percentile(arr[:,:,:3],[0,5,50,95,100],axis=0))


def batch():
    out = {}
    for family in ('labels','decks','eye'):
        g = rng('primary',family)
        vals = []
        for _ in range(1 if family=='eye' else 8):
            pack = B.X.relabelled(g,B.E) if family=='labels' else B.E
            decks = B.DK if family!='decks' else {k:B.X.random_deck(g,b) for k,b in B.DK.items()}
            a = []
            for spec in B.SPEC.values():
                y,ok = B.C['reader'](B.C['grid']([pack]),spec,decks)
                a.append(measures(y)[0] if ok[0] else [-1]*5)
            v = np.array(a)
            assert np.array_equal(v[:,:3],C.inspect([pack],decks)[0][0])
            vals.append(v)
        out[family] = np.array(vals)
    return out


if __name__=='__main__':
    t = time.perf_counter()
    meta = matched()
    meta['seconds'] = time.perf_counter()-t
    B.dump('selection',meta)
    print(meta['seconds'],flush=True)
