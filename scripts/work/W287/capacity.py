"""Verify Hall-type lower bounds without constructing a rank assignment."""

import json
import random
import time
from itertools import combinations, permutations

from trial import (ASSIGNMENTS, MENU, NAMES, NULL_SEED, RESULTS, protocol_digest, read_eye,
                   shifted, write_json)
from wire import PALETTE_RANKS, combine_costs, forward_costs, inverse_costs


def bound(costs):
    local = sum(min(row) for row in costs.values())
    if local:
        return local, []
    witness_rows = []
    upper = max(max(row) for row in costs.values())
    for level in range(1, upper + 1):
        domains = {glyph: sum(1 << rank for rank, cost in enumerate(row) if cost < level)
                   for glyph, row in costs.items()}
        order = sorted(domains, key=lambda g: (bin(domains[g]).count("1"), g))
        best, selected, capacity = 0, (), 0
        covered = 0
        for prefix, glyph in enumerate(order, 1):
            covered |= domains[glyph]
            size = bin(covered).count("1")
            if prefix - size > best:
                best, selected, capacity = prefix - size, tuple(order[:prefix]), size
        for container in sorted(set(domains.values())):
            contained, identical = [], []
            used = 0
            for glyph in sorted(domains):
                mask = domains[glyph]
                if mask & container == mask:
                    contained.append(glyph)
                    used |= mask
                if mask == container:
                    identical.append(glyph)
            for group, union in ((contained, used), (identical, container)):
                size = bin(union).count("1")
                if len(group) - size > best:
                    best, selected, capacity = len(group) - size, tuple(group), size
        if best:
            witness_rows.append([level, best, capacity, sorted(selected)])
    return sum(row[1] for row in witness_rows), witness_rows


def verify(costs, witnesses):
    local = sum(min(row) for row in costs.values())
    if local:
        assert not witnesses
        return local
    expected = {level: (deficit, capacity, group)
                for level, deficit, capacity, group in witnesses}
    total = 0
    for h in range(1, 1 + max(max(row) for row in costs.values())):
        allowed = {glyph: frozenset(rank for rank, cost in enumerate(row) if cost < h)
                   for glyph, row in costs.items()}
        # A separate set-based implementation of the full certificate menu.
        _, domains = zip(*sorted(allowed.items(), key=lambda item: (len(item[1]), item[0])))
        covered = set()
        scores = [0]
        for n, domain in enumerate(domains, 1):
            covered.update(domain)
            scores.append(n - len(covered))
        for domain in set(domains):
            contained = [item for item in domains if item <= domain]
            scores.append(len(contained) - len(set().union(*contained)))
            scores.append(domains.count(domain) - len(domain))
        maximum = max(scores)
        if maximum:
            deficit, capacity, subset = expected[h]
            assert deficit == maximum and capacity == len(set().union(*(allowed[g] for g in subset)))
            assert len(set(subset)) == capacity + deficit
        else:
            assert h not in expected
        total += maximum
    return total


def controls():
    rng = random.Random(NULL_SEED + 4)
    supported = {
        "shared_singleton": ({0: (0, 1, 1, 1, 1), 1: (0, 1, 1, 1, 1)}, 1),
        "persistent_two_slots": (
            {0: (0, 0, 2, 2, 2), 1: (0, 0, 2, 2, 2), 2: (0, 0, 2, 2, 2)}, 2
        ),
        "distinct_singletons": ({0: (0, 1, 1, 1, 1), 1: (1, 0, 1, 1, 1)}, 0),
    }
    for costs, truth in supported.values():
        found, certs = bound(costs)
        assert found == truth == verify(costs, certs)
    assignments = list(permutations(range(5)))
    lower_at_optimum = 0
    for _ in range(128):
        costs = {glyph: tuple(rng.randrange(4) for _ in range(5)) for glyph in range(5)}
        optimum = min(sum(row[chart[glyph]] for glyph, row in costs.items()) for chart in assignments)
        found, certs = bound(costs)
        assert found == verify(costs, certs) <= optimum
        lower_at_optimum += found == optimum
    return {"seed": NULL_SEED + 4, "tiny_matrices": 128, "bijections_per_matrix": 120,
            "bound_at_optimum": lower_at_optimum,
            "fixed_boundaries": {name: truth for name, (_, truth) in supported.items()}}


def scan(raw, physical, previous):
    frames = tuple(row[0] for row in raw)
    scenarios = {}
    for assignment, drivers in zip(ASSIGNMENTS, (frames, shifted(frames))):
        for setting in MENU:
            setting_id = "/".join((*setting.rule, assignment))
            grades = {}
            for palette in PALETTE_RANKS:
                allowed = len(palette)
                forward = [forward_costs(row[1:], frame, setting, palette)
                           for row, frame in zip(raw, drivers)]
                inverse = [inverse_costs(panel.glyphs, frame, setting, palette)
                           for panel, frame in zip(physical, drivers)]
                record = {}
                for i, j in combinations(range(len(raw)), 2):
                    pair = f"{NAMES[i]}/{NAMES[j]}"
                    costs = combine_costs([forward[i], forward[j]])
                    recheck = combine_costs([inverse[i], inverse[j]])
                    assert costs == recheck
                    prior = previous[setting_id][str(allowed)]["pairs"][pair]["outside_at_least"]
                    assert sum(min(row) for row in recheck.values()) == prior
                    found, witnesses = bound(costs)
                    assert found == verify(recheck, witnesses)
                    if not prior:
                        record[pair] = {"outside_at_least": found, "certificates": witnesses}
                grades[allowed] = record
            scenarios[setting_id] = grades
    return scenarios


def main():
    begin = time.perf_counter()
    protocol = protocol_digest("## Follow-up 4 as fixed before running")
    positives = controls()
    previous = json.loads((RESULTS / "wire.json").read_text(encoding="utf-8"))["scenarios"]
    raw, physical, pins = read_eye()
    result = scan(raw, physical, previous)
    write_json(RESULTS / "capacity.json", {
        "command": "python3 -B scripts/work/W287/capacity.py", "protocol_sha256": protocol,
        "pins": pins, "controls": positives, "previous_scope_counts_rechecked": 16 * 3 * 36,
        "zero_local_pairs": result,
        "certificate_columns": ["threshold", "deficit", "union_capacity", "raw_glyphs"],
        "seconds": time.perf_counter() - begin,
    }, indent=None)
    for palette in (30, 32, 40):
        for assignment in ASSIGNMENTS:
            floors = [row["outside_at_least"] for key, scenario in result.items()
                      if key.endswith("/" + assignment) for row in scenario[palette].values()]
            print(palette, assignment, "strengthened", len(floors) - floors.count(0),
                  "of", len(floors), "max bound", max(floors))


if __name__ == "__main__":
    main()
