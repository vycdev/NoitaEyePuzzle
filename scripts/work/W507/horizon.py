"""Predict longer disjoint-rune means with fixed and extended training."""
from time import perf_counter
import numpy as np
from sample import SEED,N,source,save,direct
from profile import H,B,batch,q,best
from population import prices

SCALES = [1,2,4,8,16,32]
CUTS = np.unique(np.concatenate([N*s for s in SCALES]))


def data(lang,rng):
    records,counts = [],[]
    for text in source(lang).values():
        blocks = []
        for i in range(0,len(text)-3072+1,3072):
            w = text[i:i+3072]
            null = ''.join(rng.permutation(list(w)))
            iid = ''.join(map(chr,rng.integers(16,size=len(w),dtype=np.uint8)))
            rows = []
            for seq in [w,null,iid]:
                bits = np.array(prices(seq))[CUTS-1]
                assert list(bits)==[sum(p[2] for p in direct(seq[:n])) for n in CUTS]
                rows.append(bits/CUTS)
            blocks.append(rows)
        counts.append(len(blocks))
        records.append(np.mean(blocks,axis=0))
    return np.array(records),counts


def evaluate(arms,scales,mode,weights):
    s = scales[-1]
    subset = {'short':[1],'scaled':[s],'pooled':scales}[mode]
    train = np.unique(np.concatenate([N[:5]*r for r in subset]))
    k = len(train)
    n = np.concatenate((train,N[5:]*s))
    positions = np.searchsorted(CUTS,n)
    assert np.array_equal(CUTS[positions],n) and max(train)<n[k]
    y = weights@np.column_stack((arms[::2,positions[:k]],arms[1::2,positions[k:]]))
    f = batch(y,n=n,k=k)
    # Check every profiled prediction against a literal residual grid.
    x = np.exp(-B[:,None]*np.log(n))
    for j,h in enumerate(H):
        target = y[0,:k]-h
        v = x[:,:k]
        a = np.maximum(0,(v@target)/(v*v).sum(axis=1))
        err = ((a[:,None]*v-target)**2).sum(axis=1)
        p = best(err)
        assert abs(f['b'][0,j]-B[p])<1e-10
        assert np.allclose(f['pred'][0,j],h+a[p]*x[p],atol=1e-10,rtol=0)
    t = f['test']
    dt = t-t.min(axis=1,keepdims=True)
    mask = dt<=.05
    widths = 100-mask.argmax(axis=1)-mask[:,::-1].argmax(axis=1)
    out = dict(n=n,y=y[0],grid=t[0],width=widths[0]/20,width_q=q(widths[1:]/20),
               count=sum(widths[1:]>=20),four=sum(mask[1:,80]),zero=sum(mask[1:,0]),
               zero_gap=dt[0,0],zero_gap_q=q(dt[1:,0]),pair=sum(mask[1:,25]&mask[1:,60]),
               held_predictions=f['pred'][0,[0,25,60,80],k:])
    for name,e in [('train',f['train']),('held',t)]:
        j = best(e)
        ii = (np.arange(1,len(j)),j[1:])
        v = f['b'][ii]
        out[name] = dict(h=H[j[0]],b=f['b'][0,j[0]],test=t[0,j[0]],test_q=q(t[ii]),h_q=q(H[j[1:]]),
                         edges=[int(sum(u==a)) for u,a in ((j[1:],0),(j[1:],100),(v,.01),(v,1.))])
    return out


if __name__=='__main__':
    start = perf_counter()
    rng = np.random.default_rng(SEED+4)
    for lang in ['EN','FI']:
        a,counts = data(lang,rng)
        idx = rng.integers(17,size=(1999,17))
        weights = np.vstack(([1]*17,[np.bincount(r,minlength=17) for r in idx]))/17
        result = dict(counts=counts,cuts=CUTS,curves=a)
        for arm,name in enumerate(('verse','null','iid')):
            for mode in ('short','scaled','pooled'):
                out = {}
                for i,s in enumerate(SCALES):
                    out[s] = evaluate(a[:,arm],SCALES[:i+1],mode,weights) if s!=1 or mode=='short' else result[name+'_short'][1]
                result[name+'_'+mode] = out
                print(lang,name,mode,[(int(z['count']),int(z['four']),round(z['held']['test'],3)) for z in out.values()])
        save(lang+'_horizon',result)
    print(perf_counter()-start)
