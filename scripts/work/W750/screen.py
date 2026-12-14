"""Reproduce the W750 frozen screen. Run from repository root with Python -B."""
from collections import Counter, defaultdict
from itertools import product
import random

from model import (P,M,S,LIMIT,MENU,FORMAT,POLICIES,Budget,holds,make,sha,save,audit,
                   pm,rewind,base,verify,inverse,held_direct,held_explicit,held_end)
from bounds import Invert, Sliding


def tiny():
    counts = Counter()
    for p,mult in [(11,2),(31,3),(43,3)]:
        assert len({pow(mult,i,p) for i in range(p-1)})==p-1
        for w in (3,5,7):
            back = {t:(Invert(t,w,p,mult),Sliding(t,w,p,mult)) for t in range(1,p)}
            for extra,h,r,f,m,s in product(range(2),POLICIES,range(2),range(2),(2,w),range(2)):
                k = 2+extra
                cell = (2,k,h,r,f,m,s)
                by_end = defaultdict(set)
                for seed in range(1,p):
                    res = make(seed,cell,w,p,mult)
                    if res is None:
                        counts['unreachable'] += 1
                        continue
                    end,x,perm,lengths,orders,leading = res
                    d = sum(lengths)+m-1+s
                    by_end[end].add(d)
                    assert seed==end*pow(mult,-d,p)%p
                    counts['complete'] += 1
                    counts['leading'] += leading
                    counts['forced_rows'] += k*f
                    counts['wraps'] += d>p-1
                    assert sorted(perm)==list(range(m))
                    for row,skip in zip(orders,holds(k,h,w)):
                        assert sorted(row)==[j for j in range(w+(skip is not None)) if j!=skip]
                for end,(inv,sl) in back.items():
                    layers = inv.trace(cell)
                    assert layers==sl.trace(cell), (p,w,cell,end,layers,sl.trace(cell))
                    found = set() if len(layers)<k else set(range(layers[-1][0],layers[-1][1]+1))
                    assert found==by_end[end],(end,p,w,cell,found,by_end[end])
                    counts['tests'] += 1
                    counts['nonempty'] += bool(found)
    assert min(counts.values())>0
    return dict(counts)


def plants(seeds):
    out = []
    stats = Counter()
    for i,(seed,cell) in enumerate(zip(seeds,MENU,strict=True)):
        a,k,policy,r,f,m,s = cell
        res = make(seed,cell)
        ranks = audit(seed,cell,res)
        end,x,perm,ds,orders,leading = res
        d = sum(ds)+m-1+s
        b,sl = Invert(end),Sliding(end)
        layers = b.trace(cell)
        assert layers==sl.trace(cell) and len(layers)==k
        u = m-1+s
        for length,(lo,hi) in zip(ds[::-1],layers):
            u += length
            assert lo<=u<=hi
        assert d==u and end*pow(M,-d,P)%P==seed
        if policy=='plain':
            pair = inverse(x,82,r,f,k)
            assert tuple(v+m-1+s for v in pair)==layers[-1]
        h = holds(k,policy)[0]
        if h is not None:
            assert held_end(seed,83,r,h,f)==seed*pow(M,ds[0],P)%P
        stats['leading'] += leading
        stats['plants_with_leading'] += leading>0
        stats['forced_rows'] += f*k
        stats['rows'] += k
        stats['advances_before_deal'] += d
        stats['max_draws'] = max(stats['max_draws'],max(ds))
        stats['max_lookback'] = max(stats['max_lookback'],b.max_scan,sl.max_scan)
        out.append([i,seed,d,end,layers[-1],leading,sha(b''.join(ranks)+perm)])
    assert stats['plants_with_leading'] and stats['forced_rows']
    return dict(stats=stats,fields=['id','seed','calls','end','bounds','leading','sha256_ranked_plus_perm'],plants=out)


