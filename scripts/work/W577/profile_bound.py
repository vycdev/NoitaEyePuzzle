"""Permutation-invariant necessary and sufficient condition for unordered copies."""
from time import perf_counter
from collections import Counter
from itertools import permutations
import json
from scan import WORDS,OUT,MODES,plant,spans,rng,tokens
from replay import raw,spelling
from relax import layouts


def profile(x):
    return sorted(Counter(x).values(),reverse=True)


def cost(t,x):
    a,b = profile(t),profile(x)
    loss = len(x)-sum(min(i,j) for i,j in zip(a,b))
    # Independently count deficits per frequency layer.
    ta = [sum(t.count(c)>=i for c in set(t)) for i in range(1,len(t)+1)]
    tb = [sum(x.count(c)>=i for c in set(x)) for i in range(1,len(x)+1)]
    assert sum(max(0,i-j) for i,j in zip(ta,tb))==loss
    return loss


def main():
    start = perf_counter()
    gen = rng('profile',0)
    for n in range(1,10):
        for r in range(100):
            x,t = [[gen.randrange(5) for i in range(n)] for _ in range(2)]
            a,b = profile(t),profile(x)
            exact = n-max(sum(min(i,j) for i,j in zip(a,p)) for p in permutations(b+[0]*max(0,len(a)-len(b))))
            assert exact==cost(t,x)
    y = raw()
    for r in range(24):
        key,z,bad,_ = plant(y,r)
        assert sum(cost(t,bad[j][i:i+len(t)]) for j,i,t in spans(key))==1
        for j,i,t in spans(key):
            x = list(z[j][i:i+len(t)])
            gen.shuffle(x)
            assert cost(t,x)==0
    table = {}
    single = {}
    paired = Counter()
    by_mode = {}
    by_layout = {}
    for m,s in MODES:
        t = tokens(WORDS,m,s)
        assert profile(t)==profile(spelling(WORDS,m,s))
        d = Counter()
        for j,x in enumerate(y):
            for i in range(1,len(x)-len(t)+1):
                v = cost(t,x[i:i+len(t)])
                table[m,s,j,i] = v
                d[v] += 1
        single[f'{m}{s}'] = [profile(t),d]
    for m in range(2):
        for a,b,g,j,i,h,k in layouts(y):
            v = table[m,a,j,i]+table[m,b,h,k]
            paired[v] += 1
            by_mode.setdefault(m,Counter())[v]+=1
            by_layout.setdefault(g,Counter())[v]+=1
    assert sum(paired.values())==9656
    out = dict(single=single,pair=paired,mode=by_mode,layout=by_layout,seconds=perf_counter()-start)
    print(out)
    (OUT/'profile.json').write_text(json.dumps(out,indent=1)+'\n')

if __name__=='__main__':
    main()
