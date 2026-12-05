"""Check all fixed numeric advances at the W343 literals' native starts."""

import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
from random import Random
from time import perf_counter

import replay
import run
import screen


SEED = 343226603
TITLE, PREAMBLE = screen.normalize(screen.LITERALS)


def geometry(panel):
    end = 1 + len(TITLE)
    native = [t for t in range(1, len(panel) - len(PREAMBLE))
              if panel[t + 1].row_pair > panel[t].row_pair]
    bare = {"bare/frame": 1, "bare/after-title": end}
    bare.update((f"bare/seam-{k}", t) for k, t in enumerate(native, 1) if t not in bare.values())
    linked = {"linked/immediate": end}
    linked.update((f"linked/seam-{k}", t)
                  for k, t in enumerate((x for x in native if x >= end), 1)
                  if t != end)
    return {"title": (("issuer", 1, TITLE),), **{
        name: (("preamble", t, PREAMBLE),) for name, t in bare.items()
    }, **{
        name: (("issuer", 1, TITLE), ("preamble", t, PREAMBLE)) for name, t in linked.items()
    }}


def verify_geometry(panel, fields):
    pair_lengths = list(Counter(x.row_pair for x in panel).values())
    starts = set()
    raw = 0
    for length in pair_lengths:
        if raw > 1 and raw + len(PREAMBLE) <= len(panel):
            starts.add(raw - 1)
        raw += length
    assert raw == len(panel)
    bare = {spans[-1][1] for kind, spans in fields.items() if kind.startswith("bare")}
    linked = {spans[-1][1] for kind, spans in fields.items() if kind.startswith("linked")}
    end = 1 + len(TITLE)
    assert bare == starts | {1, end}
    assert linked == {t for t in starts if t >= end} | {end}


def points(panel, panel_index, fields):
    return tuple(
        screen.Evidence(panel_index, cell, kind, letter, panel[cell + 1].glyph, panel[cell + 1].glyph)
        for kind, start, text in fields
        for cell, letter in enumerate(text, start)
    )


def corrected(rows, step):
    return tuple(row._replace(rank=(row.glyph - step * row.cell) % screen.SIZE) for row in rows)


def repeated_pairs(rows):
    for j, current in enumerate(rows):
        for prior in rows[:j]:
            if prior.letter == current.letter and (current.cell - prior.cell) % screen.SIZE:
                yield prior, current


def solve(rows, alphabet):
    enumeration = {}
    for step in range(screen.SIZE):
        chart, _ = screen.fit(corrected(rows, step))
        if chart is not None:
            enumeration[step] = chart
    anchor, repeat = next(repeated_pairs(rows))
    forced = (repeat.glyph - anchor.glyph) * pow(repeat.cell - anchor.cell, -1, screen.SIZE) % screen.SIZE

    # In the independent route, rotate the alphabet and compare first occurrences.
    rotations = replay.rotation_views(alphabet, max(row.cell for row in rows) + 1, forced)
    rotated_rows = tuple(row._replace(rank=rotations[row.cell].index(row.glyph)) for row in rows)
    first_failure = replay.first_difference(rotated_rows)
    direct, direct_failure = screen.fit(corrected(rows, forced))
    assert first_failure == direct_failure
    if first_failure is None:
        replay.roundtrip(rotated_rows, rotations)
        assert enumeration == {forced: direct}
    else:
        assert not enumeration
    return enumeration, forced, first_failure, (anchor, repeat)


