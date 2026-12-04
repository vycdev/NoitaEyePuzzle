"""Stationary occupancy and effect-size calibration for the two replication rules."""

import argparse
import bisect
import itertools
import json
import math
import time
from collections import Counter

import screen


CELLS = tuple(itertools.product((1 / 82, .05, .125, .35), (.65, 1.0)))
CASES = 256
CAP = 2400
LATENT = (83, 84)


def cumulative_stationary(ordinary, arms, banks, q, eta):
    """Solve balance for the two hidden states, then for every ordinary state."""
    transit = (1 - q) / (len(ordinary) - 1)
    ordinary_mass = 1 / (1 + q)
    size = Counter(arms[label] for label in ordinary)
    weights = [
        {label: (1 - eta) / len(ordinary) + eta * (label in bank) / len(bank)
         for label in ordinary}
        for bank in banks
    ]
    upstream = [
        [math.fsum(weight[label] for label in ordinary if arms[label] == role)
         for weight in weights]
        for role in range(2)
    ]
    a = 1 + transit - q * upstream[0][0]
    b = -q * upstream[0][1]
    c = -q * upstream[1][0]
    d = 1 + transit - q * upstream[1][1]
    r0, r1 = (q * transit * ordinary_mass * size[role] for role in range(2))
    determinant = a * d - b * c
    special_mass = ((d * r0 - b * r1) / determinant, (a * r1 - c * r0) / determinant)
    ordinary_masses = [
        (transit * ordinary_mass + sum(mass * weight[label] for mass, weight in zip(special_mass, weights)))
        / (1 + transit)
        for label in ordinary
    ]
    assert abs(math.fsum(ordinary_masses) - ordinary_mass) < 1e-13
    for role, mass in enumerate(special_mass):
        incoming = q * math.fsum(value for label, value in zip(ordinary, ordinary_masses) if arms[label] == role)
        assert abs(mass - incoming) < 1e-13
    initial = list(itertools.accumulate(ordinary_masses + list(special_mass)))
    assert abs(initial[-1] - 1) < 1e-13
    initial[-1] = 1.0
    return initial


def sample_word(ordinary, arms, banks, q, eta, cumulative, tape):
    states = ordinary + list(LATENT)
    previous = states[bisect.bisect_right(cumulative, tape[0])]
    word = [previous]
    for u in tape[1:]:
        if previous in LATENT:
            if u < eta:
                options = banks[previous - LATENT[0]]
                previous = options[int(u / eta * len(options))]
            else:
                previous = ordinary[int((u - eta) / (1 - eta) * len(ordinary))]
        elif u < q:
            previous = LATENT[arms[previous]]
        else:
            gap = bisect.bisect_left(ordinary, previous)
            index = int((u - q) / (1 - q) * (len(ordinary) - 1))
            previous = ordinary[index + int(index >= gap)]
        word.append(previous)
    return word


