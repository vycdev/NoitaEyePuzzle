"""Route-free necessary conditions. No candidate alphabet or key is recovered."""
from collections import Counter
from itertools import chain, permutations, product
import json
import time
import maze as m

SETS = [set(range(30)),{j for j,c in enumerate(m.ABC) if c.isalpha() or c==' '}]
SETS.append(SETS[1] | {m.ABC.index(c) for c in ",.?!:;-'\""})
ORDER = (3,0,1,2)


def columns(s,order=ORDER):
    a = [None]*4
    i = 0
    for j in order:
        k = len(s[j::4])
        a[j] = s[i:i+k]
        i += k
    assert i==len(s)
    return a


def capacity(n,counts):
    # Every run spends one of each per cycle, then at most three extras.
    q = min(counts)
    extra = 0
    for j in range(4):
        t = 0
        while counts[(j+t)%4]>q:
            t += 1
        extra = max(extra,min(t,n-j-4*q))
    return 4*q+extra


def direct(n,counts):
    return max(b-a for a in range(n+1) for b in range(a,n+1)
               if all(len(range(a+(j-a)%4,b,4))<=counts[j] for j in range(4)))


def tiny():
    for n in range(1,13):
        best = Counter()
        for bits in product((0,1),repeat=n):
            counts = tuple(sum(bits[j::4]) for j in range(4))
            longest = max(map(len,''.join(map(str,bits)).split('0')))
            best[counts] = max(best[counts],longest)
        for k,r in best.items():
            assert capacity(n,k)==direct(n,k)==r


def floor(seq,k):
    freq = list(Counter(seq).values())
    cost = sum(sorted(freq,reverse=True)[k:])
    # Count layers of the histogram. Each layer can retain at most k bins.
    assert cost==sum(max(0,sum(x>=j for x in freq)-k) for j in range(1,max(freq)+1))
    return cost


def local(groups,k):
    return sum(floor(g,k) for g in groups)


def shared(rows,k):
    return local([list(chain.from_iterable(g)) for g in zip(*rows)],k)


def test(k):
    plants = list(m.verse())
    for i in (0,9):
        seqs = [[m.ABC.index(x) for x in t] for t in plants[i:i+9]]
        for pre in (True,False):
            rows = []
            for p in seqs:
                c = [p[j] for j in m.path(len(p),'DLLU')]
                groups = columns(c) if pre else [c[j::4] for j in range(4)]
                rows.append([[(x*(j+2)+5*j)%83 for x in g] for j,g in enumerate(groups)])
            assert shared(rows,k)==0
            assert sum(local(row,k) for row in rows)==0
            # Force every phase over the cap by one distinct symbol.
            for j in range(4):
                cells = [(g[j],i) for g in rows for i in range(len(g[j]))]
                for i,(group,t) in enumerate(cells):
                    group[t] = i%(k+1)
                assert shared(rows,k)>=j+1
            assert shared(rows,k)==sum(sum(len(r[j]) for r in rows)//(k+1) for j in range(4))


def analyze(data,S):
    k = len(S)
    test(k)
    phase = [[s[j::4] for j in range(4)] for s in data]
    col = [columns(s) for s in data]
    result = dict(size=k,shared_phase=shared(phase,k),shared_column=shared(col,k),
                  panel_phase=[local(row,k) for row in phase],
                  panel_column=[local(row,k) for row in col],
                  any_order=[min(local(columns(s,o),k) for o in permutations(range(4))) for s in data])
    for sign in [1,-1]:
        allowed = [{(a+sign*d)%83 for a in S} for d in (12,22,24,0)]
        union = set.union(*allowed)
        fixed,relaxed,runs = [],[],[]
        for s in data:
            bits = [x in allowed[i%4] for i,x in enumerate(s)]
            fixed.append(bits.count(False))
            assert fixed[-1]==sum((x-sign*m.KEY[i%4])%83 not in S for i,x in enumerate(s))
            relaxed.append(sum(x not in union for x in s))
            counts = [sum(b) for b in columns(bits)]
            cap = capacity(len(s),counts)
            assert cap==direct(len(s),counts)
            runs.append(cap)
        result[str(sign)] = dict(fixed=fixed,union_size=len(union),free_choice=relaxed,run=runs)
    return result


def main():
    start = time.perf_counter()
    tiny()
    data = [row[2:] for row in m.inputs()]
    out = [analyze(data,s) for s in SETS]
    for r in out:
        print(r)
        print([sum(r[k]) for k in ['panel_phase','panel_column','any_order']],
              [(sum(r[t]['fixed']),sum(r[t]['free_choice'])) for t in ['1','-1']])
    secs = time.perf_counter()-start
    print(secs)
    (m.OUT/'capacity.json').write_text(json.dumps(dict(results=out,seconds=secs),indent=1)+'\n')


if __name__=='__main__':
    main()
