"""Compare complete canonical key sets against literal toy deck enumeration."""
from collections import Counter
from itertools import combinations, permutations
from random import Random

from jc1962_toys import moves, toy_encode
from sr1980_model import ORDINARY, build, exact_key, next_key


def admissible(plain, crib, space):
    return all(
        (letter == space) == (clue == space)
        for line, prefix in zip(plain, crib, strict=True)
        for letter, clue in zip(line, prefix)
    )


def exhaustive(case):
    n, count, width = (case[name] for name in ("n", "reader_count", "width"))
    cipher, crib = case["ciphertext"], case["prefixes"]
    for move in moves(n, width):
        for reset in permutations(range(n)):
            for ordinary_sites in combinations(range(1, n), count - 1):
                bank = {p: a for a, p in enumerate((*ordinary_sites, 0))}
                plain = []
                for row, prefix in zip(cipher, crib, strict=True):
                    deck, line = list(reset), []
                    for t, glyph in enumerate(row):
                        a = bank.get(deck.index(glyph))
                        if a is None or (t < len(prefix) and
                                         (a == count - 1) != (prefix[t] == count - 1)):
                            break
                        line.append(a)
                        deck = deck[1:] + deck[:1]
                        if a == count - 1:
                            deck = [deck[p] for p in move]
                    else:
                        plain.append(tuple(line))
                        continue
                    break
                else:
                    yield (reset, tuple(move), (*ordinary_sites, 0), tuple(plain))


def draw(seed):
    rng = Random(seed)
    n = 4 + seed % 2
    count = 2 + seed % 3 % 2
    width = 2 + seed % 3
    reset = rng.sample(range(n), n)
    sites = sorted(rng.sample(range(1, n), count - 1)) + [0]
    move = rng.choice(list(moves(n, width)))
    size = [1, 4, 7, 12][(seed // 2) % 4]
    plain = [rng.choices(range(count), k=size + j) for j in range(2)]
    cipher = toy_encode(sites, reset, move, plain)
    depth = size if seed % 5 else max(1, size // 2)
    crib = [[count - 1 if a == count - 1 else ORDINARY for a in line[:depth]]
            for line in plain]
    if seed % 4 == 1:
        row = rng.choice(cipher)
        t = rng.randrange(len(row))
        row[t] = (row[t] + 1) % n
    if seed % 4 == 2:
        row = rng.choice(crib)
        t = rng.randrange(len(row))
        row[t] = ORDINARY if row[t] == count - 1 else count - 1
    return dict(n=n, width=width, reader_count=count, space_site=0,
                spaces_only=True, ciphertext=cipher, prefixes=crib)


def validate():
    tally, rows = Counter(), []
    for seed in range(1980000, 1981000):
        case = draw(seed)
        expected = set(exhaustive(case))
        category = min(2, len(expected))
        if tally[category] == 8 or len(expected) > 20:
            continue
        model = build(case)
        actual, profile = set(), Counter()
        try:
            found = next_key(model, profile)
            while found is not None:
                assert admissible(found["plaintext"], case["prefixes"], case["reader_count"] - 1)
                item = (tuple(found["q"]), tuple(found["separator_row"]), tuple(found["sites"]),
                        tuple(map(tuple, found["plaintext"])))
                assert item in expected and item not in actual, (seed, item)
                actual.add(item)
                model.block_joint_key(found["q"], found["separator_row"], found["sites"])
                found = exact_key(model, profile)
        finally:
            model.solver.delete()
        assert expected == actual, (seed, len(expected), len(actual))
        rows.append(dict(seed=seed, case=case, exact_canonical_keys=len(actual),
                         sat_shape=model.shape()))
        tally[category] += 1
        if sum(tally.values()) == 24:
            return rows
    raise AssertionError(tally)
