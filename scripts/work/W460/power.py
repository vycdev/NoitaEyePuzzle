"""How often would naturally sparse relabelled copies pass the four-hit criterion?"""
from fractions import Fraction
from itertools import combinations
from math import comb, prod, lcm
from screen import (load, physical, edges, PAIRS, ORDER, paircheck, save, Random, permutations,
                    defaultdict, Counter, perf_counter, MENU, scan)
from damage import conditioned

ARMS = defaultdict(list)
for i,j,w,s,t in MENU:
    if not t:
        ARMS[i,j].append((w,s))
SEAMS = [e for e in edges(ORDER) if e in ARMS]


def rate(w):
    # First symbol chosen without loss. At each subsequent step 82 choices.
    m = w//2
    dist = Counter({1:1})
    for _ in range(m-1):
        nxt = Counter()
        for d,c in dist.items():
            nxt[d]+=c*(d-1)
            nxt[d+1]+=c*(83-d)
        dist = nxt
    paths = Counter({(d,0,1):c for d,c in dist.items()})
    for _ in range(w-m):
        nxt = Counter()
        for (d,h,inside),c in paths.items():
            nxt[d,h+1,1]+=c*(d-inside)
            nxt[d,h,0]+=c*(82-d+inside)
        paths = nxt
    assert sum(paths.values())==82**(w-1)
    return Fraction(sum(c for (d,h,z),c in paths.items() if h>=4),82**(w-1))


def two_or_more(rates):
    dist = Counter({0:Fraction(1)})
    for p in rates:
        nxt = Counter()
        for h,c in dist.items():
            nxt[h+1]+=p*c
            nxt[h]+= (1-p)*c
        dist = nxt
    return float(sum(c for h,c in dist.items() if h>=2))


def average(values):
    return sum(values)/len(values)


def hits(x):
    return sum(v in x[:len(x)//2] for v in x[len(x)//2:])


def metrics(packet):
    rates = {w:rate(w) for w in range(12,35)}
    data = []
    for i,j in SEAMS:
        arms = ARMS[i,j]
        margin = [(hits(packet[i][-w:]),hits(packet[j][s:s+w])) for w,s in arms]
        data.append(dict(i=i,j=j,total=len(arms),bottleneck=max(map(min,margin)),
                         both=sum(min(row)>=4 for row in margin),
                         heads=sum(b>=4 for a,b in margin),
                         markov=float(average([rates[w] for w,s in arms]))))
    model = [r['markov'] for r in data]
    fixed = [r['heads']/r['total'] for r in data]
    return dict(rows=data,width_rates={w:float(v) for w,v in rates.items()},
                markov=[average([a*b for a,b in combinations(model,2)]),two_or_more(model)],
                fixed=[average([a*b for a,b in combinations(fixed,2)]),two_or_more(fixed)])


def simulate():
    rng = Random(46008)
    counts = [0]*len(SEAMS)
    packets = Counter()
    for _ in range(20000):
        passed = 0
        for k,e in enumerate(SEAMS):
            w,s = rng.choice(ARMS[e])
            x = [rng.randrange(83)]
            for _ in range(w-1):
                u = rng.randrange(82)
                x.append(u+(u>=x[-1]))
            perm = rng.sample(range(83),83)
            y = [perm[u] for u in x]
            h = paircheck(x,y)
            assert h==hits(x)
            counts[k]+=h>=4
            passed+=h>=4
        packets[passed]+=1
    return counts,packets


# Common integer scale for all weighted sums, including the final pair average.
DEN = lcm(*(len(v) for v in ARMS.values()))
FACT = {k:prod(range(84-k,84)) for k in range(1,35)}
SCALE = DEN*FACT[34]
AVG = lcm(*(comb(k,2) for k in range(2,9)))


def weights(packet):
    out = {e:0 for e in ARMS}
    for i,j,w,s,h in scan(packet)[1][0]:
        d = len(set(packet[i][-w:]))
        factor = SCALE//(FACT[d]*len(ARMS[i,j]))
        out[i,j]+=83*82**(w-1)*factor
    return out


def mixture(table,order=ORDER):
    n = prev = total = 0
    for e in edges(order):
        if e in table:
            n+=1
            v = table[e]
            total+=prev*v
            prev+=v
    return total*(AVG//comb(n,2)) if n>=2 else 0


def main():
    start = perf_counter()
    packet,coords = physical()
    assert packet==load()
    result = metrics(packet)
    print(result,flush=True)
    counts,packets = simulate()
    assert all(abs(n/20000-row['markov'])<.015 for row,n in zip(result['rows'],counts))
    assert abs(sum(v for h,v in packets.items() if h>=2)/20000-result['markov'][1])<.015
    table = weights(packet)
    obs = mixture(table)
    orders = Counter(mixture(table,p) for p in permutations(ORDER))
    rng = Random(46009)
    null = Counter(mixture(weights(conditioned(packet,rng))) for _ in range(399))
    ex = []
    for i,j,w,s,h in scan(packet)[1][0]:
        if i+1==j:
            ex.append([i,j,w,s,coords[i][-w],coords[i][-1],coords[j][s],coords[j][s+w-1]])
    result.update(sim_counts=counts,sim_packets=packets,
                  weights=[[i,j,v/SCALE] for (i,j),v in table.items() if v],
                  exact_adjacent=ex,observed=obs/(SCALE*SCALE*AVG),
                  order_ge=sum(v for c,v in orders.items() if c>=obs),
                  order_tied=orders[obs],null_ge=sum(v for c,v in null.items() if c>=obs),
                  null_tied=null[obs],seconds=perf_counter()-start)
    save('power.json',result)
    print(counts,packets,result['observed'],result['order_ge'],result['null_ge'],result['seconds'])


if __name__=='__main__':
    main()
