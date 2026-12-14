"""Upper certificate for every bounded-width interval partition of a slot ring."""
import json
from itertools import combinations
from random import Random
import sys
import time

import numpy as np
from screen import (ALPHA, CELLS, LENS, OUT, PAIRS, books, decks_checked,
                    digest, eye, holm, inverse, write)
from replay import read_eyes, positions
from selector import streams

CAPS=(4,6,8,10,12)


def pairs(w):
    # Stable ID = panel-pair order, left start, right start.
    triples=[np.array(list(zip(x,x[1:],x[2:])),dtype=int) for x in w]
    return np.concatenate([np.stack((np.repeat(triples[i],len(triples[j]),axis=0),
                                     np.tile(triples[j],(len(triples[i]),1))),axis=1)
                           for i,j in PAIRS])


def mask_for(x,y,n):
    if (y-x)%n>n//2:
        x,y=y,x
    unrolled=((1<<((y-x)%n))-1)<<x
    return (unrolled & ((1<<n)-1)) | (unrolled>>n)


def forced(rows,n):
    table=[[mask_for(x,y,n) for y in range(n)] for x in range(n)]
    return [table[a][d]|table[b][e]|table[c][f] for (a,b,c),(d,e,f) in rows.tolist()]


def infeasible(mask,h,n):
    bits=mask|(mask<<n)
    for _ in range(h-1):
        bits &= bits>>1
    return bool(bits)


def graph(masks,n,h):
    # adj[v] is a bitset of records incompatible with v, including duplicate
    # comparisons as distinct vertices. Each h-link interval needs a cut.
    covers=[0]*n
    for j,m in enumerate(masks):
        while m:
            low=m&-m
            covers[low.bit_length()-1]|=1<<j
            m-=low
    all_vertices=(1<<len(masks))-1
    runs=[sum(1<<((a+k)%n) for k in range(h)) for a in range(n)]
    cache={0:all_vertices}
    def supersets(need):
        if need not in cache:
            low=need&-need
            cache[need]=covers[low.bit_length()-1]&supersets(need-low)
        return cache[need]
    adj=[]
    for j,m in enumerate(masks):
        bad=0
        for seq in runs:
            if seq&m:
                bad |= supersets(seq & ~m)
        assert not bad & (1<<j)
        adj.append(bad)
    return adj


def partition(adj,order):
    # First-fit into a class iff incompatible with all its current members.
    classes=[]
    can=[]
    for i in order:
        bit=1<<i
        for k,options in enumerate(can):
            if options&bit:
                classes[k].append(i)
                can[k]&=adj[i]
                break
        else:
            classes.append([i])
            can.append(adj[i])
    return classes


def certificate(masks,h,n=83):
    ix=[i for i,m in enumerate(masks) if not infeasible(m,h,n)]
    chosen=[masks[i] for i in ix]
    adj=graph(chosen,n,h)
    order=range(len(adj))
    candidates=[partition(adj,seq) for seq in (order,sorted(order,key=lambda k:adj[k].bit_count()),
                                              sorted(order,key=lambda k:-adj[k].bit_count()))]
    best=min(candidates,key=len)
    cert=[[ix[i] for i in c] for c in best]
    return cert,list(map(len,candidates))


def verify(rows,cert,h,n=83):
    # Independent route using distances in both directions and sets of
    # ordered links. A legal arc has at most h vertices in each component.
    dist=np.abs(rows[:,0]-rows[:,1])
    eligible=np.flatnonzero((np.minimum(dist,n-dist)<h).all(axis=1))
    def conflict(links):
        for start in links:
            if (start-1)%n not in links and all((start+j)%n in links for j in range(1,h)):
                return True
        return len(links)==n
    feasible={}
    for i in eligible:
        links=set()
        for u,v in zip(*rows[i].tolist()):
            while u!=v:
                if (v-u)%n<h:
                    links.add(u)
                    u=(u+1)%n
                else:
                    u=(u-1)%n
                    links.add(u)
        if not conflict(links):
            feasible[int(i)]=links
    assert sorted(j for c in cert for j in c)==sorted(feasible)
    checks=0
    for c in cert:
        for i,j in combinations(c,2):
            assert conflict(feasible[i] | feasible[j])
            checks+=1
    return checks,len(feasible)


