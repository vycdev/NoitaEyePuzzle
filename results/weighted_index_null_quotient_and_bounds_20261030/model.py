"""Augmented-state equations; no full permutation enumeration in this module."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from itertools import permutations, product
from math import factorial, prod


def counts(n, m):
    # Integer words in [ceil(i*m/n), ceil((i+1)*m/n)).
    return [((i+1)*m+n-1)//n-(i*m+n-1)//n for i in range(n)]


def weights(c):
    a = counts(c['N'], c['word_modulus']) if c['law'] == 'floor' else c['word_counts']
    return a, sum(a)


def setup(c):
    B = [set() for _ in c['S']]
    for h in c['H']:
        for i, t in ((h['i'], h['start']), (h['j'], h['other_start'])):
            B[i].update(range(t, t+h['length']))
    U = sorted({c['S'][i][t] for i, b in enumerate(B) for t in b})
    must = {c['S'][i][t] for i, b in enumerate(B) for t in b if t <= c['OPEN'][i]}
    return B, U, must


def bases(c, q):
    B, U, must = setup(c)
    x = dict(zip(U, q))
    if any(x[v] != v for v in must):
        return None
    rows = [[v if t <= c['OPEN'][i] else x[v] if t in B[i] else None
             for t, v in enumerate(s)] for i, s in enumerate(c['S'])]
    for s, row in zip(c['S'], rows):
        a, b = Counter(s), Counter(v for v in row if v is not None)
        if any(b[v] > a[v] for v in b):
            return None
        if any(v is not None and v == w for v, w in zip(row, row[1:])):
            return None
    return rows


def multicolor(labels, capacities):
    """Unique assignments to named unused images, never hidden domain matchings."""
    if not labels:
        yield ()
        return
    for k, v in enumerate(capacities):
        if v:
            z = list(capacities)
            z[k] -= 1
            for tail in multicolor(labels[1:], z):
                yield (k,)+tail


def graph(c):
    n = c['N']
    a, m = weights(c)
    classes = sorted(set(a))
    color = [classes.index(v) for v in a]
    _, U, must = setup(c)
    untracked = sorted(set(range(n))-set(U))
    capacities = [sum(color[b] == k for b in untracked) for k in range(len(classes))]
    states = []
    for q in permutations(range(n), len(U)):
        if bases(c, q) is None:
            continue
        unused = sorted(set(range(n))-set(q))
        for assignment in multicolor(unused, capacities):
            z = [-1]*n
            for v, k in zip(unused, assignment):
                z[v] = k
            states.append((q, tuple(z)))
    index = {x: i for i, x in enumerate(states)}
    K = []
    for q, colors in states:
        row = defaultdict(int)
        here = index[q, colors]
        for i, u in enumerate(U):
            if u in must:
                continue
            for j in range(i):
                v = U[j]
                if v in must:
                    continue
                z = list(q)
                z[i], z[j] = z[j], z[i]
                target = (tuple(z), colors)
                if target in index:
                    row[index[target]] += 2*a[u]*a[v]
            for z in range(n):
                if colors[z] < 0:
                    continue
                qq, cc = list(q), list(colors)
                qq[i] = z
                cc[z], cc[q[i]] = -1, colors[z]
                target = (tuple(qq), tuple(cc))
                if target in index:
                    row[index[target]] += 2*a[u]*classes[colors[z]]
        # Distinct unused images exchange weight classes; same-class swaps stay.
        for z in range(n):
            for y in range(z):
                if colors[z] >= 0 and colors[y] >= 0 and colors[z] != colors[y]:
                    cc = list(colors)
                    cc[z], cc[y] = cc[y], cc[z]
                    row[index[q, tuple(cc)]] += 2*classes[colors[z]]*classes[colors[y]]
        row[here] += m*m-sum(row.values())
        K.append(dict(sorted((j, w) for j, w in row.items() if w)))
    return dict(states=states, K=K, denominator=m*m, classes=classes, domain_colors=color,
                capacities=capacities, lift=prod(factorial(v) for v in capacities), U=U, must=sorted(must))


def push(p, U, domain_colors):
    q = tuple(p[u] for u in U)
    colors = [-1]*len(p)
    for b, z in enumerate(p):
        if b not in U:
            colors[z] = domain_colors[b]
    return q, tuple(colors)


def shuffle_law(c, q, ideal=False):
    """Exact indexed choice paths, duplicate labels aggregated after shuffling."""
    rows = bases(c, q)
    m = weights(c)[1]
    out = []
    for source, row in zip(c['S'], rows):
        left = Counter(source)-Counter(v for v in row if v is not None)
        pool = [v for v in sorted(left) for _ in range(left[v])]
        law = defaultdict(F)
        for js in product(*(range(k) for k in range(len(pool), 1, -1))):
            p, mass = pool[:], F(1)
            for k, j in zip(range(len(pool), 1, -1), js):
                mass *= F(1, k) if ideal else F(counts(k, m)[j], m)
                p[k-1], p[j] = p[j], p[k-1]
            stream = iter(p)
            word = tuple(next(stream) if v is None else v for v in row)
            if all(x != y for x, y in zip(word, word[1:])):
                law[word] += mass
        out.append(dict(law))
    return out


def packets(c, q, cap, ideal=False):
    bodies = shuffle_law(c, q, ideal)
    distributions = []
    for law in bodies:
        success = sum(law.values(), F(0))
        factor = sum(((1-success)**j for j in range(cap)), F(0))
        distributions.append({k: v*factor for k, v in law.items()})
    packet = defaultdict(F)
    for words in product(*(d.keys() for d in distributions)):
        packet[words] += prod(d[w] for d, w in zip(distributions, words))
    packet = dict(packet)
    packet[None] = 1-sum(packet.values(), F(0))
    return packet
