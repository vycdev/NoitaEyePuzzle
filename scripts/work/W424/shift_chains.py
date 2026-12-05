"""Audit each shifted chain and the exact first-shift probability."""
from fractions import Fraction
from itertools import permutations, product
import json
from random import Random
from time import perf_counter

from calibrate import ARM_NAMES, DRAWS, inverse, make_plant, read_physical, read_trace, utc
from openings import LENGTHS, RESULTS, dump, prefixes_from_edges
from shifted import by_registration, partial_orbit, via_first_return


def paths(edges):
    successor = {}
    predecessor = {}
    for a, b in edges:
        assert b[1] == a[1] + 1
        assert successor.setdefault(a, b) == b
        assert predecessor.setdefault(b, a) == a
    result = []
    for root in sorted(set(successor) - set(predecessor)):
        chain = [root]
        while chain[-1] in successor:
            chain.append(successor[chain[-1]])
        result.append(chain)
    assert sum(len(chain) - 1 for chain in result) == len(edges)
    return result


def two_output_probability(reset_top, x, y, size):
    if x == reset_top:
        return Fraction(int(y == reset_top))
    if x == y:
        return Fraction(0)
    return Fraction(1, size - 1)


def tiny_two_outputs():
    counts = {}
    for size in (3, 4, 5):
        reset = tuple(range(size))
        candidates = [(base, inverse(base)) for base in permutations(reset)]
        comparisons = 0
        for x, y in product(reset, repeat=2):
            successes = 0
            for base, back in candidates:
                left, right = read_physical(base, back, reset, (x, y))
                successes += left == right
                comparisons += 1
            assert Fraction(successes, len(candidates)) == two_output_probability(0, x, y, size)
        counts[size] = comparisons
    return counts


def classify_arm(arm, groups, paths_found, geometry, root_receipt):
    _, reset, _, _, ciphertext = make_plant(arm, groups)
    alphabet = range(len(reset))
    chain_rows = []
    for path in paths_found:
        panel, last = path[-1]
        first = path[0][1]
        assert path == [(groups[t][panel], t) for t in range(first, last + 1)]
        entry_glyph = ciphertext[panel][first - 1] if first else reset[0]
        glyphs = ciphertext[panel][first:last + 1]
        _, conflict = partial_orbit([entry_glyph, *(x for x in alphabet if x != entry_glyph)],
                                    glyphs)
        orbit = [entry_glyph, *glyphs]
        renamed = [0 if x == entry_glyph else x + 1 for x in orbit]
        period = via_first_return(renamed)
        assert (period is None) == (conflict is not None)
        chain_rows.append({"panel": panel, "first": first, "last": last,
                           "period_or_distinct_arrows": period, "conflict": conflict,
                           "orbit_glyphs": orbit})

    (a, t), (b, u) = min(geometry)
    assert (t, u) == (0, 1)
    assert ciphertext[a][:2] == ciphertext[b][:2]
    two = ciphertext[a][:2]
    exact_p = two_output_probability(reset[0], *two, len(reset))
    rng = Random(424101 + arm)
    unname = inverse(reset)
    n_pass = 0
    for _ in range(DRAWS):
        base = rng.sample(alphabet, len(reset))
        back = inverse(base)
        physical = read_physical(base, back, reset, two)
        replay = read_trace(back, unname, two)
        assert replay == physical
        n_pass += replay[0] == replay[1]
    zero_certified = any(row["conflict"] for row in chain_rows)
    bound = 0.0 if zero_certified else root_receipt["mandatory_path_exact_probability"]
    return {"arm": ARM_NAMES[arm], "chains": chain_rows,
            "all_shifted_zero_certified": zero_certified, "all_shifted_upper_bound": bound,
            "first_shift_probability_exact": str(exact_p),
            "first_shift_passing_draws": n_pass, "first_shift_draws": DRAWS}


def main():
    utc_start = utc()
    start = perf_counter()
    registration = json.loads((RESULTS / "registration.json").read_text(encoding="utf-8"))
    root_receipt = json.loads((RESULTS / "shifted.json").read_text(encoding="utf-8"))
    aligned = [tuple(map(tuple, edge)) for edge in registration["aligned"]]
    shifted = [tuple(map(tuple, edge)) for edge in registration["shifted_right_plus_one"]]
    groups = prefixes_from_edges(aligned, LENGTHS)
    paths_found = paths(by_registration(groups, shifted))
    tiny = tiny_two_outputs()
    arms = [classify_arm(i, groups, paths_found, shifted, root_receipt["arms"][i])
            for i in range(len(ARM_NAMES))]
    receipt = {"utc_start": utc_start, "utc_end": utc(), "wall_seconds": perf_counter() - start,
               "first_shift": min(shifted), "path_lengths": [len(chain) for chain in paths_found],
               "tiny_base_word_pairs": tiny, "arms": arms}
    dump("shift_chains.json", receipt)
    print("Path lengths:", receipt["path_lengths"])
    for arm in arms:
        print(arm["arm"], arm["all_shifted_upper_bound"], arm["first_shift_probability_exact"],
              arm["first_shift_passing_draws"])


if __name__ == "__main__":
    main()
