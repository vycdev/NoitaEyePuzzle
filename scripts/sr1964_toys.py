"""Finite reference search and supplied-key checks for the Noita reset model."""

from itertools import combinations
from random import Random

from sr1964_model import Encoding, Key, Rules, physical, solve, verify


def brute_force(bodies, rules, *, full=True):
    """Enumerate legal banks, then assign each newly encountered card recursively."""
    n, limit = rules.cards, rules.max_word
    if full:
        banks = ((0, *ordinary) for ordinary in combinations(range(2, n - 1), rules.readers - 1)
                 if all(b > a + 1 for a, b in zip(ordinary, ordinary[1:])))
    else:
        # Read any nonzero site at every letter in the space-only projection.
        banks = [tuple(range(n))]
    for bank in banks:
        coordinates = {}
        used = set()

        def visit(i, t, age):
            if i == len(bodies):
                return True
            if t == len(bodies[i]):
                return age != 0 and visit(i + 1, 0, 0)
            glyph = bodies[i][t]
            for r in bank:
                if (r == 0 and age == 0) or (r != 0 and age == limit):
                    continue
                q = (r + age) % n
                next_age = age + 1 if r else 0
                if glyph in coordinates:
                    if coordinates[glyph] == q and visit(i, t + 1, next_age):
                        return True
                elif q not in used:
                    coordinates[glyph] = q
                    used.add(q)
                    if visit(i, t + 1, next_age):
                        return True
                    used.remove(q)
                    del coordinates[glyph]
            return False

        if visit(0, 0, 0):
            return True
    return False


def key_witness(bodies, text, key, rules):
    coords = [0] * rules.cards
    for q, g in enumerate(key.deck):
        coords[g] = q
    ages = []
    for row in text:
        current = 0
        path = []
        for rank in row:
            path.append(current)
            current = current + 1 if rank else 0
        ages.append(path)
    verify(bodies, coords, key.readers, rules, ranks=text, ages=ages)
    return dict(coordinates=coords, readers=list(key.readers), ages=ages)


def toys(seed, clock_stop, tick):
    rng = Random(seed)
    outcomes = []
    for i in range(40):
        tick()
        rules = Rules(11 if i % 3 else 9, 3, 2 + i % 4)
        if i % 2 == 0:
            options = [(a, b) for a, b in combinations(range(2, rules.cards - 1), 2) if b > a + 1]
            key = Key(tuple(rng.sample(range(rules.cards), rules.cards)), (0, *rng.choice(options)))
            text = []
            for _ in range(1 + i % 3):
                words = [[rng.randint(1, 2) for _ in range(rng.randint(1, rules.max_word))]
                         for _ in range(1 + i % 7)]
                text.append([rank for word in words for rank in [*word, 0]][:-1][:30])
                if text[-1][-1] == 0:
                    text[-1].pop()
            bodies = [physical(body, key) for body in text]
            witness = key_witness(bodies, text, key, rules)
            assert Encoding(bodies, rules, full=True).check_known(witness, clock_stop) == 'SAT'
        else:
            bodies = [[rng.randrange(rules.cards) for _ in range(8 + i % 12)]
                      for _ in range(1 + i % 3)]
        expected = brute_force(bodies, rules)
        projected = brute_force(bodies, rules, full=False)
        row, _ = solve(bodies, rules, 4, clock_stop, relax_budget=1)
        assert bool(expected) == (row['verdict'] == 'SAT') and row['verdict'] != 'CAPPED', (i, row)
        assert row['phases'][0]['verdict'] == ('SAT' if projected else 'UNSAT'), (i, row)
        outcomes.append(dict(case=i + 1, sizes=list(map(len, bodies)), expected=expected,
                             space_only=projected, known_key=(i % 2 == 0), **row))
    return outcomes
