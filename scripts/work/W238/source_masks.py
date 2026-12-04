"""Compare single repeat markers to exact adjacent-equality masks in both editions."""

import json
from collections import Counter
from pathlib import Path
from time import perf_counter, process_time

import replay
from structure import single_marker_witness
from trial import ALPHABET, LENGTHS, NAMES, RESERVED, ROOT, RANKS, check, eye_bodies, make_chart, sha256, source_texts

OUTPUT = ROOT / "results/work/W238/source_masks.json"
MARKER = RESERVED[0][0]
PLANTS_PER_ARM = 4
PLANT_SEARCH = 1000


def equalities(text):
    return bytes(left == right for left, right in zip(text, text[1:]))


def marker_pattern(wire, marker):
    if wire[0] == marker:
        return None
    return bytes(rank == marker for rank in wire[1:])


def rolling_counts(values, patterns):
    width = len(next(iter(patterns)))
    assert width > 0 and all(len(pattern) == width for pattern in patterns)
    if len(values) < width:
        return dict.fromkeys(patterns, 0)
    by_code = {int.from_bytes(pattern, "big"): 0 for pattern in patterns}
    keep = (1 << (8 * width)) - 1
    code = int.from_bytes(values[:width - 1], "big")
    for cell in values[width - 1:]:
        code = ((code << 8) | cell) & keep
        if code in by_code:
            by_code[code] += 1
    return {pattern: by_code[int.from_bytes(pattern, "big")] for pattern in patterns}


def overlap_count(values, pattern):
    hits = 0
    offset = values.find(pattern)
    while offset >= 0:
        hits += 1
        offset = values.find(pattern, offset + 1)
    return hits


def count_patterns(values, patterns):
    counts = rolling_counts(values, patterns)
    assert counts == {pattern: overlap_count(values, pattern) for pattern in patterns}
    return counts


def test_indexing():
    cases = (
        ("AAB", {b"\x00": 1, b"\x01": 1}),
        ("AAAB", {b"\x01\x00": 1, b"\x01\x01": 1, b"\x00\x01": 0}),
        ("AAAAA", {b"\x01\x01": 3, b"\x01\x01\x01\x01": 1}),
    )
    for text, expected in cases:
        by_width = {width: {pattern: count for pattern, count in expected.items() if len(pattern) == width}
                    for width in set(map(len, expected))}
        for patterns in by_width.values():
            assert count_patterns(equalities(text), set(patterns)) == patterns
    assert equalities("AAB"[1:]) == b"\x00"


def known_marker_packets(stream):
    chart, _ = make_chart("", (MARKER,))
    packets = []
    for k in range(PLANTS_PER_ARM):
        bodies = []
        for j, length in enumerate(LENGTHS):
            first = 24_000 + 1800 * k + 179 * j
            for offset in range(first, first + PLANT_SEARCH):
                text = stream[offset:offset + length]
                assert len(text) == length
                equality = equalities(text)
                if b"\x01" in equality and b"\x01\x01" not in equality:
                    wire = replay.encode(text, ALPHABET, "", (MARKER,))
                    assert check(wire, "", (MARKER,), chart) == (text, None)
                    pattern = marker_pattern(wire, MARKER)
                    assert pattern == equality
                    bodies.append((offset, pattern))
                    break
            else:
                raise RuntimeError(f"No plant found in {PLANT_SEARCH} starts at {first}")
        packets.append(bodies)
    return packets


def minimum_noninventory(bodies, ranks, inventory):
    hist = Counter(rank for body in bodies for rank in body)
    costs = []
    for marker in ranks:
        ordinary = sorted((count for rank, count in hist.items() if rank != marker), reverse=True)
        costs.append((sum(ordinary[inventory:]), marker))
    best_cost, best_marker = min(costs)
    return {"minimum_cells": best_cost, "witness_marker": best_marker}


def evaluate_source(stream, bodies, ranks, legal_single):
    values = equalities(stream)
    controls = known_marker_packets(stream)
    support = Counter()
    panels = []
    for j, (name, wire) in enumerate(zip(NAMES, bodies)):
        patterns = {rank: marker_pattern(wire, rank) for rank in ranks}
        cases = {pattern for pattern in patterns.values() if pattern is not None}
        cases.update(packet[j][1] for packet in controls)
        counts = count_patterns(values, cases)
        hits = [counts.get(patterns[rank], 0) for rank in ranks]
        support.update(rank for rank in ranks if hits[rank])
        plant_rows = []
        for packet in controls:
            offset, pattern = packet[j]
            assert values[offset:offset + len(pattern)] == pattern
            assert counts[pattern] > 0
            plant_rows.append({"offset": offset, "matching_windows": counts[pattern]})
        panels.append({
            "name": name, "length": len(wire), "eligible_windows": len(stream) - len(wire) + 1,
            "eye_counts_by_rank": hits, "supported_ranks": sum(bool(hit) for hit in hits),
            "fixed_marker_82_count": hits[MARKER], "control_windows": plant_rows,
        })
    inventory = len(set(stream))
    return {
        "stream_length": len(stream), "inventory": "".join(sorted(set(stream))),
        "min_noninventory_emissions": minimum_noninventory(bodies, legal_single, inventory),
        "panels": panels, "windows_counted": sum(panel["eligible_windows"] for panel in panels),
        "max_body_support": max(support.values(), default=0), "fixed_marker_82_bodies": support[MARKER],
        "joint_survivors": sorted(rank for rank, hits in support.items() if hits == len(bodies)),
        "joint_survivors_passing_grammar": sorted(
            rank for rank, hits in support.items() if hits == len(bodies) and rank in legal_single
        ),
    }


def main():
    start, cpu = perf_counter(), process_time()
    test_indexing()
    _, bodies, _ = eye_bodies()
    ranks = sorted(RANKS)
    legal_single = [rank for rank in ranks if single_marker_witness(bodies, rank) is None]
    arms = []
    for language, spaced in source_texts().items():
        for mode, stream in (("collapsed spaces", spaced), ("letters only", spaced.replace(" ", ""))):
            result = evaluate_source(stream, bodies, ranks, legal_single)
            arms.append({"language": language, "view": mode, **result})
    receipt = {
        "script_sha256": sha256(Path(__file__).read_bytes()),
        "plants_per_arm": PLANTS_PER_ARM, "arms": arms,
        "wall_seconds": perf_counter() - start, "cpu_seconds": process_time() - cpu,
    }
    OUTPUT.write_text(json.dumps(receipt, ensure_ascii=False, separators=(",", ":")) + "\n",
                      encoding="utf-8")
    for arm in arms:
        print({key: value for key, value in arm.items() if key != "panels"})


if __name__ == "__main__":
    main()
