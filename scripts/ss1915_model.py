"""Physical emit, rotate left by the letter stride, then swap fixed sites."""

from dataclasses import dataclass
from itertools import combinations
from random import Random


@dataclass(frozen=True)
class Key:
    reset: tuple
    readers: tuple
    strides: tuple
    swaps: tuple

    def validate(self, common):
        n = len(self.reset)
        k = len(self.readers)
        assert set(self.reset) == set(range(n))
        assert len(set(self.readers)) == k and all(0 <= x < n for x in self.readers)
        assert len(self.strides) == len(set(self.strides)) == len(self.swaps) == k
        assert all(0 < d < n for d in self.strides)
        assert all(0 <= a < b < n for a, b in self.swaps)
        assert (len(set(self.swaps)) == 1) if common else (len(set(self.swaps)) == k)


def draw(seed, per_letter=False):
    from nj1775_model import bank

    rng = Random(seed)
    n, k = 83, 27
    reset = tuple(rng.sample(range(n), n))
    readers = bank('no-adjacent', rng.getrandbits(64), n, k)
    strides = tuple(rng.sample(range(1, n), k))
    sites = list(combinations(range(n), 2))
    swaps = tuple(rng.sample(sites, k if per_letter else 1))
    return Key(reset, tuple(readers), strides, swaps if per_letter else swaps * k)


def successors(plain, k):
    allowed = [set() for _ in range(k)]
    for row in plain:
        for x, y in zip(row, row[1:]):
            allowed[x].add(y)
    return allowed


def common_candidate(plain, seed):
    """Draw distinct strides after removing those that cause an observed double."""
    base = draw(seed)
    n, k = len(base.reset), len(base.readers)
    a, b = base.swaps[0]
    pull = [b if p == a else a if p == b else p for p in base.readers]
    domains = [sorted(set(range(1, n)) - {(base.readers[x]-pull[y]) % n for y in targets})
               for x, targets in enumerate(successors(plain, k))]
    rng = Random(f'{seed}/legal-strides')
    for row_draw in range(1, 1025):
        strides = tuple(rng.choice(domain) for domain in domains)
        if len(set(strides)) == k:
            return Key(base.reset, base.readers, strides, base.swaps), row_draw
    return None, 1024


def matched_candidate(plain, base, seed):
    """Keep reset, bank and strides fixed; use a different legal swap for each letter."""
    rng = Random(seed)
    n, k = len(base.reset), len(base.readers)
    all_swaps = tuple(combinations(range(n), 2))
    taken = {base.swaps[0]}
    swaps = []
    for x, targets in enumerate(successors(plain, k)):
        prohibited = {base.readers[y] for y in targets}
        p = (base.readers[x]-base.strides[x]) % n
        # A swap must touch p if p already lies at an illegal next reader.
        candidates = (sorted((min(p, q), max(p, q)) for q in range(n)
                             if q != p and q not in prohibited) if p in prohibited else all_swaps)
        legal = [pair for pair in candidates if pair not in taken and
                 (pair[1] if p == pair[0] else pair[0] if p == pair[1] else p) not in prohibited]
        if not legal:
            return None
        swaps.append(rng.choice(legal))
        taken.add(swaps[-1])
    return Key(base.reset, base.readers, base.strides, tuple(swaps))


def affine_normalize(key):
    """Prime-size affine relabelling maps the common swap to sites 0 and 1."""
    n = len(key.reset)
    a, b = key.swaps[0]
    scale = pow(b-a, -1, n)
    map_site = lambda r: (r-a)*scale % n
    reset = [None]*n
    for site, glyph in enumerate(key.reset):
        reset[map_site(site)] = glyph
    return Key(tuple(reset), tuple(map_site(r) for r in key.readers),
               tuple(d*scale % n for d in key.strides), ((0, 1),)*len(key.readers))


def encode_with_pre_swap(plain, key):
    """Conjugate all positions by T and physically put the swap before rotation."""
    a, b = key.swaps[0]
    reset = list(key.reset)
    reset[a], reset[b] = reset[b], reset[a]
    readers = [b if p == a else a if p == b else p for p in key.readers]
    wire = []
    for message in plain:
        deck, row = reset[:], []
        for x in message:
            row.append(deck[readers[x]])
            deck[a], deck[b] = deck[b], deck[a]
            d = key.strides[x]
            deck = deck[d:] + deck[:d]
        wire.append(row)
    return wire


def advance(deck, stride, swap):
    moved = deck[stride:] + deck[:stride]
    a, b = swap
    moved[a], moved[b] = moved[b], moved[a]
    return moved


def encode(plain, key):
    wire = []
    for message in plain:
        deck, row = list(key.reset), []
        for x in message:
            row.append(deck[key.readers[x]])
            deck = advance(deck, key.strides[x], key.swaps[x])
        wire.append(row)
    return wire


def decode(wire, key):
    """Independent push replay using glyph positions and a reader-site lookup."""
    n = len(key.reset)
    readers = {p: x for x, p in enumerate(key.readers)}
    reset = [key.reset.index(g) for g in range(n)]
    plain = []
    for message in wire:
        positions, row = reset[:], []
        for glyph in message:
            x = readers[positions[glyph]]
            row.append(x)
            a, b = key.swaps[x]
            for g, p in enumerate(positions):
                q = (p - key.strides[x]) % n
                positions[g] = b if q == a else a if q == b else q
        plain.append(row)
    return plain


def compose(first, second):
    return tuple(first[z] for z in second)


def inverse(permutation):
    result = [0] * len(permutation)
    for a, b in enumerate(permutation):
        result[b] = a
    return tuple(result)


def distance(first, second):
    relative = compose(first, inverse(second))
    seen = set()
    cycles = 0
    for a in range(len(first)):
        if a in seen:
            continue
        cycles += 1
        while a not in seen:
            seen.add(a)
            a = relative[a]
    return len(first) - cycles


def rotation(n, stride):
    return tuple((r + stride) % n for r in range(n))


def charts(plain, key, windows, forks):
    """Entrance powers and exact distances to local and global cycle powers."""
    n = len(key.reset)
    decks, phases = [], []
    for message in plain:
        deck, prefix = [key.reset], [0]
        for x in message:
            deck.append(tuple(advance(list(deck[-1]), key.strides[x], key.swaps[x])))
            prefix.append((prefix[-1] + key.strides[x]) % n)
        decks.append(deck)
        phases.append(prefix)
    answer = []
    for w in windows:
        i, s, j, t = (w[x] for x in ('i', 's', 'j', 't'))
        f = min(forks[i, j], s, t)
        common = decks[i][f]
        chart = compose(decks[j][t], inverse(decks[i][s]))
        d = (phases[j][t] - phases[i][s]) % n
        power = rotation(n, d)
        local = compose(common, compose(power, inverse(common)))
        global_ = compose(key.reset, compose(power, inverse(key.reset)))
        cancelled = 2 * (s > f and t > f)
        dl, dg = distance(chart, local), distance(chart, global_)
        assert dl <= s + t - 2*f - cancelled and dg <= s + t - cancelled
        assert (dl - s - t) % 2 == (dg - s - t) % 2 == 0
        answer.append(dict(id=w['id'], power=d, local_distance=dl, reset_distance=dg))
    return answer
