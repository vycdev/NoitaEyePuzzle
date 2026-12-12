"""Finite exact LZ78 mean costs. No fitted empirical probabilities."""
from collections import defaultdict
from itertools import product
from math import comb,log2
from time import perf_counter
import numpy as np
from sample import SEED,N,save
from profile import fit,H,best


def exact(q,limit=96):
    # pool[l][m][s] counts strings ending at their m-th phrase at s,
    # restricting the first letter of each phrase to a block of 2**l.
    levels = int(log2(q))
    assert 2**levels==q
    pool = [[{0:1}] for _ in range(levels+1)]
    full = pool[-1]
    for m in range(1,limit):
        # One first-letter bucket. First insertion consumes one letter.
        # Subsequent suffixes form a fresh parse with unrestricted alphabet.
        pool[0].append({s+m:c for s,c in full[m-1].items() if s+m<limit})
        for level in range(1,levels+1):
            half = pool[level-1]
            row = defaultdict(int)
            for i in range(m//2+1):
                ways = comb(m,i)*(1 if m==2*i else 2)
                for x,c in half[i].items():
                    for y,d in half[m-i].items():
                        if x+y<limit:
                            row[x+y] += c*d*ways
            pool[level].append(dict(row))
        if not full[m]:
            break
    # Charge next phrase iff s<n, using common denominator q^n.
    num,total = [],0
    for s in range(limit):
        total += sum((5+m.bit_length())*row.get(s,0) for m,row in enumerate(full))
        total *= q
        num.append(total)
    return num, len(full)-1


def prices(s):
    # Count the cost at every cut including pending phrases.
    edges = {}
    pos = cost = 0
    out = []
    for c in s:
        if pos==0:
            cost += len(edges).bit_length()+5
        out.append(cost)
        if (pos,c) in edges:
            pos = edges[pos,c]
        else:
            edges[pos,c] = len(edges)+1
            pos = 0
    return out


def describe(y):
    f = fit(y[None,:])
    train,test = f['train'][0],f['test'][0]
    j,k = best(train),best(test)
    ok = H[test<=test.min()+.05]
    return dict(y=y,h=H[j],b=f['b'][0,j],train_rmse=np.sqrt(train[j]/5),held_rmse=test[j],
                held_h=H[k],held_b=f['b'][0,k],best=test.min(),accepted=ok,width=np.ptp(ok),
                zero=test[0],grid=test)


def main():
    start = perf_counter()
    rng = np.random.default_rng(SEED+1)
    summary = {}
    for q in (1,2,4,8,16,32):
        num,m = exact(q)
        n = max(k for k in range(1,13) if q**k<=65536)
        totals = np.zeros(n,dtype=np.int64)
        for word in product(range(q),repeat=n):
            totals += prices(word)
        assert all(totals[i]==num[i]*q**(n-i-1) for i in range(n))
        y = np.array([num[int(k)-1]/q**int(k)/k for k in N])
        costs = np.array([prices(w) for w in rng.integers(q,size=(32768,96),dtype=np.uint8)])[:,N-1]/N
        se = costs.std(axis=0,ddof=1)/np.sqrt(len(costs))
        err = costs.mean(axis=0)-y
        assert np.all(abs(err)<=6*se+1e-10)
        z = describe(y)
        truth = log2(q)
        z.update(max_m=m,exhaust_length=n,numerators=[str(num[int(k)-1]) for k in N],
                 mc_error=err,mc_se=se,truth=truth,error=z['h']-truth,truth_gap=z['grid'][int(truth*20)]-z['best'])
        print(q,m,y.round(3),*[round(z[key],5) for key in ('h','b','held_h','width','truth_gap','best')])
        summary[str(q)] = z
    save('population',summary)
    cases = []
    for h in (0,1.25,3,5):
        for b in (.01,.07,.2,.5,1.):
            f = describe(h+(7-h)*(N/16)**(-b))
            assert f['h']==h and f['b']==b
            cases.append([h,b,f['width'],f['best']])
    print(cases)
    save('artificial',cases)
    print(perf_counter()-start)


if __name__=='__main__':
    main()
