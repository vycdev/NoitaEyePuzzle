"""Finite conditional sign-count distributions. No sampled signs."""
import itertools
from collections import Counter, defaultdict
from functools import lru_cache
from math import comb, prod, isclose
from screen import L, features

# Features are (mean D, mean S, slope D, slope S).
T = sum(L)
X = [9*n-T for n in L]
W = [x/sum(y*n for y,n in zip(X,L)) for x in X]
UPPER = [(a,b) for a in range(4) for b in range(a,4)]


@lru_cache(None)
def counts(k,runs):
    """Integer counts. All legal assignments have equal probability."""
    ways = {(0,0,False):1}
    for size in runs:
        for i in range(size):
            nxt = Counter()
            for (d,s,last_single),n in ways.items():
                # On a continuation exclude the last name from its category.
                new = k-d
                repeat = s-int(i>0 and last_single)
                other = d-s-int(i>0 and not last_single)
                assert min(new,repeat,other)>=0
                if new:
                    nxt[d+1,s+1,True] += new*n
                if repeat:
                    nxt[d,s-1,False] += repeat*n
                if other:
                    nxt[d,s,False] += other*n
            ways = nxt
    out = Counter()
    for (d,s,_),n in ways.items():
        out[d,s] += n
    assert sum(out.values())==k**len(runs)*(k-1)**(sum(runs)-len(runs))
    return out


@lru_cache(None)
def reduced(k,runs):
    h = defaultdict(lambda:[0,0,0])
    for (d,s),n in counts(k,runs).items():
        a = h[d]
        a[0] += n
        a[1] += n*s
        a[2] += n*s*s
    return h


def histogram(word,bank):
    # Convolve coefficient triples (count, sum S, sum S^2) at each D.
    runs = defaultdict(list)
    for c,group in itertools.groupby(word):
        runs[c].append(len(list(group)))
    h = {0:(1,0,0)}
    for c,sizes in runs.items():
        p = reduced(bank[c],tuple(sorted(sizes)))
        out = defaultdict(lambda:[0,0,0])
        for i,(a,b,c2) in h.items():
            for j,(x,y,z) in p.items():
                t = out[i+j]
                t[0] += a*x
                t[1] += a*y+b*x
                t[2] += a*z+2*b*y+c2*x
        h = out
    return dict(h)


@lru_cache(None)
def ratios(m,d):
    # d includes the pinned head. Probability that j specified others are missing.
    return tuple(comb(m-d,j)/comb(m-1,j) for j in range(m-d+1))


def avoidance(h,m):
    total = sum(v[0] for v in h.values())
    rows = [[0.]*6 for _ in range(m-min(h)+1)]
    for d,(a,b,c) in h.items():
        p,s,s2 = a/total,b/total,c/total
        for row,r in zip(rows,ratios(m,d)):
            u,v = p*r,s*r
            row[0] += u
            row[1] += u*d
            row[2] += v
            row[3] += u*d*d
            row[4] += v*d
            row[5] += s2*r
    return rows


def conditional(hists,m=83):
    """Inclusion-exclusion, retaining 4 means and 10 raw second moments."""
    result = [0.]*15
    for j,terms in enumerate(zip(*(avoidance(h,m) for h in hists))):
        weight = (-1)**j*comb(m-1,j)*prod(t[0] for t in terms)
        vals = [0.]*4
        cov = [0.]*10
        for w,(p,d,s,dd,ds,ss) in zip(W,terms):
            d /= p
            s /= p
            u,v,z = dd/p-d*d,ds/p-d*s,ss/p-s*s
            vals[0] += d/9
            vals[1] += s/9
            vals[2] += w*d
            vals[3] += w*s
            cov[0] += u/81
            cov[1] += v/81
            cov[2] += u*w/9
            cov[3] += v*w/9
            cov[4] += z/81
            cov[5] += v*w/9
            cov[6] += z*w/9
            cov[7] += u*w*w
            cov[8] += v*w*w
            cov[9] += z*w*w
        if not j:
            uncond = vals
        result[0] += weight
        for i,x in enumerate(vals):
            result[1+i] += weight*x
        for i,(a,b) in enumerate(UPPER):
            result[5+i] += weight*(cov[i]+vals[a]*vals[b])
    p = result[0]
    assert 0<p<=1+1e-10
    mu = [v/p for v in result[1:5]]
    cov = [x/p-mu[a]*mu[b] for x,(a,b) in zip(result[5:],UPPER)]
    return p,mu,cov,uncond


