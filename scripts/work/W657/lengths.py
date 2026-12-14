"""Nested length sweep. Joint M law includes correlations within 3-run panels."""
from collections import Counter
import itertools as it
import json
from time import monotonic
from math import prod
from screen657 import OUT, Test, P, rng, score
from exact import multinomial, parts, legal, convolve
from deal import deal

CUT = (38,21,11,9,8,4,3,1)


def three(pool,widths,seams):
    # Label doubles individually. Each can add one to at most one pair.
    ends = set(it.chain.from_iterable(seams))
    labels = [v for v in pool if pool[v]>1 or v in ends]
    assert max(pool.values())==2
    table = Counter()
    which = list(it.combinations(range(3),2))
    for alloc in it.product(*(parts(pool[v],3) for v in labels)):
        fill = [w-sum(col) for w,col in zip(widths,zip(*alloc))]
        if min(fill)<0:
            continue
        count = multinomial(fill)
        for col,n,(l,r) in zip(zip(*alloc),fill,seams):
            f = dict(zip(labels,col))
            count *= legal((n+col.count(1),col.count(2),0),f.get(l,0),f.get(r,0))
        if count:
            h = tuple(sum(a[i]*a[j] for a in alloc) for i,j in which)
            table[h] += count
    check,_ = deal(pool,widths,seams)
    assert sum(check.values())==sum(table.values())
    for y in range(len(pool)+1):
        assert sum(w for (_,v,_),w in table.items() if v==y)==sum(
            w for (v,_,_),w in check.items() if v==y)
    out = Counter()
    for hs,n in table.items():
        key = [0]*len(CUT)
        for (i,j),h in zip(which,hs):
            key[CUT.index(min(widths[i],widths[j]))] += h*h
        out[tuple(key)] += n
    return out


def evaluate(packet,runs):
    d = [0]*len(CUT)
    for p,x in packet.items():
        for (a,b),(c,e) in it.combinations(runs[p],2):
            h = len(set(x[a:b])&set(x[c:e]))
            d[CUT.index(min(b-a,e-c))] += h*h
    return list(it.accumulate(d))


def main():
    start = monotonic()
    t = Test()
    old = json.loads((OUT/'exact.json').read_text())
    observed = evaluate(t.body,t.runs)
    assert observed[4]==old['total']['full']['observed']
    assert set(CUT)=={min(b-a,d-c) for runs in t.runs.values()
                      for (a,b),(c,d) in it.combinations(runs,2)}
    laws = {}
    counts = Counter()
    for p,x in t.body.items():
        runs = t.runs[p]
        widths = [b-a for a,b in runs]
        counts.update(min(a,b) for a,b in it.combinations(widths,2))
        if len(widths)==2:
            j = CUT.index(min(widths))
            laws[p] = {tuple(int(k) if i==j else 0 for i in range(len(CUT))):n
                       for k,n in old[p]['hist'].items()}
        elif len(widths)==3:
            pool = Counter(x[i] for i in t.free[p])
            seams = [(x[a-1],x[b] if b<len(x) else None) for a,b in runs]
            laws[p] = three(pool,widths,seams)
            if p in old:
                assert sum(laws[p].values())==old[p]['legal']
    marginals = []
    for j in range(len(CUT)):
        dists = []
        for law in laws.values():
            dist = Counter()
            for v,n in law.items():
                dist[sum(v[:j+1])] += n
            dists.append(dist)
        marginals.append(convolve(dists))
    den = prod(sum(law.values()) for law in laws.values())
    assert all(sum(hist.values())==den for hist in marginals)
    tails = []
    for hist in marginals:
        row = {}
        acc = 0
        for v in sorted(hist):
            row[v] = (den-acc,acc+hist[v])
            acc += hist[v]
        tails.append(row)
    best = min(min(row[v]) for row,v in zip(tails,observed))
    # After each cutoff store only total and increments not yet consumed.
    # Introduce a whole panel when its first comparison becomes eligible.
    enter = {p:next(i for i in range(len(CUT)) if any(v[i] for v in law))
             for p,law in laws.items()}
    survivors = {(0,)*len(CUT):1}
    accden = 1
    sequence = []
    for j,w in enumerate(CUT):
        for p,law in laws.items():
            if enter[p]!=j:
                continue
            accden *= sum(law.values())
            nxt = Counter()
            for state,n in survivors.items():
                for v,m in law.items():
                    nxt[tuple(a+b for a,b in zip(state,v[j:]))] += n*m
            survivors = nxt
        nxt = Counter()
        for state,n in survivors.items():
            if min(tails[j][state[0]])>best:
                new = (state[0]+state[1],)+state[2:] if len(state)>1 else state
                nxt[new] += n
        survivors = nxt
        sequence.append(accden-sum(survivors.values()))
        if j==4:
            partial = sequence[-1],accden
        print(w,observed[j],[u/den for u in tails[j][observed[j]]],sequence[-1]/accden,flush=True)
    assert accden==den
    # Cartesian check, collapsed to one scalar per first eligible panel.
    independent = []
    for p in t.active:
        d = Counter()
        for v,n in laws[p].items():
            d[enter[p],sum(v[:5])] += n
        independent.append(d)
    selected = 0
    for tup in it.product(*(d.items() for d in independent)):
        values = [0]*5
        for (j,v),n in tup:
            values[j] += v
        if any(min(tails[j][s])<=best for j,s in enumerate(it.accumulate(values))):
            selected += prod(n for _,n in tup)
    assert selected==partial[0]
    hits = 0
    counts_mc = [[0,0] for _ in CUT]
    for case in range(9999):
        packet = t.draw(rng('lengths',case))
        stats = evaluate(packet,t.runs)
        if case<100:
            for j,w in enumerate(CUT):
                # Pad each eligible run with unique private symbols to reuse
                # the >=5 bit mask implementation without adding intersections.
                val = 0
                for p,x in packet.items():
                    u,spans = [],[]
                    for a,b in t.runs[p]:
                        if b-a>=w:
                            offset = len(u)
                            u.extend(x[a:b])
                            while len(u)-offset<5:
                                u.append(83+len(u))
                            spans.append((offset,len(u)))
                    val += score(u,spans)
                assert val==stats[j]
        hits += min(min(row[v]) for row,v in zip(tails,stats))<=best
        for c,v,target in zip(counts_mc,stats,observed):
            c[0] += v>=target
            c[1] += v<=target
    result = dict(adjusted=sequence[-1]/den,mc=(hits+1)/10000,mc_hits=hits,
                  exact_count=sequence[-1],den=den,first_five=partial[0]/partial[1],
                  panels={p:len(law) for p,law in laws.items()},
                  cuts=[dict(minimum=w,pairs=sum(n for i,n in counts.items() if i>=w),
                             observed=v,upper=row[v][0]/den,lower=row[v][1]/den,mc_ge_le=c)
                        for w,v,row,c in zip(CUT,observed,tails,counts_mc)],seconds=monotonic()-start)
    print(result['adjusted'],result['mc'],result['seconds'])
    (OUT/'lengths.json').write_text(json.dumps(result,indent=1)+'\n')


if __name__=='__main__':
    main()
