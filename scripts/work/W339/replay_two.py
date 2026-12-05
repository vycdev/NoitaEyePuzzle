"""Doubled-x lattice replay of the W339 follow-up, including both null menus."""

import argparse
import itertools
import json
import random
import time
from collections import Counter, defaultdict

import replay


EAST = tuple(name for name in replay.NAMES.values() if name.startswith("E"))
MENU = [(b, a) for a, b in itertools.combinations(EAST, 2)]


def enumerated_bands(left, right, width, row_count):
    result = {}
    for row, x in sorted(left.keys() & right.keys()):
        if row_count == 2 and row % 2:
            continue
        col = x // 2
        upper = replay.locations(row, col, width)
        hold = upper if row_count == 2 else replay.locations(row + 2, col, width)
        if not (upper | hold) <= left.keys() & right.keys():
            continue
        offsets = [d for d in sorted(replay.OFFSETS, key=lambda offset: (abs(offset), offset))
                   if replay.move(upper | hold, d) <= right.keys() and
                   replay.move(upper | hold, -d) <= right.keys()]
        result[row, col] = (upper, hold, offsets)
    return result


def geometry(bands):
    nonzero = [(row, sites, {d: replay.move(sites, d) for d in shifts if d})
               for (row, _), (_, sites, shifts) in bands.items() if any(shifts)]
    pairs = assignments = 0
    for (row, a, moved_a), (row_b, b, moved_b) in itertools.combinations(nonzero, 2):
        if abs(row - row_b) >= 2:
            count = len(moved_a) * len(moved_b) - len(moved_a.keys() & moved_b.keys())
        elif a & b:
            continue
        else:
            count = sum(d != e and not dest_a & dest_b for d, dest_a in moved_a.items()
                        for e, dest_b in moved_b.items())
        pairs += count > 0
        assignments += count
    return [len(bands), len(nonzero), pairs, assignments]


