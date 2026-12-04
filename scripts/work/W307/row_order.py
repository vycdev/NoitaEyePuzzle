"""Check the W190 geometric order as a fixed alternative to canonical rail visits."""

import json
import random
import time
from itertools import groupby
from pathlib import Path

import replay
import trial


MENU = [setting for setting in trial.MENU if setting.mechanism == "feedback"]
RAILS = ("up", "down")


def route(panel, start):
    groups = {rail: [] for rail in RAILS}
    display = []
    eligible = [(i, t) for i, t in enumerate(panel.triangles) if i >= start]
    for _, row in groupby(eligible, key=lambda it: it[1].coordinates[0][0] // 2):
        physical = list(row)
        for rail in RAILS:
            lane = [(min(c for _, c in t.coordinates), i) for i, t in physical if t.rail == rail]
            cells = [i for _, i in sorted(lane, reverse=rail == "down")]
            groups[rail].extend(cells)
            display.extend(cells)
    assert sorted(display) == list(range(start, len(panel.values)))
    return groups, display


def independent_route(widths, start):
    # The canonical up/down alternation restarts at each native row boundary.
    raw_start, reading = 0, []
    rail_cells = {rail: [] for rail in RAILS}
    for width in widths[::2]:
        full, extra = divmod(width, 3)
        assert extra in (0, 2)
        raw_end = raw_start + 2 * full + (extra == 2)
        up = [i for i in range(raw_start, raw_end, 2) if i >= start]
        down = [i for i in range(raw_start + 1, raw_end, 2) if i >= start][::-1]
        rail_cells["up"].extend(up)
        rail_cells["down"].extend(down)
        reading.extend(up + down)
        raw_start = raw_end
    return rail_cells, reading


def decode(panel, setting, chart, paths):
    indices = {glyph: i for i, glyph in enumerate(chart)}
    values = [None] * len(panel.values)
    for rail, cells in paths.items():
        history = [trial.LETTER_RANK[p] for p in setting.primers[rail]]
        for t, pos in enumerate(cells):
            value = (indices[panel.values[pos]] - setting.sign * history[t]) % len(chart)
            history.append(value)
            values[pos] = trial.ALPHABET[value]
    return values


def encode(plain, setting, chart, reference_paths, prefix):
    wire = list(prefix) + [None] * (len(plain) - setting.start)
    for rail, cells in reference_paths.items():
        text = [trial.ALPHABET.index(plain[pos]) for pos in cells]
        primer = [trial.ALPHABET.index(c) for c in setting.primers[rail]]
        keystream = (primer + text)[:len(text)]
        for pos, p, k in zip(cells, text, keystream):
            wire[pos] = chart[(p + setting.sign * k) % len(chart)]
    assert all(value is not None for value in wire)
    return wire


def reference_decode(panel, setting, chart, paths):
    values = [None] * len(panel.values)
    for rail, cells in paths.items():
        primer = setting.primers[rail]
        for phase, letter in enumerate(primer):
            lane = cells[phase::len(primer)]
            ciphertext = [chart.index(panel.values[pos]) for pos in lane]
            for j, pos in enumerate(lane):
                chain = list(reversed(ciphertext[:j + 1])) + [trial.ALPHABET.index(letter)]
                rank = sum((-setting.sign) ** distance * value for distance, value in enumerate(chain))
                values[pos] = trial.ALPHABET[rank % len(chart)]
    return values


def checked_decode(panel, setting, chart):
    paths, display = route(panel, setting.start)
    independent, other_display = independent_route(panel.widths, setting.start)
    assert paths == independent and display == other_display
    positioning = decode(panel, setting, chart, paths)
    assert positioning == reference_decode(panel, setting, chart, independent)
    wire = encode(positioning, setting, chart, independent, panel.values[:setting.start])
    assert wire == panel.values
    assert replay.render(wire, panel.triangles, panel.widths) == panel.rows
    seeded_positions = [pos for rail, cells in paths.items() for pos in cells[:len(setting.primers[rail])]]
    display_index = {pos: i for i, pos in enumerate(display)}
    first_pass = [display_index[cells[len(setting.primers[rail])]] for rail, cells in paths.items()
                  if len(cells) > len(setting.primers[rail])]
    return {"row_local": "".join(positioning[pos] for pos in display),
            "canonical": "".join(positioning[setting.start:]),
            "row_local_tail_start": max(first_pass) if len(first_pass) == 2 else len(display),
            "canonical_tail_start": max(seeded_positions) - setting.start + 1,
            "position_changes": sum(pos != other for pos, other in zip(sorted(display), display))}


def plants():
    chart = [glyph for glyph in range(125) if glyph % 3 != 1][:83]
    wrong_clock_changes = 0
    for index, setting in enumerate(MENU):
        for text in (*trial.PLANT_TEXT[index % len(trial.PLANT_TEXT)], trial.ALPHABET + trial.ALPHABET[::-1]):
            scaffold = trial.make_plant(text, setting, chart)
            paths, display = route(scaffold, setting.start)
            placed = [None] * len(scaffold.values)
            for pos, letter in zip(display, text):
                placed[pos] = letter
            values = encode(placed, setting, chart, paths, scaffold.values[:setting.start])
            rows = replay.render(values, scaffold.triangles, scaffold.widths)
            triangles = replay.physical_triangles(rows)
            panel = trial.Panel([t.value for t in triangles], [t.rail for t in triangles], triangles, rows)
            observed = checked_decode(panel, setting, chart)
            assert observed["row_local"] == text
            assert observed["canonical"] == "".join(placed[setting.start:])
            assert trial.decrypt(panel, setting, chart) != observed["canonical"]
            wrong_clock_changes += 1
    return {"bilingual_packets": len(MENU), "exact_bodies": 2 * len(MENU), "all_rank_exercises": len(MENU),
            "wrong_clock_changes": wrong_clock_changes}


def diagnostics(renderings):
    tails = [row["row_local"][max(24, row["row_local_tail_start"]):] for row in renderings.values()]
    longest = max((sum(1 for _ in run) for tail in tails
                   for yes, run in groupby(c in trial.PALETTE for c in tail) if yes), default=0)
    return {"palette_cells": sum(c in trial.PALETTE for tail in tails for c in tail),
            "graded_cells": sum(map(len, tails)), "longest_palette_run": longest}


def main():
    start = time.perf_counter()
    note = trial.NOTE.read_text(encoding="utf-8")
    protocol = note.split("### Follow-up 3 —", 1)[1].split("\n### Follow-up", 1)[0].strip()
    control = plants()
    eyes = trial.read_eye()
    chart = sorted({glyph for panel in eyes.values() for glyph in panel.values[1:]})
    assert len(chart) == 83
    master = random.Random(trial.MASTER_SEED)
    nulls, null_info = [], []
    for replicate in range(1, trial.NULL_COUNT + 1):
        seed = master.getrandbits(64)
        packet, info = trial.make_null(eyes, seed)
        nulls.append(packet)
        null_info.append({"id": replicate, "seed": seed, "panel_attempts_and_changes": info})
    original = json.loads((trial.RESULTS / "trial.json").read_text(encoding="utf-8"))
    assert null_info == original["null_packets"]
    receipts, transcripts = [], []
    for setting in MENU:
        read = {name: checked_decode(panel, setting, chart) for name, panel in eyes.items()}
        controls = [{name: checked_decode(panel, setting, chart) for name, panel in packet.items()}
                    for packet in nulls]
        scores = [diagnostics(renderings) for renderings in controls]
        assert len({score["graded_cells"] for score in scores}) == 1
        pick = max(range(trial.NULL_COUNT), key=lambda i: (scores[i]["palette_cells"], scores[i]["longest_palette_run"], -i))
        receipts.append({"setting": setting.code, "eye_diagnostic": diagnostics(read),
                         "geometry_and_tail_boundaries": {name: {k: v for k, v in row.items() if isinstance(v, int)}
                                                         for name, row in read.items()},
                         "null_diagnostics": scores, "read_null_id": pick + 1})
        transcripts.append({"setting": setting.code, "eyes": read, "nulls": controls, "read_null_id": pick + 1})
    output = trial.write_json(trial.GENERATED / "row_order_outputs.json", transcripts)
    receipt = {"command": "python3 -B scripts/work/W307/row_order.py", "protocol_sha256": trial.sha256(protocol.encode()),
               "inputs": [trial.pin(p) for p in (trial.CSV_PATH, trial.JSON_PATH)],
               "code": [trial.pin(p) for p in (Path(__file__).resolve(), trial.SCRIPT, trial.SCRIPT.with_name("replay.py"))],
               "chart": chart, "plants": control, "settings": receipts, "null_packets": null_info,
               "eye_bodies_replayed": len(MENU) * len(eyes), "null_bodies_replayed": len(MENU) * len(eyes) * trial.NULL_COUNT,
               "output": output, "elapsed_seconds": time.perf_counter() - start}
    path = trial.RESULTS / "row_order.json"
    trial.write_json(path, receipt, indent=2)
    print(f"{path.relative_to(trial.ROOT)}: {len(MENU)} settings, {len(eyes)} bodies, {trial.NULL_COUNT} null packets, "
          f"{receipt['elapsed_seconds']:.2f} seconds")


if __name__ == "__main__":
    main()
