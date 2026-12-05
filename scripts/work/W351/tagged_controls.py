"""Finite-chart repeat oracles and independently named deck controls."""

from collections import Counter
from itertools import product
from random import Random

from commute_controls import canonical, trace
from split_start import decide, overlap
from tagged_decks import decide_tagged, verify_physical


def repeat_rows(words, shifts, prime):
    observations = []
    for word in words:
        site = 0
        row = []
        for action in word:
            site = (site + shifts[action]) % prime
            row.append(site)
        observations.append(canonical(row))
    return tuple(observations)


def exhaustive(prime):
    words = tuple(word for width in range(1, 4) for word in product(range(2), repeat=width))
    stats = Counter()
    for pair in product(words, repeat=2):
        exact = {repeat_rows(pair, shifts, prime) for shifts in product(range(prime), repeat=2)}
        patterns = [sorted({canonical(trial) for trial in product(range(prime), repeat=len(word))})
                    for word in pair]
        for rows in product(*patterns):
            arm = decide_tagged(pair, rows, pair, rows, prime, tuple(range(prime)), 35180,
                                float("inf"), run_integer=False)
            possible = rows in exact
            assert (arm["status"] == "FEASIBLE") == possible
            if not possible and arm["status"] == "UNKNOWN":
                assert arm["completion"]["dfs_exhausted"]
            stats["queries"] += 1
            stats["feasible"] += possible
            stats["algebraic_collision"] += arm["status"] == "FULL_ORBIT_COLLISION"
            stats["injectivity_only"] += arm["status"] == "UNKNOWN"
    return {**stats, "word_menus": len(words) ** 2, "literal_cyclic_shift_pairs": len(words) ** 2 * prime ** 2}


def focused():
    # The second full traversal is a transposition of two names, not a rotation.
    words = ((0,) * 5,) * 2
    rows = ((1, 2, 3, 4, 0), (2, 1, 3, 4, 0))
    arbitrary = decide_tagged(words, rows, words, rows, 5, tuple(range(5)), 35181, float("inf"))
    same_chart = decide(words, rows, words, rows, 5, float("inf"), overlap(rows))
    assert arbitrary["status"] == "FEASIBLE" and same_chart["status"] == "COLLISION"

    # Equal moves have observed periods two and three on separate named panels.
    words = ((0,) * 3, (0,) * 4)
    rows = ((1, 0, 1), (2, 3, 4, 2))
    mixed = decide_tagged(words, rows, words, rows, 5, tuple(range(5)), 35181, float("inf"))
    assert mixed["status"] == "INTEGER_COLLISION"
    assert mixed["field"]["forced_pairs"] == mixed["integers"]["forced_pairs"] == 4

    # These traces actually come from 3-site noncommuting position permutations.
    word = (0, 1, 1, 2, 1)
    maps = ((0, 1, 2), (1, 0, 2), (0, 2, 1))
    row = trace(word, maps, tuple(range(3)))
    assert row == (0, 1, 0, 0, 2)
    unrestricted = decide_tagged((word,), (row,), (word,), (row,), 3, tuple(range(3)), 35181, float("inf"))
    assert unrestricted["status"] == "INTEGER_COLLISION"

    # A true regular orbit of order six, with one invariant site on a seven-site deck.
    words = ((0, 0, 0, 1, 1, 1, 1, 1), (1,) * 6)
    deck_a = tuple(range(7))
    deck_b = (6, 3, 2, 1, 4, 5, 0)
    maps = tuple(tuple((s + shift) % 6 if s < 6 else s for s in range(7)) for shift in (3, 1))
    rows = trace(words[0], maps, deck_a), trace(words[1], maps, deck_b)
    composite = {"orbit_size": 6, "reset_decks": (deck_a, deck_b), "action_scalars": [(0, 3), (1, 1)]}
    physical = verify_physical(composite, words, rows, tuple(range(7)))
    impossible_full = decide_tagged(words, rows, words, rows, 7, tuple(range(7)), 35181, float("inf"))
    assert impossible_full["status"] == "FULL_ORBIT_COLLISION" and not impossible_full["integers"]["forced_pairs"]

    return {"nonrotation_reset": {"tagged": arbitrary["status"], "shared_chart": same_chart["status"],
                                   "replay": arbitrary["replay"]},
            "mixed_periods": mixed["integers"]["forced_pairs"],
            "unrestricted_noncommuting": unrestricted["integers"]["forced_pairs"],
            "composite_orbit": {"physical": physical, "full_orbit_status": impossible_full["status"],
                                "field_pairs": impossible_full["field"]["forced_pairs"],
                                "integer_pairs": impossible_full["integers"]["forced_pairs"]}}


def full_size():
    rng = Random(35181)
    alphabet = tuple(range(83))
    for _ in range(2):
        shifts = tuple(rng.sample(range(1, 83), 5))
        permutations = tuple(tuple((site + shift) % 83 for site in alphabet) for shift in shifts)
        decks = tuple(tuple(rng.sample(alphabet, len(alphabet))) for _ in range(9))
        words = tuple(tuple(rng.randrange(5) for _ in range(114)) for _ in range(9))
        rows = tuple(trace(word, permutations, deck) for word, deck in zip(words, decks))
        assert set().union(*rows) == set(alphabet)
        supplied = {"orbit_size": 83, "reset_decks": decks, "action_scalars": list(enumerate(shifts))}
        provided = verify_physical(supplied, words, rows, alphabet)
        result = decide_tagged(words, rows, words, rows, 83, alphabet, 35181, float("inf"))
        assert result["status"] == "FEASIBLE"
        yield {"status": result["status"], "supplied_replay": provided,
               "inferred_replay": result["replay"], "search": result["completion"]}


def controls():
    return {"focused": focused(), "finite": {p: exhaustive(p) for p in (3, 5)},
            "full_size": list(full_size())}
