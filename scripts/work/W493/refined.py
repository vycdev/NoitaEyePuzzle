"""Refined count matching and rigid panelwise translations."""
import csv
import json
import math
import time
from collections import defaultdict, Counter
import itertools as it
import numpy as np
from main import plan,rng_for,shuffle_masks,dump,OUT,UNITS,A,NAMES
from exact import recover,values,rates
from localize import holm


def panels():
    w=[[] for _ in NAMES]
    for r in csv.DictReader(open("data/derived/trigrams.csv")):
        if int(r["index"]):
            s=r["message"]
            w[NAMES.index(s[0].upper()+s[-1])].append(int(r["value"]))
    spans=[set() for _ in w]
    for r in json.loads(A.read_text())["rows"]:
        for name,(a,b) in zip(r["bodies"],r["coordinates"]):
            spans[NAMES.index(name)].update(range(a,b))
    return list(map(np.array,w)),spans


def refine(x,op,end,words,i):
    counts=np.array([np.bincount(w,minlength=83) for w in words])
    early=np.array([np.bincount(w[:24],minlength=83) for w in words])
    blocks=[]
    for u,c,f,k in plan(x,op,end):
        group=list(UNITS[u])
        assert (counts[group].sum(0)==x[u]).all()
        other=early.sum(0)-early[group].sum(0)
        classes=defaultdict(list)
        for j in f:
            key=(tuple(counts[group,j]) if i&1 else (),other[j] if i&2 else 0)
            classes[key].append(j)
        for idx in classes.values():
            blocks.append((u,c,np.array(idx),int(end[u,idx].sum())))
    return blocks


def translations(x,op,end,words,spans):
    plans=[]
    diagnostics=[]
    for u,g in enumerate(UNITS):
        offsets=[range(24-min(spans[i]),len(words[i])-max(spans[i])) if spans[i] else [0] for i in g]
        target=Counter(x[u,end[u]&~op[u]])
        # Bitsets allow independent verification with an explicit union of names.
        tickets=[[sum(1<<int(t) for t in set(words[i][np.array(sorted(spans[i]),int)+d]))
                  for d in off] for i,off in zip(g,offsets)]
        base=sum(1<<int(j) for j in np.flatnonzero(op[u]))
        names=np.arange(83)
        a=[]
        for indices in it.product(*(range(len(o)) for o in offsets)):
            tag=base
            for b,j in zip(tickets,indices):
                tag |= b[j]
            if tag.bit_count()!=int(end[u].sum()):
                continue
            row=np.unpackbits(np.frombuffer(tag.to_bytes(11,'little'),np.uint8),bitorder='little')[:83].astype(bool)
            if Counter(x[u,row&~op[u]])==target:
                a.append(row)
        counts=Counter(tuple(names[row]) for row in a)
        other=Counter()
        for delta in it.product(*offsets):
            seen=set(np.flatnonzero(op[u]))
            for i,d in zip(g,delta):
                seen.update(words[i][s+d] for s in spans[i])
            if sorted(x[u,list(seen)])==sorted(x[u,end[u]]):
                other[tuple(sorted(seen))]+=1
        assert counts==other and tuple(names[end[u]]) in counts
        plans.append(np.stack(a))
        diagnostics.append(dict(ranges=[[min(o),max(o)] for o in offsets],
                                all=math.prod(map(len,offsets)),kept=len(a),unique=len(counts),
                                multiplicities=sorted(Counter(counts.values()).items())))
    return plans,diagnostics


def law(x,op,end,w,spans,i):
    if i==4:
        plans,d=translations(x,op,end,w,spans)
        size=math.prod(map(len,plans))
        def generate(rng,b):
            return np.stack([a[rng.integers(len(a),size=b)] for a in plans],axis=1)
        def enum():
            for rows in it.product(*plans):
                yield np.stack(rows)
        return size,d,generate,enum
    blocks=refine(x,op,end,w,i)
    eligible=[b for b in blocks if 0<b[-1]<len(b[2])]
    size=math.prod(math.comb(len(f),k) for u,c,f,k in eligible)
    def generate(rng,b):
        return shuffle_masks(rng,op,blocks,b)
    def enum():
        base=end.copy()
        for u,c,f,k in eligible:
            base[u,f]=False
        for indices in it.product(*(it.combinations(f,k) for u,c,f,k in eligible)):
            mask=base.copy()
            for (u,c,f,k),idx in zip(eligible,indices):
                mask[u,list(idx)]=True
            yield mask
    return size,eligible,generate,enum


def test(i,x,op,end,w,spans):
    size,d,draw,enum=law(x,op,end,w,spans,i)
    z=values(x,end[None])[0,2]
    rng=rng_for("refined",i)
    seen=set()
    a=[]
    seq=enum() if size<=200000 else None
    n=size if seq else 199999
    for j in range(0,n,2048):
        b=min(n-j,2048)
        m=np.stack(list(it.islice(seq,b))) if seq else draw(rng,b)
        assert np.all(m[:,op])
        for u,c,f,k in plan(x,op,end):
            assert (m[:,u,f].sum(axis=1)==k).all()
        seen.update(row.tobytes() for row in np.packbits(m.reshape(b,-1),axis=1))
        a.extend(values(x,m)[:,2])
    a=np.array(a)
    h=int((a<=z+1e-10).sum())
    result=dict(hits=h,n=n,p=h/n) if seq else rates(h,n)
    result.update(i=i,support=size,details=d,distinct=len(seen),z_q=np.quantile(a,[.025,.5,.975]))
    if len(seen)>=100:
        calls=[]
        for case in range(24):
            trial=draw(rng_for(f'refined-null-{i}',case),100)
            null=values(x,trial)[:,2]
            calls.append(int((null<=null[0]+1e-10).sum()))
        result.update(ranks=calls,false_calls=sum(k<=5 for k in calls))
    if len(seen)<100 or result["false_calls"]>2:
        result['raw_p']=result['p']
        result['p']=1.
    return result


if __name__=="__main__":
    t=time.perf_counter()
    x,m=recover()
    rows=[test(i,x,*m[:2],*panels()) for i in range(1,5)]
    holm(rows)
    dump("refined",rows)
    for r in rows:
        if r['i']!=4:
            del r['details']
        print(r)
    print(time.perf_counter()-t)
