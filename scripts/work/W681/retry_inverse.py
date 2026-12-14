"""Follow-up 5. All possible boundaries for setups with rejected duplicates."""
import time
from itertools import product
import numpy as np
from common import P, A, S, BULK, pm, save, nulls, sha, shuffle, independently_shuffle
from tables import seeds, load
from expanded import summarize

RULES = [(n,r,f,k) for n,r,f in product((27,30,74,82,83),(0,1),(0,1))
         for k in ((1,) if n<82 else (1,27,30,74,82,83))]


def inverse(target, n, r, f, k, p=P, a=A):
    """Distances from all possible starts to target, inclusive, or None.

    Let t index a *post*-draw state. L(t) is the shortest suffix ending
    there that contains n-f distinct labels. A row starting immediately
    after state i finishes by t iff i <= t-L(t). Thus starts whose
    completion belongs to [u,v] are exactly [u-L(u-1), v-L(v)].
    Compose k times, using backward distances from target.
    """
    ainv = pow(a,-1,p)
    def length(d):
        x = target*pow(ainv,d,p)%p
        seen = set()
        t = 0
        while len(seen)<n-f:
            q,rem = divmod((n-r)*x,p)
            seen.add(q+int(r and 2*rem>=p))
            x = x*ainv%p
            t += 1
            if t == p-1 and len(seen)<n-f:
                return None
        return t
    lo = hi = 0
    for _ in range(k):
        left, right = length(lo), length(hi+1)
        if left is None or right is None:
            return None
        lo,hi = lo+left,hi+right
        if lo>hi:
            return None
    return lo,hi


def simulate(seed, n, r, f, k, p=P, a=A):
    x, steps = seed, 0
    for _ in range(k):
        order, beginning = {}, x
        while len(order)<n-f:
            x = pm(x) if (p,a)==(P,A) else x*a%p
            j = int((n-r)*(x/p)+r/2)
            order[j] = None
            steps += 1
            if x == beginning and len(order)<n-f:
                return None,None
        if f:
            missing, = set(range(n))-order.keys()
            order[missing] = None
        assert sorted(order)==list(range(n))
    return x,steps


def test_tiny():
    checks = 0
    for p,a in [(11,2),(31,3),(43,3)]:
        assert len({pow(a,d,p) for d in range(p-1)}) == p-1
        for n,r,f,k in product(range(3,8),[0,1],[0,1],[1,2,5,30]):
            by_end = {t:set() for t in range(1,p)}
            for s in by_end:
                t,d = simulate(s,n,r,f,k,p,a)
                if t is not None:
                    by_end[t].add(d)
            for t,distances in by_end.items():
                bounds = inverse(t,n,r,f,k,p,a)
                found = set() if bounds is None else set(range(bounds[0],bounds[1]+1))
                assert distances==found, (p,n,r,f,k,t,distances,found)
                checks += 1
    return checks


def matrix():
    path = BULK/'retry.u32'
    assert sha(path.read_bytes())==load('forward')['sha256']
    return np.fromfile(path,dtype='<u4').reshape(-1,len(RULES),2)


def run():
    t0 = time.perf_counter()
    tiny = test_tiny()
    log = matrix()
    starts = seeds()
    assert len(log)==len(starts)
    current = np.unique(log[:,:,0])
    draws = np.array(nulls(),dtype=np.uint32)
    score = summarize(current,draws)
    samples, hits, result, tests = [], [], [], 0
    for col,rule in enumerate(RULES):
        ends, ds = log[:,col,:].T
        jumps,index = np.unique(ds,return_inverse=True)
        multipliers = np.array([pow(A,int(d),P) for d in jumps],dtype=np.int64)
        assert np.array_equal(ends,starts*multipliers[index]%P)
        # One positive per column through fully different physical implementation.
        i = (col*347+41) % len(starts)
        s = int(starts[i])
        x,d = simulate(s,*rule)
        assert (x,d)==(ends[i],ds[i]) and x in current
        lo,hi = inverse(x,*rule)
        assert lo<=d<=hi and shuffle(x)==independently_shuffle(x)
        samples.append([s,d,x,lo,hi])
        # Every random hit checked at the route level, not just as a target.
        for j in np.flatnonzero(np.isin(ends,draws,kind='sort')):
            y,z = simulate(int(starts[j]),*rule)
            a,b = inverse(y,*rule)
            assert a<=z<=b and (y,z)==(ends[j],ds[j])
            tests+=1
        bounds = inverse(S,*rule)
        candidates = []
        if bounds:
            for d in range(bounds[0],bounds[1]+1):
                s = S*pow(A,-d,P)%P
                assert simulate(s,*rule)==(S,d)
                candidates.append([s,d])
                if s in starts:
                    assert shuffle(S)==independently_shuffle(S)
                    hits.append((rule,s,d))
        assert np.count_nonzero(ends==S)==sum(h[0]==rule for h in hits)
        result.append(dict(rule=rule,distinct=np.unique(ends).size,
                           min_steps=int(ds.min()),max_steps=int(ds.max()),
                           all_seed_preimage=bounds,preimage_count=len(candidates)))
    assert bool(hits)==(S in current)
    report = dict(tiny=tiny, format=['n','round','force_last','rows'],
                  per_setup=result, preimages=sum(t['preimage_count'] for t in result),
                  pairs=len(starts)*len(RULES), null_routes=tests, plants=samples,
                  coverage=score, hits=hits, elapsed_s=time.perf_counter()-t0)
    save('retry.json',report)
    print({k:v for k,v in report.items() if k not in ('per_setup','plants','coverage')})
    print({k:v for k,v in score.items() if k!='null_indices'})
    print('nonempty', [w for w in result if w['preimage_count']])


if __name__ == '__main__':
    run()
