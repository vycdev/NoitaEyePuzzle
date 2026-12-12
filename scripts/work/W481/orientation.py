"""Independent synchronized menu replay plus orientation-matched nulls."""
import csv, itertools, json, math, time
from fractions import Fraction
from collections import Counter
import screen as sc


def load():
    with open('data/derived/trigrams.csv') as fp:
        rows = list(csv.DictReader(fp))
    bodies,intervals = [],[]
    for name in sc.NAMES:
        body = [r for r in rows if r['message']==('east' if name[0]=='E' else 'west')+name[1:]][1:]
        bodies.append([int(r['value']) for r in body])
        groups = []
        for p,g in itertools.groupby(body,key=lambda r:r['row_pair']):
            line = list(g)
            a = int(line[0]['index'])-1
            if a>=24 and len(line)>=8:
                assert all(x['type']==('down' if j%2 else 'up') for j,x in enumerate(line))
                groups.append([a+j for j in range(len(line))])
        intervals.append(groups)
    return bodies,intervals


def get_costs(B,mode):
    result = []
    chart = sorted(set(sum(B,[])))
    for i,x in enumerate(B):
        other = B[:i]+B[i+1:]
        sample = []
        for j in range(max(map(len,other))):
            col = [y[j] for y in other if j<len(y)]
            if j<24:
                if mode=='suffix':
                    continue
                if mode=='collapsed':
                    col = sorted(set(col))
            sample.extend(col)
        counts = [sample.count(v) for v in chart]
        ranks = sorted(counts)
        scores = []
        for k in range(1,21):
            cutoff = ranks[k-1]
            share = Fraction(k-ranks.index(cutoff),ranks.count(cutoff))
            scores.append([share if n==cutoff else int(n<cutoff) for n in counts])
        scores.append([1+n for n in counts])
        result.append([[s[chart.index(v)] for v in x] for s in scores])
    return result


def rank(raw,stats,key,reverse):
    order = sorted(range(len(raw)),key=raw.__getitem__,reverse=reverse)
    # Descend along the ordered score list from worst to best, assigning ties
    # the last rank in their group.
    end = len(raw)
    for j in range(len(raw)-1,-1,-1):
        a = order[j]
        if j==len(raw)-1 or raw[a]!=raw[order[j+1]]:
            end = j+1
        stats[a] = min(stats[a],end)
        if a==0:
            key.append(end)


def evaluate(B,G,mode):
    sync = mode!='independent'
    if sync:
        groups = [list(zip(*[( [(i,j) for j in g[h]] ) for i,g in enumerate(G) if h<len(g)]))
                  for h in range(4)]
        if mode=='up':
            groups = [g[::2] for g in groups]
        N = math.prod(map(len,groups))
    else:
        N = 10000
        r = sc.rng('up')
        sites = [[(i,j) for j in interval[::2]] for i,g in enumerate(G) for interval in g]
        draws = [[s[0] for s in sites]]+[[r.choice(s) for s in sites] for _ in range(N-1)]
    stats = [N]*N
    marginals = {}
    for ref in ('whole','suffix','collapsed'):
        costs = get_costs(B,ref)
        for k in range(21):
            q = math.lcm(*(z.denominator for c in costs for z in c[k]))
            values = [[int(v*q) for v in c[k]] for c in costs]
            fn = math.prod if k==20 else sum
            def col(cells):
                return fn(values[i][j] for i,j in cells)
            if sync:
                vals = [[col(cells) for cells in g] for g in groups]
                raw = [fn(t) for t in itertools.product(*vals)]
            else:
                raw = list(map(col,draws))
            key = []
            rank(raw,stats,key,k!=20)
            marginals[ref+'-'+('log' if k==20 else str(k+1))] = key[0]
    dist = Counter(stats)
    return dict(N=N,raw=marginals,adj={k:sum(v for z,v in dist.items() if z<=m)
                                       for k,m in marginals.items()})


def main():
    start = time.perf_counter()
    B,G = load()
    result = {}
    for mode in ('up','independent','all'):
        d = evaluate(B,G,mode)
        print(mode,d['N'],[(key,z,d['adj'][key]) for key,z in d['raw'].items()
                           if key.endswith(('-9','-log'))],min(d['adj'].items(),key=lambda z:z[1]),flush=True)
        result[mode] = d
    result['seconds'] = time.perf_counter()-start
    print(result['seconds'])
    (sc.OUT/'orientation.json').write_text(json.dumps(result)+'\n')

if __name__=='__main__':
    main()
