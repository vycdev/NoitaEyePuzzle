"""Physical no-double and clustered first-order controls for scale.py."""

import json
import time
from fractions import Fraction

import power
import scale
import screen


CASES = 512
LIMIT = 900
MIXES = (0, .75)
GLOBAL = {value: tuple(x for x in screen.LABELS if x != value) for value in screen.LABELS}


def build_banks(source):
    permuted = source.sample(screen.LABELS, len(screen.LABELS))
    banks = permuted[:41], permuted[41:]
    return {value: tuple(x for x in bank if x != value) for bank in banks for value in bank}


def verify_balance(neighbors, mix):
    probability = Fraction(str(mix))
    incoming = dict.fromkeys(screen.LABELS, Fraction(0, 1))
    for label, local in neighbors.items():
        weight = (1 - probability) / 82
        outgoing = {
            step: weight + (probability / len(local) if step in local else 0)
            for step in GLOBAL[label]
        }
        assert sum(outgoing.values()) == 1
        for step, value in outgoing.items():
            incoming[step] += value
    assert set(incoming.values()) == {1}
    return len(neighbors)


def generate_word(source, length, local, mix):
    current = source.randrange(83)
    labels = [current]
    for _ in range(1, length):
        support = local[current] if mix and source.random() < mix else GLOBAL[current]
        current = support[source.randrange(len(support))]
        labels.append(current)
    return labels


def make_report(rows):
    cells = []
    for mix in MIXES:
        for size in scale.SCALES:
            cohort = [row for row in rows if row["mix"] == mix and row["replicates"] == size]
            n = len(cohort)
            cell = {"mix": mix, "replicates": size, "completed": n}
            for rule in ("tight", "relaxed"):
                passed = sum(row[rule] for row in cohort)
                interval = power.interval(passed, n)
                cell[rule] = {
                    "passed": passed, "wilson95": interval,
                    "adequate": n == CASES and interval[1] <= .075,
                }
            cells.append(cell)
    return cells


def main():
    started = time.monotonic()
    journal = []
    vectors = exact = audited = 0
    with (screen.BULK / "scale_null_journal.jsonl").open("w") as stream:
        for case in range(CASES):
            if time.monotonic() - started > LIMIT:
                break
            for model, mix in enumerate(MIXES):
                source = screen.rng(95 + model, case)
                neighbors = [build_banks(source) for _ in screen.PANELS]
                audit = case % 64 == 0
                if audit:
                    vectors += sum(verify_balance(local, mix) for local in neighbors)
                rows = []
                for replicate in range(1, max(scale.SCALES) + 1):
                    for body, (length, local) in enumerate(zip(screen.LENGTHS, neighbors)):
                        word = generate_word(source, length, local, mix)
                        if audit:
                            assert all(a != b for a, b in zip(word, word[1:]))
                        scale.add_rows(word, -2, body, rows, replicate)
                    if replicate in scale.SCALES:
                        result, checked = scale.evaluate(rows, None, True, audit)
                        exact += checked
                        audited += int(audit)
                        result.update(case=case, mix=mix, replicates=replicate)
                        journal.append(result)
                        stream.write(json.dumps(result, separators=(",", ":")) + "\n")
                stream.flush()
            if (case + 1) % 32 == 0:
                print(f"Exposure path controls: {case + 1} cases per cell", flush=True)
    screen.write_json(screen.RESULTS / "scale_null.json", {
        "cells": make_report(journal), "capped": len(journal) != len(MIXES) * len(scale.SCALES) * CASES,
        "kernel_rows_checked": vectors, "audited_packet_scales": audited,
        "independent_exact_ranks": exact, "seconds": time.monotonic() - started,
    })


if __name__ == "__main__":
    main()
