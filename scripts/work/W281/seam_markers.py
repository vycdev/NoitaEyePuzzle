#!/usr/bin/env python3
"""Screen a nontext marker at each crossed physical row-pair seam."""

import argparse
from collections import Counter
from dataclasses import dataclass
from itertools import combinations, product
import json
import random
from time import perf_counter

import inputs
import replay
from physical_controls import ROW_PAIRS, ROW_WIDTH, build_rows
from restarts import ANCHOR, anchor_flags, check_anchor
from screen import DECOY_SEED, N_SHUFFLES, SOURCE, SPACES, compare, decoys, encoding, utc


ROW_SEED = 20261204286
PLANT_SEED = 281908
OUT = inputs.ROOT / "results/work/W281/seam_markers.json"


@dataclass(frozen=True)
class Placement:
    panel: str
    spaces: bool
    positions: tuple
    omitted: tuple


def masks(start, n, pairs, seams):
    eligible = [s for s in seams if start < s < start + n + len(seams)]
    for selected in product(*((None, (s - 1, s), (s, s)) for s in eligible)):
        chosen = tuple(item for item in selected if item is not None)
        skipped = tuple(sorted({pos for pos, _ in chosen}))
        if len(skipped) != len(chosen):
            continue
        end = start + n + len(skipped)
        if end > len(pairs) or (skipped and (skipped[0] <= start or skipped[-1] >= end - 1)):
            continue
        positions = tuple(i for i in range(start, end) if i not in skipped)
        represented = {pairs[i] for i in positions}
        if all(pairs[s - 1] in represented and pairs[s] in represented for _, s in chosen):
            yield positions, skipped


def alternate_masks(start, n, pairs, seams):
    for end in range(start + n, min(len(pairs), start + n + len(seams)) + 1):
        on_boundary = sorted({i for seam in seams if start < seam < end
                              for i in (seam - 1, seam) if start < i < end - 1})
        for skipped in combinations(on_boundary, end - start - n):
            positions = tuple(i for i in range(start, end) if i not in skipped)
            present = {pairs[i] for i in positions}
            valid = [[seam for seam in seams if i in (seam - 1, seam)
                      and pairs[seam - 1] in present and pairs[seam] in present]
                     for i in skipped]
            if any(len(set(used)) == len(skipped) for used in product(*valid)):
                yield positions, skipped


def layout(physical, widths):
    placements = []
    for panel, cells in physical.items():
        pairs = tuple(cell["row_pair"] for cell in cells)
        seams = [i for i in range(1, len(pairs)) if pairs[i - 1] != pairs[i]]
        for spaces, n in widths.items():
            for start in range(inputs.MASK, len(cells) - n + 1):
                settings = set(masks(start, n, pairs, seams))
                assert settings == set(alternate_masks(start, n, pairs, seams))
                placements.extend(Placement(panel, spaces, positions, skipped)
                                  for positions, skipped in sorted(settings))
    return placements


