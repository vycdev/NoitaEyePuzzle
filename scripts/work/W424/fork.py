"""Finite two-path projection of the synthetic shifted constraints."""
from collections import Counter
from itertools import permutations, product
import json
from math import factorial
from time import perf_counter

from calibrate import emit_physical, make_plant, utc
from openings import LENGTHS, RESULTS, dump, prefixes_from_edges
from shift_chains import paths
from shifted import by_registration, finish_permutation


def transpose(site, center, other):
    if site == center:
        return other
    return center if site == other else site


def merge(arrows):
    mapping = {}
    inverse = {}
    for a, b in arrows:
        if mapping.setdefault(a, b) != b or inverse.setdefault(b, a) != a:
            return None
    return mapping


def arrows_through_root(top, word):
    return list(zip((top, *word), word))


def count_completions(alphabet, top, left, right):
    left_arrows = arrows_through_root(top, left)
    right_arrows = arrows_through_root(top, right)
    total = viable_pairs = 0
    witness = None
    for a, b in permutations(alphabet, 2):
        base_map = merge([(transpose(x, top, a), y) for x, y in left_arrows]
                         + [(transpose(x, top, b), y) for x, y in right_arrows])
        # Independently use the left action L instead of the common base.
        # R = L T_a T_b, so only the right arrows need translating.
        left_map = merge(left_arrows + [
            (transpose(transpose(x, top, b), top, a), y)
            for x, y in right_arrows])
        assert (base_map is None) == (left_map is None)
        if base_map is None:
            continue
        assert base_map == {transpose(x, top, a): y for x, y in left_map.items()}
        viable_pairs += 1
        total += factorial(len(alphabet) - len(base_map))
        if witness is None:
            witness = (a, b, finish_permutation(len(alphabet), base_map))
    return total, viable_pairs, witness


def tiny_fork_counts():
    report = {}
    for size in (3, 4, 5):
        reset = tuple(range(size))
        observed = Counter()
        observed_reader_pairs = {}
        for base in permutations(reset):
            repeated_words = {a: tuple(emit_physical(base, reset, (a, a))) for a in reset}
            for a, b in permutations(reset, 2):
                outcome = (repeated_words[a], repeated_words[b])
                observed[outcome] += 1
                observed_reader_pairs.setdefault(outcome, set()).add((a, b))
        words = list(product(reset, repeat=2))
        tests = 0
        for left, right in product(words, repeat=2):
            if left[0] == right[0]:
                continue
            count, viable, _ = count_completions(reset, 0, left, right)
            assert count == observed[left, right]
            assert viable == len(observed_reader_pairs.get((left, right), set()))
            tests += 1
        report[size] = {"tested_word_pairs": tests, "physical_base_reader_cases": sum(observed.values())}
    return report


def replay_orbit(base, center, reader, word):
    actual = []
    site = center
    for _ in word:
        site = base[transpose(site, center, reader)]
        actual.append(site)
    assert actual == word


def main():
    utc_start = utc()
    start = perf_counter()
    registration = json.loads((RESULTS / "registration.json").read_text(encoding="utf-8"))
    aligned = [tuple(map(tuple, edge)) for edge in registration["aligned"]]
    shifted = [tuple(map(tuple, edge)) for edge in registration["shifted_right_plus_one"]]
    groups = prefixes_from_edges(aligned, LENGTHS)
    chains = paths(by_registration(groups, shifted))
    root = next(chain for chain in chains if chain[0][1] == 0)
    eligible = [chain for chain in chains if chain[0][1]
                and (groups[chain[0][1] - 1][chain[-1][0]], chain[0][1] - 1) in root]
    other = min(eligible, key=lambda chain: (chain[0][1], chain[-1][0]))
    root_panel, root_end = root[-1]
    other_panel, other_end = other[-1]
    fork = other[0][1]

    _, reset, _, _, ciphertext = make_plant(1, groups)
    alphabet = range(len(reset))
    assert ciphertext[root_panel][:fork] == ciphertext[other_panel][:fork]
    top = ciphertext[root_panel][fork - 1]
    left = ciphertext[root_panel][fork:root_end + 1]
    right = ciphertext[other_panel][fork:other_end + 1]
    assert left[0] != right[0]
    tiny = tiny_fork_counts()
    count, pairs, witness = count_completions(alphabet, top, left, right)
    if witness:
        a, b, base = witness
        replay_orbit(base, top, a, left)
        replay_orbit(base, top, b, right)

    out = {"utc_start": utc_start, "utc_end": utc(), "wall_seconds": perf_counter() - start,
           "synthetic_arm": "repeated-label-sparse", "fork": fork, "panels": [root_panel, other_panel],
           "common_entrance_top": top, "left_after_fork": left, "right_after_fork": right,
           "candidate_reader_pairs": len(reset) * (len(reset) - 1),
           "viable_reader_pairs": pairs, "local_conjugated_base_completions": str(count),
           "witness_reader_a_reader_b_base": witness, "independent_small_checks": tiny}
    dump("fork.json", out)
    print(f"Fork at {fork}: {pairs} reader pairs and {count} local base completions.")


if __name__ == "__main__":
    main()
