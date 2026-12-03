"""Exhaust one-cell edits with increasingly permissive partial charts."""

from collections import Counter
import hashlib
import json
from random import Random
from time import perf_counter

from screen import HOLD, NULL_DRAWS, ROOT, halo_indices, no_double, read_eyes, registration, write_receipt


WIDTHS = (8, 12, 16)
ALLOWANCES = (0, 1, None)
SEED = 196213604
CAP = 100_000
BULK = ROOT / "generated/work_W196"


def geometry(bodies, rows, width, editable=HOLD):
    for row in rows:
        name, bounds = row
        forward, inverse = registration(bodies, row)
        pair = tuple(sorted(b[0] for b in bounds))
        for direction in ("left", "right"):
            positions = [halo_indices(bodies[p], a, b, direction, width) for p, a, b in bounds]
            flanks = tuple(tuple((i, bodies[p][i]) for i in pos)
                           for (p, _, _), pos in zip(bounds, positions))
            yield name, pair, bounds, direction, forward, inverse, flanks, editable


def compatibility(left, right, forward, inverse):
    new_forward, new_inverse, seen = {}, {}, set()
    steps = []
    blocker = ("end",)
    for (i, glyph), (j, other) in zip(left, right):
        fixed_other = forward.get(glyph)
        next_other = new_forward.get(glyph, fixed_other)
        next_glyph = new_inverse.get(other, inverse.get(other))
        forward_conflict = next_other is not None and next_other != other
        inverse_conflict = next_glyph is not None and next_glyph != glyph
        if forward_conflict or inverse_conflict:
            blocker = ("conflict", i, j, glyph, other, forward_conflict, inverse_conflict)
            break
        if fixed_other is not None:
            seen.add((glyph, other))
        elif next_other is None:
            new_forward[glyph] = other
            new_inverse[other] = glyph
        steps.append((i, j, glyph, other, len(seen), len(new_forward)))
    return steps, blocker


def cap_prefix(steps, blocker, allowance):
    if allowance is not None:
        for length, step in enumerate(steps):
            if step[-1] > allowance:
                return length, ("fresh_limit", *step[:4])
    return len(steps), blocker


def search(bodies, rows, details=False):
    h = hashlib.sha256()
    summaries = []
    witnesses = []
    for width in WIDTHS:
        grouped = {cap: {"wins": 0, "max_inherited": 0, "max_prefix": 0, "prefix_histogram": Counter(),
                         "mask_count": 0, "pairs": set(), "sites": set()} for cap in ALLOWANCES}
        for name, pair, bounds, direction, forward, inverse, flanks, editable in geometry(bodies, rows, width):
            steps, blocker = compatibility(*flanks, forward, inverse)
            baseline = {cap: cap_prefix(steps, blocker, cap)[0] for cap in ALLOWANCES}
            for side, (panel, _, _) in enumerate(bounds):
                if panel not in editable:
                    continue
                own = flanks[side]
                for offset, (index, _) in enumerate(own):
                    changed = list(flanks)
                    changed[side] = own[:offset] + own[offset + 1:]
                    repaired, obstruction = compatibility(*changed, forward, inverse)
                    for cap in ALLOWANCES:
                        length, first_stop = cap_prefix(repaired, obstruction, cap)
                        known = repaired[length - 1][-2] if length else 0
                        new = repaired[length - 1][-1] if length else 0
                        win = length >= baseline[cap] + 2 and length > offset and known >= 2
                        record = (width, name, direction, panel, index, cap, baseline[cap],
                                  length, known, new, first_stop, win)
                        h.update(repr(record).encode() + b"\n")
                        summary = grouped[cap]
                        summary["mask_count"] += 1
                        summary["max_inherited"] = max(summary["max_inherited"], known)
                        summary["max_prefix"] = max(summary["max_prefix"], length)
                        summary["prefix_histogram"][length] += 1
                        if win:
                            summary["wins"] += 1
                            summary["pairs"].add(pair)
                            summary["sites"].add((panel, index))
                            if details:
                                witnesses.append({
                                    "record": record, "extension": repaired[:length], "pair": pair,
                                })
        for cap, summary in grouped.items():
            summary["pairs"] = sorted(summary["pairs"])
            summary["sites"] = sorted(summary["sites"])
            summaries.append({"width": width, "cap": cap, **summary})
    return {
        "sha256": h.hexdigest(), "settings": summaries, "witnesses": witnesses,
        "statistic": max(len(s["pairs"]) for s in summaries),
    }


def lock_indices(bodies, rows):
    locked = {panel: set(range(24)) for panel in HOLD}
    for _, bounds in rows:
        for panel, start, end in bounds:
            if panel in locked:
                locked[panel].update(range(start, end))
    return {p: sorted(set(range(len(bodies[p]))) - locked[p]) for p in HOLD}


def permute_free(body, sites, rng):
    glyphs = [body[i] for i in sites]
    for attempt in range(1, CAP + 1):
        rng.shuffle(glyphs)
        packet = list(body)
        for index, value in zip(sites, glyphs):
            packet[index] = value
        if no_double(packet):
            return packet, attempt
    raise TimeoutError("A geometry packet reached the frozen rejection cap")


def main():
    begun = perf_counter()
    bodies, rows = read_eyes()
    observed = search(bodies, rows[5:], details=True)
    free = lock_indices(bodies, rows)
    max_halo_sites = set()
    for _, _, bounds, _, _, _, flanks, _ in geometry(bodies, rows[5:], max(WIDTHS)):
        for (panel, _, _), cells in zip(bounds, flanks):
            if panel in HOLD:
                max_halo_sites.update((panel, i) for i, _ in cells)
    rng = Random(SEED)
    null_totals = Counter()
    attempts_total = Counter()
    BULK.mkdir(parents=True, exist_ok=True)
    path = BULK / "geometry_null.jsonl"
    unknown = None
    with path.open("w") as stream:
        for draw in range(NULL_DRAWS):
            packet = dict(bodies)
            try:
                for panel in HOLD:
                    packet[panel], attempts = permute_free(bodies[panel], free[panel], rng)
                    attempts_total[panel] += attempts
            except TimeoutError as error:
                unknown = str(error)
                break
            result = search(packet, rows[5:])
            null_totals[result["statistic"]] += 1
            stream.write(json.dumps({
                "draw": draw, "bodies": {p: packet[p] for p in HOLD},
                "sha256": result["sha256"], "statistic": result["statistic"],
            }, separators=(",", ":")) + "\n")
    receipt = {
        "observed": observed, "free_cells": {p: len(sites) for p, sites in free.items()},
        "unique_halo_cells": len(max_halo_sites),
        "free_halo_cells": sum(i in free[p] for p, i in max_halo_sites),
        "null_stats": sorted(null_totals.items()), "null_attempts": attempts_total,
        "bulk": {"path": str(path.relative_to(ROOT)), "bytes": path.stat().st_size,
                 "sha256": hashlib.sha256(path.read_bytes()).hexdigest()},
        "unknown": unknown,
        "tail": [1 + sum(n for k, n in null_totals.items() if k >= observed["statistic"]), 400]
        if unknown is None else None,
    }
    write_receipt("geometry.json", receipt)
    print(json.dumps({**receipt, "observed": {**observed, "witnesses": len(observed["witnesses"])},
                      "seconds": perf_counter() - begun}))


if __name__ == "__main__":
    main()
