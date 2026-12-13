"""Minimum dropped constraints for a degree ceiling, followed by coloring witnesses."""
from functools import lru_cache
import itertools
import time
from bank import degrees, graph, color, complete, rng
from check import OUT, read_csv
from run import save


def split(g, n, k):
    d = degrees(g, n)
    h = {v: x-k for v, x in enumerate(d) if x > k}
    inner = sorted((u,v) for u,v in g if u in h and v in h)
    outer = {v: sorted(e for e in g if v in e and sum(e)-v not in h) for v in h}
    return h, inner, outer


def minimum(g, n, k):
    h, inner, outer = split(g, n, k)
    states = {tuple(h.values()): (0, ())}
    for e in inner:
        other = states.copy()
        for need, (cost, taken) in states.items():
            rest = tuple(max(0, x-int(v in e)) for x, v in zip(need, h))
            if rest != need:
                best = (cost+g[e], taken+(e,))
                other[rest] = min(best, other.get(rest, best))
        states = other
    candidates = []
    for need, (cost, taken) in states.items():
        if all(x <= len(outer[v]) for v, x in zip(h, need)):
            extra = tuple(e for v, x in zip(h, need)
                          for e in sorted(outer[v], key=g.get)[:x])
            candidates.append((cost+sum(g[e] for e in extra), taken+extra))
    return min(candidates)


def lower(g, n, k):
    # A removed edge saves one unit over separate payments only when used by
    # both endpoints. These shared credits form a capacitated matching.
    h, inner, outer = split(g, n, k)
    vertices = sorted(h)

    @lru_cache(None)
    def shared(i, caps):
        if i == len(inner):
            return 0
        u, v = inner[i]
        ans = shared(i+1, caps)
        if caps[vertices.index(u)] and caps[vertices.index(v)]:
            nxt = tuple(c-(x in (u,v)) for x,c in zip(vertices,caps))
            ans = max(ans, 1 + shared(i+1, nxt))
        return ans

    return sum(h.values())-shared(0, tuple(h.values()))


def weighted_check(g, n, k):
    h, inner, outer = split(g, n, k)
    # Enumerate internal subsets recursively, incrementally maintaining
    # the price of external deficits. This also handles impossible deficits.
    inf = sum(g.values())+1
    price = {}
    for v in h:
        costs = sorted(g[e] for e in outer[v])
        price[v] = [sum(costs[:i]) if i <= len(costs) else inf for i in range(h[v]+1)]
    need = h.copy()

    def enumerate_choices(i, total):
        if i == len(inner):
            return total
        skip = enumerate_choices(i+1, total)
        e = inner[i]
        total += g[e]
        for v in e:
            if need[v] > 0:
                total += price[v][need[v]-1]-price[v][need[v]]
            need[v] -= 1
        take = enumerate_choices(i+1, total)
        for v in e:
            need[v] += 1
        return min(skip, take)

    return enumerate_choices(0, sum(price[v][-1] for v in h))


def test():
    for rep in range(100):
        r = rng('margin', rep)
        n = r.randrange(3, 7)
        k = r.randrange(n)
        g = {e:r.randint(1,4) for e in itertools.combinations(range(n), 2) if r.random()<.58}
        for weights in (dict.fromkeys(g, 1), g):
            best = sum(weights.values())
            for mask in range(1 << len(g)):
                keep = [e for i,e in enumerate(g) if (mask >> i)&1]
                if max(degrees(keep, n)) <= k:
                    best = min(best, sum(weights[e] for e in g if e not in keep))
            assert best == minimum(weights, n, k)[0] == weighted_check(weights, n, k)
            if set(weights.values()) <= {1}:
                assert best == lower(weights, n, k)


def audit(packet, trim, k):
    start = time.process_time()
    g = graph(packet, trim)
    floor = lower(g, 83, k)
    h, inner, _ = split(g, 83, k)
    result = dict(k=k, needs=h, internal=inner, floor=floor)
    for name, weights in [('types', dict.fromkeys(g, 1)), ('occurrences', g)]:
        cost, drops = minimum(weights, 83, k)
        assert cost == floor or (name == 'occurrences' and cost == weighted_check(g, 83, k))
        residual = set(g)-set(drops)
        proof = color(residual, k)
        moves = complete(proof['classes'], 83, True)
        assert len(moves) == k and len(set(drops)) == len(drops)
        assert all(sum(x == y for x,y in enumerate(row)) == 1 and
                   all(row[row[x]] == x for x in range(83)) for row in moves)
        skipped = []
        for j,b in enumerate(packet):
            for i in range(trim, len(b)-1):
                u,v = b[i:i+2]
                if tuple(sorted((u,v))) in drops:
                    skipped.append([j,i])
                else:
                    assert any(row[u] == v and row[v] == u for row in moves)
        assert cost == (len(drops) if name == 'types' else len(skipped))
        result[name] = dict(cost=cost, drops=drops, skipped=skipped, **proof)
    assert time.process_time()-start < 120
    print(trim, k, sum(h.values()), len(inner), floor, result['occurrences']['cost'])
    return result


if __name__ == '__main__':
    start = time.perf_counter()
    test()
    packet = [r[1:] for r in read_csv()]
    save('margins', [[audit(packet,t,k) for k in (26,27,29,30,31)] for t in (0,1)])
    print('total', time.perf_counter()-start)
