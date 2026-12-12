"""Nonuniform iid population costs and terminal/rounding decomposition."""
from collections import Counter
import itertools
import json
from math import comb,log2
import random
from time import perf_counter
import numpy as np
from profile import batch,means,best,H,q
from sample import SEED,N,OUT,source,sample,shuffle,save,direct
from population import describe

MODES = ('standard','real','tail','both')


def distribution(p,n):
    # sum over first-letter counts by adding one letter at a time
    p = np.sort(p)
    assert abs(sum(p)-1)<1e-12
    a = len(p)
    # law[i,m,s] is joint mass of total length s and m phrase initials
    # confined to first i letters (not normalized within i).
    law = np.zeros((a+1,n+1,n+1))
    law[:,0,0] = 1
    for m in range(1,n+1):
        for i,r in enumerate(p,1):
            row = law[i,m]
            row[:] = law[i-1,m]
            for k in range(1,m+1):
                # New initial appears k times, adds k letters and k-1
                # suffix insertions. Others retain their internal order.
                left = law[i-1,m-k]
                right = law[a,k-1]
                row[k:] += (comb(m,k)*r**k)*np.convolve(left,right)[:n+1-k]
        if not law[a,m].any():
            break
    return law[a]


def expected(p,n):
    d = distribution(p,n)
    # At a renewal the prefix ends cleanly, otherwise its last charge
    # is for a partially matched known phrase.
    renew = d.sum(axis=0)[1:]
    assert renew.min()>=0 and renew.max()<=1+1e-12
    start = np.cumsum(d[:,:-1],axis=1)
    ptr = np.log2(np.arange(1,n+2))
    base = (np.ceil(ptr)+5)@start
    real = (ptr+5)@start
    lost = 5*(1-renew)
    return np.stack((base,real,base-lost,real-lost))/np.arange(1,n+1)


def exhaustive():
    p = [.25,.75]
    target = expected(p,10)
    for n in range(1,11):
        ans = np.zeros(4)
        for word in itertools.product('ab',repeat=n):
            f = direct(''.join(word))
            w = .75**word.count('b')*.25**word.count('a')
            for j in range(4):
                ans[j] += w*sum((log2(k+1) if j%2 else b-5)+(5 if c or j<2 else 0)
                               for k,(_,c,b) in enumerate(f))/n
        np.testing.assert_allclose(ans,target[:,n-1],rtol=0,atol=1e-11)


def population():
    refs = json.loads((OUT/'population.json').read_text())
    out = {}
    for qsize in [1,2,4,8,16,32,'EN','FI']:
        if isinstance(qsize,int):
            p = np.ones(qsize)/qsize
        else:
            c = Counter(''.join(source(qsize).values()))
            p = np.array(list(c.values()))/sum(c.values())
        truth = -sum(p*np.log2(p))
        all_y = expected(p,96)[:,N-1]
        if isinstance(qsize,int):
            np.testing.assert_allclose(all_y[0],refs[str(qsize)]['y'],rtol=0,atol=1e-10)
        values = {}
        for mode,y in zip(MODES,all_y):
            desc = describe(y)
            desc.update(entropy=truth,nearest_gap=desc['grid'][np.argmin(abs(H-truth))]-desc['best'])
            values[mode] = desc
        out[qsize] = values
        print(qsize,round(truth,3),[(float(z['h']),float(z['width']),round(float(z['nearest_gap']),4))
                                     for z in values.values()])
    save('nonuniform',out)


def empirical():
    out = {}
    rng = random.Random(SEED)
    gen = np.random.default_rng(SEED)
    for lang in ['EN','FI']:
        book = source(lang)
        idx = gen.integers(24,size=(1999,24))
        summary = np.array(json.loads((OUT/(lang+'.json')).read_text())['counts'])
        base,size,tail = np.moveaxis(summary,-1,0)
        ptr = np.log2(np.arange(1,97))
        rounded = np.r_[0,np.cumsum(np.ceil(ptr)+5)]
        assert np.array_equal(rounded[size],base)
        real = np.r_[0,np.cumsum(ptr+5)][size]
        prices = np.stack((base,real,base-tail*5,real-tail*5))
        for i in range(48):
            words,_ = sample(book,rng)
            null,_ = shuffle(words,rng)
            for arm,rows in enumerate((words,null)):
                for j,w in enumerate(rows):
                    for k,n in enumerate(N):
                        f = direct(w[:n])
                        vals = [sum((log2(t+1) if m%2 else b-5)+(5 if c or m<2 else 0)
                                    for t,(_,c,b) in enumerate(f)) for m in range(4)]
                        assert np.max(abs(prices[:,i,arm,j,k]-vals))<1e-10
        for arm,name in enumerate(('verse','shuffle')):
            for m,mode in enumerate(MODES):
                y = means(prices[m,:,arm].mean(axis=1)/N,idx)
                f = batch(y)
                t = f['test']
                ok = t<=t.min(axis=1,keepdims=True)+.05
                widths = 100-ok.argmax(axis=1)-ok[:,::-1].argmax(axis=1)
                j = best(f['train'])
                k = best(t)
                z = dict(y=y[0],train_h=H[j[0]],train_b=f['b'][0,j[0]],train_h_q=q(H[j[1:]]),
                         zero=t[0,0],held_h=H[k[0]],best=t[0,k[0]],width=widths[0]/20,
                         width_q=q(widths[1:]/20),count=int(sum(widths[1:]>=20)),
                         edges=[int(sum(j[1:]==r)) for r in (0,100)],
                         b_edges=[int(sum(f['b'][np.arange(1,len(j)),j[1:]]==r)) for r in (.01,1)])
                out[lang+'_'+name+'_'+mode] = z
                print(lang,name,mode,z['count'],z['train_h'],z['train_b'],z['width'])
    save('pricing',out)


if __name__=='__main__':
    start = perf_counter()
    exhaustive()
    population()
    empirical()
    print(perf_counter()-start)
