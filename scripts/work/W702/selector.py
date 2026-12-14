"""Follow-up B. Raw-distance decomposition, selector power and order control."""
from collections import Counter
import ctypes as ct
import json
from random import Random
import sys
import time

import numpy as np
from screen import (ALPHA, BULK, CELLS, INC, LENS, OUT, PAIRS, books, decks_checked,
                    digest, emit, eye, generate, group, head, holm, inverse, matching,
                    nulls, tail, write)
from replay import triple_rows

LIB = ct.CDLL(str((BULK/'spectrum.so').resolve()))
LIB.spectrum.argtypes = [ct.c_int]+[ct.c_void_p]*4+[ct.c_int,ct.c_uint64,ct.c_void_p,ct.c_void_p]
LIB.spectrum.restype = ct.c_int
POLICIES = ['uniform','round','favorite']


def streams():
    # 512 plant seeds, then two source ensembles, then head and order draws.
    r=Random(702)
    return [[r.getrandbits(64) for _ in range(128)] for _ in CELLS], [r.getrandbits(64) for _ in range(4)]


def spectrum(w,m,n=0,seed=0,fast=False):
    """If n>0, m contains a single map and n includes the original wire."""
    lens=np.array(list(map(len,w)),dtype=np.int32)
    assert lens.tolist()==LENS
    x=np.ascontiguousarray(np.concatenate(w),dtype=np.uint8)
    m=np.ascontiguousarray(m,dtype=np.uint8)
    assert x.max()<83 and m.max()<30 and m.shape==((83,) if n else (len(m),83))
    y=np.zeros((n or len(m),4),dtype=np.int32)
    attempts=np.zeros(9,np.int32)
    sample=np.empty_like(x)
    bad=LIB.spectrum(len(y),x.ctypes.data,lens.ctypes.data,m.ctypes.data,y.ctypes.data,
                     (2 if fast else int(n>0)),seed,attempts.ctypes.data,sample.ctypes.data)
    assert bad==-1, bad
    if n:
        for a,b in zip(w,np.split(sample,np.cumsum(lens)[:-1])):
            assert sorted(a)==sorted(b) and (b[1:]!=b[:-1]).all()
    else:
        assert (y[:,0]==y[0,0]).all()
    return y,attempts,sample


def count_source(strings):
    hist=[Counter(s[j:j+3] for j in range(len(s)-2)) for s in strings]
    return np.array([sum(v*hist[j][key] for key,v in hist[i].items()) for i,j in PAIRS])


def recount(w,g):
    windows=triple_rows(w)
    pairs=[]
    for i,j in PAIRS:
        a,b=windows[i][:,None,:],windows[j][None,:,:]
        same=(g[a]==g[b]).all(axis=-1)
        h=(a!=b).sum(axis=-1)
        pairs.append(np.bincount(h[same],minlength=4))
    return np.array(pairs)


def alt(paths,g,policy):
    pools=[np.where(g==i)[0].tolist() for i in range(int(g.max())+1)]
    out=[]
    for path in paths:
        visit=Counter()
        row=[]
        for i in g[path]:
            choices=pools[i]
            if policy=='favorite':
                nxt=choices[int(bool(row) and row[-1]==choices[0])]
            else:
                nxt=choices[visit[i]%len(choices)]
                visit[i]+=1
            assert not row or nxt!=row[-1]
            row.append(nxt)
        out.append(row)
    return out


def power(idx,fast=False):
    t=time.perf_counter()
    cell=CELLS[idx]
    d,_=decks_checked()
    g=group(cell)
    lab=g[inverse([d])[0]]
    text=books()[cell[0]]
    seeds=streams()[0][idx]
    rows={key:[] for key in POLICIES}
    for seed in seeds:
        rng=Random(seed)
        paths,starts,names=generate(rng,text,cell)
        words=[text[b:b+n] for b,n in zip(starts,LENS)]
        reference=int(count_source(words).sum())
        expected=[[names[ALPHA[cell[0]].index(c)] for c in s] for s in words]
        sham=head(rng,d)
        maps=g[np.vstack([inverse([d]),nulls(rng,d,999)])]
        for policy in POLICIES:
            v=paths if policy=='uniform' else alt(paths,g,policy)
            assert all(g[x].tolist()==y and all(i!=j for i,j in zip(x,x[1:]))
                       for x,y in zip(v,expected))
            r=[]
            for b in (d,sham):
                w=emit(b,v)
                x,_,_=spectrum(w,maps)
                r.extend([tail(x[:,3]),tail(x.sum(1))])
                if b==d:
                    assert int(x[0].sum())==reference
                    buckets=x[0].tolist()
                    order,attempts,sample=spectrum(w,lab,1000,rng.getrandbits(64),fast)
                    assert np.array_equal(order[0],x[0])
                    y=order.sum(1)
                    # Compare first null to the remaining 998 and itself.
                    p,check=tail(y),tail(y[1:])
                    if len(rows[policy])==0:
                        sample_w=np.split(sample,np.cumsum(LENS)[:-1])
                        assert np.array_equal(recount(sample_w,lab).sum(0),order[1])
                        assert np.array_equal(recount(w,lab).sum(0),x[0])
            rows[policy].append(buckets+r+[p,check])
    result={}
    for policy,data in rows.items():
        z=np.array(data)
        flags=(z[:,4:]<=.0025).sum(axis=0).tolist()
        result[policy]=dict(flags=flags,medians=np.median(z[:,:4],axis=0).tolist(),data=data)
        print(cell,policy,flags,result[policy]['medians'],flush=True)
    write(f'selector_{idx}.json',dict(cell=cell,fast=fast,seconds=time.perf_counter()-t,
          fields=['d0','d1','d2','d3','original','inclusive','sham_original','sham_inclusive',
                  'order','exchangeable_order'],result=result))


