"""Independent four-bit check. Uniform starts and physical deletion lists."""
import json
import math
import sys
import time
import numpy as np
from base import (D,E,L,A,C,OUT,W,LEN,EDITS,CP,CQ,CC,dump,gen,rng,texts,ranks,slow,count,
                  validate)

DECK = np.array([[card for card in D if card!=prev] for prev in range(83)])
DELTA = {(p,t) for p,q,c,k in EDITS for t in range(c,c+k)}


def replace(x,b,book,g,tally):
    for p,q,c,k in EDITS:
        ref = x[p,c:c+k].tolist()
        sib = x[2,c] if c==25 else x[7,c] if c==21 else -1
        def ok(i):
            return (book[i]!=ref[0] and book[i]!=sib and book[i+k-1]!=ref[-1]
                    and all(b[book[i+j]]==b[t] for j,t in enumerate(ref)))
        for _ in range(2048):
            i = g.randrange(len(book)-k)
            if ok(i):
                break
        else:
            tally[0]+=1
            choices = [i for i in range(len(book)-k) if ok(i)]
            if not choices:
                tally[1]+=1
                return False
            i = g.choice(choices)
        x[q,c:c+k] = book[i:i+k]
    return True


def physical(y,verify):
    z = np.full(y.shape,D[0],np.int16)
    for c in range(1,y.shape[2]):
        z[:,:,c] = DECK[z[:,:,c-1],y[:,:,c]]
    z[y<0] = -1
    z[:,:,0] = np.array([row[0] for row in E])
    if verify:
        for i in range(10):
            for p,n in enumerate(LEN):
                row = W.enc_sd(D,y[i,p,1:n].tolist(),1,E[p][:1])
                assert z[i,p,:n].tolist()==row
    good = np.ones(len(y),bool)
    for p,q,l,r in ((0,1,25,50),(6,8,21,43)):
        for t in range(l,r):
            good &= (z[:,p,t]!=z[:,q,t])==((p,t) in DELTA)
    return good


def run(lang):
    t = time.perf_counter()
    book = list(L.TEXT[lang][0])
    labels = ('suffix recheck',lang)
    g,bg,tg = rng(*labels,'base'),rng(*labels,'bits and spans'),gen(*labels,'tables')
    tally = [0,0]
    totals = np.zeros(4,int)
    for j in range(400):
        x = texts(g,lang,250,[0,0])
        b = [[bg.randrange(2) for _ in range(A[lang])] for _ in x]
        ok = [replace(xx,bb,book,bg,tally) for xx,bb in zip(x,b)]
        x,b = x[ok],np.array(b,dtype=np.int16)[ok]
        validate(x)
        h = C['hist'](x,'Hb4',1,b,A[lang])
        assert (h[:,CP,CC]==h[:,CQ,CC]).all()
        y = ranks(tg,x,h)
        take = physical(y,j==0)
        out = count(y)
        assert not out[:,0].any()
        for row,vals in zip(y[take],out[take]):
            assert slow(row)==vals.tolist()
        low = take & (out[:,1]<=1)
        totals += [len(x),take.sum(),low.sum(),(low & (out[:,2]<=56)).sum()]
        if j%100==99:
            print(lang,j+1,totals,time.perf_counter()-t,flush=True)
    ref = json.loads((OUT/('aware_'+lang+'4.json')).read_text())['cells']['suffix']
    old = [ref['total']['n']]+[ref['raw'][k] for k in ('n','le_one_R','also_le56_K')]
    z = []
    for a,b in [(1,0),(2,1),(3,1)]:
        rate = (old[a]+totals[a])/(old[b]+totals[b])
        error = math.sqrt(rate*(1-rate)*(1/old[b]+1/totals[b]))
        z.append((totals[a]/totals[b]-old[a]/old[b])/error)
    print(lang,tally,z,flush=True)
    dump('replay_aware_'+lang,dict(counts=totals,baseline=old,pooled_z=z,
                                  fallback_unsupported=tally,seconds=time.perf_counter()-t))
    assert max(map(abs,z))<=5


if __name__ == '__main__':
    run(sys.argv[1])
