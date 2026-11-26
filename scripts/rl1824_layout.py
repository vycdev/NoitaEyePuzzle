"""Rebuild the nine Noita Eye messages from their committed physical eye rows."""

import csv
import hashlib
import json
import shutil
import time
from datetime import datetime, timezone
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "results/rowlayout_1824_20261126"
GENERATED = ROOT / "generated/rowlayout_1824"
START = datetime.fromisoformat("2026-11-26T08:37:39+00:00")
# Uptime sampled at 08:38:14 UTC. Charge the preceding 35 seconds in full.
START_UPTIME = 1205206.382460333 - 35
LIMIT_SECONDS = 3 * 3600
NAMES = ("east1", "west1", "east2", "west2", "east3", "west3",
         "east4", "west4", "east5")
RAW = "data/raw/ngraham_eyes.json"
DERIVED = "data/derived/messages.json"
CSV = "data/derived/trigrams.csv"
RENDER = "data/derived/ninji_render_function.c"


def read(path):
    return json.loads((ROOT / path).read_text())


def dump(name, data):
    (RESULTS / name).write_text(json.dumps(data, indent=2) + "\n")


def sha(path):
    return hashlib.sha256((ROOT / path).read_bytes()).hexdigest()


def clock(stage, **details):
    now = datetime.now(timezone.utc)
    awake = time.clock_gettime(time.CLOCK_UPTIME_RAW) - START_UPTIME
    utc = (now - START).total_seconds()
    free = shutil.disk_usage(ROOT).free
    entry = dict(stage=stage, utc=now.isoformat(), awake_seconds=round(awake, 6),
                 utc_seconds=round(utc, 6), free_bytes=free, **details)
    with (RESULTS / "CLOCK.jsonl").open("a") as stream:
        stream.write(json.dumps(entry) + "\n")
    print(json.dumps(entry), flush=True)
    if max(awake, utc) >= LIMIT_SECONDS:
        raise TimeoutError("Three-hour awake cap")
    if free < 6 * 1024**3:
        raise RuntimeError("Disk floor of 6 GiB")
    return entry


def unpack_grid(stream):
    assert stream.endswith("5")
    return [list(map(int, row)) for row in stream[:-1].split("5")]


def triangulate(rows):
    """Read disjoint triples of columns in alternating triangle orientations."""
    assert len(rows) % 2 == 0
    groups = []
    for top in range(0, len(rows), 2):
        bottom = top + 1
        group = []
        count, remainder = divmod(len(rows[top]) + len(rows[bottom]), 3)
        assert remainder == 0
        for index in range(count):
            col = 3 * (index // 2)
            up = index % 2 == 0
            if up:
                coordinates = [[top, col], [top, col + 1], [bottom, col]]
            else:
                coordinates = [[bottom, col + 2], [bottom, col + 1], [top, col + 2]]
            digits = [rows[row][x] for row, x in coordinates]
            group.append(dict(type="up" if up else "down", coordinates=coordinates,
                              digits=digits, value=int("".join(map(str, digits)), 5)))
        groups.append(group)
    used = [tuple(cell) for group in groups for glyph in group
            for cell in glyph["coordinates"]]
    expected = [(row, col) for row, items in enumerate(rows) for col in range(len(items))]
    assert sorted(used) == expected
    return groups


def layout_record(rows, groups):
    full = 0
    pairs = []
    for index, group in enumerate(groups):
        end = full + len(group)
        pairs.append(dict(rows=[2 * index, 2 * index + 1],
                          full_interval=[full, end],
                          body_interval=[max(0, full - 1), end - 1]))
        full = end
    boundaries = []
    for row in range(len(rows) - 1):
        full_seam = pairs[row // 2]["full_interval"][1] if row % 2 else None
        boundaries.append(dict(after_row=row, full_glyph_cut=full_seam,
                               body_glyph_cut=None if full_seam is None else full_seam - 1))
    return dict(row_widths=list(map(len, rows)), full_glyphs=full, body_glyphs=full - 1,
                pairs=pairs, row_boundaries=boundaries,
                body_seams=[b["body_glyph_cut"] for b in boundaries
                            if b["body_glyph_cut"] is not None])


def rebuild():
    raw = read(RAW)["messages"]
    canonical = read(DERIVED)["messages"]
    with (ROOT / CSV).open(newline="") as fixture:
        csv_rows = list(csv.DictReader(fixture))
    assert tuple(raw) == tuple(canonical) == NAMES
    expected_csv = []
    layouts = {}
    bodies = []
    for name in NAMES:
        stream = raw[name]
        rows = unpack_grid(stream)
        assert stream == canonical[name]["rendered_stream"]
        assert rows == canonical[name]["rows"]
        groups = triangulate(rows)
        index = 0
        glyphs = []
        for pair, group in enumerate(groups):
            for glyph in group:
                glyphs.append(dict(index=index, row_pair=pair, **glyph))
                expected_csv.append(dict(message=name, index=str(index), row_pair=str(pair),
                                         type=glyph["type"], value=str(glyph["value"]),
                                         digits_base5="".join(map(str, glyph["digits"]))))
                index += 1
        assert glyphs == canonical[name]["trigrams"]
        values = [glyph["value"] for glyph in glyphs]
        assert values == canonical[name]["values"]
        layouts[name] = layout_record(rows, groups)
        bodies.append(values[1:])
    assert expected_csv == csv_rows
    assert sum(map(len, bodies)) == 1027
    assert len({glyph for body in bodies for glyph in body}) == 83
    return bodies, layouts


def main():
    cpu = time.process_time()
    clock("stage0_rebuild_before")
    _, layouts = rebuild()
    dump("LAYOUT.json", dict(
        coordinate="Zero-based cuts, before the glyph with that index. Body drops full glyph 0.",
        within_pair="Both rows contribute to every glyph. Null marks a row edge with no linear glyph cut.",
        messages=layouts,
    ))
    result = dict(
        inputs={path: sha(path) for path in (RAW, DERIVED, CSV, RENDER)},
        ledger=dict(paths=["notes/IDEAS.md", "data/research-map.json", "notes/EYE_FACTS.md"],
                    queries="row seam, row boundary, row pair, physical rows, reading order, "
                            "alternate scans, space-filling, A27/A70 and proximity to copy, "
                            "opening, fork, isomorph",
                    nearest=["A27 Hilbert/Morton score", "A70 alternating-row readability",
                             "1228 ROW_SEAM/ROW_BRAID source-encoder admissions",
                             "A84 row checksums"],
                    exact_repeat=False, fallback_triggered=False),
        full_glyphs=sum(row["full_glyphs"] for row in layouts.values()),
        body_glyphs=sum(row["body_glyphs"] for row in layouts.values()),
        eye_cells=sum(sum(row["row_widths"]) for row in layouts.values()),
        physical_rows=sum(len(row["row_widths"]) for row in layouts.values()),
        pair_seams=sum(len(row["body_seams"]) for row in layouts.values()),
        geometry_oddity_for_stage2=False,
        geometry_decision="Complete disjoint triangles reproduce both canonical inputs. "
                          "Only inter-pair row edges cut the glyph stream.",
        passed=True,
    )
    result["cpu_seconds"] = time.process_time() - cpu
    dump("STAGE0.json", result)
    clock("stage0_checkpoint", cpu_seconds=result["cpu_seconds"])


if __name__ == "__main__":
    main()
