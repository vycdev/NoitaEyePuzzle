"""Follow-up 8. Two packet-independent Hb2 table laws, compared with independent injections."""
import json
import sys
import time

import numpy as np
from common import (OUT,TMP,READ,LANG,SPEC,F,L,X,NCLK,equal,count,loops,output,score,reader,grid)
from joint import gen,sample,inputs,encode
from own_plants import physically_encode
from reproduce import build,pvalue

MODES = ['frequency','random']


def allocate(x,h,order,k):
    n,A = order.shape
    # order is a per-letter priority index. Each history has its own row for frequent letters.
    layout = np.where(order[:,None,:]<k,4*order[:,None,:]+np.arange(4)[None,:,None],
                      3*k+order[:,None,:])
    assert np.all(np.diff(np.sort(layout,axis=-1),axis=-1)>0)
    assert layout.max()<82
    y = layout[np.arange(n)[:,None,None],h,x].astype(np.int16)
    y[x<0] = -1
    return y


def draw():
    cal = np.empty((2,2,3,30000,2),np.int16)
    own = np.empty((2,2,13,500,13,2),np.int16)
    extra = np.empty((2,2,2,30500,2),np.int16)
    frequent = {}
    for li,lang in enumerate(LANG):
        A = len(L.ALPHA[lang])
        k = (82-A)//3
        freq = np.bincount(L.book(lang),minlength=A)
        fixed = np.argsort(-freq,kind='stable')
        frequent[lang] = dict(ordered=fixed[:k].tolist(),coverage=float(freq[fixed[:k]].sum()/freq.sum()))
        for fi,st in enumerate((1,3)):
            g = gen('allocation',lang,st)
            for i in range(0,30500,250):
                n = 250
                x = sample(g,lang,st,n)
                bits = g.integers(2,size=(n,A),dtype=np.int16)
                h,e,f = inputs(x,bits,st)
                order = np.tile(np.argsort(fixed),(n,1))
                for mode,priority in enumerate((order,g.permuted(order,axis=1))):
                    y = allocate(x,h,priority,k)
                    eq = equal(y)
                    assert (eq|~e).all()
                    # Exhaustive equality condition: same letter and (same history or one-rank letter).
                    tag = priority[np.arange(n)[:,None,None],x]
                    assert np.array_equal(eq,equal(x)&(equal(h)|(tag[:,X.OP,X.OC]>=k)))
                    kr = count(eq)
                    assert loops(y[0])==kr[0].tolist()
                    extra[mode,li,fi,i:i+n] = kr-f
                    if i<30000:
                        cal[mode,li,fi,i:i+n] = kr
                        if fi==1:
                            cal[mode,li,2,i:i+n] = kr
                        continue
                    for nr in ([82,83] if st==3 else [82]):
                        perm = g.permuted(np.broadcast_to(np.arange(nr,dtype=np.int16),(n,NCLK,nr)),axis=2)
                        z = perm[np.arange(n)[:,None,None],np.arange(NCLK),y]
                        z[y<0] = -1
                        assert np.array_equal(equal(z),eq)
                        for j,name in enumerate(READ):
                            if F[j]!=fi or (name=='RF') != (nr==83):
                                continue
                            v = encode(z,SPEC[name])
                            assert np.array_equal(v[:2],grid(physically_encode(name,z[:2])))
                            if name!='RF':
                                reread,ok = reader(v,SPEC[name])
                                assert np.array_equal(reread,z) and ok.all()
                            s = score(v)
                            assert np.array_equal(s[:,j],kr)
                            own[mode,li,j,i-30000:i-30000+n] = s
            print(lang,st,flush=True)
    np.savez_compressed(TMP/'allocation.npz',cal=cal,own=own,extra=extra)
    output('frequent',frequent)
    return cal,own,extra


def evaluate(cal,own,extra):
    result = {}
    data = np.load(TMP/'reproduce.npz')
    t0 = build(data['draw'],'KR')
    n3 = data['n3']
    eye = json.loads((OUT/'target.json').read_text())
    target = np.array([eye['eyes'][n]['counts'] for n in READ])
    exact = np.load(TMP/'exact.npy')
    def flags(rows,t):
        return pvalue(rows,t).max(-1)*160<=20001
    for m,name in enumerate(MODES):
        t = build(cal[m],'KR')
        d = extra[m]
        assert d.min()>=0
        e = pvalue(target,t)
        false = flags(own[m],t).sum(-1)
        n = int(flags(n3,t).sum())
        result[name] = dict(num=e.tolist(),max_num=int(e.max()),reject=bool(flags(target,t)),
                            power=bool(n>=400 and false.max()<=25),
                            n3=n,matched=int(flags(exact,t).sum()),own=false.tolist(),
                            independent_rule=flags(own[m],t0).sum(-1).tolist(),
                            extra_mean=d.mean(2).tolist(),extra_zero=(d==0).sum(2).tolist(),
                            extra_median=np.median(d,axis=2).tolist())
    return result


if __name__ == '__main__':
    t0 = time.perf_counter()
    if 'reuse' in sys.argv:
        saved = np.load(TMP/'allocation.npz')
        cal,own,extra = (saved[k] for k in ('cal','own','extra'))
    else:
        cal,own,extra = draw()
        output('allocation_draw',dict(seconds=time.perf_counter()-t0))
    t0 = time.perf_counter()
    if (TMP/'reproduce.npz').exists():
        result = evaluate(cal,own,extra)
        print(result)
        output('allocation',dict(results=result,seconds=time.perf_counter()-t0))
    else:
        print('draw saved')