def pair(cell, case):
    q, eta = CELLS[cell]
    source = screen.rng(50 + cell, case)
    glyph = source.choice(screen.LABELS)
    dim = source.randrange(3)
    digits = source.sample(range(4), 2)
    ordinary = [x for x in screen.LABELS if x != glyph]
    true_arms = {label: screen.ARMS[label][dim] for label in ordinary}
    banks = [[label for label in ordinary if label // 25 == digit] for digit in digits]
    base = cumulative_stationary(ordinary, true_arms, banks, q, eta)
    stable_packet = []
    switched_packet = []
    audit = []
    for body, length in enumerate(screen.LENGTHS):
        tape = [source.random() for _ in range(length)]
        stable = sample_word(ordinary, true_arms, banks, q, eta, base, tape)
        permuted = None
        if body < 6:
            other = stable
        else:
            assignment = list(true_arms.values())
            source.shuffle(assignment)
            permuted = dict(zip(ordinary, assignment))
            initial = cumulative_stationary(ordinary, permuted, banks, q, eta)
            other = sample_word(ordinary, permuted, banks, q, eta, initial, tape)
        stable_packet.append([glyph if x in LATENT else x for x in stable])
        switched_packet.append([glyph if x in LATENT else x for x in other])
        if case % 64 == 0:
            audit.append({"tape": tape, "switched_arms": permuted, "stable": stable, "switched": other})
    for packet in (stable_packet, switched_packet):
        screen.assert_words(packet)
    if audit:
        screen.save_compact(screen.BULK / f"power_law_{cell}_{case}.json",
                            {"target": [glyph, dim], "digits": digits, "bodies": audit})
    return (stable_packet, switched_packet), (glyph, dim)


def coverage(rows):
    panels = [set(), set(), set()]
    for _, body, arm in rows:
        if body >= 6:
            panels[body - 6].add(arm)
    return sum(len(arms) == 2 for arms in panels), len(set.union(*panels))


def evaluate(words, target, cell, case, arm):
    _, menu, values = screen.build_plan(words)
    result = screen.measure(menu, values, detail=True)
    choice = result["choice"]
    chosen_truth = choice == list(target)
    train_sites = sum(words[b][i] == target[0] for b, i in screen.SITES if b < 6)
    held_sites = sum(words[b][i] == target[0] for b, i in screen.SITES if b >= 6)
    target_rows = next((rows for g, d, rows in menu if (g, d) == target), None)
    tight_possible = target_rows is not None and coverage(target_rows)[0] >= 2
    relaxed_possible = target_rows is not None and coverage(target_rows)[1] == 2 and sum(
        any(words[b][i] == target[0] for i in screen.CENTERS[b]) for b in range(6, 9)
    ) >= 2
    tight = result["replication"]
    held = result.get("by_body", [])[6:]
    pooled = bool(held) and all(sum(sum(counts[r]) for counts in held) for r in range(2))
    relaxed = pooled and sum(gain > screen.TOL for gain in result.get("held_gains", [])) >= 2
    assert not tight or relaxed
    journal = {
        "target_train": train_sites, "target_held": held_sites,
        "target_eligible": target_rows is not None, "truth_chosen": chosen_truth,
        "tight_possible_for_target": tight_possible, "relaxed_possible_for_target": relaxed_possible,
        "tight_rep": tight, "relaxed_rep": relaxed,
    }
    hits = None
    audit = case % 64 == 0
    references = []
    assignments = bytearray()
    if relaxed:
        groups = list({glyph: [index for index, _, _ in rows] for glyph, _, rows in menu}.values())
        assert len({index for group in groups for index in group}) == sum(map(len, groups))
        source = screen.rng(60 + cell, case + arm * 10_000)
        hits = 0
        for _ in range(screen.DRAWS):
            assigned = screen.shuffled_successors(groups, values, source)
            ref = screen.measure(menu, assigned)
            hits += ref["total"] >= result["total"] - screen.TOL
            if audit:
                references.append([ref["choice"], ref["total"], ref["replication"]])
                assignments.extend(assigned)
    if audit:
        stem = f"power_audit_{cell}_{case}_{arm}"
        screen.save_compact(screen.BULK / f"{stem}.json", {"observed": result, "references": references})
        (screen.BULK / f"{stem}.bin").write_bytes(assignments)
    journal["hits"] = hits
    return journal


def interval(successes, n):
    if n == 0:
        return [None, None]
    z = 1.959963984540054
    p = successes / n
    multiplier = 1 + z * z / n
    mid = (p + z * z / (2 * n)) / multiplier
    delta = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / multiplier
    return [max(0, mid - delta), min(1, mid + delta)]


def summarize(trials):
    cells = {}
    for cell in sorted(set(row["cell"] for row in trials)):
        cohort = [row for row in trials if row["cell"] == cell]
        n = len(cohort)
        result = {"q": CELLS[cell][0], "eta": CELLS[cell][1], "completed": n}
        for label in ("stable", "switched"):
            group = [row[label] for row in cohort]
            row = {
                name: sum(sub[name] for sub in group)
                for name in ("target_train", "target_held", "target_eligible", "truth_chosen",
                             "tight_possible_for_target", "relaxed_possible_for_target", "tight_rep", "relaxed_rep")
            }
            row["scored_tails"] = sum(sub["hits"] is not None for sub in group)
            for rule in ("tight", "relaxed"):
                passed = sum(sub[rule + "_rep"] and sub["hits"] <= 19 for sub in group)
                row[rule] = {"passed": passed, "wilson95": interval(passed, n)}
            result[label] = row
        for rule in ("tight", "relaxed"):
            result[rule + "_adequate"] = (
                n == CASES and result["stable"][rule]["wilson95"][0] >= .75
                and result["switched"][rule]["wilson95"][1] <= .125
            )
        cells[cell] = result
    return cells


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("shard", type=int, choices=(0, 1))
    args = parser.parse_args()
    started = time.monotonic()
    trials = []
    cells = range(args.shard, len(CELLS), 2)
    with (screen.BULK / f"power_shard_{args.shard}.jsonl").open("w") as stream:
        for case in range(CASES):
            for cell in cells:
                if time.monotonic() - started > CAP:
                    break
                packets, target = pair(cell, case)
                stable, switched = [evaluate(word, target, cell, case, arm) for arm, word in enumerate(packets)]
                record = {"cell": cell, "case": case, "target": target, "stable": stable, "switched": switched}
                trials.append(record)
                stream.write(json.dumps(record, separators=(",", ":")) + "\n")
                stream.flush()
            else:
                if (case + 1) % 32 == 0:
                    print(f"Shard {args.shard}: {case + 1} pairs per cell", flush=True)
                continue
            break
    screen.write_json(screen.RESULTS / f"power_shard_{args.shard}.json", {
        "seconds": time.monotonic() - started, "capped": len(trials) != len(cells) * CASES,
        "cells": summarize(trials),
    })


if __name__ == "__main__":
    main()
