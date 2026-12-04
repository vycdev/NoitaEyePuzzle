"""Rebuild each fixed span-codebook null and replay the recorded tile witnesses."""

import csv
import json
import random
from collections import Counter, defaultdict
from pathlib import Path
from time import perf_counter

from replay import NAMES, load_literal, scan_lines, union_components

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "results/work/W264"
SEED = 2641903
PREFIX = 25  # The physical frame followed by 24 body trigrams.
MAX_PROPOSALS = 512


def mutable_indices():
    groups = {name: defaultdict(list) for name in NAMES}
    with (ROOT / "data/derived/trigrams.csv").open(newline="") as handle:
        for row in csv.DictReader(handle):
            name, idx = row["message"], int(row["index"])
            if idx >= PREFIX:
                # The primary generator sorts up before down.
                groups[name][int(row["row_pair"]), row["type"] != "up"].append(idx)
    return {name: [group for _, group in sorted(bands.items())] for name, bands in groups.items()}


def replicate(canonical, strata, rng):
    digits = [item[2] for item in canonical]
    for proposals in range(1, MAX_PROPOSALS + 1):
        permutation = list(range(len(canonical)))
        for group in strata:
            selected = group.copy()
            rng.shuffle(selected)
            for dest, source in zip(group, selected):
                permutation[dest] = source
        values = [digits[i] for i in permutation]
        if not any(a == b for a, b in zip(values, values[1:])):
            break
    else:
        raise AssertionError("the completed original null unexpectedly hits a proposal cap")
    assert values[:PREFIX] == digits[:PREFIX]
    assert Counter(values) == Counter(digits)
    assert all({permutation[idx] for idx in group} == set(group) for group in strata)
    return [(idx, sites, values[idx]) for idx, sites, _ in canonical], proposals


def check_cover(target_coordinates, trigrams, cover, chart, first):
    atoms = set((r // 2, x // 6) for r, x in target_coordinates)
    claimed = set()
    for top, stop, left, end in cover:
        block = {(r, x) for r in range(top, stop) for x in range(left, end)}
        assert not claimed & block
        claimed |= block
        footprint = {(r, x) for r, x in target_coordinates if (r // 2, x // 6) in block}
        tile_rows = {r // 2 for r, _ in footprint}
        tile_columns = {x // 6 for _, x in footprint}
        assert {top, stop - 1} <= tile_rows and {left, end - 1} <= tile_columns
        for component in map(set, union_components(footprint)):
            assert len(component) >= 6 and len({r for r, _ in component}) >= 2
            measured = {length for axis in (0, 1) for _, length in scan_lines(component, axis)}
            clues = [digits for _, sites, digits in trigrams if component.issuperset(sites)]
            assert any({chart[d] for d in digits} == measured for digits in (clues[:1] if first else clues))
    assert atoms <= claimed


def main():
    started = perf_counter()
    stored = json.loads((OUT / "common_map.json").read_text())["null"]
    assert len(stored["packets"]) == 39
    literal, triangles = load_literal()
    groups = mutable_indices()
    rng = random.Random(SEED)
    proposals = []
    hits = []
    capped = []
    for i, decision_pair in enumerate(stored["packets"]):
        packet = {}
        for name in NAMES:
            trigrams, count = replicate(triangles[name], groups[name], rng)
            packet[name] = trigrams
            proposals.append(count)
        had_witness = False
        for j, decision in enumerate(decision_pair):
            if decision["status"] != "covered":
                continue
            had_witness = True
            chart = decision["map"]
            positive = [length for length in chart if length]
            assert len(set(positive)) == len(positive)
            assert len(decision["covers"]) == len(NAMES)
            for name, rectangles in zip(NAMES, decision["covers"]):
                check_cover(literal[name], packet[name], rectangles, chart, first=j == 0)
        if had_witness:
            hits.append(i)
        elif any(item["status"] == "UNKNOWN" for item in decision_pair):
            capped.append(i)
    upper = (1 + len(hits) + len(capped)) / 40
    assert upper == stored["upper_tail_bound"]
    receipt = {"hits": hits, "unresolved": capped, "tail_interval": ((1 + len(hits)) / 40, upper),
               "panel_proposals": sum(proposals), "largest_proposal_count": max(proposals),
               "seconds": perf_counter() - started}
    (OUT / "common_map_null_replay.json").write_text(json.dumps(receipt, separators=(",", ":")) + "\n")
    print(json.dumps(receipt))


if __name__ == "__main__":
    main()
