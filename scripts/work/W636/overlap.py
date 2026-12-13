"""Circular string assembly and the independent reversible graph test."""
from functools import lru_cache
from itertools import product, combinations_with_replacement, combinations, chain
from time import perf_counter

from run636 import eyes, lists, save
from wheels import graph, measure


@lru_cache(maxsize=100000)
def shortest(strings):
    if not strings:
        return 0
    a = max(strings, key=len)
    # A shorter cycle has to be a repeating prefix of a.
    for k in range(1, len(a)+1):
        if a[k:] == a[:-k]:
            ring = a[:k]*(len(a)//k+2)
            if all(b in ring for b in strings):
                return k
    words = [b for b in strings if not any(b != c and b in c for c in strings)]
    n = len(words)
    assert n >= 2
    cost = [[next(t for t in range(1, len(x)+1) if y.startswith(x[t:]))
             for y in words] for x in words]

    @lru_cache(None)
    def finish(i, mask):
        if not mask:
            return cost[i][0]
        return min(cost[i][j]+finish(j, mask ^ (1 << j))
                   for j in range(1, n) if mask & (1 << j))

    result = finish(0, (1 << n)-2)
    assert result > len(a)
    finish.cache_clear()
    return result


def direct(rows):
    return shortest(tuple(sorted(set(bytes(row) for row in rows if row))))


def orient(rows):
    ids = [i for i, row in enumerate(rows) if row != row[::-1]]
    for flags in product((False, True), repeat=max(0, len(ids)-1)):
        flips = [i for i, rev in zip(ids[1:], flags) if rev]
        yield flips, [row[::-1] if i in flips else row for i, row in enumerate(rows)]


def reversible(rows, support):
    d = len(support)
    if d < 2:
        return True
    adj = {v: set() for v in support}
    for row in rows:
        for a, b in zip(row, row[1:]):
            if a == b:
                return False
            adj[a].add(b)
            adj[b].add(a)
        if d > 2 and any(a == b for a, b in zip(row, row[2:])):
            return False
    if any(len(s) > 2 for s in adj.values()):
        return False
    unseen = set(support)
    while unseen:
        component = set()
        todo = [next(iter(unseen))]
        while todo:
            u = todo.pop()
            if u in unseen:
                unseen.remove(u)
                component.add(u)
                todo.extend(adj[u])
        if len(component) < d and all(len(adj[u]) == 2 for u in component):
            return False
    return True


def test(rows):
    d = len(set(chain.from_iterable(rows)))
    a = measure(rows)
    assert direct(rows) == a['minimum']
    choices = [(direct(r), f) for f, r in orient(rows)]
    best, flips = min(choices)
    assert (best == d) == reversible(rows, set(chain.from_iterable(rows)))
    b = measure([r[::-1] if i in flips else r for i, r in enumerate(rows)])
    assert b['minimum'] == best
    return dict(forward=a['minimum'], reversible=best, flips=flips,
                trials=len(choices), support=d, word=b['word'], starts=b['starts'])


def subset_tests(table, flex):
    feasible = []
    cores = [None]*len(table)
    failures = []
    for n in range(1, 10):
        for ids in combinations(range(9), n):
            count = 0
            for x, rows in enumerate(table):
                active = [rows[i] for i in ids]
                support = set(chain.from_iterable(active))
                ok = reversible(active, support) if flex else graph(active) is None
                if not ok:
                    count += 1
                if cores[x] is None:
                    full = set(chain.from_iterable(rows))
                    # An extra singleton for every full-support vertex adds
                    # no adjacency but forbids a proper closed component.
                    augmented = active + [[v] for v in sorted(full-support)]
                    if not (reversible(active, full) if flex else graph(augmented) is None):
                        cores[x] = ids
            failures.append(count)
            if not count:
                feasible.append(ids)
    return dict(pass_sets=feasible, first_core=cores, failed_counts=failures)


def main():
    start = perf_counter()
    for q, limit in [(2, 3), (3, 2)]:
        universe = [r for l in range(limit+1) for r in product(range(q), repeat=l)]
        for rows in combinations_with_replacement(universe, 3):
            s = test(rows)
            assert s['reversible'] == min(measure(r)['minimum'] for _, r in orient(rows))
    for trim in range(2):
        table = lists(eyes(), trim)
        stats = [test(rows) for rows in table]
        scans = [subset_tests(table, f) for f in (False, True)]
        for flex, scan in enumerate(scans):
            key = ['forward', 'reversible'][flex]
            assert all((s[key] > s['support']) == bool(core)
                       for s, core in zip(stats, scan['first_core']))
            from collections import Counter
            print(trim, key, sum(s[key]-s['support'] for s in stats),
                  Counter(len(c) for c in scan['first_core'] if c),
                  Counter(map(len, scan['pass_sets'])), sum(s['trials'] for s in stats))
        save('variants'+str(trim), dict(stats=stats, subsets=scans))
    print(perf_counter()-start)


if __name__ == '__main__':
    main()
