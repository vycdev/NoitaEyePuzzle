"""Grade hidden-chart copy settings that have no all-direct collision."""

import hashlib
import json
import signal
import sys
from itertools import permutations
from pathlib import Path
from time import perf_counter

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "W018"))
from hidden_trifid import (LABEL_COUNT, PERIODS, SPANS, aligned_positions,
                           inverse_slots, inverse_values, make_plant, screen)


SEEDS = range(202612030330, 202612030338)
ROOT = Path(__file__).resolve().parents[3]
NOTE = ROOT / "notes/work/WORK_W033.md"
SOURCES = ("scripts/work/W018/hidden_trifid.py", "scripts/work/W018/replay_closure.py",
           "scripts/work/W033/screen.py", "scripts/work/W033/replay.py")


def diagnostics(ciphertext, chart, periods, shift):
    slots = [inverse_slots(row, period) for row, period in zip(ciphertext, periods)]
    values = [inverse_values(row, period, chart) for row, period in zip(ciphertext, periods)]
    direct_pairs_by_axis = [set() for _ in range(3)]
    mismatches = []
    for right, span in enumerate(SPANS, start=1):
        aligned = aligned_positions(span, shift)
        mismatches.append(sum(values[0][i] != values[right][j] for i, j in aligned))
        for i, j in aligned:
            for left_slot, right_slot in zip(slots[0][i], slots[right][j]):
                left_label, left_axis = divmod(left_slot, 3)
                right_label, right_axis = divmod(right_slot, 3)
                if left_axis == right_axis and left_label != right_label:
                    pair = tuple(sorted((left_label, right_label)))
                    direct_pairs_by_axis[left_axis].add(pair)
    return {"periods": periods, "shift": shift, "known_chart_mismatches": mismatches,
            "all_direct_pairs": sorted(set.intersection(*direct_pairs_by_axis))}


def run_packet(seed, rival_menu):
    source, chart, ciphertext = make_plant(seed)
    true = diagnostics(ciphertext, chart, PERIODS, 0)
    true["known_chart_matches_source"] = all(
        inverse_values(row, period, chart) == source_row
        for row, period, source_row in zip(ciphertext, PERIODS, source)
    )
    true["stages"] = screen(ciphertext, LABEL_COUNT, PERIODS, SPANS)

    rivals = []
    selected = 0
    for periods, shift in rival_menu:
        rival = diagnostics(ciphertext, chart, periods, shift)
        rival["eligible"] = all(rival["known_chart_mismatches"]) and not rival["all_direct_pairs"]
        if rival["eligible"] and selected < 2:
            rival["stages"] = screen(ciphertext, LABEL_COUNT, periods, SPANS, shift)
            selected += 1
        rivals.append(rival)
    return {"seed": seed, "ciphertext": ciphertext,
            "occupied_labels": len({label for row in ciphertext for label in row}),
            "true": true, "rivals": rivals}


def main():
    signal.alarm(300)
    started = perf_counter()
    protocol = NOTE.read_text(encoding="utf-8").split("## Test as fixed before running\n", 1)[1]
    protocol = protocol.split("\n## What was run", 1)[0]
    source_hashes = {path: hashlib.sha256((ROOT / path).read_bytes()).hexdigest()
                     for path in SOURCES}
    rival_menu = [(periods, 0) for periods in permutations(PERIODS) if periods != PERIODS]
    rival_menu.extend((PERIODS, shift) for shift in range(1, 12))
    cases = [run_packet(seed, rival_menu) for seed in SEEDS]
    receipt = {"protocol_section_sha256": hashlib.sha256(protocol.encode()).hexdigest(),
               "source_sha256": source_hashes, "cases": cases,
               "runtime_seconds": perf_counter() - started}
    print(json.dumps(receipt, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
