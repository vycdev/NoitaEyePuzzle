"""Follow-up 7: exact W771 membership shuffles conditioned on the full return geometry."""
import ast
import itertools
from collections import Counter
import json
import time
from types import SimpleNamespace
import numpy as np
from base import (WORK, OUT, TMP, L, E, SPEC, X, LEN, NCLK, C, CELLS, count, slow, rng,
                  selected, dump)
from placement import masks, cost
import decide as main
import large_decide as fresh


def null_lib():
    path = WORK/'W771/w771lib.py'
    module = ast.parse(path.read_text())
    module.body = [f for f in module.body if isinstance(f,(ast.FunctionDef,ast.ClassDef)) and
                   f.name in ['Structure','valid','violations','start_of']]
    env = dict(WINDOWS=X.L.WINDOWS,MAXLAG=30,FIXED_UPTO=2,SHORT=X.L.SHORT,
               G1={0,1,2},G2={6,7,8},np=np)
    exec(compile(module,str(path),'exec'),env)
    N = SimpleNamespace(Structure=env['Structure'],valid=env['valid'],violations=env['violations'])
    w = selected('W778/exact_null.py',['factor','permitted','toy','draw'],
                 dict(N=N,rng=rng,np=np,itertools=itertools,Counter=Counter))
    return N,w


def sample():
    N,w = null_lib()
    toy = w['toy']()
    s = N.Structure(E,maxlag=0)
    allrows = []
    for a in w['draw'](s,19999,'complete-return-window'):
        assert not N.violations(s,a).any()
        v = np.full((len(a),9,NCLK),-1,np.int16)
        for i,n in enumerate(LEN):
            v[:,i,:n] = a[:,s.slot[i]]
            assert (np.sort(v[:,i,:n],axis=-1)==sorted(E[i])).all()
            assert (v[:,i,:3]==E[i][:3]).all()
            assert (v[:,i,1:n]!=v[:,i,:n-1]).all()
        for (i,j),l in L.SPRE.items():
            assert (v[:,i,1:l+1]==v[:,j,1:l+1]).all()
            assert (v[:,i,l+1]!=v[:,j,l+1]).all()
        for (i,j),(c,d) in X.L.WINDOWS.items():
            eq = np.array(E[i][c:d+1])==E[j][c:d+1]
            assert ((v[:,i,c:d+1]==v[:,j,c:d+1])==eq).all()
        batch = []
        for spec in SPEC.values():
            y,ok = C['reader'](v,spec)
            assert ok.all()
            stats = count(y)
            assert slow(y[0])==stats[0].tolist()
            pack = [row[:n].tolist() for row,n in zip(v[0],LEN)]
            assert np.array_equal(C['ref_trace'](pack,spec),y[0])
            batch.append(np.column_stack((stats,masks(y))))
        assert np.array_equal(batch[1],batch[4])
        allrows.append(np.stack(batch,axis=1))
    arr = np.concatenate(allrows)
    assert arr.shape==(19999,6,5)
    np.save(TMP/'matched.npy',arr)
    return dict(toy=toy,slots=s.ns,units=len(s.units),draw=w['draw'].info)


def compare(arr):
    totals = [[],[]]
    ey = json.loads((OUT/'eyes.json').read_text())
    f = json.loads((OUT/'precision.json').read_text())['cells']
    valid = {}
    diagnostics = {}
    for lang,m in CELLS:
        key = lang+str(m)
        mat = main.model(main.get('train',key),main.get('cal',key))
        p = main.evaluate(arr,*mat)
        totals[0].append(p)
        if m not in valid:
            z = cost(arr[...,3:],m,verify=False)[...,0].sum(-1)
            valid[m] = np.concatenate((arr[...,:2],z[...,None]),axis=-1)
        fun = fresh.model(fresh.mrz(fresh.large(key,'train')),fresh.mrz(fresh.large(key,'cal')),True,0)[1]
        q = fun(valid[m])
        totals[1].append(q)
        diagnostics[key]=dict(MR=(p<=100).sum(0),MRZ=(q<=5000).sum(0),
                              impossible=(q==0).sum(0))
    eye_max=[max(max(d['p_num']) for d in ey['decisions'].values()),
             max(max(d['MRZ0']['p_num']) for d in f.values())]
    stats = []
    for i,cut in enumerate([100,5000]):
        maxima = np.array(totals[i]).max((0,2))
        u = int((maxima<=eye_max[i]).sum())
        stats.append(dict(all_flag=int((maxima<=cut).sum()),eye=eye_max[i],
                          lower=u,adjusted=min(1,2*(u+1)/20000),median=np.median(maxima)))
    return dict(all=stats,diagnostics=diagnostics,
                quantiles=np.percentile(arr[:,:,:2],[0,5,50,95,100],axis=0))


if __name__ == '__main__':
    t = time.perf_counter()
    meta = sample()
    res = compare(np.load(TMP/'matched.npy'))
    print(res['all'],res['quantiles'],flush=True)
    dump('matched',dict(summary=res,draw=meta,seconds=time.perf_counter()-t))
