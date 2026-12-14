"""Aggregate repeatability of a fixed shared_1 screen. No key output."""
from hashlib import sha256
import itertools as it
import json
import time
import numpy as np
from scipy.stats import binomtest

import benchmark as b
from conditional import packets, BANKS


def cycles(q):
    remaining=set(range(len(q)))
    while remaining:
        x=min(remaining)
        c=[]
        while x in remaining:
            remaining.remove(x)
            c.append(x)
            x=q[x]
        yield c


def covered(q,read):
    return sum(len(c) for c in cycles(q) if set(c).intersection(read))


def finite():
    result=[]
    for n,r in [(5,2),(6,2),(6,3),(7,3)]:
        fixed=range(r)
        total=full=0
        for perm in it.permutations(range(n)):
            if any(perm[v]<r for v in fixed):
                continue
            total+=1
            full+=covered(perm,fixed)==n
        assert full*(n-r)==r*total
        result.append(dict(n=n,r=r,total=total,full=full))
    return result


def lookup(row,read):
    # Decompose into disjoint cycles; index each time directly.
    table=np.zeros((len(read),max(b.LENS)),dtype='u1')
    for cyc in cycles(row):
        for a,x in enumerate(read):
            if x in cyc:
                table[a,:]=np.array(cyc)[(np.arange(max(b.LENS))+cyc.index(x))%len(cyc)]
    assert np.unique(table[:,:83]).size==covered(row,read)
    check=set()
    for x in read:
        for _ in range(83):
            check.add(x)
            x=row[x]
    assert len(check)==covered(row,read)
    return table


def draw(rng,book,box,fixed):
    lines=packets(rng,book)
    varied=np.tile(np.frombuffer(b.D,'u1'),(b.N,1))
    varied[:,:74]=rng.permuted(varied[:,:74],axis=1)
    scores=np.zeros((3,b.N),dtype='<u2')
    # W2 first. Intersect by successive prefix agreement at the panel level
    # instead of using the precomputed ordered panel cuts.
    order=[3,8,7,6,5,4,2,1,0]
    pair_weight=[b.W[np.ix_(deck,deck)].astype('u1') for deck in fixed]
    n=0
    for step in range(1,len(order)):
        i=order[step]
        depth=max(int(b.PREF[i,j]) for j in order[:step])
        n+=b.LENS[i]-depth
        times=np.arange(depth-1,b.LENS[i])
        slot=box[lines[i][:,depth-1:],times]
        for j,mat in enumerate(pair_weight):
            scores[j]+=mat[slot[:,:-1],slot[:,1:]].sum(axis=1,dtype='u2')
        wire=np.take_along_axis(varied,slot,axis=1)
        scores[2]+=b.W[wire[:,:-1],wire[:,1:]].sum(axis=1,dtype='u2')
    assert n==817
    return scores


def classify(a,c):
    minus=int((a<c).sum())
    plus=int((a>c).sum())
    x,y=np.quantile(a,[.025,.975],method='inverted_cdf')
    if x>78 or y<78 or np.quantile(c,.025,method='inverted_cdf')<=78:
        return False
    if np.median(a.astype('i4')-c)>=0 or minus<=plus:
        return False
    return binomtest(minus,minus+plus,.5,alternative='greater').pvalue<=.01/8


def analyze(li,book):
    parent=json.loads((b.OUT/f'conditional_shared_1_{b.LANG[li]}.json').read_text())
    signatures=[sha256(),sha256()]
    events=[]
    support=[]
    for r in range(BANKS):
        rng=b.rng_for(3,2,li,r)
        read,rows=b.generate(rng,2,len(b.ALPH[li]))
        assert len(set(rows))==1
        table=lookup(rows[0],read)
        support.append(covered(rows[0],read))
        d=np.frombuffer(b.D,'u1')
        sham=d.copy()
        rng.shuffle(sham[:74])
        runs=[]
        for j,source in enumerate([rng,b.rng_for(6,2,li,r)]):
            triple=draw(source,book,table,[d,sham])
            signatures[j].update(sha256(triple.tobytes()).digest())
            runs.append([classify(a,triple[-1]) for a in triple[:2]])
        events.append(runs)
    assert signatures[0].hexdigest()==parent['sha256']
    events=np.array(events)
    persist=events.all(axis=1)
    full=np.array(support)==83
    result=dict(B_replay=True,second_digest=signatures[1].hexdigest(),all_reachable=int(full.sum()),
                full_prior=len(b.ALPH[li])/(83-len(b.ALPH[li])))
    for i,arm in enumerate(['D','sham']):
        first,second=events[:,:,i].T
        assert int(first.sum())==parent[arm]['passes']
        result[arm]=dict(first=int(first.sum()),second=int(second.sum()),both=int(persist[:,i].sum()),
                         first_full=int((first&full).sum()),both_full=int((persist[:,i]&full).sum()))
    a=int((persist[:,0]&~persist[:,1]).sum())
    c=int((persist[:,1]&~persist[:,0]).sum())
    result.update(D_only=a,sham_only=c,sign_p=binomtest(a,a+c,alternative='greater').pvalue if a+c else 1.)
    return result


def main():
    start=time.monotonic()
    report={'tiny':finite(),'cells':{}}
    for li,book in enumerate(b.read_books()):
        c=analyze(li,book)
        report['cells'][b.LANG[li]]=c
        print(b.LANG[li],c,flush=True)
    lo,hi=sorted(report['cells'].values(),key=lambda c:c['sign_p'])
    lo['holm']=min(1.,lo['sign_p']*2)
    hi['holm']=max(lo['holm'],hi['sign_p'])
    report['passed']=hi['holm']<=.01
    report['seconds']=round(time.monotonic()-start,3)
    b.dump('persist.json',report)


if __name__=='__main__':
    main()