def tiny():
    rng=Random(702)
    settings=0
    for n,h in [(7,2),(7,3),(9,4)]:
        rows=np.array([[[rng.randrange(n) for _ in range(3)] for side in range(2)]
                       for k in range(500)])
        masks=forced(rows,n)
        cert,_=certificate(masks,h,n)
        verify(rows,cert,h,n)
        for bits in range(1,1<<n):
            cuts=[i for i in range(n) if (bits>>i)&1]
            if max(np.diff(cuts+[cuts[0]+n]))>h:
                continue
            labels=np.searchsorted(cuts,np.arange(n))%len(cuts)
            got=(labels[rows[:,0]]==labels[rows[:,1]]).all(axis=1)
            assert got.tolist()==[not m&bits for m in masks]
            assert sum(got)<=len(cert)
            settings+=1
    return settings


def synthetic_check(rows,h,cert,step,seed):
    rng=Random(seed)
    top=[]
    for _ in range(32):
        a=step if step!=1 else rng.choice([27,30])
        sizes=[1]*a
        for _ in range(83-a):
            sizes[rng.choice([i for i,v in enumerate(sizes) if v<h])]+=1
        g=np.roll(np.repeat(np.arange(a),sizes),rng.randrange(83))
        hit=(g[rows[:,0]]==g[rows[:,1]]).all(axis=1)
        assert int(hit.sum())<=len(cert)
        top.append(int(hit.sum()))
    return max(top)


def run(tag):
    t=time.perf_counter()
    d,d9=decks_checked()
    w=eye(d)
    original=pairs(w)
    inv=inverse([d,d9])[int(tag=='D9')].astype(int)
    # Independent numbering follows the ring one legal step at a time.
    inv2=positions()[int(tag=='D9')]
    raw=pairs([x[26:] for x in read_eyes()])
    out={}
    for step in (1,27,30):
        coord=inv*pow(step,-1,83)%83
        pos=coord[original]
        lookup={i*step%83:i for i in range(83)}
        check=np.array([lookup[int(i)] for i in inv2])[raw]
        assert np.array_equal(pos,check)
        masks=forced(pos,83)
        summary={}
        for h in CAPS:
            cert,choices=certificate(masks,h)
            nchecks,simple=verify(check,cert,h)
            top=synthetic_check(pos,h,cert,step,702+step*100+h)
            summary[h]=dict(simple=simple,bounds=choices,upper=len(cert),
                            paired_exclusions=nchecks,plant_max=top,
                            cert_sha256=digest(json.dumps(cert,separators=(',',':')).encode()))
            print(tag,step,h,simple,choices,top,round(time.perf_counter()-t,2),flush=True)
        out[step]=summary
    write(f'width_{tag}.json',dict(seconds=time.perf_counter()-t,settings=out))


def replay_source(a,seed,info):
    # Independent calculation by base-A triple codes and panel dot products.
    rng=Random(seed)
    book=books()[a]
    arr=np.array([ALPHA[a].index(c) for c in book],dtype=np.int32)
    tokens=(arr[:-2]*a+arr[1:-1])*a+arr[2:]
    hist=np.zeros((9,a**3),np.int32)
    y=[]
    for _ in range(16384):
        cur=[]
        for i,n in enumerate(LENS):
            k=rng.randint(0,len(book)-n)
            z=tokens[k:k+n-2]
            cur.append(z)
            np.add.at(hist[i],z,1)
        y.append([hist[i,cur[j]].sum() for i,j in PAIRS])
        for i,z in enumerate(cur):
            hist[i,z]=0
    x=np.array(y,dtype=np.int32)
    assert digest(x.tobytes())==info['hash']
    return x.sum(1)


def finish():
    t=time.perf_counter()
    info=json.loads((OUT/'inclusive.json').read_text())['book']
    source={a:replay_source(a,seed,info[str(a)]) for a,seed in zip(ALPHA,streams()[1])}
    records=[]
    for b in ('D','D9'):
        result=json.loads((OUT/f'width_{b}.json').read_text())['settings']
        for a,kind in CELLS:
            for h in CAPS:
                step=1 if kind=='block' else a
                bound=result[str(step)][str(h)]['upper']
                count=int((source[a]<=bound).sum())
                records.append(dict(b=b,a=a,kind=kind,h=h,upper=bound,le=count,p=(count+1)/16385))
    for r,p in zip(records,holm([x['p'] for x in records])):
        r['holm40']=p
        print(r['b'],r['a'],r['kind'],r['h'],r['upper'],r['le'],p)
    write('width_summary.json',dict(tiny=tiny(),seconds=time.perf_counter()-t,tests=records))


if __name__=='__main__':
    if sys.argv[1]=='finish':
        finish()
    elif sys.argv[1]=='tiny':
        print(tiny())
    else:
        run(sys.argv[1])
