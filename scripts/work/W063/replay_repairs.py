"""Recount all bounded repair decisions using the independent block solver."""

import itertools
import json
import time
from collections import Counter

import replay
from localize import RECEIPTS


def main():
    started = time.perf_counter()
    primary = json.loads((RECEIPTS / "block_invariant.json").read_text())
    local = json.loads((RECEIPTS / "localize.json").read_text())
    packet, rows, _ = replay.extract(primary["input"]["chart_in_rank_order"])
    indexed = tuple((group, pair) for group, arrow in enumerate(packet) for pair in arrow)
    repaired = set()
    trials = {}
    for distance in (1, 2):
        trial_count = 0
        for removed in itertools.combinations(indexed, distance):
            trial_count += 1
            reduced = tuple(tuple(pair for pair in arrow if (group, pair) not in removed)
                            for group, arrow in enumerate(packet))
            result, _ = replay.solve(83, reduced)
            if any(count for _, count in result.values()):
                repaired.add(removed)
        trials[distance] = trial_count
    expected = {
        tuple((group, packet[group][position]) for group, position in entry["dropped"])
        for entry in local["repairs"]["pair_repairs"]
    }
    assert repaired == expected

    multiplicity = Counter((group, pair) for group, row in enumerate(rows) for pair in row)
    locations = [(group, offset) for group, row in enumerate(rows) for offset in range(len(row))]
    repaired_positions = []
    for distance in (1, 2):
        for cells in itertools.combinations(locations, distance):
            counts = multiplicity.copy()
            for group, offset in cells:
                counts[group, rows[group][offset]] -= 1
            missing = tuple(edge for edge in indexed if not counts[edge])
            if missing in repaired:
                repaired_positions.append(cells)
    expected_positions = [tuple(map(tuple, entry["cells"])) for entry in local["repairs"]["position_repairs"]]
    assert repaired_positions == expected_positions
    result = {
        "trials": trials, "pair_repairs": sorted(repaired), "position_repairs": repaired_positions,
        "seconds": time.perf_counter() - started,
    }
    (RECEIPTS / "replay_repairs.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result))


if __name__ == "__main__":
    main()