def max_panel_width(lattice, row):
    joined_columns = set.intersection(*[{x // 2 for r, x in lattice if r == i} for i in range(row, row + 4)])
    longest = 0
    for start in joined_columns:
        end = start
        while end in joined_columns:
            end += 1
        longest = max(longest, end - start)
    return longest


def verify_frontier(lattices, metadata):
    document = replay.load("results/work/W339/frontier.json")
    counts = {}
    for name in EAST:
        maxima = [max_panel_width(lattices[name], r) for r in range(len(metadata[name]["row_lengths"]) - 3)]
        assert maxima == document["panel_four_row_longest_runs"][name]
    for left, right in MENU:
        for rows, label in ((2, "two_rows"), (4, "four_rows")):
            for width in range(1, 13):
                result = geometry(enumerated_bands(lattices[left], lattices[right], width, rows))
                assert result == document["pairs"][f"{left}/{right}"][label][str(width)]
                counts[left, right, label, width] = result
    viable = [width for width in range(6, 13) if counts["E5", "E4", "two_rows", width][2]]
    assert max(viable, default=None) == document["width"]
    return document["width"], len(counts)


def measurement(left, right, bands, width):
    records, selected = [], []
    min_matches = -(-2 * width // 3)
    min_gain = -(-width // 6)
    for (row, col), (sites, _, offsets) in bands.items():
        per_row = [{d: sum(left[r, x] == right[r, x + 2 * d] for r, x in sites if r == y)
                    for d in offsets} for y in (row, row + 1)]
        maxima = [min(counts, key=lambda d: (-counts[d], abs(d), d)) for counts in per_row]
        record = {"band": [row, col], "learned": maxima, "eligible_shifts": offsets,
                  "scores": [[counts[d] for d in offsets] for counts in per_row]}
        records.append(record)
        d, other = maxima
        if d and d == other:
            held = [[counts[d], counts[0], counts[-d]] for counts in per_row]
            slacks = [slack for m, z, n in held for slack in (m - min_matches, m - z - min_gain,
                                                            m - n - min_gain)]
            record.update({"held_matches": held, "margin": min(slacks)})
            selected.append((record, sites, replay.move(sites, d)))
    candidates = []
    for (a, a_in, a_out), (b, b_in, b_out) in itertools.combinations(selected, 2):
        if a_in & b_in or a_out & b_out or a["learned"][0] == b["learned"][0]:
            continue
        minimum, maximum = sorted((a["margin"], b["margin"]))
        matches = sum(m for case in (a, b) for m, _, _ in case["held_matches"])
        candidates.append(((minimum, maximum, matches), [a, b]))
    rank, best = max(candidates, key=lambda candidate: candidate[0], default=((None, None, None), None))
    return {"score": rank[0], "best_two": best, "reciprocal_regions": len(selected),
            "reciprocal_pairs": len(candidates), "qualifying_pairs": sum(rank[0] >= 0 for rank, _ in candidates),
            "regions": records}


def triangle_sites(lattice):
    sites = {}
    triangle_blocks = {(r // 2, x // 6) for r, x in lattice}
    for pair, block in sorted(triangle_blocks):
        r, x = pair * 2, block * 6
        up = ((r, x), (r, x + 2), (r + 1, x + 1))
        down = ((r + 1, x + 5), (r + 1, x + 3), (r, x + 4))
        for kind, triangle in enumerate((up, down)):
            covered = set(triangle) & lattice.keys()
            assert not covered or len(covered) == 3
            if covered:
                sites.setdefault((pair, kind), []).append(triangle)
    groups = [sites[key] for key in sorted(sites)]
    assert {site for group in groups for triangle in group for site in triangle} == lattice.keys()
    return groups


def permute_triangles(lattice, groups, rng):
    output = {}
    for group in groups:
        columns = [tuple(lattice[site] for site in triangle) for triangle in group]
        shuffled_indices = list(range(len(group)))
        rng.shuffle(shuffled_indices)
        for triangle, index in zip(group, shuffled_indices):
            output.update(zip(triangle, columns[index]))
    assert Counter((r, v) for (r, _), v in output.items()) == Counter((r, v) for (r, _), v in lattice.items())
    return output


def verify_eyes(lattices, width, metadata):
    recorded = replay.load("results/work/W339/two_row_eye.json")
    assert recorded["pair_menu"] == replay.json_form(MENU)
    bands = {(a, b): enumerated_bands(lattices[a], lattices[b], width, 2) for a, b in MENU}
    for a, b in MENU:
        report = recorded["pairs"][f"{a}/{b}"]
        original = {key: value for key, value in report.items() if not key.endswith(("_tail", "_exceedances"))}
        assert original == measurement(lattices[a], lattices[b], bands[a, b], width)
    groups = {name: triangle_sites(lattices[name]) for name in EAST}
    count = 0
    for arm, seed in (("rows", 339120503), ("triangles", 339120504)):
        rng = random.Random(seed)
        null = recorded["nulls"][arm]
        assert seed == null["seed"] and len(null["pair_scores"]) == len(null["maxima"]) == 999
        for pair_scores, maximum in zip(null["pair_scores"], null["maxima"]):
            if arm == "rows":
                shuffled = {name: replay.shuffled_lattice(lattices[name], rng, len(metadata[name]["row_lengths"]))
                            for name in EAST}
            else:
                shuffled = {name: permute_triangles(lattices[name], groups[name], rng) for name in EAST}
            scores = [measurement(shuffled[a], shuffled[b], bands[a, b], width)["score"] for a, b in MENU]
            assert scores == pair_scores and max((value for value in scores if value is not None), default=None) == maximum
            count += len(scores)
        for report in recorded["pairs"].values():
            score = report["score"]
            exceed = sum(score is None or value is not None and value >= score for value in null["maxima"])
            assert exceed == report[f"{arm}_exceedances"] and (1 + exceed) / 1000 == report[f"{arm}_tail"]
    return {"verified_observed_bands": sum(map(len, bands.values())), "verified_null_pair_scores": count,
            "eligible_triangles_by_east_panel": {name: sum(map(len, groups[name])) for name in EAST}}


def verify_controls(lattices, width):
    result = replay.load("results/work/W339/two_row_controls.json")
    packets = replay.load("generated/work_W339/two_row_control_packets.json")
    calls = defaultdict(int)
    rates = [0] * 4
    assert len(packets) == len(result["cases"]) == 96
    for packet, expected in zip(packets, result["cases"]):
        left = replay.lattice_from_rows(packet["source"])
        assert left.keys() == lattices["E5"].keys()
        for arm, grid in packet["alternatives"].items():
            right = replay.lattice_from_rows(grid)
            assert right.keys() == lattices["E4"].keys()
            measured = measurement(left, right, enumerated_bands(left, right, width, 2), width)
            measured.pop("regions")
            assert measured == expected["arms"][arm]
            calls[arm] += measured["qualifying_pairs"] > 0
            if arm == "plant":
                exact = measured["qualifying_pairs"] > 0
                for i, (row, col, offset) in enumerate(expected["truth"]):
                    footprint = replay.locations(row, col, width)
                    differences = Counter(r for r, x in footprint if left[r, x] != right[r, x + 2 * offset])
                    assert all(differences[y] == expected["dose"] for y in (row, row + 1))
                    if exact:
                        chosen = measured["best_two"][i]
                        intersection = footprint & replay.locations(*chosen["band"], width)
                        exact &= chosen["learned"][0] == offset and len(intersection) >= 2 * (width - 1)
                assert exact == expected["recovered"]
                rates[expected["dose"]] += exact
    assert rates == result["recovered_by_dose"] and dict(calls) == result["calls"]
    return {"verified_plant_cases": len(packets), "verified_control_cases": 72, "verified_recovery_counts": rates}


def main(stage):
    start, tick = replay.now(), time.monotonic()
    lattices, metadata, _ = replay.build_lattices()
    if stage == "geometry":
        width, count = verify_frontier(lattices, metadata)
        report = {"width": width, "verified_frontier_cells": count}
    else:
        width = replay.load("results/work/W339/frontier.json")["width"]
        report = verify_controls(lattices, width) if stage == "controls" else verify_eyes(lattices, width, metadata)
    report.update({"start_utc": start, "end_utc": replay.now(), "seconds": time.monotonic() - tick})
    (replay.OUT / f"replay_two_{stage}.json").write_text(json.dumps(report, indent=2) + "\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("geometry", "controls", "eye"))
    main(parser.parse_args().stage)
