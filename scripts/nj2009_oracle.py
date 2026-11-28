"""Exhaust physical toy keys and compare both joins and their replay classes."""
from collections import Counter
from itertools import product
from random import Random

from jc1962_cases import absent_letters, replay, replay_class
from jc1962_toys import exhaust, moves, toy_encode
from jl1966_cases import at_zero, hide
from jl1966_model import build as original_build, next_key
from nj2009_clauses import obeys_n
from nj2009_worker import build
from sj1999_oracle import digest, signature


def mechanical_n(sites, move):
    """Test the card moves physically for all ordered pairs of readers."""
    n = len(move)
    reset = list(range(n))
    shifted = reset[1:] + reset[:1]
    for p, q in product(sites, repeat=2):
        if reset[p] == shifted[q]:
            return False
    return all(a != b for a, b in toy_encode(
        sites, reset, move, list(map(list, product(range(len(sites)), repeat=2)))))


def toy(index, seed):
    rng = Random(seed)
    n, count, width = 6 + index % 2, 3, 2 + index % 2
    reset = rng.sample(range(n), n)
    candidates = list(moves(n, width))
    while True:
        sites = rng.sample(range(n), count)
        move = rng.choice(candidates)
        separated = all((p + 1) % n not in sites for p in sites)
        kind = index % 4
        # Two positive probes move the emitted space card off its cyclic site.
        movable_space = move[(sites[-1] - 1) % n] != (sites[-1] - 1) % n
        if ((kind == 0 and mechanical_n(sites, move) and (index < 8 or movable_space))
                or (kind == 1 and separated and not mechanical_n(sites, move))
                or (kind == 2 and not separated) or kind == 3):
            break
    if kind == 3 and index % 8 == 3:
        glyphs, prefixes = [[0, 0]], [[0, 0]]
    else:
        plain = [[a] + rng.choices(range(count), k=10 if index % 8 < 4 else 4)
                 for a in range(count)]
        if kind == 2 and index % 8 == 6:
            plain = [([a] + [a] * 4) for a in range(count - 1)]
        glyphs = toy_encode(sites, reset, move, plain)
        prefixes = plain if index % 8 < 4 else [line[:3] for line in plain]
    return at_zero(hide(dict(n=n, width=width, reader_count=count,
                             ciphertext=glyphs, prefixes=prefixes)))


def all_sat_keys(case, builder):
    model = builder(case, "second")
    keys = []
    try:
        while key := next_key(model):
            replay(case, key)
            keys.append(key)
            model.block_joint_key(key["q"], key["separator_row"], key["sites"])
    finally:
        model.solver.delete()
    return keys


def bins(case, keys):
    absent = absent_letters(case)
    return Counter(replay_class(key["plaintext"], absent) for key in keys)


def run(seeds):
    rows = []
    for index, seed in enumerate(seeds):
        case = toy(index, seed)
        unrestricted = list(exhaust(case))
        restricted = []
        for key in unrestricted:
            sites, move = (key[name] for name in ("sites", "separator_row"))
            expected = mechanical_n(sites, move)
            assert obeys_n(sites, move) == expected
            if expected:
                restricted.append(key)
        counts = []
        for wanted, builder in ((unrestricted, original_build), (restricted, build)):
            actual = all_sat_keys(case, builder)
            signatures = sorted(map(signature, actual))
            assert signatures == sorted(map(signature, wanted))
            histogram = bins(case, actual)
            assert histogram == bins(case, wanted)
            counts.append(dict(keys=len(actual), replay_classes=len(histogram),
                               key_set_sha256=digest(signatures)))
        rows.append(dict(seed=seed, n=case["n"], width=case["width"],
                         pattern_lengths=list(map(len, case["prefixes"])),
                         ciphertext_has_double=any(a == b for line in case["ciphertext"]
                                                   for a, b in zip(line, line[1:])),
                         baseline=counts[0], with_n=counts[1]))
    assert any(row["with_n"]["keys"] for row in rows)
    assert any(row["baseline"]["keys"] > row["with_n"]["keys"] and not row["ciphertext_has_double"]
               for row in rows)
    assert any(row["baseline"]["replay_classes"] > 1 for row in rows)
    return rows


if __name__ == "__main__":
    from ft1578_runtime import environment, write
    from nj2009_runtime import OUT, WORK

    environment(WORK)
    write(OUT / "ORACLE.json", dict(status="PASS", cases=run(range(20090100, 20090116))))
