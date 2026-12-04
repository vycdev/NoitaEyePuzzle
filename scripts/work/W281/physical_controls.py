#!/usr/bin/env python3
"""Exercise the primary scanner on real row geometry with an inserted glyph."""

import json
import random
from time import perf_counter

import inputs
import replay
from corpus import triangles
from screen import Frame, SOURCE, SPACES, compare, encoding, frames_for, utc


OUT = inputs.ROOT / "results/work/W281/physical_controls.json"
SEED = 281907
ROW_WIDTH = 39
ROW_PAIRS = 5


def build_rows(carrier):
    rows = [[-1] * ROW_WIDTH for _ in range(2 * ROW_PAIRS)]
    for i, glyph in enumerate(carrier):
        pair, inside = divmod(i, 2 * ROW_WIDTH // 3)
        block, down = divmod(inside, 2)
        upper = 2 * pair
        col = 3 * block
        if down:
            coordinates = ((upper + 1, col + 2), (upper + 1, col + 1), (upper, col + 2))
        else:
            coordinates = ((upper, col), (upper, col + 1), (upper + 1, col))
        digits = (glyph // 25, glyph // 5 % 5, glyph % 5)
        for (r, c), digit in zip(coordinates, digits):
            assert rows[r][c] == -1
            rows[r][c] = digit
    assert all(0 <= digit <= 4 for row in rows for digit in row)
    return rows


def observe(carrier, frame):
    rows = build_rows(carrier)
    primary = triangles(rows)[1:]
    separate = replay.physical_cells(rows)[1:]
    assert primary == separate
    assert [cell["value"] for cell in separate] == carrier[1:]
    positions = frame.positions()
    return primary, tuple(separate[i]["value"] for i in positions)


def control(spaces, marker_at_seam, rng):
    tags, head, tail = encoding(SOURCE, spaces, "tagged")
    seam = 77  # after three complete 26-trigram row pairs, on the body scale
    start = seam - head - int(not marker_at_seam)
    frame = Frame("E1", spaces, start, 1, head, tail)
    carrier = [i % 7 for i in range(ROW_PAIRS * 2 * ROW_WIDTH // 3)]
    draw = rng.sample(range(83), len(set(tags)) + 2)
    chart = dict(zip(dict.fromkeys(tags), draw))
    marker, mutant = draw[-2:]
    for target, tag in zip(frame.positions(), tags):
        carrier[target + 1] = chart[tag]
    carrier[frame.seam + 1] = marker
    phys, observed = observe(carrier, frame)
    seam_set = inputs.row_starts({"E1": phys})
    last_start = len(phys) - head - tail
    candidates = {"E1": {i: ["control"] for i in (start, start + 2, last_start)}}
    frames, _ = frames_for({"E1": phys}, candidates, seam_set)
    qualified = {(f.panel, f.spaces, f.start, f.gap) for f in frames}
    widths = {keep: encoding(SOURCE, keep, "tagged")[1:] for keep in SPACES}
    assert replay.placements({"E1": phys}, candidates, widths) == qualified
    assert ("E1", spaces, start, 1) in qualified
    assert ("E1", spaces, start + 2, 1) not in qualified
    assert ("E1", spaces, last_start, 0) in qualified
    assert ("E1", spaces, last_start, 1) not in qualified
    assert (phys[frame.seam - 1]["row_pair"] != phys[frame.seam]["row_pair"]) == marker_at_seam
    assert (phys[frame.seam]["row_pair"] != phys[frame.tail_start]["row_pair"]) != marker_at_seam
    assert phys[frame.seam]["value"] == marker
    fit = compare(tags, observed, head)
    assert fit.qualifies
    replay.check(tags, observed, head, fit)
    offset = fit.forecast[0]
    changed = frame.positions()[offset]
    carrier[changed + 1] = mutant
    mutant_phys, broken = observe(carrier, frame)
    failed = compare(tags, broken, head)
    assert failed.head_exact and failed.conflict[1] == offset
    replay.check(tags, broken, head, failed)
    return {
        "spaces": spaces,
        "marker_at_first_cell_of_new_row_pair": marker_at_seam,
        "start": start,
        "marker_at_body_cell": frame.seam,
        "marker_pupils": phys[frame.seam]["coordinates"],
        "mutation_at_body_cell": changed,
        "mutated_pupils": mutant_phys[changed]["coordinates"],
        "forecast_cells": len(fit.forecast),
        "forecast_tags": fit.forecast_tags,
    }


def main():
    begun = utc()
    clock = perf_counter()
    rng = random.Random(SEED)
    results = [control(spaces, before, rng) for spaces in SPACES for before in (False, True)]
    receipt = {"started_utc": begun, "ended_utc": utc(), "seed": SEED,
               "wall_seconds": perf_counter() - clock, "results": results}
    OUT.write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    print("W281 seam control passed four physical plants and four physical mutations", utc())


if __name__ == "__main__":
    main()