def history_check(x):
    """Reuse the local sign-word check in W718/verify.py, plus W681/held.py."""
    out = []
    for n,r in product((82,83),(1,0)):
        hist = held_explicit(x,n,r)
        assert set(hist)==held_direct(x,n,r)
        rules = set(base.policies(n)[:2 if n==82 else 4])
        states,word,y = [],0,x
        for i in range(LIMIT+1):
            states.append(y)
            j = ((n-r)*y+r*(P//2))//P
            word |= (j-(n-1)*y//P)<<i
            if i==0:
                target = j
            elif j==target:
                break
            y = rewind(y)
        else:
            raise TimeoutError('no repeat')
        peak,options = verify.Local(states,n,P,rules).get(word)
        assert set(options)==set(hist.values())
        inv = Invert(x)
        for f in (0,1):
            for h in ([None] if n==82 else range(83)):
                rule = ('held_' if h is not None else '')+('force' if f else 'draw')
                mask = 1<<(n if h is None else h)
                expected = {d for d,v in options.items() if v.get(rule,0)&mask}
                bounds = inv.step(0,0,r,f,h)
                assert expected==(set() if not bounds else set(range(bounds[0],bounds[1]+1)))
        out.append([n,r,i,peak,len(hist)])
    return out


def evaluate(end,menu=MENU):
    b = Invert(end)
    sl = Sliding(end)
    layers = []
    for cell in menu:
        left = b.trace(cell)
        right = sl.trace(cell)
        assert left==right, (end,cell,left,right)
        layers.append(left)
    assert sl.queries==b.queries
    return layers,b.queries,max(b.max_scan,sl.max_scan)


def eye():
    c0 = base.check_deal()
    assert pm(c0['after82'])==1914101305
    control = list(dict.fromkeys(c[:5]+(1,0) for c in MENU))
    zeros,_,zmax = evaluate(S,control)
    assert all(len(u)<c[1] for c,u in zip(control,zeros))
    assert all(inverse(S,82,r,f,2) is None for r,f in product((0,1),repeat=2))
    control_values = history_check(S)
    layers,q,look = evaluate(S)
    gaps = {}
    seen = defaultdict(set)
    survivors = []
    for i,(c,t) in enumerate(zip(MENU,layers)):
        a,k,h,r,f,m,s = c
        g = m-1+s
        if g not in gaps:
            e = S*pow(M,-g,P)%P
            gaps[g] = dict(row_end=e,local=history_check(e),depths=Counter())
        gaps[g]['depths'][len(t)] += 1
        if len(t)<k:
            continue
        for d in range(t[-1][0],t[-1][1]+1):
            seed = S*pow(M,-d,P)%P
            res = make(seed,c)
            end,x,perm,ds,orders,leading = res
            assert end==S and sum(ds)+g==d and x==gaps[g]['row_end']
            ranks = audit(seed,c,res)
            seen['predecessors'].add(seed)
            seen['orders'].add(orders)
            seen['ranked'].add(ranks)
            seen['with_input'].add((ranks,perm))
            survivors.append(dict(id=i,cell=c,seed=seed,holds=holds(k,h),draws=ds,
                                  order=sha(b''.join(orders)),ranked=sha(b''.join(ranks)),
                                  permutation=sha(perm),per_row=[sha(row) for row in ranks]))
    distinct = {k:len(seen[k]) for k in ('predecessors','orders','ranked','with_input')}
    return dict(deal=c0,zero=dict(local=control_values,depths=Counter(map(len,zeros)),lookback=zmax),
                gap=gaps,format=FORMAT,cells=MENU,layers=layers,queries=q,lookback=look,
                distinct=distinct,survivors=survivors)


def nulls(draws,budget):
    trials = []
    successes = Counter()
    hist = Counter()
    levels = Counter()
    queries = maximum = 0
    for i,x in enumerate(draws):
        budget.report()
        layers,q,look = evaluate(x)
        queries += q
        maximum = max(maximum,look)
        hits = []
        for j,(cell,t) in enumerate(zip(MENU,layers)):
            levels[len(t)] += 1
            if len(t)==cell[1]:
                successes[j] += 1
                hits.append([j,*t[-1]])
        hist[len(hits)] += 1
        trials.append([x,hits])
        if i%100==99:
            print('null',i+1,budget.report(),flush=True)
    return dict(trials=trials,cell_hits=successes,hits=len(draws)-hist[0],histogram=hist,
                depth=levels,queries=queries,max_scan=maximum)


def run():
    rng = random.Random(750)
    draws = [rng.randrange(1,P) for _ in range(999)]
    seeds = [rng.randrange(1,P) for _ in MENU]
    budget = Budget()
    small = tiny()
    print('tiny',small,budget.report(),flush=True)
    pos = plants(seeds)
    print('plants',pos['stats'],budget.report(),flush=True)
    save('controls',dict(tiny=small,**pos,time=budget.report()))
    screen = Budget()
    raw = eye()
    save('eye',dict(**raw,time=screen.report()))
    print('eye',raw['gap'],raw['distinct'],screen.report(),flush=True)
    b = Budget()
    ref = nulls(draws,screen)
    save('null',dict(**ref,time=b.report(),combined=screen.report()))
    print('null hits',ref['hits'],ref['histogram'],ref['max_scan'],screen.report())


if __name__=='__main__':
    run()
