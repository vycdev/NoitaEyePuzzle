"""Replay W196 from physical coordinates and independent equality checks."""

import argparse
from collections import Counter, defaultdict
import csv
from fractions import Fraction
import hashlib
import json
from math import comb
from pathlib import Path
from random import Random
import re
from time import perf_counter


ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "results/work/W196"
ORDER = "E1 W1 E2 W2 E3 W3 E4 W4 E5".split()
CONTROL_ROWS = [
    ("S01", [("E4", 29, 57), ("W4", 30, 58)]),
    ("S02", [("W4", 76, 103), ("E5", 71, 98)]),
    ("S03", [("E4", 81, 107), ("E5", 26, 52)]),
]


def physical_sheet():
    derived = ROOT / "data/derived"
    payload = json.loads((derived / "messages.json").read_text())["messages"]
    csv_panels = defaultdict(list)
    with (derived / "trigrams.csv").open(newline="") as stream:
        for row in csv.DictReader(stream):
            csv_panels[row["message"]].append(row)
    bodies, sites, count = {}, {}, Counter()
    for panel in ORDER:
        name = {"E": "east", "W": "west"}[panel[0]] + panel[1]
        message = payload[name]
        pupil = {(g["row"], g["x2"]): g["orientation"] for g in message["glyphs"]}
        assert len(pupil) == len(message["glyphs"]) and len(message["rows"]) % 2 == 0
        assert pupil == {
            (row, 2 * col + row % 2): direction
            for row, line in enumerate(message["rows"]) for col, direction in enumerate(line)
        }
        used, glyphs, coordinates = set(), [], []
        for upper in range(0, len(message["rows"]), 2):
            for c in range(len(message["rows"][upper])):
                x = 2 * c
                if c % 3 == 0:
                    vertices = ((upper, x), (upper, x + 2), (upper + 1, x + 1))
                    kind = "up"
                elif c % 3 == 2:
                    vertices = ((upper + 1, x + 1), (upper + 1, x - 1), (upper, x))
                    kind = "down"
                else:
                    continue
                assert used.isdisjoint(vertices)
                used.update(vertices)
                digits = "".join(str(pupil[v]) for v in vertices)
                label = int(digits, 5)
                index = len(glyphs)
                row = csv_panels[name][index]
                trace = message["trigrams"][index]
                assert (row["index"], row["row_pair"], row["type"], row["digits_base5"], row["value"]) == (
                    str(index), str(upper // 2), kind, digits, str(label)
                )
                assert list(vertices) == [(y, 2 * col + y % 2) for y, col in trace["coordinates"]]
                assert (trace["index"], trace["row_pair"], trace["type"], trace["value"]) == (
                    index, upper // 2, kind, label
                )
                assert list(map(int, digits)) == trace["digits"]
                glyphs.append(label)
                coordinates.append(vertices)
        assert used == pupil.keys()
        assert len(glyphs) == len(csv_panels[name]) and glyphs == message["values"]
        assert glyphs[1] == 66
        count.update({"native_pupils": len(used), "physical_trigrams": len(glyphs)})
        bodies[panel], sites[panel] = glyphs[1:], coordinates[1:]
    return bodies, sites, count


def catalogue():
    path = ROOT / "notes/EYE_PASSAGE_CONTEXT_ATLAS_20261029.md"
    rows = []
    for line in path.read_text().splitlines():
        fields = line.split("|")
        if len(fields) < 4 or "[" not in fields[2] or not re.fullmatch(r" P\d\d ", fields[1]):
            continue
        bounds = [
            (panel, int(first), int(last))
            for token in fields[2].split("/")
            for panel, first, last in [re.findall(r"[EW]\d|\d+", token)]
        ]
        rows.append((fields[1].strip(), bounds))
    assert len(rows) == 18
    return rows


def fit(bodies):
    seen = defaultdict(list)
    counts = Counter()
    locations = []
    for panel in ORDER[:6]:
        for j in range(24, len(bodies[panel])):
            label = bodies[panel][j]
            counts[label] += 1
            if j < len(bodies[panel]) - 2:
                context = tuple(bodies[panel][j + k] for k in (1, 2))
                seen[context].append(label)
                locations.append((label, context))
    ranks, before = [], 0
    for label, count in sorted(counts.items()):
        if not 2 <= count <= 8:
            continue
        choices = []
        for context, predecessors in seen.items():
            yes = predecessors.count(label)
            no = len(predecessors) - yes
            if yes and no:
                choices.append((-yes, context, no))
        before += len(choices)
        for negated, context, no in sorted(choices)[:4]:
            ranks.append((-negated, label, context, no))
    ranks.sort(key=lambda row: (-row[0], row[1], row[2]))
    menu = [[m, list(pair), n, no] for n, m, pair, no in ranks]
    marker = menu[0][0] if menu else None
    return {
        "marker": marker, "pairs": [pair for m, pair, *_ in menu if m == marker],
        "menu": menu, "before_per_marker_cap": before,
        "rare_labels": sum(2 <= n <= 8 for n in counts.values()),
        "suffix_counts": [[m, n] for m, n in sorted(counts.items())],
        "opportunities": len(locations),
    }


def pooled_counts(bodies, marker, targets):
    by_panel = {}
    for panel in ORDER[6:]:
        seq = bodies[panel]
        indices = range(24, len(seq) - 2)
        marker_idx = {i for i in indices if seq[i] == marker}
        context_idx = {i for i in indices if tuple(seq[i + 1:i + 3]) in targets}
        by_panel[panel] = [len(context_idx & marker_idx), len(marker_idx),
                           len(context_idx - marker_idx), len(indices) - len(marker_idx)]
    return list(map(sum, zip(*by_panel.values()))), by_panel


def verify_context(bodies, trained, seed, receipt):
    marker = trained["marker"]
    if marker is None:
        assert receipt is None
        return False
    targets = {tuple(pair) for pair in trained["pairs"]}
    pooled, by_panel = pooled_counts(bodies, marker, targets)
    h, n, other_h, other_n = pooled
    N = n + other_n
    exact_num = sum(
        comb(h + other_h, x) * comb(N - h - other_h, n - x)
        for x in range(n + 1) if h <= x <= h + other_h and n - x <= N - h - other_h
    )
    exact_den = comb(N, n)
    assert receipt["pooled"] == pooled and receipt["hypergeom_tail"] == [exact_num, exact_den]
    if "by_panel" in receipt:
        assert receipt["by_panel"] == by_panel
    rng = Random(seed)
    histogram = Counter()
    attempts = 0
    for _ in range(399):
        trial = {}
        for panel in ORDER[6:]:
            sequence = bodies[panel]
            rest = list(sequence[24:])
            while True:
                attempts += 1
                rng.shuffle(rest)
                candidate = list(sequence[:24]) + rest
                if all(candidate[i - 1] != candidate[i] for i in range(24, len(candidate))):
                    break
            assert Counter(candidate[24:]) == Counter(sequence[24:])
            trial[panel] = candidate
        totals, _ = pooled_counts(trial, marker, targets)
        histogram[tuple(totals)] += 1
    excess = sum(multiplicity for (hits, opp, _, _), multiplicity in histogram.items()
                 if Fraction(hits, opp or 1) >= Fraction(h, n or 1))
    assert receipt["shuffle_tail"] == [1 + excess, 400]
    attempt_key = "null_attempts" if "null_attempts" in receipt else "shuffle_attempts"
    assert receipt[attempt_key] == attempts
    if "null_histogram" in receipt:
        assert receipt["null_histogram"] == [[list(k), v] for k, v in sorted(histogram.items())]
    return bool(n and other_n and h * other_n > other_h * n
                and Fraction(exact_num, exact_den) <= Fraction(1, 20)
                and Fraction(excess + 1, 400) <= Fraction(1, 20))


def full_edges(left, right):
    assert len(left) == len(right)
    arrows = frozenset(zip(left, right))
    for a, b in arrows:
        for c, d in arrows:
            assert (a == c) == (b == d)
    return arrows


def window(bodies, bounds, direction, width=8):
    endpoints = []
    for panel, low, high in bounds:
        current = bodies[panel]
        if direction == "left":
            positions = range(max(0, low - width), low)
            endpoints.append([(i, current[i]) for i in reversed(positions)])
        else:
            positions = range(high, min(high + width, len(current)))
            endpoints.append([(i, current[i]) for i in positions])
    return endpoints


def matched_positions(left, right, edges, deleted=None):
    zipped = zip(*(cell_iterator(current, side, deleted) for side, current in enumerate((left, right))))
    aligned = []
    for (i, glyph), (j, other) in zipped:
        if (glyph, other) not in edges:
            break
        aligned.append((i, j))
    return aligned


def cell_iterator(cells, side, deleted):
    return (cell for cell in cells if (side, cell[0]) != deleted)


def structure(bodies, rows, marker, targets, editable, coordinates=None):
    reports = []
    counts = Counter()
    witnesses = []
    for row, bounds in rows:
        core = [bodies[panel][lo:hi] for panel, lo, hi in bounds]
        edges = full_edges(*core)
        counts.update({"core_arrows": len(edges), "core_cells": len(core[0]), "registrations": 1})
        for direction in ("left", "right"):
            endpoints = window(bodies, bounds, direction)
            baseline = len(matched_positions(*endpoints, edges))
            for side, (panel, lo, hi) in enumerate(bounds):
                if panel not in editable:
                    continue
                seq = bodies[panel]
                options, winners = {}, {}
                for index, _ in endpoints[side]:
                    kept = matched_positions(*endpoints, edges, (side, index))
                    counts["raw_masks"] += 1
                    counts[f"raw_{direction}"] += 1
                    here = [aligned[side] for aligned in kept]
                    can_pass = any((i > index) == (direction == "right") and i != index
                                   for i in here)
                    max_achievable = min(len(endpoints[side]) - 1, len(endpoints[1 - side]))
                    last_possible = [
                        p for p, _ in endpoints[side] if p != index
                    ][:max_achievable]
                    if max_achievable < baseline + 2 or not last_possible:
                        continue
                    if not ((last_possible[-1] > index) == (direction == "right")):
                        continue
                    options[index] = here
                    if can_pass and len(kept) - baseline >= 2:
                        winners[index] = len(kept) - baseline
                        counts[f"wins_{direction}"] += 1
                        if coordinates:
                            witnesses.append({
                                "row": row, "panel": panel, "direction": direction,
                                "index": index, "raw_index": index + 1, "glyph": seq[index],
                                "pupils": coordinates[panel][index], "aligned_body_positions": kept,
                            })
                nominated = []
                hits = []
                for index, kept in options.items():
                    if index < 24 or index + 2 >= len(seq) or seq[index] != marker:
                        continue
                    after = list(seq[index + 1:index + 3])
                    nominated.append([index, after])
                    if tuple(after) not in targets:
                        continue
                    hits.append({
                        "index": index, "pair": after, "marker_gain": winners.get(index, 0),
                        "predecessor_gain": winners.get(index - 1, 0) if index - 1 in options else None,
                        "pair_in_verified_extension": set(range(index + 1, index + 3))
                        <= (set(kept) | set(range(lo, hi))),
                    })
                reports.append({
                    "row": row, "panels": sorted(b[0] for b in bounds), "direction": direction,
                    "endpoint": panel, "baseline": baseline, "eligible": len(options),
                    "gains": [[k, v] for k, v in sorted(winners.items())],
                    "marker_sites": nominated, "hits": hits,
                })
    return reports, counts, witnesses


def verify_summary(rows, summary):
    trials = [(tuple(row["panels"]), row["endpoint"], hit)
              for row in rows for hit in row["hits"]]
    positives = [(pair, panel, hit["index"]) for pair, panel, hit in trials if hit["marker_gain"]]
    paired = [hit for _, _, hit in trials if hit["predecessor_gain"] is not None]
    arbitrary_good, arbitrary_n = [
        sum(get(row) for row in rows if row["hits"])
        for get in (lambda row: len(row["gains"]), lambda row: row["eligible"])
    ]
    distinct_successes = any(
        first[0] != second[0] and first[1:] != second[1:]
        for first in positives for second in positives
    )
    expected = {
        "marker_trials": len(trials), "marker_calls": len(positives),
        "unique_marker_sites": len({(panel, hit["index"]) for _, panel, hit in trials}),
        "distinct_success_pairs": len({pair for pair, _, _ in positives}),
        "arbitrary_trials": arbitrary_n, "arbitrary_calls": arbitrary_good,
        "arbitrary_all_trials": sum(row["eligible"] for row in rows),
        "arbitrary_all_calls": sum(len(row["gains"]) for row in rows),
        "predecessor_trials": len(paired),
        "predecessor_calls": sum(bool(hit["predecessor_gain"]) for hit in paired),
        "paired_marker_calls": sum(bool(hit["marker_gain"]) for hit in paired),
        "two_distinct_pair_and_site": distinct_successes,
    }
    passes = distinct_successes and Fraction(len(positives), len(trials) or 1) > Fraction(
        arbitrary_good, arbitrary_n or 1
    ) and (not paired or expected["paired_marker_calls"] > expected["predecessor_calls"])
    assert summary == {**expected, "passes": passes}
    return passes


def verify_edit(packet, edit, bodies, arm):
    name = edit["row"]
    bounds = next(bounds for row, bounds in CONTROL_ROWS if row == name)
    side, direction = edit["tag_side"], edit["direction"]
    panel, index = edit["tagged_panel"], edit["edit_index"]
    marker_index = edit["marker_index"]
    sequence = bodies[panel]
    assert sequence[index] == edit["carrier_inserted"] and sequence[marker_index] == packet["marker"]
    if arm != "ordinary":
        assert sequence[marker_index + 1:marker_index + 3] == packet["pair"]
    if arm == "predecessor":
        assert index == marker_index - 1
    else:
        assert index == marker_index
    chart = dict(edit["chart"])
    inverse = {v: k for k, v in chart.items()}
    assert len(chart) == len(inverse) == 16
    core = [bodies[p][a:b] for p, a, b in bounds]
    assert dict(zip(core[side], core[1 - side])) == chart
    assert dict(zip(core[1 - side], core[side])) == inverse
    endpoints = window(bodies, bounds, direction)
    tagged = endpoints[side]
    clean = edit["clean_flank"]
    inserted = next(i for i, (pos, _) in enumerate(tagged) if pos == index)
    encoded = clean[:inserted] + [edit["carrier_inserted"]] + clean[inserted:]
    assert [g for _, g in tagged] == encoded[:8]
    assert [g for _, g in endpoints[1 - side]] == [chart[g] for g in clean[:8]]
    for (pos, left), (_, right) in zip(cell_iterator(tagged, side, (side, index)), endpoints[1 - side]):
        assert chart[left] == right and inverse[right] == sequence[pos]


def controls():
    receipt = json.loads((OUT / "controls.json").read_text())
    path = ROOT / receipt["packet"]["path"]
    raw = path.read_bytes()
    assert len(raw) == receipt["packet"]["bytes"]
    assert hashlib.sha256(raw).hexdigest() == receipt["packet"]["sha256"]
    counts = Counter()
    arm_calls = Counter()
    for line, case_result in zip(raw.splitlines(), receipt["cases"]):
        packet = json.loads(line)
        case = packet["case"]
        assert case == case_result["case"] == counts["packets"]
        counts["packets"] += 1
        trained = fit(packet["training"])
        selected = trained["marker"] == packet["marker"] and trained["pairs"] == [packet["pair"]]
        assert selected == case_result["correct_selection"]
        for arm, view in packet["arms"].items():
            bodies = {**packet["training"], **view["holdout"]}
            assert all(all(a != b for a, b in zip(seq, seq[1:])) for seq in bodies.values())
            for edit in view["expected_edits"]:
                verify_edit(packet, edit, bodies, arm)
                counts["true_edits_replayed"] += 1
            replay, new_counts, _ = structure(
                bodies, CONTROL_ROWS, trained["marker"], set(map(tuple, trained["pairs"])), ORDER[6:]
            )
            counts.update(new_counts)
            report = case_result["arms"][arm]
            enrichment = verify_context(bodies, trained, 196213702 + case, report)
            structure_pass = verify_summary(replay, report["extension"])
            assert report["call"] == (enrichment and structure_pass)
            arm_calls[arm] += report["call"]
            planted = {(edit["tagged_panel"], edit["edit_index"]) for edit in view["expected_edits"]}
            true_found = {
                (r["endpoint"], hit["index"]) for r in replay for hit in r["hits"]
                if hit["marker_gain"] and (r["endpoint"], hit["index"]) in planted
            }
            assert report["true_extension_sites"] == [list(site) for site in sorted(true_found)]
            if arm == "collision":
                correct = bool(selected and report["call"] and len(true_found) >= 2)
                assert correct == case_result["collision_correct_call"]
                counts["correct_calls"] += correct
    assert counts["packets"] == len(raw.splitlines()) == len(receipt["cases"]) == 24
    assert dict(arm_calls) == receipt["calls"]
    assert counts["correct_calls"] == receipt["correct_collision_calls"]
    assert receipt["qualified"] == (
        counts["correct_calls"] >= 18 and all(arm_calls[arm] <= 2 for arm in ("ordinary", "predecessor"))
    )
    return {"counts": counts, "calls": arm_calls}


def eye():
    expected = json.loads((OUT / "eye.json").read_text())
    bodies, coordinates, count = physical_sheet()
    rows = catalogue()
    training = fit(bodies)
    assert training == expected["training"]
    targets = set(map(tuple, training["pairs"]))
    replay, halo_counts, witnesses = structure(
        bodies, rows[5:], training["marker"], targets, ORDER[6:], coordinates
    )
    assert replay == expected["halos"]
    assert verify_summary(replay, expected["extension"]) == expected["extension"]["passes"]
    verify_summary([r for r in replay if all(p in ORDER[6:] for p in r["panels"])],
                   expected["extension_holdout_only"])
    context_pass = verify_context(bodies, training, 196213602, expected["enrichment"])
    assert expected["call"] == (context_pass and expected["extension"]["passes"])
    _, overlap, all_witnesses = structure(bodies, rows, None, set(), ORDER, coordinates)
    assert overlap["raw_right"] == 288 and overlap["wins_right"] == 0
    return {"wire": count, "w196": halo_counts, "all_atlas": overlap,
            "w196_witnesses": witnesses, "all_atlas_witnesses": all_witnesses}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("controls", "eye"))
    args = parser.parse_args()
    started = perf_counter()
    result = controls() if args.stage == "controls" else eye()
    (OUT / f"{args.stage}_replay.json").write_text(json.dumps(result, sort_keys=True) + "\n")
    print(json.dumps({**result, "seconds": perf_counter() - started}))


if __name__ == "__main__":
    main()
