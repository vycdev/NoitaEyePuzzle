"""Independent physical and finite projection audits for W393."""
from collections import Counter
from itertools import chain, pairwise, permutations
from random import Random
from time import process_time

from cc2123_opening import make_case
from factored import FactoredFormula


def inverse_origins(n, text, sites, row):
    """Follow each read backward through earlier events, without updating a deck."""
    space = len(sites) - 1
    for at, token in enumerate(text):
        slot = sites[token]
        for earlier in reversed(text[:at]):
            if earlier == space:
                slot = row[slot]
            slot = (slot + 1) % n
        yield slot


def apply_key(deck, row, sites, text):
    return [[deck[p] for p in inverse_origins(len(deck), body, sites, row)] for body in text]


def shape_legal(n, row, sites, widths):
    return (len(row) == n and set(row) == set(range(n)) and len(set(sites)) == len(sites)
            and set(sites) <= set(range(n)) and sum(a != b for a, b in enumerate(row)) in widths
            and all((p + 1) % n not in sites and (row[p] + 1) % n != sites[-1] for p in sites))


def independent_replay(key, text, glyphs, widths):
    row, sites, deck = (key[field] for field in ('row', 'sites', 'physical'))
    assert key['advance'] == 1 and len(deck) == 83 and set(deck) == set(range(83))
    assert len(sites) == 27 and shape_legal(83, row, sites, widths)
    assert all(0 <= token < 27 for token in chain.from_iterable(text))
    assert list(map(len, text)) == list(map(len, glyphs))
    assert apply_key(deck, row, sites, text) == glyphs
    return sum(map(len, glyphs))


def brute_project(case, widths):
    n, reader_count = case['n'], case['reader_count']
    observed = list(chain.from_iterable(case['ciphertext']))
    banks = [(*ordinary, 0) for ordinary in permutations(range(1, n), reader_count - 1)
             if all((p + 1) % n not in (*ordinary, 0) for p in (*ordinary, 0))]
    expected = set()
    possibilities = 0
    for row in permutations(range(n)):
        for sites in banks:
            if not shape_legal(n, row, sites, widths):
                continue
            possibilities += 1
            origins = chain.from_iterable(inverse_origins(n, body, sites, row)
                                          for body in case['prefixes'])
            pairs = set(zip(origins, observed, strict=True))
            if len(pairs) == len({p for p, _ in pairs}) == len(set(observed)):
                expected.add(row)
    return expected, possibilities


def toy_cases():
    rng = Random(39320261205)
    widths = (2, 3, 4)
    for n, sites in ((5, [2, 0]), (7, [2, 4, 0])):
        legal = [row for row in permutations(range(n)) if shape_legal(n, row, sites, widths)]
        for kind in ('repeated', 'singleton'):
            for i in range(6):
                for _ in range(1000):
                    row = rng.choice(legal)
                    deck = rng.sample(range(n), n)
                    space = len(sites) - 1
                    if kind == 'singleton':
                        heads = [[space, 0], [space, space]] if i % 2 == 0 else [[0, 0], [0, space]]
                    else:
                        root = [0, space]
                        heads = [root + [first] + [rng.randrange(len(sites)) for _ in range(3+i % 3)]
                                 for first in (0, space)]
                    ciphertext = apply_key(deck, row, sites, heads)
                    cells = {tuple(body[:j+1]) for body in ciphertext for j in range(len(body))}
                    counts = Counter(prefix[-1] for prefix in cells)
                    if (max(counts.values()) == 1) == (kind == 'singleton'):
                        break
                else:
                    raise RuntimeError(f'Toy generation exhausted {n} {kind}')
                yield n, kind, i, make_case(ciphertext, heads, n, len(sites), 0)


def check_toys():
    started = process_time()
    widths = (2, 3, 4)
    records = []
    for n, kind, i, case in toy_cases():
        expected, brute_keys = brute_project(case, widths)
        formula = FactoredFormula(case, widths)
        seen = set()
        try:
            for _ in range(5000):
                status, witness = formula.query(None, 420)
                if status is False:
                    break
                if status is True:
                    deck, sites, row = witness
                    assert apply_key(deck, row, sites, case['prefixes']) == case['ciphertext']
                    assert row not in seen
                    seen.add(row)
                    formula.block(sum(a != b for a,b in enumerate(row)), row)
            else:
                raise TimeoutError('Toy projection did not exhaust')
            assert seen == expected, (n, kind, i, seen - expected, expected - seen)
            records.append(dict(n=n, kind=kind, index=i, legal_moves=len(seen), brute_keys=brute_keys,
                                widths={w:sum(sum(a != b for a,b in enumerate(row)) == w for row in seen)
                                        for w in widths}, calls=formula.calls, shape=formula.shape()))
        finally:
            formula.close()
    return dict(cases=records, cpu_s=process_time()-started)


def check_twin(plant, twin):
    assert list(map(len, plant)) == list(map(len, twin))
    assert set(chain.from_iterable(plant)) == set(chain.from_iterable(twin)) == set(range(83))
    for original, shuffled in zip(plant, twin, strict=True):
        assert original[:30] == shuffled[:30] and original[-1] == shuffled[-1]
        assert sorted(zip(original[:-1], original[1:])) == sorted(zip(shuffled[:-1], shuffled[1:]))
        assert all(a != b for a, b in pairwise(shuffled))
    return sum(a != b for x, y in zip(plant, twin, strict=True) for a, b in zip(x, y, strict=True))
