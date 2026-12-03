#!/usr/bin/env python3
"""Calibrate the inventory test on shuffled, menu-matched Eye packets."""

import itertools
import json
import random
import signal
import time
from collections import Counter
from pathlib import Path

from screen import (OPPORTUNITIES, OUT, ROOT, cap_expired, input_tapes, integral_choices,
                    integral_masks, placements, sha, utc)
from translation import common_class, direct_match


FIELD = 83
UNIVERSE = (1 << FIELD) - 1
REPLAY_INDICES = {0, 7, 15, 23, 31, 38}


def opportunities(tape):
    return tuple(i for i, (a, b) in enumerate(zip(tape, tape[1:]), 1) if (a + 1) % FIELD == b)


def shuffle_body(tape, rng, wanted):
    fixed = set(range(24))
    for i in wanted:
        fixed.update((i - 1, i))
    locations = [[i for i in range(phase, len(tape), 4) if i not in fixed] for phase in range(4)]
    pools = [[tape[i] for i in indices] for indices in locations]
    for attempt in range(1, 4097):
        trial = list(tape)
        for indices, values in zip(locations, pools):
            rng.shuffle(values)
            for i, value in zip(indices, values):
                trial[i] = value
        trial = tuple(trial)
        if trial == tape or any(a == b for a, b in zip(trial, trial[1:])):
            continue
        if opportunities(trial) == wanted:
            assert all(tape[i] == trial[i] for i in fixed)
            assert all(Counter(tape[r::4]) == Counter(trial[r::4]) for r in range(4))
            return trial, attempt
    raise ValueError("Null body did not satisfy the registered conditions within 4096 proposals")


def translated_class_hits(occupied, first_three=True):
    if not first_three:
        return False, False
    complements = [UNIVERSE ^ mask for mask in occupied]
    triple = common_class(complements, 3, FIELD) is not None
    return triple, triple and common_class(complements, 4, FIELD) is not None


def intersection_hits(occupied):
    complements = [UNIVERSE ^ mask for mask in occupied]
    triple = direct_match(complements, 3, FIELD)
    return triple, triple and direct_match(complements, 4, FIELD)


def totals(flags, paths_per_drift):
    assert len(flags) == 83 * paths_per_drift
    by_rung = [bytes(score) for score in zip(*flags)]
    return {"paths": len(flags), "triple_paths": sum(by_rung[0]), "quadruple_paths": sum(by_rung[1]),
            "triple_flags_sha256": sha(by_rung[0]), "quadruple_flags_sha256": sha(by_rung[1])}


def classify_both(tapes):
    integrals = [integral_choices(tape, FIELD)[0] for tape in tapes]
    flags_eight, flags_nine = [], []
    for drift in range(FIELD):
        body_rows = [[integral_masks(row, FIELD, drift) for row in choices] for choices in integrals]
        for first_eight in itertools.product(*body_rows[:8]):
            merged = [0] * 4
            for body_mask in first_eight:
                for r, mask in enumerate(body_mask):
                    merged[r] |= mask
            hits = translated_class_hits(merged)
            flags_eight.append(hits)
            for extension in body_rows[8]:
                combined = [p | q for p, q in zip(merged, extension)]
                flags_nine.append(translated_class_hits(combined, first_three=hits[0]))
    return {"historical_eight": totals(flags_eight, 256), "extension_nine": totals(flags_nine, 1024)}


def replay_arm(tapes, paths):
    return totals([intersection_hits(replay) for _, _, _, replay in placements(tapes, FIELD)], paths)


def classify_null(tapes, index):
    seed = 1139500 + index
    rng = random.Random(seed)
    packet, attempts = zip(*(shuffle_body(tape, rng, wanted) for tape, wanted in zip(tapes, OPPORTUNITIES)))
    primary = classify_both(packet)
    comparisons = {}
    if index in REPLAY_INDICES:
        comparisons = {"historical_eight": primary["historical_eight"] == replay_arm(packet[:8], 256),
                       "extension_nine": primary["extension_nine"] == replay_arm(packet, 1024)}
        for arm, matches in comparisons.items():
            if not matches:
                primary[arm] = {"status": "UNKNOWN_replay_disagreement"}
    return {"seed": seed, "attempts": attempts, "packet_sha256": sha(b"".join(map(bytes, packet))),
            "arms": primary, "independent_replay": comparisons}


def main():
    assert __debug__, "Run with assertions enabled."
    previous_stages = ("controls_initial", "controls", "triples", "refinement")
    receipts = {name: json.loads((OUT / f"{name}.json").read_text()) for name in previous_stages}
    for receipt in receipts.values():
        assert receipt["status"] == "complete"
    for path, digest in receipts["triples"]["source_sha256"].items():
        assert sha((ROOT / path).read_bytes()) == digest
    total_cpu = sum(receipt["cpu_seconds"] for receipt in receipts.values())
    cpu_budget = min(600, 898 - total_cpu)
    assert cpu_budget > 0
    started_utc, start_time = utc(), time.process_time()
    signal.signal(signal.SIGPROF, cap_expired)
    signal.setitimer(signal.ITIMER_PROF, cpu_budget)
    completed = []
    try:
        tapes, framing = input_tapes()
        assert framing == receipts["triples"]["framing"]
        for index in range(39):
            completed.append(classify_null(tapes, index))
            print(f"Null {index + 1:02d}/39 completed", flush=True)
        status = "complete"
    except TimeoutError:
        status = "UNKNOWN_cpu_cap"
    finally:
        signal.setitimer(signal.ITIMER_PROF, 0)
    receipt = {"status": status, "started_utc": started_utc, "finished_utc": utc(),
               "cpu_seconds": round(time.process_time() - start_time, 3), "cpu_cap_seconds": cpu_budget,
               "source_sha256": sha(Path(__file__).read_bytes()), "null_packet_count": len(completed),
               "packets": completed}
    with (OUT / "nulls.json").open("x", encoding="utf-8") as handle:
        json.dump(receipt, handle, indent=2)
        handle.write("\n")


if __name__ == "__main__":
    main()
