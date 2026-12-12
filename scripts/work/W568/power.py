"""Attainable power on identical margins, with incidental pair agreements."""
from collections import Counter
import json
from itertools import permutations, product
from math import prod, perm, sqrt
from time import perf_counter
from exact import joint, PART, COST, edges
from screen import OUT, load, seed, write, score, test, legal, tails
from pins import Pins, patterns, interval


def wilson(x,n):
    z = 1.95996398454
    p = x/n
    m = (p+z*z/(2*n))/(1+z*z/n)
    r = z*sqrt((p*(1-p)+z*z/(4*n))/n)/(1+z*z/n)
    return [p,m-r,m+r]


def positive(panel,dose,rng):
    a,b,c = panel.bags
    options = list(permutations(sorted((a&b&c).elements()),dose))
    weights = [prod(bag[x] for bag in panel.bags for x in opt) for opt in options]
    assert all(len(set(opt))==dose for opt in options)
    tries = 0
    while True:
        tries += 1
        sites = sorted(rng.sample(panel.ts,dose))
        opt = rng.choices(options,weights=weights)[0]
        rows = [a.copy() for a in panel.rows]
        for w,bag,idx in zip(rows,panel.bags,panel.slots):
            rest = list((bag-Counter(opt)).elements())
            rng.shuffle(rest)
            pins = dict(zip(sites,opt))
            for u in idx:
                w[u] = pins[u] if u in pins else rest.pop()
            if not legal(w):
                break
        else:
            if [u for u in panel.ts if rows[0][u]==rows[1][u]==rows[2][u]]==sites:
                return rows,tries


def negative(panel,p,rng):
    options = list(patterns(p,0,len(panel.ts)))
    weights = [panel.weight(c) for c in options]
    for trial in range(1,100001):
        spec = rng.choices(options,weights=weights)[0]
        locs = iter(rng.sample(panel.ts,p))
        seen = set()
        pins = [{} for _ in panel.rows]
        for k,d in zip(spec,panel.deck):
            for _ in range(k):
                u = next(locs)
                x,labels = rng.choice(d)
                for i,c in labels:
                    seen.add((x,i,c))
                    pins[i][u] = x
        if len(seen)!=2*p:
            continue
        rows = [a.copy() for a in panel.rows]
        for w,bag,idx,pin in zip(rows,panel.bags,panel.slots,pins):
            rest = list((bag-Counter(pin.values())).elements())
            rng.shuffle(rest)
            for u in idx:
                w[u] = pin[u] if u in pin else rest.pop()
            if not legal(w):
                break
        else:
            sizes = [len({w[u] for w in rows}) for u in panel.ts]
            if 1 not in sizes and sizes.count(2)==p:
                return rows,trial
    raise RuntimeError('matched negative UNKNOWN')


def assemble(base,groups,free,draws):
    packet = [w.copy() for w in base]
    for g,rows in zip(groups,draws):
        for i,a in zip(g,rows):
            assert sorted(base[i])==sorted(a) and legal(a)
            assert all(x==y or u in free[i] for u,(x,y) in enumerate(zip(base[i],a)))
            packet[i] = a
    return packet


def run(k):
    w,groups,free,clocks,info = load()
    ab = [Pins(w,g,free,ts) for g,ts in zip(groups,clocks)]
    pop = json.loads((OUT/'population.json').read_text())
    dist = joint(83,sum(info['runs'],[]))
    passes = {(r['P'],r['T']) for r in pop['frontier'] if r['population_pass']}
    doses = [k,1]
    attempts = [0,0]
    hist = Counter()
    pairs = []
    rng = seed(f'dose{k}',0)
    n = 10000
    for case in range(n):
        pos = []
        for j,(panel,dose) in enumerate(zip(ab,doses)):
            rows,tries = positive(panel,dose,rng)
            attempts[j] += tries
            pos.append(rows)
        packet = assemble(w,groups,free,pos)
        p,t,det = score(packet,groups,clocks)
        assert [x['T'] for x in det]==doses
        hist[p]+=1
        if case<24:
            nrng = seed(f'counter{k}',case)
            target = [x['P'] for x in det]
            fallback = target[0]>len(clocks[0])
            if fallback:
                assert k==2
                target = [6,p-6]
                nrng = seed('fallback2',case)
            controls = [negative(panel,r,nrng) for panel,r in zip(ab,target)]
            neg = assemble(w,groups,free,[a[0] for a in controls])
            np,nt,ndet = score(neg,groups,clocks)
            assert nt==0 and [x['P'] for x in ndet]==target
            assert np==p
            a = test(packet,groups,free,clocks,dist,f'doseN{k}',case,199)
            b = test(neg,groups,free,clocks,dist,f'counterN{k}',case,199)
            assert not b['call'] and a['call']==((p,t) in passes)
            pairs.append(dict(P=[x['P'] for x in det],fallback=fallback,target=target,positive=a['call'],negative=b['call'],
                              N=[a['N'],b['N']],negative_tries=[x[1] for x in controls]))
    audit = []
    for panel,r,dose,tries in zip(ab,pop['groups'],doses,attempts):
        # Ordered site draws and ordered names, with dose! descriptions of every success.
        proposal = perm(len(panel.ts),dose)*sum(prod(bag[x] for bag in panel.bags for x in opt)
                     for opt in permutations(sorted((panel.bags[0]&panel.bags[1]&panel.bags[2]).elements()),dose))
        proposal /= prod(perm(len(s),dose) for s in panel.slots)
        mass = r['paths'][dose]/panel.total
        from math import factorial
        for bag in panel.bags:
            mass *= prod(factorial(k) for k in bag.values())
        rate = mass*factorial(dose)/proposal
        # Negative binomial waiting time for n successes.
        z = (tries-n/rate)*rate/sqrt(n*(1-rate))
        assert abs(z)<5
        audit.append(dict(tries=tries,rate=rate,z=z))
    laws = [joint(83,r) for r in info['runs']]
    den = num = 1
    for law,dose in zip(laws,doses):
        den *= sum(v for (_,t),v in law.items() if t==dose)
        num *= law[3*dose,dose]
    assert all((p,k+1) in passes for p in (3*(k+1),))
    assert all(p==3*(k+1) for p,t in passes if t==k+1)
    return dict(doses=doses,hist=hist,power=wilson(hist[3*(k+1)],n),audit=audit,
                chain_power=num/den,positive_calls=sum(x['positive'] for x in pairs),pairs=pairs)


def length_curve(independent):
    table = [edges(83,s) for s in PART+[()]]
    dp = {(-1,0,0):1}
    out = []
    for n in range(1,164):
        nxt = Counter()
        for (old,p,t),v in dp.items():
            for j,m in table[-1 if independent else old].items():
                a,b = COST[j]
                if p+a<=8:
                    nxt[j,p+a,t+b]+=v*m
        dp = nxt
        if n>=4:
            mass = Counter()
            for (_,p,t),v in dp.items():
                mass[p,t]+=v
            tail,_ = tails(mass,8,2)
            out.append([n,float(tail),20*tail<=1])
    return out


if __name__=='__main__':
    start = perf_counter()
    curves = {k:length_curve(k=='iid') for k in ['iid','one_run']}
    for k,c in curves.items():
        first = next((x for x in c if x[2]),None)
        print(k,first,flush=True)
    data = []
    for k in (1,2):
        data.append(run(k))
        print({a:b for a,b in data[-1].items() if a!='pairs'},flush=True)
    write('power',dict(curves=curves,results=data,seconds=perf_counter()-start))
