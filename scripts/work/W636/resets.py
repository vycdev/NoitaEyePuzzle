"""Exact reset versus slot tradeoff."""
from collections import Counter
from functools import lru_cache
from itertools import chain, combinations, combinations_with_replacement, product
from time import perf_counter

from overlap import direct
from run636 import eyes, lists, save
from wheels import place


def split(rows, cuts):
    chunks = []
    for i, row in enumerate(rows):
        last = 0
        for j in range(1, len(row)):
            if (i, j) in cuts:
                chunks.append(row[last:j])
                last = j
        if row:
            chunks.append(row[last:])
    return chunks


def retained(rows):
    # A subset of distinct arrows is realizable iff it is an injective
    # partial function and contains no proper directed cycle.
    counts = Counter(pair for row in rows for pair in zip(row, row[1:]))
    d = len(set(chain.from_iterable(rows)))
    arcs = counts.most_common()
    out, used = {}, set()
    best = 0

    def branch(i, score, remaining):
        nonlocal best
        if score+remaining <= best:
            return
        best = max(best, score)
        if i == len(arcs):
            return
        (a, b), w = arcs[i]
        if a not in out and b not in used:
            v = b
            while v != a and v in out:
                v = out[v]
            if v != a or len(out)+1 == d:
                out[a] = b
                used.add(b)
                branch(i+1, score+w, remaining-w)
                del out[a]
                used.remove(b)
        branch(i+1, score, remaining-w)

    branch(0, 0, sum(counts.values()))
    return sum(counts.values())-best


def curve(rows):
    support = sorted(set(chain.from_iterable(rows)))
    d = len(support)
    links = [(i, j) for i, row in enumerate(rows) for j in range(1, len(row))]
    arrows = [(rows[i][j-1], rows[i][j]) for i, j in links]
    best = 1+sum(map(len, rows))
    result, records = [], []
    masks = exact = 0
    for budget in range(len(links)+1):
        chosen = None
        for indices in combinations(range(len(links)), budget):
            masks += 1
            keep = set(arrows[i] for i in range(len(links)) if i not in indices)
            f = Counter(a for a, _ in keep)
            g = Counter(b for _, b in keep)
            if sum(max(1, f[v], g[v]) for v in support) >= best:
                continue
            cuts = [links[i] for i in indices]
            k = direct(split(rows, cuts))
            exact += 1
            if k < best:
                chosen, best = cuts, k
            if k == d:
                break
        result.append(best-d)
        if chosen is not None:
            pieces = split(rows, chosen)
            word, phases = place(pieces, best)
            assert all(row[j] == word[(s+j) % best] for row,s in zip(pieces, phases)
                       for j in range(len(row)))
            records.append(dict(budget=budget, cuts=chosen, word=word, phases=phases))
        if best == d:
            break
    assert best == d and len(result)-1 == retained(rows)
    return dict(front=result, records=records, masks=masks, exact=exact)


@lru_cache(None)
def segmentation(row, word):
    if not row:
        return 0
    long = word*(len(row)+1)
    return min([1+segmentation(row[i:], word) for i in range(1, len(row)+1)
                if bytes(row[:i]) in bytes(long)] or [100])


def brute(rows):
    labels = sorted(set(chain.from_iterable(rows)))
    if not labels:
        return [0]
    answer = []
    for k in range(len(labels), sum(map(len, rows))+1):
        cost = min(sum(segmentation(row, word)-1 for row in rows if row)
                   for word in product(labels, repeat=k) if set(word) == set(labels))
        if not answer:
            answer = [None]*(cost+1)
        for b in range(cost, len(answer)):
            if answer[b] is None:
                answer[b] = k-len(labels)
        if not cost:
            break
    return answer


def combine(fronts):
    total = [0]
    for f in fronts:
        new = [10000]*(len(total)+len(f)-1)
        for a,x in enumerate(total):
            for b,y in enumerate(f):
                new[a+b] = min(new[a+b], x+y)
        total = new
    return total


def main():
    start = perf_counter()
    for q, limit in [(2, 3), (3, 2)]:
        universe = [r for l in range(limit+1) for r in product(range(q), repeat=l)]
        for rows in combinations_with_replacement(universe, 3):
            assert brute(rows) == curve(rows)['front']
    print('tiny', perf_counter()-start)
    for t in (0, 1):
        table = lists(eyes(), t)
        data = [curve(rows) for rows in table]
        total = combine([r['front'] for r in data])
        links = sum(len(r)-1 for rows in table for r in rows if r)
        print(t, links, sum(r['masks'] for r in data), sum(r['exact'] for r in data),
              total, max((len(r['front'])-1,x) for x,r in enumerate(data)))
        save('resets'+str(t), dict(links=links, total=total, sources=data))
    print(perf_counter()-start)


if __name__ == '__main__':
    main()
