"""Fixed-transition controls and local count-only obstructions."""
from collections import Counter
from functools import lru_cache
from itertools import chain, permutations, combinations_with_replacement
from time import perf_counter

from run636 import eyes, lists, rng, shuffled, prior, save
from overlap import direct
from wheels import graph


def count_order(rows):
    support = frozenset(chain.from_iterable(rows))
    d = len(support)
    if not d:
        return 'ok', ()
    a = min(support)
    sets = []
    for row in rows:
        counts = Counter(row)
        base = len(row)//d
        if any(counts[x] not in (base, base+1) for x in support):
            return 'imbalance', None
        high = {x for x in support if counts[x] > base}
        # Cut before anchor and require intervals avoiding it.
        s = support-high if a in high else frozenset(high)
        if 1 < len(s) < d-1:
            sets.append(s)

    @lru_cache(None)
    def extend(left):
        if not left:
            return ()
        candidates = left
        for s in sets:
            if s & left and s-left:
                candidates = candidates & s
        for x in sorted(candidates):
            tail = extend(left-{x})
            if tail is not None:
                return (x,) + tail
        return None

    order = extend(support-{a})
    extend.cache_clear()
    return ('interval', None) if order is None else ('ok', (a,)+order)


def matches(rows, word):
    d = len(word)
    if not d:
        return not any(rows)
    return all(any(sorted(row) == sorted(word[(i+j) % d] for j in range(len(row)))
                   for i in range(d)) for row in rows)


def independently_possible(rows):
    # For failed instances only, draw consecutive blocks explicitly,
    # allowing arbitrary permutations inside each block.
    support = sorted(set(chain.from_iterable(rows)))
    d = len(support)
    if not d:
        return True
    targets = []
    for row in rows:
        residual = list(row)
        for _ in range(len(row)//d):
            for x in support:
                if x not in residual:
                    return False
                residual.remove(x)
        if len(set(residual)) < len(residual):
            return False
        if len(residual) > d//2:
            residual = sorted(set(support)-set(residual))
        if len(residual) > 1:
            targets.append(residual)
    targets.sort(key=len, reverse=True)

    def visit(i, word):
        if i == len(targets):
            return True
        block = targets[i]
        for s in range(d if i else 1):
            for perm in permutations(block):
                new = word.copy()
                for j, v in enumerate(perm):
                    t = (s+j) % d
                    if v in new and new[t] != v or new[t] not in (None, v):
                        break
                    new[t] = v
                else:
                    if visit(i+1, new):
                        return True
        return False

    return visit(0, [None]*d)


def lower(rows):
    labels = sorted(set(chain.from_iterable(rows)))
    pairs = set(pair for r in rows for pair in zip(r, r[1:]))
    f = Counter(u for u, v in pairs)
    g = Counter(v for u, v in pairs)
    bounds = {x: max(1, f[x], g[x]) for x in labels}
    for x in labels:
        assert bounds[x] == max([1]+[len({r[i+1] for r in seqs for i in range(len(r)-1)
                                         if r[i] == x}) for seqs in (rows, [r[::-1] for r in rows])])
    return bounds


def controls():
    small = [list(c) for n in range(4) for c in combinations_with_replacement(range(4), n)]
    for rows in combinations_with_replacement(small, 3):
        key, w = count_order(rows)
        if w is not None:
            assert matches(rows, w)
        assert (key == 'ok') == independently_possible(rows)
    # Force balanced circular-interval contradictions.
    for d in range(4, 9):
        rows = [[0, 1], [0, 2], [0, 3], list(range(d))]
        assert count_order(rows)[0] == 'interval' and not independently_possible(rows)


def audit(packet):
    fail = support = length = 0
    for rows in lists(packet, 0):
        d = len(set(chain.from_iterable(rows)))
        k = direct(rows)
        assert (k > d) == bool(graph(rows))
        fail += k > d
        support += d
        length += k
    return [fail, support, length, length-support]


def main():
    start = perf_counter()
    controls()
    packet = eyes()
    for t in (0, 1):
        wire = [panel[t:] for panel in packet]
        real = audit(wire)
        evidence = []
        for x, rows in enumerate(lists(wire, 0)):
            key, w = count_order(rows)
            if w is None:
                assert not independently_possible(rows) and graph(rows)
            else:
                assert matches(rows, w)
            bound = lower(rows)
            assert sum(bound.values()) <= direct(rows)
            evidence.append(dict(result=key, order=w, bound=bound))
        print(t, real, Counter(v['result'] for v in evidence),
              sum(sum(v['bound'].values()) for v in evidence),
              max((max(v['bound'].values()), x) for x,v in enumerate(evidence)))
        samplers = [prior.EulerSampler(panel) for panel in wire]
        controls_by_arm = {}
        for arm in ('N', 'Euler'+str(t)):
            results = []
            for i in range(99):
                rand = rng(arm, i)
                if arm == 'N':
                    null = [p[t:] for p in shuffled(packet, i)]
                else:
                    null = [s.draw(rand) for s in samplers]
                    for old, new in zip(wire, null):
                        assert sorted(zip(old, old[1:])) == sorted(zip(new, new[1:]))
                        assert (old[0], old[-1]) == (new[0], new[-1])
                results.append(audit(null))
            controls_by_arm[arm] = results
            print(arm, [(min(y), sorted(y)[49], max(y)) for y in zip(*results)])
        save('counts'+str(t), dict(real=real, evidence=evidence, controls=controls_by_arm))
    print(perf_counter()-start)


if __name__ == '__main__':
    main()