def qualify(forms, widths):
    rng = random.Random(PLANT_SEED)
    checked = 0
    for spaces, nmarkers, first_side in product(SPACES, (2, 3), (-1, 0)):
        tags, cut, _ = forms[spaces]
        start = 44
        skipped = tuple(s + (first_side if i % 2 == 0 else -1 - first_side)
                        for i, s in enumerate((51, 77, 103)[:nmarkers]))
        positions = tuple(i for i in range(start, start + len(tags) + nmarkers) if i not in skipped)
        carrier = [i % 7 for i in range(ROW_PAIRS * 2 * ROW_WIDTH // 3)]
        draw = rng.sample(range(83), len(set(tags)) + 1)
        chart, unused = dict(zip(dict.fromkeys(tags), draw)), draw[-1]
        for i, tag in zip(positions, tags):
            carrier[i + 1] = chart[tag]
        physical = replay.physical_cells(build_rows(carrier))[1:]
        placements = layout({"E1": physical}, widths)
        assert Placement("E1", spaces, positions, skipped) in placements
        glyphs = tuple(physical[i]["value"] for i in positions)
        fit = compare(tags, glyphs, cut)
        assert fit.qualifies
        replay.check(tags, glyphs, cut, fit)
        change = fit.forecast[0]
        carrier[positions[change] + 1] = unused
        broken_rows = replay.physical_cells(build_rows(carrier))[1:]
        broken = tuple(broken_rows[i]["value"] for i in positions)
        invalid = compare(tags, broken, cut)
        assert invalid.head_exact and invalid.conflict[1] == change
        replay.check(tags, broken, cut, invalid)
        checked += 1
    return checked


def by_row_range(physical):
    return {p: [0] + sorted(inputs.row_starts({p: cells})[p]) + [len(cells)]
            for p, cells in physical.items()}


def shuffle_rows(bodies, bounds, rng):
    packet = {}
    for panel, body in bodies.items():
        endpoints = bounds[panel]
        shuffled = list(body)
        for a, b in zip(endpoints, endpoints[1:]):
            first = max(inputs.MASK, a + 1)
            if first >= b - 1:
                continue
            movable = list(body[first:b - 1])
            while True:
                rng.shuffle(movable)
                candidate = [body[first - 1]] + movable + [body[b - 1]]
                if all(x != y for x, y in zip(candidate, candidate[1:])):
                    break
            shuffled[first:b - 1] = movable
        draw = tuple(shuffled)
        assert draw[:inputs.MASK] == body[:inputs.MASK]
        assert all(x != y for x, y in zip(draw, draw[1:]))
        for a, b in zip(endpoints, endpoints[1:]):
            assert (draw[a], draw[b - 1]) == (body[a], body[b - 1])
            assert Counter(draw[a:b]) == Counter(body[a:b])
        packet[panel] = draw
    return packet


def run_menu(placements, bodies, forms, *, audit=False):
    results = Counter()
    shapes = Counter()
    exact = []
    for frame in placements:
        body = bodies[frame.panel]
        first = tuple(body[i] for i in frame.positions[:len(ANCHOR)])
        flags = anchor_flags(first)
        if audit:
            check_anchor(first, flags)
        results["frames"] += 1
        shapes[len(frame.omitted)] += 1
        if not flags[2]:
            continue
        results["anchor"] += 1
        tags, cut, _ = forms[frame.spaces]
        glyphs = tuple(body[i] for i in frame.positions)
        assert tags[:len(ANCHOR)] == tuple((char, 0) for char in ANCHOR)
        fit = compare(tags, glyphs, cut)
        replay.check(tags, glyphs, cut, fit)
        results["head"] += fit.head_exact
        results["exact"] += fit.conflict is None
        results["qualified"] += fit.qualifies
        if fit.conflict is None:
            exact.append({**vars(frame), "forecast": len(fit.forecast), "tags": fit.forecast_tags,
                          "qualified": fit.qualifies})
    return results, shapes, exact


def prepare(source):
    return {s: encoding(source, s, "tagged") for s in SPACES}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--preflight", action="store_true", help="run only target-free sanity checks")
    args = parser.parse_args()
    begun = utc()
    timer = perf_counter()
    forms = prepare(SOURCE)
    widths = {s: len(form[0]) for s, form in forms.items()}
    plants = qualify(forms, widths)
    if args.preflight:
        print(f"W281 multiple-seam preflight passed {plants} physical plants", utc())
        return
    receipts, messages, atlas, physical = inputs.load()
    _, checked, _ = replay.coordinates(messages, atlas)
    assert physical == checked
    bodies = {p: tuple(cell["value"] for cell in cells) for p, cells in checked.items()}
    bounds = by_row_range(checked)
    placements = layout(checked, widths)
    tally, shapes, matches = run_menu(placements, bodies, forms, audit=True)
    original = json.loads((inputs.ROOT / "results/work/W281/primary.json").read_text(encoding="utf-8"))
    assert original["inputs"] == receipts
    zero = {(f.panel, f.spaces, f.positions[0]) for f in placements if not f.omitted}
    for row in original["eye_trials"]:
        if row["law"] == "tagged" and row["gap"] == 0:
            panel, spaces, head, tail = row["panel"], row["spaces"], row["head"], row["tail"]
            assert (panel, spaces, head[0]) in zero
            tags, cut, _ = forms[spaces]
            fit = compare(tags, bodies[panel][head[0]:tail[1]], cut)
            assert fit.head_exact == row["head_exact"] and fit.qualifies == row["qualified"]
            assert (fit.conflict is None) == (row["first_conflict"] is None)

    decoy_rng = random.Random(DECOY_SEED)
    row_rng = random.Random(ROW_SEED)
    source_null = [run_menu(placements, bodies, prepare(s))[0] for s, _ in decoys(decoy_rng)]
    row_null = [run_menu(placements, shuffle_rows(bodies, bounds, row_rng), forms)[0]
                for _ in range(N_SHUFFLES)]
    tails = {label: (1 + sum(r["qualified"] >= tally["qualified"] for r in results))
             / (len(results) + 1)
             for label, results in (("source", source_null), ("row", row_null))}
    report = {
        "started_utc": begun, "ended_utc": utc(), "wall_seconds": perf_counter() - timer,
        "inputs": receipts, "plant_seed": PLANT_SEED, "plants": plants,
        "eye_counts": tally, "skip_histogram": shapes, "eye_matches": matches,
        "source_null": source_null, "source_seed": DECOY_SEED,
        "row_null": row_null, "row_seed": ROW_SEED, "tails": tails,
    }
    OUT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({key: report[key] for key in ("plants", "eye_counts", "skip_histogram", "tails",
                                                   "wall_seconds")}, indent=2))


if __name__ == "__main__":
    main()
