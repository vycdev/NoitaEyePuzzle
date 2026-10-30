"""Literal full-P, integer-word and whole-word oracle, independent of model.py."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from itertools import permutations, product


def indices(c, n=None):
    proposal = n is None
    n = c['N'] if proposal else n
    if c['law'] == 'floor' or not proposal:
        m = c['word_modulus'] if c['law'] == 'floor' else sum(c['word_counts'])
        return [w*n//m for w in range(m)]
    return [j for j, v in enumerate(c['word_counts']) for _ in range(v)]


def base(c, p):
    selected = set()
    must = set()
    for h in c['H']:
        for body, begin in ((h['i'], h['start']), (h['j'], h['other_start'])):
            for t in range(begin, begin+h['length']):
                selected.add((body, t))
                if t <= c['OPEN'][body]:
                    must.add(c['S'][body][t])
    if any(p[x] != x for x in must):
        return None
    result = []
    for i, source in enumerate(c['S']):
        budget = Counter(source)
        row = []
        for t, x in enumerate(source):
            y = x if t <= c['OPEN'][i] else p[x] if (i, t) in selected else None
            row.append(y)
            if y is not None:
                budget[y] -= 1
        if any(v < 0 for v in budget.values()):
            return None
        for t in range(1, len(row)):
            if row[t] is not None and row[t-1] == row[t]:
                return None
        result.append(row)
    return result


def full(c, ideal=False):
    n = c['N']
    states = [p for p in permutations(range(n)) if base(c, p) is not None]
    index = {p: i for i, p in enumerate(states)}
    alphabet = list(range(n)) if ideal else indices(c)
    # Enumerate literal ordered rational-word atoms before aggregating indices.
    proposals = Counter(product(alphabet, repeat=2))
    must = {c['S'][i][t] for h in c['H']
            for i, begin in ((h['i'], h['start']), (h['j'], h['other_start']))
            for t in range(begin, begin+h['length']) if t <= c['OPEN'][i]}
    rows = []
    for i, p in enumerate(states):
        row = defaultdict(int)
        for (a, b), mass in proposals.items():
            z = list(p)
            if a not in must and b not in must:
                z[a], z[b] = z[b], z[a]
            row[index.get(tuple(z), i)] += mass
        rows.append(dict(sorted(row.items())))
    return states, rows, len(alphabet)**2


def body_attempt(c, source, row, ideal=False):
    # Enumerate raw words at each shuffle step; combine identical array states.
    remain = Counter(source)
    for v in row:
        if v is not None:
            remain[v] -= 1
    pool = tuple(v for v in sorted(remain) for _ in range(remain[v]))
    law = {pool: F(1)}
    for size in range(len(pool), 1, -1):
        choices = list(range(size)) if ideal else indices(c, size)
        nxt = defaultdict(F)
        for arr, mass in law.items():
            for j in choices:
                a = list(arr)
                a[size-1], a[j] = a[j], a[size-1]
                nxt[tuple(a)] += mass/len(choices)
        law = nxt
    good = defaultdict(F)
    for arr, mass in law.items():
        cursor = iter(arr)
        word = tuple(next(cursor) if v is None else v for v in row)
        if not any(word[t] == word[t-1] for t in range(1, len(word))):
            good[word] += mass
    # Independent Cartesian completed-word membership, including zero word mass.
    legal = set()
    for w in product(sorted(set(source)), repeat=len(source)):
        if Counter(w) != Counter(source):
            continue
        if any(w[t] == w[t-1] for t in range(1, len(w))):
            continue
        if all(v is None or v == w[t] for t, v in enumerate(row)):
            legal.add(w)
    assert set(good) <= legal
    return dict(good), legal


def packet(c, p, cap, ideal=False):
    rows = base(c, p)
    partial = {(): F(1)}
    for source, row in zip(c['S'], rows):
        attempt, _ = body_attempt(c, source, row, ideal)
        failure = 1-sum(attempt.values(), F(0))
        # Explicit sequential attempt recursion (no closed geometric formula).
        active = F(1)
        success = defaultdict(F)
        for _ in range(cap):
            for word, mass in attempt.items():
                success[word] += active*mass
            active *= failure
        nxt = defaultdict(F)
        for prefix, mass in partial.items():
            if prefix is None:
                nxt[None] += mass
                continue
            nxt[None] += mass*active
            for word, prob in success.items():
                nxt[prefix+(word,)] += mass*prob
        partial = dict(nxt)
    partial.setdefault(None, F(0))
    return partial
