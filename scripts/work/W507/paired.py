"""Couple sources of equal entropy by adding the clock to every letter."""
from time import perf_counter
import numpy as np
from sample import SEED,N,L,D,depth,prefix,valid,save,direct
from profile import batch,H,best
from crosscheck import project
from population import prices
from rank import probability


def packets(rng,p):
    raw,projected,branch = [],[],[]
    attempts = 0
    for i,n in enumerate(L):
        d = D[i]
        for trial in range(100000):
            attempts += 1
            first = rng.integers(16)
            steps = np.where(rng.random(n-1)<p,0,rng.integers(16,size=n-1))
            s = (first+np.r_[0,np.cumsum(steps)])%16
            w = ''.join(map(chr,s))
            if not trial:
                raw.append(w)
            if len(projected)==i:
                v = prefix(projected,i)+w[d:]
                if valid(projected,v):
                    projected.append(v)
            if len(branch)==i:
                stem = prefix(branch,i)
                if i:
                    t = (s[d:]+ord(stem[-1])-s[d-1])%16
                    assert np.array_equal((np.diff(np.r_[ord(stem[-1]),t])%16),steps[d-1:])
                    v = stem+''.join(map(chr,t))
                else:
                    v = w
                if valid(branch,v):
                    branch.append(v)
            if len(branch)==len(projected)==i+1:
                break
        else:
            raise RuntimeError('fork cap')
    return [raw,projected,branch],attempts


def curve(rows,tree):
    twin = [''.join(chr((ord(c)+i)%16) for i,c in enumerate(w)) for w in rows]
    if tree:
        for family in rows,twin:
            for (a,b),d in depth.items():
                assert next(i for i,(u,v) in enumerate(zip(family[a],family[b])) if u!=v)==d
    data = []
    for family in rows,twin:
        bits = []
        for s in family:
            costs = np.array(prices(s))[N-1]
            # Derive all charged lengths from the direct dictionary's phrase endpoints.
            lengths = [0]
            sizes = []
            fees = []
            for j,c,fee in direct(s):
                lengths.append(lengths[j]+len(c))
                sizes.append(lengths[-1])
                fees.append(fee)
            assert sum(sizes)==len(s)
            assert np.array_equal(costs,np.cumsum(fees)[np.searchsorted(np.cumsum(sizes),N)])
            bits.append(costs)
        data.append(np.mean(bits,axis=0)/N)
    return data


def order(y):
    f = batch(y)
    j = best(f['train'])
    winners,e,b = project(y,N,5)
    assert np.array_equal(winners,j)
    np.testing.assert_allclose(f['test'],np.sqrt((e**2).mean(axis=-1)),atol=1e-10)
    np.testing.assert_allclose(f['b'],b,atol=1e-12)
    out = {}
    for tag,v in [('h',H[j]),('price',y[:,4])]:
        v = v.reshape(24,3,2)
        for fam,name in enumerate(('copy','advance')):
            m = v[:,:,fam]
            pairs = [[int(sum(m[:,a]<m[:,b])),int(sum(m[:,a]>m[:,b]))] for a,b in [(0,1),(0,2),(1,2)]]
            out[tag+name] = dict(pairs=pairs,median=np.median(m,axis=0),values=m)
    out['edges'] = [int(sum(j==k)) for k in (0,100)]
    out['b_edges'] = [int(sum(f['b'][np.arange(len(j)),j]==r)) for r in (.01,1)]
    return out


if __name__=='__main__':
    start = perf_counter()
    rng = np.random.default_rng(SEED+7)
    probs = [probability(h,0) for h in (1.25,3,4)]
    data,tries = [],[]
    for _ in range(24):
        group = []
        for i in range(48):
            arms = []
            for p in probs:
                rows,t = packets(rng,p)
                tries.append(t)
                arms.append([curve(r,j>0) for j,r in enumerate(rows)])
            group.append(arms)
        g = np.array(group)
        data.append(np.concatenate([g[::2,...,:5].mean(axis=0),g[1::2,...,5:].mean(axis=0)],axis=-1))
    arr = np.array(data)
    scores = {}
    for i,tag in enumerate(['raw','projected','continuous']):
        z = order(arr[:,:,i,:,:].reshape(-1,7))
        scores[tag] = z
        print(tag,[(k,z[k]['pairs'],z[k]['median']) for k in ('hcopy','hadvance','pricecopy','priceadvance')])
    save('paired',dict(scores=scores,y=arr,attempts=sum(tries)))
    print(perf_counter()-start)
