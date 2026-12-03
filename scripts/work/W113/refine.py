#!/usr/bin/env python3
"""Verify exact omission rungs, surviving shapes, and reset membership."""

import itertools
import json
import random
import signal
import time
from pathlib import Path

from screen import (OUT, ROOT, cap_expired, check_rung, input_tapes, placements, sha, utc,
                    verify_witness)
from translation import members, rotate, subset_classes


def literal_paths(cipher, key, initial, modulus):
    states = {(initial, 0)}
    previous_cipher = None
    for i, observed in enumerate(cipher):
        next_states = set()
        for last, used in states:
            for candidate in range(modulus):
                raw = (candidate + last + key[i % 4]) % modulus
                emitted = (raw + (raw == previous_cipher)) % modulus
                if emitted == observed:
                    next_states.add((candidate, used | (1 << candidate)))
        previous_cipher = observed
        states = next_states
    return {used for _, used in states}


def literal_minima(tapes, modulus, initial):
    minima = [modulus, modulus]
    inverses_checked = 0
    for key in itertools.product(range(modulus), repeat=4):
        arms = [literal_paths(tape, key, initial, modulus) for tape in tapes]
        for inventories in itertools.product(*arms):
            union = 0
            for mask in inventories:
                union |= mask
            minima[0] = min(minima[0], bin(union).count("1"))
            minima[1] = min(minima[1], bin(union | (1 << initial)).count("1"))
            inverses_checked += 1
    return minima, inverses_checked


def add_reset(occupied, independent, drift, modulus):
    return (occupied[:3] + (occupied[3] | (1 << ((-drift) % modulus)),),
            independent[:3] + (independent[3] | 1,))


def tiny_minima(tapes, modulus):
    largest_holes = [0, 0]
    for drift, _, occupied, independent in placements(tapes, modulus):
        for include_reset, (primary, replay) in enumerate((
                (occupied, independent), add_reset(occupied, independent, drift, modulus))):
            for size in range(modulus - 1, largest_holes[include_reset], -1):
                if check_rung(primary, replay, size, modulus) is not None:
                    largest_holes[include_reset] = size
                    break
    return [modulus - holes for holes in largest_holes]


def control_word(rng, modulus, length, first=None):
    word = [rng.randrange(modulus) if first is None else first]
    for _ in range(1, length):
        draw = rng.randrange(modulus - 1)
        word.append(draw + (draw >= word[-1]))
    return tuple(word)


def literal_controls():
    result = []
    for modulus in (3, 5, 7):
        rng = random.Random(113000 + modulus)
        inverses = 0
        reset_changes = 0
        for case in range(24):
            if case < 12:
                tapes = (control_word(rng, modulus, 5),)
            else:
                first = control_word(rng, modulus, 4)
                tapes = (first, control_word(rng, modulus, 4, first[0]))
            expected, path_count = literal_minima(tapes, modulus, 1)
            assert tiny_minima(tapes, modulus) == expected
            reset_changes += expected[0] != expected[1]
            inverses += path_count
        result.append({"modulus": modulus, "packets": 24, "keys_per_packet": modulus ** 4,
                       "literal_inverse_rank_unions_checked": inverses,
                       "packets_where_reset_costs_one_rank": reset_changes})
    return result


def direct_classes(occupied, size):
    """Collect all surviving classes by literal intersections and all 83 translations."""
    complements = sorted((set(range(83)) - set(members(mask)) for mask in occupied), key=len)
    remaining = {frozenset(complements[0])}
    for complement in complements[1:]:
        translates = [{(rank + shift) % 83 for rank in complement} for shift in range(83)]
        remaining = {left.intersection(right) for left in remaining for right in translates
                     if len(left & right) >= size}
    represented = set()
    for subset in {part for common in remaining
                   for part in itertools.combinations(sorted(common), size)}:
        represented.add(min(tuple(sorted((rank + shift) % 83 for rank in subset))
                            for shift in range(83)))
    return represented


def classify(occupied, size):
    universe = (1 << 83) - 1
    return set.intersection(*(set(subset_classes(universe ^ mask, size, 83)) for mask in occupied))


