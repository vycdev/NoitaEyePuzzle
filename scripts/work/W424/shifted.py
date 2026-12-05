"""Deduplicate the shifted controls and certify a necessary constant-reader orbit."""
from collections import Counter
from fractions import Fraction
from itertools import permutations, product
import json
from math import factorial
from random import Random
from time import perf_counter

from calibrate import (ARM_NAMES, DRAWS, count_matches, inverse, make_plant, moved_site,
                       read_physical, read_trace, utc)
from openings import LENGTHS, RESULTS, dump, prefixes_from_edges


def by_registration(opening, edges):
    return Counter(((opening[t][a], t), (opening[u][b], u)) for (a, t), (b, u) in edges)


def by_prefix_tuples(ciphertext, edges):
    memberships = {}
    basis = {}
    for panel, row in enumerate(ciphertext):
        for clock in range(len(row)):
            prefix = tuple(row[:clock + 1])
            basis[panel, clock] = memberships.setdefault(prefix, (panel, clock))
    return Counter((basis[left], basis[right]) for left, right in edges)


def longest_root_chain(groups, lengths, links):
    chains = []
    for panel, length in enumerate(lengths):
        nodes = [(groups[t][panel], t) for t in range(length)]
        chain = [nodes[0]]
        for a, b in zip(nodes, nodes[1:]):
            if (a, b) not in links:
                break
            chain.append(b)
        chains.append((panel, chain))
    return max(chains, key=lambda row: (len(row[1]), -row[0]))


def partial_orbit(reset, glyphs):
    """For constant r, P = B T_r has these mandatory arrows."""
    coordinates = [0, *(reset.index(glyph) for glyph in glyphs)]
    arrows = {}
    predecessors = {}
    for i, (left, right) in enumerate(zip(coordinates, coordinates[1:])):
        if left in arrows and arrows[left] != right:
            return arrows, {"clock": i, "axis": "source", "site": left,
                            "first": arrows[left], "second": right}
        if right in predecessors and predecessors[right] != left:
            return arrows, {"clock": i, "axis": "destination", "site": right,
                            "first": predecessors[right], "second": left}
        arrows[left] = right
        predecessors[right] = left
    return arrows, None


def via_first_return(coordinates):
    """Independently count forced arrows by the cycle period through reset site zero."""
    visited = {0}
    for clock, site in enumerate(coordinates[1:], 1):
        if site == 0:
            return clock if all(value == coordinates[i % clock]
                                for i, value in enumerate(coordinates)) else None
        if site in visited:
            return None
        visited.add(site)
    return len(coordinates) - 1


def completion_count(size, forced, allowed):
    return 0 if forced is None else allowed * factorial(size - forced)


def finish_permutation(size, arrows):
    missing_sources = set(range(size)) - set(arrows)
    missing_destinations = set(range(size)) - set(arrows.values())
    return dict(arrows) | dict(zip(sorted(missing_sources), sorted(missing_destinations)))


