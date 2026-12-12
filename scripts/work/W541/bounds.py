"""Upper bounds for any three-link match, before vetoes. All arithmetic rational."""
from screen import *
from fractions import Fraction as F
from math import comb, factorial, perm, prod
from functools import lru_cache
from itertools import permutations, product


def legal(c):
    # Glue adjacent occurrences of like labels in sorted occurrence order.
    dp = [F(1)]
    for m in c.values():
        u = [F(0)]*(len(dp)+m)
        for k in range(1,m+1):
            w = F((-1)**(m-k)*comb(m-1,k-1),factorial(k))
            for j,a in enumerate(dp):
                u[j+k] += w*a
        dp = u
    return sum(a*factorial(j) for j,a in enumerate(dp))*prod(
        factorial(v) for v in c.values())/factorial(sum(c.values()))


def acceptance(x,gs):
    counters = [Counter(x[i] for i in g) for g in gs]
    ok = [legal(c) for c in counters]
    member = {i:j for j,g in enumerate(gs) for i in g}
    bound = prod(ok)
    for i in range(len(x)-1):
        a,b = member.get(i),member.get(i+1)
        if a==b:
            continue
        def dist(k,t):
            return counters[k] if k is not None else Counter([x[t]])
        ca,cb = dist(a,i),dist(b,i+1)
        bad = F(sum(v*cb[k] for k,v in ca.items()),sum(ca.values())*sum(cb.values()))
        bound -= bad*prod(v for k,v in enumerate(ok) if k not in (a,b))
    return bound


def partitions(k,n):
    if k==0:
        if n==0:
            yield ()
        return
    if n<1 or n>k:
        return
    for z in partitions(k-1,n-1):
        yield z+((k-1,),)
    for z in partitions(k-1,n):
        for i,b in enumerate(z):
            if k-2 not in b:
                yield z[:i]+(b+(k-1,),)+z[i+1:]


parts = [tuple(b for b in z if len(b)>1) for z in partitions(9,6)]


def requirements(seq):
    # Transitions on the two 9-cell legs specify the block of each draw.
    return Counter(tuple(sorted(tuple(sorted(side[i] for i in b))
                                for b in z for side in seq)) for z in parts)


def calculator(x,gs):
    hist = [Counter(x[i] for i in g) for g in gs]
    labels = sorted(set(x))
    @lru_cache(None)
    def ways(needs):
        # Assign any subset of the marked groups to each glyph. Distinct
        # groups may use the same label, even across the two legs.
        demands = []
        size = 1<<len(needs)
        for mask in range(1,size):
            demands.append(Counter(i for j,b in enumerate(needs) if mask>>j&1 for i in b))
        dp = [1]+[0]*(size-1)
        for a in labels:
            new = dp.copy()
            if not any(all(hist[i][a]>=c for i,c in Counter(b).items()) for b in needs):
                continue
            for mask,d in reversed(list(enumerate(demands,1))):
                w = 1
                for i,c in d.items():
                    w *= perm(hist[i][a],c)
                    if not w:
                        break
                if w:
                    # Use a snapshot: labels can satisfy multiple groups at once.
                    rem = (size-1)^mask
                    sub = rem
                    while True:
                        new[sub|mask] += dp[sub]*w
                        if not sub:
                            break
                        sub = (sub-1)&rem
            dp = new
        return dp[-1]

    def prob(req):
        den = prod(perm(len(gs[i]),c) for i,c in Counter(j for b in req for j in b).items())
        return F(ways(req),den)
    return prob


def bound(p,row):
    gs = blocks[row][p]
    x = E[p]
    acc = acceptance(x,gs)
    assert acc>0
    member = {i:j for j,g in enumerate(gs) for i in g}
    cores = {(a+h,b+h) for a,b in G[p] for h in (0,1,3)}
    seq = Counter(tuple(tuple(member[j+i] for i in range(9)) for j in ab)
                  for ab in cores)
    calc = calculator(x,gs)
    terms = Counter()
    for s,k in seq.items():
        terms.update({q:v*k for q,v in requirements(s).items()})
    raw = sum(v*calc(q) for q,v in terms.items())
    return dict(cores=len(cores),layouts=len(seq),terms=len(terms),
                acceptance=float(acc),raw=float(raw),upper=float(raw/acc),
                rational=str(raw/acc))


def check():
    for word in ('aabbbcc','aabccdd','abcde','aaabbc','aabbccdd'):
        cases = set(permutations(word))
        assert F(sum(map(no_doubles,cases)),len(cases))==legal(Counter(word))
    n = 0
    for x in ('aabbabab','ababacbc','abcabcaa'):
        gs = [list(range(4)),list(range(4,8))]
        calc = calculator(x,gs)
        paths = [a+b for a,b in product(*(set(permutations(x[i] for i in g)) for g in gs))]
        assert acceptance(x,gs)<=F(sum(map(no_doubles,paths)),len(paths))
        for req in (((0,0),(1,1)),((0,1),(0,1),(0,1)),((0,0,1),(0,1,1)),
                    ((0,0,1,1),),((0,0,0),(1,1))):
            used = [0,4]
            groups = []
            for b in req:
                inds = []
                for i in b:
                    inds.append(used[i])
                    used[i]+=1
                groups.append(inds)
            assert calc(req)==F(sum(all(len({y[i] for i in inds})==1 for inds in groups)
                                   for y in paths),len(paths))
            n += 1
    # Alternative generation via 3 independent predecessor links to distinct targets.
    z = set()
    for targets in combinations(range(2,9),3):
        for prev in product(*(range(k-1) for k in targets)):
            ids = list(range(9))
            for a,b in zip(prev,targets):
                ids[b] = ids[a]
            if no_doubles(ids):
                z.add(tuple(tuple(j for j,v in enumerate(ids) if v==i)
                            for i in range(9) if ids.count(i)>1))
    assert z==set(parts) and len(parts)==len(z)
    print(n,len(parts))


if __name__=='__main__':
    start = time.monotonic()
    check()
    out = {}
    for row in (0,1):
        table = {}
        for p,g in enumerate(G):
            if g:
                table[PANELS[p]]=bound(p,row)
                print(PANELS[p],table[PANELS[p]])
        out[row]=table
        print(row,sum(v['upper'] for v in table.values()))
    out['seconds']=time.monotonic()-start
    (OUT/'bounds.json').write_text(json.dumps(out,indent=2)+'\n')