def controls(packet, physical, alphabet, coordinates, shapes):
    rng = Random(SEED)
    groups = {prefix: [
        (i, name, fields) for i, panel in enumerate(packet)
        for name, fields in geometry(panel).items() if name.startswith(prefix)
    ] for prefix in ("bare/", "linked/")}
    results = []
    for k in range(48):
        group = groups["bare/" if k % 2 == 0 else "linked/"]
        index, name, fields = group[(k * 7 + k // 2) % len(group)]
        step = (31 * k + 7) % screen.SIZE
        symbols = sorted({c for _, _, text in fields for c in text})
        chart = dict(zip(symbols, rng.sample(range(screen.SIZE), len(symbols))))
        observed = run.filler(rng, alphabet, len(packet[index]), {1: 66})
        for _, start, text in fields:
            for t, letter in enumerate(text, start):
                observed[t + 1] = alphabet[(chart[letter] + step * t) % screen.SIZE]
        planted = replay.reconstitute(physical[index], observed, coordinates[index], shapes[index])
        rows = points(planted, index, fields)
        actual, forced, failure, pair = solve(rows, alphabet)
        assert actual == {step: tuple(sorted(chart.items()))}
        assert forced == step and failure is None
        corrupt = next(end for start, end in repeated_pairs(rows) if start.letter != pair[0].letter)
        spare = next(r for r in range(screen.SIZE) if r not in chart.values())
        observed[corrupt.cell + 1] = alphabet[(spare + step * corrupt.cell) % screen.SIZE]
        damaged = replay.reconstitute(physical[index], observed, coordinates[index], shapes[index])
        false, forced_after, failure, _ = solve(points(damaged, index, fields), alphabet)
        assert not false and forced_after == step and failure
        results.append({
            "case": k, "panel": screen.SHORT_NAMES[index], "geometry": name, "slope": step,
            "corrupt_body_cell": corrupt.cell, "scored_cells": len(rows),
        })
    return results


def shared_survivors(all_rows, alphabet):
    geometry_names = sorted(set(name for placements in all_rows for name in placements) - {"title"})
    out = []
    for geometry_name in geometry_names:
        for step in range(screen.SIZE):
            trained = [placements.get(geometry_name, {}).get(step) for placements in all_rows[:6]]
            if any(rows is None for rows in trained):
                continue
            training = corrected(sum(trained, ()), step)
            chart, _ = screen.fit(training)
            rotations = replay.rotation_views(alphabet, max(row.cell for row in training) + 1, step)
            assert (chart is None) == (replay.first_difference(training) is not None)
            if chart is None:
                continue
            replay.roundtrip(training, rotations)
            held = []
            for index in range(6, len(all_rows)):
                local = all_rows[index].get(geometry_name, {}).get(step)
                if local is None:
                    continue
                prepared = corrected(local, step)
                outcome = screen.holdout(prepared, training, chart, screen.Setting(False, False, step), alphabet)
                assert outcome["qualifies"] == (replay.first_difference(training + prepared) is None)
                if outcome["qualifies"]:
                    held.append(screen.SHORT_NAMES[index])
            out.append({"geometry": geometry_name, "slope": step, "qualified_holdouts": held})
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--started-utc", required=True)
    args = parser.parse_args()
    clock = perf_counter()
    protocol = run.NOTE.read_text(encoding="utf-8").split("### Follow-up 1 — ", 1)[1]
    protocol = protocol.split("\n### Follow-up 1 outcome", 1)[0]
    packet = screen.load_csv()
    physical, coordinates, shapes = replay.load_physical()
    assert packet == physical
    alphabet = tuple(sorted({tri.glyph for panel in packet for tri in panel[1:]}))
    assert alphabet == tuple(range(screen.SIZE))
    qualified = controls(packet, physical, alphabet, coordinates, shapes)

    records = []
    kept = []
    for index, panel in enumerate(packet):
        fields_by_name = geometry(panel)
        verify_geometry(physical[index], fields_by_name)
        kept_panel = {}
        for name, fields in fields_by_name.items():
            direct = points(panel, index, fields)
            assert direct == points(physical[index], index, fields)
            possible, forced, conflict, anchor = solve(direct, alphabet)
            if possible:
                kept_panel[name] = {step: direct for step in possible}
            coordinates_pair = run.with_coordinates(("slope-forcing-pair", *anchor), coordinates)
            records.append({
                "panel": screen.SHORT_NAMES[index],
                "geometry": name,
                "body_spans": [(kind, start, start + len(text)) for kind, start, text in fields],
                "forced_advance": forced,
                "advance_anchor": coordinates_pair,
                "first_conflict": run.with_coordinates(conflict, coordinates),
                "survives": bool(possible),
            })
        kept.append(kept_panel)
    globally_qualified = shared_survivors(kept, alphabet)
    region = Counter(x["geometry"].split("/")[0] for x in records)
    survivors = Counter(x["geometry"].split("/")[0] for x in records if x["survives"])
    result = {
        "started_utc": args.started_utc,
        "elapsed_seconds": perf_counter() - clock,
        "protocol_sha256": sha256(protocol.encode("utf-8")).hexdigest(),
        "script_sha256": run.digest(Path(__file__)),
        "input_sha256": {name: run.digest(screen.DATA / name) for name in ("trigrams.csv", "messages.json")},
        "seed": SEED, "controls": qualified,
        "physical_placements_by_type": dict(region),
        "nominal_advance_probes": screen.SIZE * len(records),
        "survivors_by_type": dict(survivors),
        "shared_settings": globally_qualified,
        "records": records,
    }
    run.write_receipt("advances.json", result)
    print(json.dumps({key: value for key, value in result.items() if key not in ("controls", "records")}))


if __name__ == "__main__":
    main()
