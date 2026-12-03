"""Independently verify the frozen W018 receipt by graph reachability."""

import json
from collections import defaultdict
from itertools import combinations, product
from pathlib import Path


def wire_by_source_slot(row, period):
    wires = {}
    for start in range(0, len(row), period):
        stop = min(start + period, len(row))
        source_order = [(pos, axis) for axis in range(3) for pos in range(start, stop)]
        output_order = [(row[pos], axis) for pos in range(start, stop) for axis in range(3)]
        wires.update(zip(source_order, output_order))
    return wires


def connected_components(neighbors):
    components = {}
    for origin in neighbors:
        if origin in components:
            continue
        components[origin] = origin
        pending = [origin]
        while pending:
            for other in neighbors[pending.pop()]:
                if other not in components:
                    components[other] = origin
                    pending.append(other)
    return components


def replay(case, arm, periods, shift):
    rows = case["ciphertext"]
    assert tuple(map(len, rows)) == (26, 26, 26)
    assert len(set().union(*map(set, rows))) == case["occupied_labels"]
    wires = [wire_by_source_slot(row, period) for row, period in zip(rows, periods)]
    neighbors = {slot: set() for slot in product(range(83), range(3))}
    direct = {}
    for right, start, stage in ((1, 0, "training"), (2, 12, "combined")):
        for offset, axis in product(range(12), range(3)):
            left_slot = wires[0][start + offset, axis]
            right_slot = wires[right][start + (offset + shift) % 12, axis]
            neighbors[left_slot].add(right_slot)
            neighbors[right_slot].add(left_slot)

        components = connected_components(neighbors)
        by_signature = defaultdict(list)
        for label in range(83):
            signature = tuple(components[label, axis] for axis in range(3))
            by_signature[signature].append(label)
        pairs = sorted(pair for group in by_signature.values() for pair in combinations(group, 2))
        expected = case["arms"][arm][stage]
        assert sorted(map(tuple, expected["colliding_labels"])) == pairs
        assert expected["rejected"] == bool(pairs)
        assert expected["classes"] == len(set(components.values()))
        direct[stage] = any(all((b, axis) in neighbors[a, axis] for axis in range(3))
                            for a, b in pairs)
    return direct


def main():
    root = Path(__file__).resolve().parents[3]
    receipt = json.loads((root / "results/work/W018/closure.json").read_text())
    checks = 0
    direct_counts = {}
    for arm, periods, shift in (("true", (3, 5, 7), 0),
                                ("mismatched_copy", (3, 5, 7), 6),
                                ("wrong_period", (5, 7, 3), 0)):
        counts = defaultdict(int)
        for case in receipt["cases"]:
            direct = replay(case, arm, periods, shift)
            checks += len(direct)
            for stage, found in direct.items():
                counts[stage] += int(found)
        direct_counts[arm] = dict(counts)
    print(json.dumps({"verified_stages": checks, "stages_with_direct_collision": direct_counts}))


if __name__ == "__main__":
    main()
