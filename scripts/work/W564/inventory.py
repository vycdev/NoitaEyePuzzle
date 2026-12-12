"""Universal exception bounds without estimating an alphabet or seed."""
from collections import Counter
import json
import time
import trial as t

CAPS = (30,45,53)


def inventory(hist):
    counts = sorted(hist,reverse=True)
    total = sum(counts)
    layers = [sum(x>=i for x in hist) for i in range(1,counts[0]+1)]
    costs = [sum(counts[k:]) for k in CAPS]
    assert costs == [total-sum(min(k,h) for h in layers) for k in CAPS]
    return [layers[0],*costs]


def bounds(rows,rule):
    kind,a,b = rule
    mat = t.matrix(135,rule)
    out = []
    for c in rows:
        z = t.apply(mat,c,0)
        # Affine expressions for p[t] from forward substitution.
        pairs = []
        for i,v in enumerate(c):
            w = 0
            for lag,m in [(4,a),(33,b)]:
                x,y = (0,1) if i<lag else ((c[i-lag],0) if kind=='C' else pairs[i-lag])
                v -= x*m
                w -= y*m
            pairs.append((v%83,w%83))
        assert list(zip(z,mat[1])) == pairs
        # Each seed contributes one row of multiplicities.
        bins = [[0]*83 for _ in range(83)]
        for (x,y),mult in Counter(pairs).items():
            for seed in range(83):
                bins[seed][x] += mult
                x = (x+y)%83
        for seed,h in enumerate(bins):
            ref = Counter(t.transform(c,rule,seed=seed))
            assert h == [ref[i] for i in range(83)]
        out.append(bins)
    pooled = [[sum(col) for col in zip(*grp)] for grp in zip(*out)]
    return [list(map(min,zip(*map(inventory,bins)))) for bins in [pooled,*out]]


def fixed(rows):
    return [inventory(list(Counter(c).values())) for c in [sum(rows,[]),*rows]]


def main():
    start = time.perf_counter()
    x = t.base558.packet()[2]
    data = []
    for r,rule in enumerate(t.M):
        actual = [t.transform(c,rule) for c in x]
        entry = dict(full=fixed(actual), tail=fixed([p[66:] for p in actual]),anyseed=bounds(x,rule))
        for text in [None,*t.base558.verse()]:
            pos = 0
            rd = t.rng('Rank',r)
            wires = []
            for n in map(len,x):
                while True:
                    p = rd.sample(range(83),83)+rd.choices(range(83),k=n-83) if text is None else text[pos:pos+n]
                    pos += 1
                    assert len(p)==n
                    c = t.transform(p,rule,enc=True)
                    if t.base558.legal(c):
                        break
                pos += n-1
                wires.append(c)
            metrics = fixed([t.transform(c,rule) for c in wires])
            if text is None:
                assert all(row[0]==83 for row in metrics)
            else:
                assert all(row[1:]==[0,0,0] for row in metrics)
                assert all(row[1:]==[0,0,0] for row in bounds(wires,rule))
        data.append(entry)
        print(rule,*(v[0] for v in entry.values()),list(map(min,zip(*entry['anyseed'][1:]))),
              list(map(sum,zip(*entry['anyseed'][1:]))))
    seconds = time.perf_counter()-start
    print(seconds)
    (t.DEST/'inventory.json').write_text(json.dumps(dict(metrics=data,seconds=seconds))+'\n')


if __name__=='__main__':
    main()
