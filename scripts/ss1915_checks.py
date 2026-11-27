"""Independent small-deck catalogue and partial-chart completion census."""

from collections import Counter
from itertools import combinations, permutations, product
from random import Random

from ss1915_exact import completion_floors, solve
from ss1915_model import distance


def canonical(rows):
    rename = {}
    return tuple(tuple(rename.setdefault(g, len(rename)) for g in row) for row in rows)


def catalogue(n, f, length, ties):
    """Enumerate original (unnormalized) pairs of sites and strides physically."""
    openings = ((0, 1, f),)
    windows = [dict(id=0, i=0, s=length-2, j=1, t=length-2, n=2)] if ties else []
    words = tuple(product(range(2), repeat=length))
    plaintexts = [(a, b) for a, b in product(words, repeat=2)
                  if a[:f] == b[:f] and a[f] != b[f] and (not ties or a[-2:] == b[-2:])]
    answers = set()
    for bank, strides, swap in product(combinations(range(n), 2),
                                       permutations(range(1, n), 2), combinations(range(n), 2)):
        encodings = {}
        for word in words:
            cards = dict(enumerate(range(n)))
            output = []
            for letter in word:
                output.append(cards[bank[letter]])
                cards = {(p-strides[letter]) % n: g for p, g in cards.items()}
                a, b = swap
                cards[a], cards[b] = cards[b], cards[a]
            encodings[word] = output
        answers.update(canonical((encodings[a], encodings[b])) for a, b in plaintexts)
    return answers, openings, windows


def check_floors():
    n = 5
    universe = tuple(permutations(range(n)))
    identity = tuple(range(n))
    cycles = []
    for row in universe:
        p = row[0]
        count = 1
        while p:
            count += 1
            p = row[p]
        if count == n:
            cycles.append(row)
    distances = {row: (distance(row, identity), min(distance(row, c) for c in cycles))
                 for row in universe}
    checked = 0
    for arrows in {tuple((p, row[p]) for p in range(n) if mask >> p & 1)
                   for row in universe for mask in range(1 << n)}:
        options = [pair for row, pair in distances.items() if all(row[a] == b for a, b in arrows)]
        assert completion_floors(dict(arrows), n) == tuple(map(min, zip(*options, strict=True)))
        checked += 1
    return checked


def run(check):
    rng = Random('ss1915/v1/tiny')
    counts = Counter()
    for n, f, length, ties in ((3, 0, 4, False), (3, 1, 5, True),
                                (5, 0, 4, True), (5, 1, 5, False)):
        answers, openings, windows = catalogue(n, f, length, ties)
        positives = rng.sample(sorted(answers), 128)
        negatives = set()
        while len(negatives) < 400:
            a = tuple(rng.choices(range(n), k=length))
            choices = [x for x in range(n) if x != a[f]]
            b = a[:f] + (rng.choice(choices),) + tuple(rng.choices(range(n), k=length-f-1))
            wire = (a, b)
            if canonical(wire) not in answers:
                negatives.add(wire)
        for packet in [*positives, *sorted(negatives)]:
            check()
            expected = canonical(packet) in answers
            observed = solve(packet, openings, windows, n, 2)
            status = observed['status']
            assert status == ('ACCEPTED' if expected else 'REFUTED'), (packet, expected, observed)
            counts[observed['reason']] += 1
    return dict(packets=sum(counts.values()), decisions=dict(counts), independent_distance_floors=check_floors())
