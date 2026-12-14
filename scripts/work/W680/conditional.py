"""Nested supplied-key experiment. A bank is the independent unit."""
from benchmark import (ALPH, COPY, CUT, D, FAMS, ID, LANG, LENS, N, OUT, REST, W,
                       decode, dump, encrypt, generate, read_books, rng_for, score)
from scipy.stats import beta, binom
import argparse
from hashlib import sha256
import json
import numpy as np
import time

BANKS=512
idx=np.arange(N)
scored=np.concatenate([np.arange(k,LENS[i])+sum(LENS[:i]) for i,k in CUT.items()])
assert len(scored)==817 and scored[0]==2
wi=W.astype('u1')
Darray=np.frombuffer(D,dtype='u1')
previous=np.concatenate([np.arange(1,n)+sum(LENS[:i]) for i,n in enumerate(LENS)])

def packets(rng,book):
    text=np.frombuffer(book,'u1')
    lines=[]
    for n,(p,k,sibs) in zip(LENS,COPY):
        starts=rng.integers(len(text)-n+1,size=N)
        for j in sibs:
            assert len(lines[j])==N
        if sibs:
            while True:
                bad=np.logical_or.reduce([text[starts+k]==lines[j][:,k] for j in sibs])
                if not bad.any():
                    break
                starts[bad]=rng.integers(len(text)-n+1,size=bad.sum())
        line=text[starts[:,None]+np.arange(n)]
        if k:
            line[:,:k]=lines[p][:,:k]
        lines.append(line)
    return lines

def slot_paths(lines,read,rows):
    # For pure shared actions the token read at time t is S^t(r_a).
    if len(set(rows))==1:
        s=np.frombuffer(rows[0],dtype='u1')
        v=np.frombuffer(read,dtype='u1')
        box=np.empty((max(LENS),len(read)),dtype='u1')
        for i in range(len(box)):
            box[i]=v
            v=s[v]
        return np.hstack([box[np.arange(n),x] for x,n in zip(lines,LENS)])
    # Only the first 83 translation entries are reachable for any row.
    arrays=[]
    for line in lines:
        n=line.shape[1]
        columns=bytearray(n*N)
        for start in range(0,n*N,n):
            d=ID
            for j,a in enumerate(line[start//n].tobytes(),start):
                columns[j]=d[read[a]]
                d=rows[a].translate(d+REST)
        arrays.append(np.frombuffer(columns,dtype='u1').reshape(N,n))
    return np.hstack(arrays)

def scores(path,decks):
    return [wi[line[:,scored-1],line[:,scored]].sum(axis=1,dtype=np.int32)
            for line in (decks[0][path],decks[1][path],decks[2][idx[:,None],path])]

def test(x,y):
    # Negative median, exact binomial criterion, central 95% by order statistics.
    z=x-y
    wins=int((z<0).sum())
    n=int((z!=0).sum())
    p=binom.sf(wins-1,n,.5) if n else 1.
    inside=int((x<=78).sum())>=26 and int((x<78).sum())<999
    below=int((y<=78).sum())<26
    ok=inside and below and np.median(z)<0 and p<=.01/8
    return [int(ok),int(inside),int(below),int(p<=.01/8),float(np.mean(x)),
            float(np.mean(z)),float(np.std(x,ddof=1)),int(np.partition(x,25)[25])]

def run_bank(book,fi,li,r):
    rng=rng_for(3,fi,li,r)
    read,rows=generate(rng,fi,len(ALPH[li]))
    sham=Darray.copy()
    rng.shuffle(sham[:74])
    lines=packets(rng,book)
    control=np.tile(Darray,(N,1))
    control[:,:74]=rng.permuted(control[:,:74],axis=1)
    decks=[Darray,sham,control]
    path=slot_paths(lines,read,rows)
    assert np.all(path[:,previous]!=path[:,previous-1])
    d,s,c=scores(path,decks)
    # Different scalar reference and a literal count for each arm.
    j=(73*r+fi*2+li)%N
    P=[x[j].tobytes() for x in lines]
    for arr,x in zip([Darray,sham,control[j]],[d,s,c]):
        deck=arr.tobytes()
        assert deck[74:]==D[74:] and sorted(deck)==list(ID)
        wire=encrypt(deck,read,rows,P,fi<2)
        assert np.array_equal(arr[path[j]],np.frombuffer(b''.join(wire),'u1'))
        assert score(wire)==x[j] and decode(deck,read,rows,wire)==P
    return test(d,c),test(s,c),sha256(np.stack([d,s,c]).astype('<u2').tobytes()).digest()

def distrib(x):
    return [float(v) for v in np.quantile(x,[.025,.5,.975],method='inverted_cdf')]

def aggregate(bank_stats):
    summary={}
    for arm,values in zip(('D','sham'),bank_stats.transpose(1,2,0)):
        passes,inside,below,sign,mean,delta,within,lower=values
        n=len(passes)
        count=int(passes.sum())
        hi=1. if count==n else float(beta.ppf(1-.05/16,count+1,n-count))
        summary[arm]=dict(passes=count,simultaneous_upper=hi,inside=int(inside.sum()),
                          control_below=int(below.sum()),sign=int(sign.sum()),
                          bank_means=distrib(mean),bank_deltas=distrib(delta),
                          mean_delta=float(delta.mean()),within_sd=distrib(within),
                          lower_endpoints=distrib(lower))
    x=bank_stats[:,:,0]
    a=int((x[:,0]>x[:,1]).sum())
    b=int((x[:,1]>x[:,0]).sum())
    summary.update(D_only=a,sham_only=b,both=summary['D']['passes']-a,
                   exact=float(binom.sf(a-1,a+b,.5)) if a+b else 1.)
    return summary

def run(languages):
    books=read_books()
    start=time.monotonic()
    for li in languages:
        for fi,fam in enumerate(FAMS):
            key=fam+'_'+LANG[li]
            t=time.monotonic()
            digest=sha256()
            values=[]
            for r in range(BANKS):
                d,s,h=run_bank(books[li],fi,li,r)
                digest.update(h)
                values.append([d,s])
                if (r+1)%128==0:
                    print(key,r+1,round(time.monotonic()-t,2),flush=True)
            result=aggregate(np.array(values))
            result.update(banks=BANKS,per_bank=N,sha256=digest.hexdigest(),
                          seconds=round(time.monotonic()-t,3))
            dump('conditional_'+key+'.json',result)
            print(key,result,flush=True)
    print('elapsed',time.monotonic()-start)

def finish():
    cells={}
    for fam in FAMS:
        for lang in LANG:
            key=fam+'_'+lang
            cells[key]=json.loads((OUT/('conditional_'+key+'.json')).read_text())
    ptr=0
    adj={}
    for j,key in enumerate(sorted(cells,key=lambda k:cells[k]['exact'])):
        ptr=max(ptr,min(1.,(8-j)*cells[key]['exact']))
        adj[key]=ptr
    passed=[f for f in FAMS if all(adj[f+'_'+lg]<=.01 for lg in LANG)]
    out=dict(holm=adj,passed=passed)
    dump('conditional.json',out)
    print(out)

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('stage',choices=['EN','FI','finish'])
    stage=parser.parse_args().stage
    if stage=='finish':
        finish()
    else:
        run([LANG.index(stage)])