def forward(hists,m=83):
    """Check all moments using union size, positive terms and integer assignment counts."""
    state = {1:[1]+[0]*14}
    for w,h in zip(W,hists):
        layer = defaultdict(lambda:[0.]*15)
        total = sum(v[0] for v in h.values())
        for d,(a,b,c) in h.items():
            s = b/a
            y = [d/9,s/9,d*w,s*w]
            mult = [0,1/9,0,w]
            yy = [y[r]*y[t]+mult[r]*mult[t]*(c/a-s*s) for r,t in UPPER]
            base = a/total/comb(m-1,d-1)
            for u,prior in state.items():
                n = prior[0]
                prev = prior[1:5]
                add = [n]+[old+n*v for old,v in zip(prev,y)]
                add.extend(prior[5+i]+n*yy[i]+prev[r]*y[t]+prev[t]*y[r]
                           for i,(r,t) in enumerate(UPPER))
                for k in range(max(0,d-u),min(m-u,d-1)+1):
                    prob = base*comb(m-u,k)*comb(u-1,d-1-k)
                    target = layer[u+k]
                    for i,value in enumerate(add):
                        target[i] += prob*value
        state = layer
    assert isclose(sum(row[0] for row in state.values()),1)
    p,*raw = state[m]
    mu = [x/p for x in raw[:4]]
    return p,mu,[x/p-mu[a]*mu[b] for x,(a,b) in zip(raw[4:],UPPER)]


def tiny():
    cases = 0
    for k in range(1,5):
        for n in range(1,7):
            for cuts in itertools.product([False,True],repeat=n-1):
                runs = [1]
                for cut in cuts:
                    if cut:
                        runs.append(1)
                    else:
                        runs[-1] += 1
                observed = Counter()
                for seq in itertools.product(range(k),repeat=n):
                    if all(cut or a!=b for cut,a,b in zip(cuts,seq,seq[1:])):
                        observed[len(set(seq)),list(Counter(seq).values()).count(1)] += 1
                assert counts(k,tuple(runs)) == observed
                cases += 1
    # Exhaustively average over the two free names on a tiny nine-panel packet.
    choices = []
    hists = []
    for i in range(9):
        word = ['ABA','AAA','AAA'][i%3]
        bank = {'A':2,'B':1}
        hists.append(histogram(word,bank))
        variants = []
        for vals in itertools.product(*[range(2) if c=='A' else [2] for c in word]):
            if any(a==b for a,b in zip(vals,vals[1:])):
                continue
            for perm in itertools.permutations(range(3)):
                if perm[vals[0]]==0:
                    variants.append(tuple(perm[x] for x in vals))
        choices.append(variants)
    # Collapse equalities of (set, singletons), then accumulate packet features.
    compact = [Counter((frozenset(v),list(Counter(v).values()).count(1)) for v in vs) for vs in choices]
    raws = [0.]*15
    for seq in itertools.product(*(c.items() for c in compact)):
        if len(set.union(set(),*(v[0] for v,k in seq)))<3:
            continue
        x = features([(len(v[0]),v[1]) for v,k in seq])
        n = prod(k for v,k in seq)
        for i,val in enumerate([1]+x+[x[a]*x[b] for a,b in UPPER]):
            raws[i] += val*n
    p,mu,cov,_ = conditional(hists,3)
    assert isclose(raws[0]/prod(map(len,choices)),p)
    assert all(abs(a-b/raws[0])<1e-9 for a,b in zip(mu,raws[1:]))
    assert all(abs(x+mu[a]*mu[b]-v/raws[0])<1e-9 for x,v,(a,b) in zip(cov,raws[5:],UPPER))
    return cases,p


if __name__=='__main__':
    print(tiny())
