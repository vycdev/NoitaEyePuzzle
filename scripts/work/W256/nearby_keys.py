#!/usr/bin/env python3
"""Exhaust small deck changes compatible with unresolved late opening aliases."""

import argparse
import itertools
import math
import signal
import subprocess
import sys
import time
from collections import Counter
from pathlib import Path

from longer_horizons import WORK as LONGER
from prose import ALPHABET, WIDTH, model, stream
from study_prose import READERS, RESULT, SIZE, bounded, engine, menu, protocol_pin
from witness import by_positions, reencrypt_all

import oracle
from run import file_pin, load, save
from study import CpuCap


MAX_MOVED = 5
CAP = 120.0


def specification(initial, bindings):
    location = {glyph: slot for slot, glyph in enumerate(initial)}
    fixed = {slot: location[glyph] for slot, glyph, _ in bindings}
    must = {index for slot, origin in fixed.items() if slot != origin for index in (slot, origin)}
    frozen = {slot for slot, origin in fixed.items() if slot == origin}
    assert not must & frozen
    free = sorted(set(range(len(initial))) - must - frozen)
    forced = {slot: fixed[slot] for slot in must if slot in fixed}
    return must, free, forced


def count_at_distance(must, free, forced, distance):
    extra = distance - len(must)
    if not 0 <= extra <= len(free):
        return 0
    open_slots = must - forced.keys()
    free_targets = must - set(forced.values())
    openings = len(open_slots) + extra
    identity = len(open_slots & free_targets) + extra
    ways = sum((-1)**n * math.comb(identity, n) * math.factorial(openings - n)
               for n in range(identity + 1))
    return math.comb(len(free), extra) * ways


def decks_at_distance(initial, constraints, distance):
    must, free, forced = constraints
    added = distance - len(must)
    if not 0 <= added <= len(free):
        return
    used = set(forced.values())
    for extra in itertools.combinations(free, added):
        moved = must | set(extra)
        places = sorted(moved - forced.keys())
        remaining = sorted(moved - used)
        for assigned in itertools.permutations(remaining):
            if any(slot == origin for slot, origin in zip(places, assigned)):
                continue
            deck = initial.copy()
            for slot, origin in itertools.chain(forced.items(), zip(places, assigned)):
                deck[slot] = initial[origin]
            yield deck


def tiny():
    counts = Counter()
    for seed in range(256950, 256974):
        rng = stream(seed, "nearby-tiny")
        size = 5
        initial, arbitrary = list(range(size)), list(range(size))
        rng.shuffle(initial)
        rng.shuffle(arbitrary)
        support = rng.sample(range(size), rng.randrange(size + 1))
        bindings = [(k, arbitrary[k], i) for i, k in enumerate(support)]
        info = specification(initial, bindings)
        all_decks = list(itertools.permutations(range(size)))
        for d in range(size + 1):
            selected = {
                deck for deck in all_decks
                if all(deck[k] == glyph for k, glyph, _ in bindings)
                and sum(a != b for a, b in zip(initial, deck)) == d
            }
            generated = [tuple(x) for x in decks_at_distance(initial, info, d)]
            assert set(generated) == selected and len(generated) == count_at_distance(*info, d)
            counts["toy_generated"] += len(generated)
            counts["toy_complete_deck_trials"] += len(all_decks)
        counts["cases"] += 1
    return counts


def verify_deck(deck, training, ciphertext, schedule, truth):
    plain, failure = by_positions(ciphertext, deck, schedule)
    again = []
    for row in ciphertext:
        decoded = oracle.decode_toy((), row, schedule, deck, READERS)
        again.append(decoded)
        if len(decoded) != len(row):
            break
    assert plain == again
    assert (failure is None) == (tuple(map(len, plain)) == model.LENGTHS)
    if failure is not None:
        panel, cell, _, _ = failure
        assert cell >= WIDTH
        assert all(tuple(row[:WIDTH]) == expected for row, expected in zip(plain[:panel + 1], training))
        return None
    assert all(tuple(row[:WIDTH]) == expected for row, expected in zip(plain, training))
    text = ["".join(ALPHABET[p] for p in row) for row in plain]
    reencrypt_all(text, deck, schedule, ciphertext)
    return sum(a != b for row, actual in zip(plain, truth) for a, b in zip(row, actual))


def targets(path):
    cipher_path = path / "cipher.json.gz"
    sealed = load(path / "longer.sealed.json.gz")
    assert sealed["cipher"] == file_pin(cipher_path)
    cipher, evaluation = load(cipher_path), load(path / "evaluation.json.gz")
    setting = tuple(evaluation["schedule"])
    index = str(menu().index(setting))
    eligible = [
        candidate
        for candidate, outcomes in zip(cipher["targets"], sealed["resolutions"])
        if index in outcomes and outcomes[index]["full"]["state"] == "unknown"
    ]
    return cipher["wire"], evaluation, eligible


