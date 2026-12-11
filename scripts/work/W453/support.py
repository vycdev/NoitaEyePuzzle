"""Audit independent positive predictions in the expanded isomorph witnesses."""

import itertools
import json
import random
import sys
import time
from collections import Counter

from expand import PACKETS, SEED, build_variants, equal_pair_set, group_trials, shape_variants
from replay import load_rows
from screen import RESERVED, ROOT
from shapes import repeat_witness, shuffle_without_adjacent


def opportunities(spec, defining_length):
    occupied = {i for start in spec["starts"] for i in range(start, start + defining_length)}
    forecasts = set()
    for left, right, length in spec["repeats"]:
        eligible = [i for i in range(length) if left + i not in occupied and right + i not in occupied]
        for i, j in itertools.combinations(eligible, 2):
            if j - i >= 2:
                forecasts.add((left + i, left + j, right + i, right + j))
    return forecasts


def supported_targets(window, forecasts):
    return {d for a, b, c, d in forecasts if window[a] == window[b] and window[c] == window[d]}


def controls():
    toy = [5, 6, 5, 6, 5, 6, 5, 18, 19, 18, 19, 18, 19, 18]
    spec = {"starts": [14, 15], "repeats": [(0, 7, 7)]}
    forecasts = opportunities(spec, 1)
    assert repeat_witness(toy, spec["repeats"][0]) is None
    assert supported_targets(toy, forecasts) == set(range(9, 14))
    toy[13] = 82
    assert repeat_witness(toy, spec["repeats"][0]) is not None
    assert supported_targets(toy, forecasts) == set(range(9, 13))


def screen(body, groups, contexts):
    census = Counter()
    for (name, a, b), trials in groups.items():
        length = contexts[name]["defining"][2]
        left, right = body[a:a + length], body[b:b + length]
        if equal_pair_set(left) != equal_pair_set(right):
            continue
        inside = length - len(set(left))
        for start, variant in trials:
            values = body[start:start + variant["length"]]
            if any(repeat_witness(values, repeat) is not None for repeat in variant["repeats"]):
                continue
            outside = len(supported_targets(values, variant["outside_forecasts"]))
            census[inside, outside] += 1
    return census


def qualifying(census):
    return sum(count for (inside, outside), count in census.items() if inside >= 5 and outside >= 5)


def null_packets(bodies, groups, contexts):
    rng = random.Random(SEED)
    packets = 0
    for _ in range(PACKETS):
        hits = 0
        for wall, body in bodies.items():
            shuffled, _ = shuffle_without_adjacent(body, rng)
            assert Counter(shuffled) == Counter(body)
            hits += qualifying(screen(shuffled, groups[wall], contexts))
        packets += hits > 0
    return {"seed": SEED, "packets": PACKETS, "qualifying_packets": packets,
            "inclusive_tail": (1 + packets) / (1 + PACKETS)}


def main(started_utc):
    start = time.perf_counter()
    controls()
    results = ROOT / "results/work/W453"
    contexts = json.loads((results / "shapes.json").read_text(encoding="utf-8"))["sources"]
    expected = json.loads((results / "expand.json").read_text(encoding="utf-8"))["shapes"]
    variants = shape_variants(build_variants(), contexts)
    upper_bounds = Counter()
    for spec in variants:
        spec["outside_forecasts"] = opportunities(spec, contexts[spec["format"]]["defining"][2])
        upper_bounds[len({d for _, _, _, d in spec["outside_forecasts"]})] += 1

    physical = load_rows()
    bodies = {wall: [cell["value"] for cell in physical[wall][1:]] for wall in RESERVED}
    groups = {wall: group_trials(body, variants) for wall, body in bodies.items()}
    total = Counter()
    per_wall = {}
    for wall, body in bodies.items():
        observed = screen(body, groups[wall], contexts)
        assert sum(observed.values()) == expected[wall]["counts"].get("all_repeat_trials", 0)
        per_wall[wall] = [[a, b, n] for (a, b), n in sorted(observed.items())]
        total.update(observed)
    observed_hit_count = qualifying(total)
    null = null_packets(bodies, groups, contexts) if observed_hit_count else None
    print(json.dumps({
        "started_utc": started_utc,
        "elapsed_seconds": time.perf_counter() - start,
        "controls_passed": True,
        "source_only_outside_upper_bound_histogram": dict(sorted(upper_bounds.items())),
        "compatible_count": sum(total.values()),
        "total_inside_outside_count": [[a, b, n] for (a, b), n in sorted(total.items())],
        "per_wall_inside_outside_count": per_wall,
        "relaxed_hits": observed_hit_count,
        "null": null,
    }, indent=2))


if __name__ == "__main__":
    main(sys.argv[1])
