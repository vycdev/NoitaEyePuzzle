"""Necessary constraints for common packed order on the high-lane gaps."""
from itertools import product, permutations
from time import perf_counter
import json
import random
from trial import OUT, KEYS, DIGITS, TEXTS, CHART, panels
from bounds import layout


def exact(rows,off,order,lanes,column):
    """Direct arithmetic on an individual full column across multiple blocks."""
    n = len(rows[0])
    for row in rows:
        rank = 0
        for t,x in zip(lanes,off):
            j,r = divmod(n*t+column,3)
            rank = 5*rank+(row[j]-x)%125//(25,5,1)[order[r]]%5
        if rank>82:
            return False
    return True


def check_trace(rows,order,lanes,domain,trace):
    # Independent replay via allowed low-value masks, subtracting the first two
    # digits from 82 at each block. No four/three/one decomposition.
    n = len(rows[0])
    live = [set(d) for d in domain]
    for c,removed in trace:
        ix = [(t*n+c)//3 for t in lanes]
        h,m,l = [live[j] for j in ix]
        def vec(t,a):
            j,r = divmod(t*n+c,3)
            return [((x[j]-a)%125)//(25,5,1)[order[r]]%5 for x in rows]
        lo = [[0]*5 for _ in rows]
        for a in l:
            for i,v in enumerate(vec(lanes[2],a)):
                for lim in range(v,5):
                    lo[i][lim] |= 1<<a
        mv = {a:vec(lanes[1],a) for a in m}
        remaining = sum(1<<a for a in l)
        forbidden = sum(1<<a for a in removed[2])
        for a in h:
            high = vec(lanes[0],a)
            if max(high)>=4:
                continue
            for b,middle in mv.items():
                legal = remaining
                for i,(x,y) in enumerate(zip(high,middle)):
                    cap = 82-25*x-5*y
                    if cap<0:
                        legal = 0
                        break
                    if cap<4:
                        legal &= lo[i][cap]
                assert not legal or (a not in removed[0] and b not in removed[1] and not legal&forbidden)
        for j,cut in zip(ix,removed):
            assert cut<=live[j]
            live[j] -= cut
    return not all(live)


def propagate(rows,order,lanes,domain):
    n = len(rows[0])
    live = [set(d) for d in domain]
    trace = []
    # Each lane at a column lands in a different packed cell because n>=3.
    table = []
    for c in range(n):
        positions = [divmod(n*t+c,3) for t in lanes]
        assert len({j for j,r in positions})==3
        table.append([{a:tuple(DIGITS[(row[j]-a)%125][order[r]] for row in rows)
                       for a in domain[j]} for j,r in positions])
    while True:
        before = len(trace)
        for c,(high,mid,low) in enumerate(table):
            ix = [(t*n+c)//3 for t in lanes]
            h,m,l = (live[j] for j in ix)
            supported = [set(),set(),set()]
            for a in h:
                if max(high[a])>=4:
                    continue
                need = [i for i,v in enumerate(high[a]) if v==3]
                if not need:
                    supported[0].add(a)
                    supported[1].update(m)
                    supported[2].update(l)
                    continue
                for b in m:
                    if any(mid[b][i]>1 for i in need):
                        continue
                    check = [i for i in need if mid[b][i]==1]
                    valid = {z for z in l if all(low[z][i]<=2 for i in check)} if check else l
                    if valid:
                        supported[0].add(a)
                        supported[1].add(b)
                        supported[2].update(valid)
            removed = [live[j]-good for j,good in zip(ix,supported)]
            if any(removed):
                trace.append((c,removed))
                for j,good in zip(ix,supported):
                    live[j] = good
            if not all(live):
                return True,trace
        if len(trace)==before:
            return False,trace


def tests():
    rng = random.Random(468)
    small = 0
    for order,lanes in product(permutations(range(3)),repeat=2):
        for n in [3,4,5]:
            domain = [rng.sample(range(125),3) for j in range(n)]
            rows = [[rng.randrange(125) for _ in range(n)] for _ in range(2)]
            found = any(all(exact(rows,[opts[(n*t+c)//3] for t in lanes],order,lanes,c)
                            for c in range(n)) for opts in product(*domain))
            bad,trace = propagate(rows,order,lanes,domain)
            assert check_trace(rows,order,lanes,domain,trace)==bad and not (found and bad)
            if n==3:
                # Not necessarily exact even at width 3, since constraints are separate.
                assert all(len({(n*t+c)//3 for t in lanes})==3 for c in range(n))
            small += found
        n = len(KEYS['K'])
        rows = []
        for b in range(8):
            text = ''.join(TEXTS)
            seq = [DIGITS[CHART.index(v)] for v in text[n*b:n*(b+1)]]
            flat = [v[lanes.index(i)] for i in range(3) for v in seq]
            rows.append([(sum(flat[3*j+r]*5**(2-order[r]) for r in range(3))+ord(x)-65)%125
                         for j,x in enumerate(KEYS['K'])])
        assert not propagate(rows,order,lanes,[range(125)]*n)[0]
    return small


def main():
    start = perf_counter()
    small = tests()
    data,sizes = panels()
    result = {}
    for label,groups in json.loads((OUT/'phases.json').read_text())['common'].items():
        k,scope,_ = label.split()
        packet = layout(data,sizes,k,scope,False)
        n = len(KEYS[k])
        result[label] = []
        for a,b,h,m,orders in groups:
            lanes = (h,m,3-h-m)
            rows = [x for x in packet[a]+packet[b] if len(x)==n]
            for order in orders:
                domain = [range(125)]*n
                bad,trace = propagate(rows,order,lanes,domain)
                assert check_trace(rows,order,lanes,domain,trace)==bad
                result[label].append([a,b,lanes,order,bad,len(trace)])
            print(label,a,b,lanes,len(orders),sum(x[4] for x in result[label][-len(orders):]),flush=True)
    seconds = perf_counter()-start
    print(seconds,small)
    (OUT/'arc.json').write_text(json.dumps(dict(seconds=seconds,tiny_sat=small,cases=result))+'\n')


if __name__=='__main__':
    main()