def packet(path, seed):
    wire, planted, eligible = targets(path)
    truth = engine.encode(planted["bodies"], ALPHABET)
    schedule = tuple(planted["schedule"])
    initial = planted["deck"]
    prefix = [row[:WIDTH] for row in wire]
    os_path = path / "nearby"
    os_path.mkdir(exist_ok=True)
    work = []
    for i, case in enumerate(eligible):
        training = engine.encode(case["rows"], ALPHABET)
        bindings = engine.checked_bindings(training, prefix, schedule, SIZE, READERS)
        order = specification(initial, bindings)
        assert len(order[0]) >= 2
        expected = [count_at_distance(*order, d) for d in range(MAX_MOVED + 1)]
        record = {"candidate": i, "tails": case["tails"], "expected": expected,
                  "first_moved_slots": sorted(order[0])}
        save(os_path / f"target-{i}.json", record)
        work.append((training, order, expected))
    for i, (training, order, expected) in enumerate(work):
        for d, total in enumerate(expected):
            if not total:
                continue
            count = 0
            proofs = []
            for deck in decks_at_distance(initial, order, d):
                assert sum(a != b for a, b in zip(deck, initial)) == d
                changed = verify_deck(deck, training, wire, schedule, truth)
                count += 1
                if count % 256 == 0:
                    checkpoint = os_path / f"progress-{i}-{d}.json"
                    checkpoint.write_text(str(count), encoding="utf-8")
                if changed is not None:
                    proof = {"deck": deck, "different_text_characters": changed, "distance": d}
                    proofs.append(proof)
                    save(os_path / f"witness-{i}-{d}-{count}.json", proof)
            assert count == total
            save(os_path / f"complete-{i}-{d}.json", {"attempted": count, "witnesses": len(proofs)})
    save(path / "nearby.done.json", {"candidate_count": len(work)})


def checkpoint_summary(path, seed):
    _, _, eligible = targets(path)
    os_path = path / "nearby"
    counts = Counter()
    examples = []
    for file in sorted(os_path.glob("witness-*.json")):
        proof = load(file)
        counts["full_keys"] += 1
        counts[f"full_keys_at_{proof['distance']}"] += 1
        counts["at_least_98pct"] += 100 * (sum(model.LENGTHS) - proof["different_text_characters"]) >= (
            98 * sum(model.LENGTHS)
        )
        if len(examples) < 3:
            examples.append(proof)
    all_expected = 0
    undeclared = 0
    for i in range(len(eligible)):
        name = os_path / f"target-{i}.json"
        if not name.exists():
            undeclared += 1
            continue
        target = load(name)
        all_expected += sum(target["expected"])
        for d in range(MAX_MOVED + 1):
            complete = os_path / f"complete-{i}-{d}.json"
            if complete.exists():
                stats = load(complete)
                counts["distance_classes_complete"] += 1
                counts["keys_checked_in_complete_classes"] += stats["attempted"]
            else:
                checkpoint = os_path / f"progress-{i}-{d}.json"
                if checkpoint.exists():
                    counts["keys_checked_in_partial_classes"] += int(checkpoint.read_text(encoding="utf-8"))
    return {
        "seed": seed, "targets": len(eligible), "unstarted_targets": undeclared, "counts": counts,
        "max_remaining_declared": all_expected - counts["keys_checked_in_complete_classes"]
        - counts["keys_checked_in_partial_classes"],
        "examples": examples,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int)
    args = parser.parse_args()
    if args.seed is not None:
        path = LONGER / str(args.seed)
        try:
            bounded(path, "nearby", CAP, lambda: packet(path, args.seed))
        except CpuCap:
            sys.exit(124)
        return
    began = time.process_time()
    checks = tiny()
    report = load(RESULT / "longer_horizons.json")
    rows = []
    for result in report["rows"]:
        seed = result["seed"]
        if "unknown" in result:
            rows.append({"seed": seed, "unknown": "longer queries incomplete"})
            continue
        path = LONGER / str(seed)
        _, _, eligible = targets(path)
        if not eligible:
            continue
        child = subprocess.run([sys.executable, "-B", __file__, "--seed", str(seed)])
        capped = child.returncode in (124, -signal.SIGXCPU)
        if not capped:
            child.check_returncode()
        row = checkpoint_summary(path, seed)
        row["cap"] = capped
        if not capped:
            row["time"] = load(path / "nearby.time.json")
        rows.append(row)
        print(seed, row["counts"], "CPU cap" if capped else "complete", flush=True)
    save(RESULT / "nearby_keys.json", {
        "rows": rows, "tiny": checks, "total_controller_cpu_seconds": time.process_time() - began,
        "script": file_pin(Path(__file__)),
        "protocol": protocol_pin(
            "### Follow-up 14 — Exhaust nearby full keys for the unresolved late aliases\n", "\n## Results\n"
        ),
    })


if __name__ == "__main__":
    main()
