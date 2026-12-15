"""Follow-up 8. Select replacement spans preserving one bit or the full relevant suffix."""
import sys
import time
from functools import lru_cache
import numpy as np
from base import (A, DK, W, L, DEPTH, EDITS, CP, CQ, CC, gen, rng, dump, TMP, validate, count,
                  roundtrip, audit_ranks)
from fresh import samples, histories, injections
from placement import masks,cost
import decide as main
import large_decide as fresh


@lru_cache(None)
def pool(lang,k):
    # W780 range(n-k), retaining multiplicities. Lexical frequency table.
    book = np.asarray(L.TEXT[lang][0],np.int32)
    rows = np.lib.stride_tricks.sliding_window_view(book,k)[:-1]
    code = rows@np.array([32**j for j in range(k)])
    ids,count = np.unique(code,return_counts=True)
    words = (ids[:,None]>>np.arange(k)*5)&31
    assert count.sum()==len(book)-k
    return words,count,rows


def compatible(words,bit,orig,sibling,h):
    valid = (words[:,0]!=orig[0]) & (words[:,-1]!=orig[-1]) & (words[:,0]!=sibling)
    for j in range(1,h+1):
        valid &= bit[words[:,-j]]==bit[orig[-j]]
    return valid


def changed(lang,m,variant,x,b,g,record):
    out = x.copy()
    valid = np.ones(len(x),bool)
    for number,(p,q,c,k) in enumerate(EDITS):
        words,freq,rows = pool(lang,k)
        h = min(m,k) if variant=='suffix' else 1
        ref = x[:,p,c:c+k]
        sib = x[:,2,c] if c==25 else x[:,7,c] if c==21 else np.full(len(x),-1)
        ids = np.arange(len(x))
        # Try independent starts in vector batches. Keep the first legal one.
        for r in range(5):
            if not len(ids):
                break
            idx = g.integers(len(rows),size=(len(ids),min(256,2**(h+2+r))))
            w = rows[idx]
            a = ids[:,None]
            ok = (w[:,:,0]!=ref[a,0]) & (w[:,:,-1]!=ref[a,-1]) & (w[:,:,0]!=sib[a])
            for j in range(1,h+1):
                ok &= b[a,w[:,:,-j]]==b[a,ref[a,-j]]
            chosen = ok.any(1)
            use = np.where(chosen)[0]
            out[ids[use],q,c:c+k] = w[use,ok[use].argmax(1)]
            ids = ids[~chosen]
        for i in ids:
            record[0,number]+=1
            keep = compatible(words,b[i],ref[i],sib[i],h)
            weights = freq*keep
            total = weights.sum()
            if record[0,number]<=4 or (not total and record[1,number]<2):
                assert total==compatible(rows,b[i],ref[i],sib[i],h).sum()
            if not total:
                record[1,number]+=1
                valid[i]=False
                continue
            j = np.searchsorted(weights.cumsum(),g.integers(total),side='right')
            out[i,q,c:c+k] = words[j]
        ix = np.where(valid)[0]
        for j in range(1,h+1):
            assert (b[ix,out[ix,q,c+k-j]]==b[ix,x[ix,p,c+k-j]]).all()
        assert (out[ix,q,c]!=sib[ix]).all()
    out = out[valid]
    validate(out)
    return out,b[valid]


def raw(y,audit):
    # SD rank to index in starting B (all labels replaced by their positions).
    z = np.zeros((len(y),4,50),np.int16)
    panels = [0,1,6,8]
    yy = y[:,panels,:50]
    for c in range(1,50):
        z[:,:,c] = yy[:,:,c]+(yy[:,:,c]>=z[:,:,c-1])
    ok = np.ones(len(y),bool)
    for i,(l,r) in enumerate([(25,50),(21,43)]):
        p = panels[2*i]
        edit = {d for a,q,c,k in EDITS if p==a for d in range(c,c+k)}
        delta = np.array([c in edit for c in range(l,r)])
        ok &= ((z[:,2*i,l:r]!=z[:,2*i+1,l:r])==delta).all(1)
    if audit:
        B = DK['D']
        for i in range(min(len(y),100)):
            for j,p in enumerate(panels):
                enc = W.enc_sd(B,y[i,p,1:50].tolist(),1,[B[74+p]])
                assert enc[1:]==[B[k] for k in z[i,j,1:]]
    return ok


def report(key,a):
    train,cal = main.get('train',key),main.get('cal',key)
    p = main.evaluate(a,*main.model(train,cal))
    q = fresh.model(fresh.mrz(fresh.large(key,'train')),fresh.mrz(fresh.large(key,'cal')),True,0)[1]
    z = q(a[:,[0,1,3]])
    def stats(x):
        return dict(n=len(x),zero_M=int((x[:,0]==0).sum()),le_one_R=int((x[:,1]<=1).sum()),
            also_le56_K=int(((x[:,1]<=1)&(x[:,2]<=56)).sum()),
            quantiles=np.percentile(x,[5,50,95],axis=0) if len(x) else None)
    return dict(total=stats(a),raw=stats(a[a[:,4]==1]),MR=int((p<=100).sum()),
                MRZ=int((z<=5000).sum()),hist=[np.bincount(v) for v in a.T])


def run(lang,m,n):
    t = time.perf_counter()
    g = rng('aware',lang,m,'text')
    bg = gen('aware',lang,m,'bits')
    variants = ['last','suffix']
    streams = {v:(gen('aware',lang,m,v,'edit'),gen('aware',lang,m,v,'table')) for v in variants}
    values = {v:[] for v in variants}
    record = {v:np.zeros((2,7),int) for v in variants}
    stats = [0,0]
    for lo in range(0,n,500):
        xx = samples(g,lang,500,stats)
        bb = bg.integers(2,size=(len(xx),A[lang]),dtype=np.int16)
        for variant in variants:
            eg,tg = streams[variant]
            x,b = changed(lang,m,variant,xx,bb,eg,record[variant])
            h = histories(x,b,m)
            y = injections(tg,x,h)
            if variant=='suffix':
                assert (h[:,CP,CC]==h[:,CQ,CC]).all()
                assert (y[:,CP,CC]==y[:,CQ,CC]).all()
            if not lo:
                audit_ranks(x[:100],h[:100],b[:100],y[:100],m)
                roundtrip(y[:100])
            ok = raw(y,lo==0)
            z = cost(masks(y),m,lo==0)[...,0].sum(1)
            assert (z<99).all()
            values[variant].append(np.column_stack((count(y),z,ok)).astype(np.int16))
        if (lo+500)%50000==0:
            print(lang,m,lo+500,round(time.perf_counter()-t,1),flush=True)
    key = lang+str(m)
    result = {}
    for variant in variants:
        a = np.concatenate(values[variant])
        result[variant] = report(key,a)
        np.save(TMP/f'aware-{key}-{variant}.npy',a)
    dump('aware_'+key,dict(n=n,redraws=stats,fallback_failed=record,cells=result,
                           seconds=time.perf_counter()-t))


if __name__ == '__main__':
    for m in DEPTH:
        run(sys.argv[1],m,500000)