def exhaustive_orbit():
    counts = {}
    for size in (3, 4, 5):
        reset = tuple(range(size))
        candidates = [(base, inverse(base)) for base in permutations(reset)]
        seen_words = 0
        total_reads = 0
        exact_nonzero = 0
        for width in range(1, 6):
            for word in product(reset, repeat=width):
                arrows, failure = partial_orbit(reset, word)
                forced = None if failure else len(arrows)
                assert via_first_return((0,) + word) == forced
                expected_all = completion_count(size, forced, size)
                expected_odd = completion_count(size, forced, size // 2)
                actual_all = actual_odd = 0
                for candidate, inverse_base in candidates:
                    slots = read_physical(candidate, inverse_base, reset, word)
                    if len(set(slots)) == 1:
                        actual_all += 1
                        actual_odd += slots[0] % 2
                assert (actual_all, actual_odd) == (expected_all, expected_odd)
                seen_words += 1
                total_reads += len(candidates)
                exact_nonzero += bool(expected_all)
        counts[size] = {"words": seen_words, "base_word_pairs": total_reads,
                        "words_allowing_a_constant_slot": exact_nonzero}
    return counts


def classify_arm(arm, groups, shifted, unique, chain, old_scores):
    planted, reset, bank, _, ciphertext = make_plant(arm, groups)
    assert (planted, reset, bank) == (old_scores["fixed_base"], old_scores["fixed_reset"],
                                     old_scores["fixed_bank"])
    width = max(t for edge in shifted for _, t in edge) + 1
    prefixes = [panel[:width] for panel in ciphertext]
    assert by_prefix_tuples(prefixes, shifted) == unique
    panel, nodes = chain
    glyphs = prefixes[panel][:len(nodes)]
    arrows, failure = partial_orbit(reset, glyphs)
    unname = inverse(reset)
    relative = [0, *(unname[glyph] for glyph in glyphs)]
    forced = None if failure else len(arrows)
    assert via_first_return(relative) == forced
    if failure:
        i = failure["clock"]
        first, second = relative[i:i + 2]
        earlier = list(zip(relative[:i], relative[1:i + 1]))
        if failure["axis"] == "source":
            assert (first, failure["first"]) in earlier and failure["second"] == second
        else:
            assert (failure["first"], second) in earlier and failure["second"] == first
    else:
        action = finish_permutation(len(reset), arrows)
        for slot in (0, bank[0]):
            candidate = [action[moved_site(site, slot)] for site in range(len(reset))]
            assert read_trace(inverse(candidate), unname, glyphs) == [slot] * len(glyphs)

    rng = Random(old_scores["candidate_seed"])
    unique_hist = Counter()
    for draw in range(DRAWS):
        candidate = rng.sample(range(len(reset)), len(reset))
        back = inverse(candidate)
        slots = [read_trace(back, unname, prefix) for prefix in prefixes]
        weighted = single = 0
        for ((a, t), (b, u)), multiplicity in unique.items():
            equality = slots[a][t] == slots[b][u]
            single += equality
            weighted += multiplicity * equality
        assert weighted == count_matches(slots, shifted) == old_scores["candidate_records"][draw][1]
        assert (single == len(unique)) == (weighted == len(shifted))
        unique_hist[single] += 1
    allowed_numerator = completion_count(len(reset), forced, len(reset))
    bank_numerator = completion_count(len(reset), forced, len(bank))
    base_count = factorial(len(reset))
    return {"arm": ARM_NAMES[arm], "deduplicated_score_histogram": dict(sorted(unique_hist.items())),
            "known_reset_relative_path": relative, "conflict": failure, "forced_arrows": forced,
            "mandatory_path_exact_fraction": str(Fraction(allowed_numerator, base_count)),
            "mandatory_path_exact_probability": float(Fraction(allowed_numerator, base_count)),
            "path_and_common_slot_in_bank_fraction": str(Fraction(bank_numerator, base_count))}


def main():
    utc_start = utc()
    start = perf_counter()
    registration = json.loads((RESULTS / "registration.json").read_text(encoding="utf-8"))
    main_receipt = json.loads((RESULTS / "calibration.json").read_text(encoding="utf-8"))
    aligned = [tuple(map(tuple, edge)) for edge in registration["aligned"]]
    shifted = [tuple(map(tuple, edge)) for edge in registration["shifted_right_plus_one"]]
    groups = prefixes_from_edges(aligned, LENGTHS)
    unique = by_registration(groups, shifted)
    chain = longest_root_chain(groups, LENGTHS, unique)
    assert len(chain[1]) >= 2
    exact = exhaustive_orbit()
    arms = [classify_arm(i, groups, shifted, unique, chain, main_receipt["arms"][i])
            for i in range(len(ARM_NAMES))]
    receipt = {"utc_start": utc_start, "utc_end": utc(), "wall_seconds": perf_counter() - start,
               "raw_size": len(shifted), "unique_size": len(unique),
               "multiplicity_histogram": dict(sorted(Counter(unique.values()).items())),
               "chain_containing_clock_zero": {"representative_panel": chain[0], "nodes": chain[1]},
               "small_exhaustive": exact, "arms": arms,
               "candidate_draws_replayed": DRAWS * len(ARM_NAMES)}
    dump("shifted.json", receipt)
    print(f"{len(shifted)} comparisons reduce to {len(unique)} unique edges.")
    print(f"Longest root-starting chain has {len(chain[1])} cells.")
    for arm in arms:
        print(arm["arm"], arm["mandatory_path_exact_probability"], arm["conflict"])
    print(f"Finished in {receipt['wall_seconds']:.2f} seconds.")


if __name__ == "__main__":
    main()