def source(a,seed):
    t=time.perf_counter()
    rng=Random(seed)
    text=books()[a]
    counts=[]
    for _ in range(16384):
        w=[text[b:b+n] for n in LENS for b in [rng.randrange(len(text)+1-n)]]
        values=count_source(w)
        if len(counts)<32:
            # Independent string equality via grouped raw comparisons.
            u=[[ALPHA[a].index(c) for c in s] for s in w]
            assert np.array_equal(values,recount(u,np.arange(a)).sum(axis=1))
        counts.append(values)
    x=np.array(counts,dtype=np.int32)
    y=x.sum(1)
    z=(y[:,None]-x@INC.T).min(1)
    return dict(seconds=time.perf_counter()-t,hash=digest(x.tobytes()),min_drop=int(z.min()),
                distribution=np.quantile(y,[0,.025,.5,.975,1]).tolist()),y


def compare():
    t=time.perf_counter()
    _,seeds=streams()
    for i in range(4):
        assert json.loads((OUT/f'selector_{i}.json').read_text())['cell']==list(CELLS[i])
    d,d9=decks_checked()
    w=eye(d)
    source_sets={a:source(a,seed) for a,seed in zip(ALPHA,seeds)}
    heads=nulls(Random(seeds[2]),d,9999)
    primary=json.loads((OUT/'eyes.json').read_text())['settings']
    out={}
    for cell in CELLS:
        a,kind=cell
        g=group(cell)
        for tag,b in [('D',d),('D9',d9)]:
            key=f'{tag}_{a}_{kind}'
            m=g[np.vstack([inverse([b]),heads])]
            x,_,_=spectrum(w,m)
            y,attempts,sample=spectrum(w,m[0],10000,seeds[3])
            pairs=recount(w,m[0])
            assert pairs.sum(0).tolist()==x[0].tolist()==y[0].tolist()
            assert pairs[:,3].tolist()==primary[key]['pairs']
            sample_w=np.split(sample,np.cumsum(LENS)[:-1])
            assert recount(sample_w,m[0]).sum(0).tolist()==y[1].tolist()
            total=int(x[0].sum())
            def stats(z):
                v=z.sum(1)
                return dict(mean=float(v[1:].mean()),sd=float(v[1:].std(ddof=1)),
                            bounds=np.quantile(v[1:],[.025,.975]).tolist(),p=tail(v),
                            sha256=digest(z.tobytes()))
            result=dict(total=total,buckets=x[0].tolist(),pairs=pairs.tolist(),
                        matching=matching(pairs[:,1:].sum(1)),
                        max_drop=int((total-INC@pairs.sum(1)).max()),
                        heads=stats(x),order=stats(y),tries=attempts.tolist(),
                        lower_book=(1+int((source_sets[a][1]<=total).sum()))/16385)
            out[key]=result
    ps=[r[arm]['p'] for r in out.values() for arm in ['heads','order']]
    corrected=iter(holm(ps))
    for (key,r),rev in zip(out.items(),holm([s['lower_book'] for s in out.values()])):
        r['heads']['holm16']=next(corrected)
        r['order']['holm16']=next(corrected)
        r['holm8_lower_book']=rev
        print(key,r['buckets'],r['total'],r['heads']['p'],r['order']['p'],r['max_drop'],rev)
    for info,_ in source_sets.values():
        print(info)
    write('inclusive.json',dict(settings=out,book={a:v[0] for a,v in source_sets.items()},
                                seconds=time.perf_counter()-t))


if __name__=='__main__':
    if sys.argv[1]=='compare':
        compare()
    else:
        for idx in sys.argv[1:]:
            if idx!='fast':
                power(int(idx),'fast' in sys.argv)
