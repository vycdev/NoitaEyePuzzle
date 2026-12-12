"""Enumerate all compulsory second-draw pools, independently by gaps and totals."""
from collections import Counter, defaultdict
from itertools import chain, product, combinations
import time
import json
import header as h


def by_gaps(rows, a):
    occupied = defaultdict(int)
    forbidden = set(h.HEAD)
    required = 0
    by_index = 0
    bit = 0
    for row in rows:
        bit = 0
        for x in row:
            if x == a:
                required |= bit
                bit = 1 << by_index
                by_index += 1
            elif not bit or occupied[x] & bit:
                forbidden.add(x)
            else:
                occupied[x] |= bit
    candidates = [(x,mask) for x,mask in sorted(occupied.items()) if x not in forbidden]
    found = set()

    def fill(left, pairs, selected):
        if not left:
            if selected:
                found.add(tuple(sorted(selected)))
            for i,(x,m) in enumerate(pairs):
                fill(0, [(y,n) for y,n in pairs[i+1:] if not n&m], selected+[x])
            return
        pivot = left & -left
        for x,m in pairs:
            if m & pivot:
                fill(left & ~m, [(y,n) for y,n in pairs if not n&m], selected+[x])
    fill(required,candidates,[])
    return found


def projects(rows,a,pool):
    for r in rows:
        projection = [x == a for x in r if x == a or x in pool]
        if projection != [i%2 == 0 for i in range(len(projection))]:
            return False
    return True


def by_totals(rows,a):
    counts = list(map(Counter,rows))
    upper = tuple(c[a] for c in counts)
    items = sorted(set(chain.from_iterable(rows))-set(h.HEAD))
    vectors = [tuple(c[x] for c in counts) for x in items]
    found = set()
    tested = 0

    def branch(i, left, pool):
        nonlocal tested
        if pool and max(left) <= 1:
            tested += 1
            if projects(rows,a,pool):
                found.add(pool)
        for j in range(i,len(items)):
            v = vectors[j]
            if sum(v) > sum(left) or any(t > s for t,s in zip(v,left)):
                continue
            branch(j+1,tuple(s-t for s,t in zip(left,v)),pool+(items[j],))
    branch(0,upper,())
    return found,tested


def examine(rows, tiny=False):
    results = []
    valid = []
    alphabet = sorted(set(chain.from_iterable(rows))-set(h.HEAD))
    for a in h.HEAD:
        pools = by_gaps(rows,a)
        check, tested = by_totals(rows,a)
        assert pools == check
        if tiny:
            assert pools == {p for k in range(1,len(alphabet)+1) for p in combinations(alphabet,k)
                             if projects(rows,a,p)}
        supported = [p for p in sorted(pools) if sum(bool(set(p).intersection(r)) for r in rows) >= 3]
        valid.append(supported)
        results.append(dict(total_pass=tested,all=sorted(pools),supported=supported))
    paired = [(x,y) for x,y in product(*valid) if set(x).isdisjoint(y)]
    return results,paired


def checks(rows):
    for i in range(128):
        g = h.rng('tiny',i)
        small = [h.HEAD+tuple(g.choice(h.HEAD+tuple(range(5))) for _ in range(g.randrange(1,10))) for j in range(4)]
        examine(small,True)
    alphabet = sorted(set(chain.from_iterable(rows))-set(h.HEAD))
    for i in range(64):
        g = h.rng('pool',i)
        g.shuffle(alphabet)
        pools = tuple(tuple(sorted(alphabet[j*4:j*4+2+(i+j)%3])) for j in range(2))
        rest = sorted(set(alphabet)-set(chain.from_iterable(pools)))
        packet = []
        for j,r in enumerate(rows):
            q = list(h.HEAD)
            for k in range(2):
                q.extend([pools[t][(j+k)%len(pools[t])] for t in range(2)])
                q.extend(h.HEAD)
            while len(q)<len(r):
                x = g.choice(rest)
                if x != q[-1]:
                    q.append(x)
            packet.append(tuple(q))
        assert pools in examine(packet)[1]


def main():
    start = time.perf_counter()
    rows,_,_ = h.inputs()
    checks(rows)
    eye = examine(rows)
    print(eye,flush=True)
    stats = [Counter() for _ in range(7)]
    for i in range(999):
        r,pairs = examine(h.shuffled(rows,h.rng('N',i)))
        counts = [v for part in r for v in (part['total_pass'],len(part['all']),len(part['supported']))]+[len(pairs)]
        for col,n in zip(stats,counts):
            col[n] += 1
    result = dict(eye=eye,null=stats,tiny=128,positive=64,seconds=time.perf_counter()-start)
    print(stats,result['seconds'])
    (h.OUT/'pools.json').write_text(json.dumps(result,indent=2)+'\n')


if __name__ == '__main__':
    main()