def analyze(tapes, original):
    triple_flags = bytearray()
    triple_catalog = []
    counts = {4: 0}
    higher_witnesses = {}
    with_reset_count = 0
    with_reset_witness = None
    for drift, path, occupied, independent in placements(tapes, 83):
        triple = check_rung(occupied, independent, 3, 83)
        triple_flags.append(triple is not None)
        if triple is None:
            continue
        classes = classify(occupied, 3)
        assert classes == direct_classes(independent, 3)
        witnesses = [verify_witness(occupied, independent, pattern, 83, drift)
                     for pattern in sorted(classes)]
        for witness in witnesses:
            for pair in itertools.combinations(witness["omissions"], 2):
                pair_mask = sum(1 << rank for rank in pair)
                assert all(not rotate(mask, shift, 83) & pair_mask
                           for mask, shift in zip(occupied, witness["phase_shifts"]))
        triple_catalog.append({"drift": drift, "path": list(path), "witnesses": witnesses})
        for size in range(4, 84):
            counts.setdefault(size, 0)
            larger = check_rung(occupied, independent, size, 83)
            if larger is None:
                break
            counts[size] += 1
            if size not in higher_witnesses:
                witness = verify_witness(occupied, independent, larger, 83, drift)
                higher_witnesses[size] = {"drift": drift, "path": list(path), **witness}
        augmented, replay = add_reset(occupied, independent, drift, 83)
        reset_pattern = check_rung(augmented, replay, 3, 83)
        if reset_pattern is not None:
            with_reset_count += 1
            if with_reset_witness is None:
                with_reset_witness = verify_witness(augmented, replay, reset_pattern, 83, drift)
                with_reset_witness.update({"drift": drift, "path": list(path)})
    assert len(triple_catalog) == original["survivors"]
    assert len(triple_flags) == original["drift_path_count"]
    assert sha(triple_flags) == original["survivor_flags_sha256"]
    constrained_pair_count = None
    if not with_reset_count:
        constrained_pair_count = 0
        for drift, path, occupied, independent in placements(tapes, 83):
            augmented, replay = add_reset(occupied, independent, drift, 83)
            pair = check_rung(augmented, replay, 2, 83)
            if pair is not None:
                constrained_pair_count += 1
                if with_reset_witness is None:
                    with_reset_witness = verify_witness(augmented, replay, pair, 83, drift)
                    with_reset_witness.update({"drift": drift, "path": list(path)})
    classes = {tuple(w["omissions"]) for row in triple_catalog for w in row["witnesses"]}
    return {"paths_with_triple": len(triple_catalog), "distinct_triple_classes": len(classes),
            "path_class_witnesses_checked": sum(len(row["witnesses"]) for row in triple_catalog),
            "paths_by_higher_rung": counts, "higher_rung_witnesses": higher_witnesses,
            "paths_with_triple_and_reset_in_book": with_reset_count,
            "paths_with_pair_and_reset_in_book_if_needed": constrained_pair_count,
            "witness_with_reset_in_book": with_reset_witness, "triple_catalog": triple_catalog}


def extend(arms):
    first_eight = {(row["drift"], tuple(row["path"])): {tuple(w["omissions"]) for w in row["witnesses"]}
                   for row in arms["historical_eight"]["triple_catalog"]}
    projected = {}
    for row in arms["extension_nine"]["triple_catalog"]:
        key = (row["drift"], tuple(row["path"][:8]))
        classes = {tuple(w["omissions"]) for w in row["witnesses"]}
        assert classes <= first_eight[key]
        projected.setdefault(key, set()).update(classes)
    return {"historical_paths_that_extend": len(projected),
            "historical_path_class_pairs_that_extend": sum(map(len, projected.values())),
            "classes_among_those_paths": len(set.union(set(), *projected.values()))}


def main():
    assert __debug__, "Run with assertions enabled."
    prior = {stage: json.loads((OUT / f"{stage}.json").read_text())
             for stage in ("controls_initial", "controls", "triples")}
    sealed = prior["triples"]
    assert sealed["status"] == "complete"
    assert all(arm["survivors"] for arm in sealed["arms"].values())
    for path, digest in sealed["source_sha256"].items():
        assert sha((ROOT / path).read_bytes()) == digest
    consumed = sum(receipt["cpu_seconds"] for receipt in prior.values())
    cpu_budget = min(300, 899 - consumed)
    start_time, started_utc = time.process_time(), utc()
    signal.signal(signal.SIGPROF, cap_expired)
    signal.setitimer(signal.ITIMER_PROF, cpu_budget)
    literal = None
    arms = {}
    try:
        literal = literal_controls()
        tapes, framing = input_tapes()
        assert framing == sealed["framing"]
        for label, count in (("historical_eight", 8), ("extension_nine", 9)):
            arms[label] = analyze(tapes[:count], sealed["arms"][label])
        projection = extend(arms)
        status = "complete"
    except TimeoutError:
        projection = None
        status = "UNKNOWN_cpu_cap"
    finally:
        signal.setitimer(signal.ITIMER_PROF, 0)
    receipt = {"status": status, "started_utc": started_utc, "finished_utc": utc(),
               "cpu_seconds": round(time.process_time() - start_time, 3),
               "cpu_cap_seconds": cpu_budget, "source_sha256": sha(Path(__file__).read_bytes()),
               "triples_receipt_sha256": sha((OUT / "triples.json").read_bytes()),
               "literal_controls": literal, "arms": arms, "e5_projection": projection}
    with (OUT / "refinement.json").open("x", encoding="utf-8") as handle:
        json.dump(receipt, handle, indent=2)
        handle.write("\n")
    print(f"refinement {status} in {receipt['cpu_seconds']} CPU seconds", flush=True)


if __name__ == "__main__":
    main()
