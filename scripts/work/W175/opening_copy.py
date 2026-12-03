"""Check whether exact shared openings can coexist with any single atlas copy."""

import json
import random
import re
import time
from itertools import product

import screen
import source
from copy_constraints import full_masks, paths
from wheel_cycles import exact_small

CAP = 120
SEED = screen.SEED + 1100


def same_head(steps, left, right, length, paths_a, paths_b):
    scheduled = all(paths_a[left][i] == paths_b[right][i] for i in range(length))
    increments = all(steps[(left + i) % len(steps)] == steps[(right + i) % len(steps)]
                     for i in range(length - 1))
    assert scheduled == increments
    return scheduled


def window_edges(raw, a, b, first, second, span, da, db, modulus):
    return [(raw[a][first + i + 1], raw[b][second + i + 1],
             (db[second + i] - da[first + i]) % modulus) for i in range(span)]


def tiny(deadline):
    rng = random.Random(SEED)
    evaluated = 0
    permitted = 0
    for i in range(64):
        width = 5
        schedule = tuple(rng.choices(range(1, width), k=3 + i % 3))
        prefix = rng.choices(range(width), k=2 + i % 3)
        pair = [[0, *prefix, *rng.choices(range(width), k=5)] for _ in range(2)]
        traces = [
            [offset % width for offset in screen.displacements(len(pair[0]), p, 1, "after", schedule)]
            for p in range(len(schedule))
        ]
        for a, b in product(range(len(schedule)), repeat=2):
            assert time.process_time() < deadline
            if not same_head(schedule, a, b, len(prefix), traces, traces):
                continue
            left, right = len(prefix) + 1, len(prefix)
            edges = window_edges(pair, 0, 1, left, right, 4, traces[a], traces[b], width)
            known = bool(exact_small(edges, width) & 1)
            _, _, relaxed = full_masks(edges, edges, width)
            # At this size the graph answer may omit a global packing obstruction.
            assert not known or relaxed & 1
            permitted += known
            evaluated += 1
    return {"tiny_packets": 64, "tiny_limits_compared": evaluated, "tiny_exact_admissions": permitted}


def supplied(notches, teeth):
    rng = random.Random(SEED + 1)
    glyphs = screen.SYNTHETIC_GLYPHS
    count = 0
    for schedule, weights in ((notches, None), (teeth, source.fine_weights(teeth))):
        original, direct = paths(schedule, weights)
        for i in range(16):
            p = rng.randrange(26)
            frames = rng.sample([g for g in glyphs if g % 26 == p], 2)
            glyph_order = rng.sample(glyphs, len(glyphs))
            sign = 1 - 2 * (i % 2)
            head = "".join(rng.choices(screen.BASE, k=(9, 20, 24)[i % 3]))
            copy = "".join(rng.choices(screen.BASE, k=28))
            starts = (32, 54)
            texts = [
                head + "".join(rng.choices(screen.BASE, k=start - len(head))) + copy
                + "".join(rng.choices(screen.BASE, k=length - start - len(copy)))
                for start, length in zip(starts, screen.LENGTHS)
            ]
            config = ("frame", sign, "after")
            raw = [screen.wheel_replay.encode(
                text, frame, config, glyph_order, screen.COMPONENTS, screen.SCREWS, weights
            ) for frame, text in zip(frames, texts)]
            decoded, _ = screen.evaluate(raw, config, glyph_order, schedule, weights)
            assert [out.text for out in decoded] == texts
            assert raw[0][1:1 + len(head)] == raw[1][1:1 + len(head)]
            for values in raw:
                tiles, odd = divmod(len(values) - 2, 2)
                rows = screen.rebuild_rows(values, (3, 3, 3 * tiles + 2 * odd, 3 * tiles + odd))
                assert screen.extract_geometry(["".join(map(str, row)) for row in rows]) == values
            assert same_head(schedule, p, p, len(head), original, direct)
            primary = window_edges(raw, 0, 1, *starts, len(copy), original[p], original[p], screen.WIDTH)
            alternative = window_edges(raw, 0, 1, *starts, len(copy), direct[p], direct[p], screen.WIDTH)
            assert full_masks(primary, alternative, screen.WIDTH)[2] & 1
            count += 1
    return count


def common_prefix(a, b):
    return next((i for i, (x, y) in enumerate(zip(a, b)) if x != y), min(len(a), len(b)))


def scan(schedule, weights, raw, physical, book, documented, deadline):
    original, direct = paths(schedule, weights)
    shelf = []
    for name, a, left, b, right, length in book:
        head = common_prefix(raw[a][1:], raw[b][1:])
        assert head == documented[name] == common_prefix(physical[a][1:], physical[b][1:])
        accepted_head = 0
        survived = 0
        details = {"registration": name, "head_length": head}
        for p, q in product(range(26), repeat=2):
            if time.process_time() >= deadline:
                details["status"] = "UNKNOWN at cap"
                break
            if same_head(schedule, p, q, head, original, direct):
                accepted_head += 1
                primary = window_edges(raw, a, b, left, right, length, original[p], original[q], screen.WIDTH)
                cross = window_edges(physical, a, b, left, right, length, direct[p], direct[q], screen.WIDTH)
                survivors = full_masks(primary, cross, screen.WIDTH)[2]
                survived += bool(survivors & 1)
        else:
            details |= {"phase_pairs_after_head": accepted_head, "phase_pairs_after_window": survived,
                        "status": "compatible" if survived else "contradiction"}
        shelf.append(details)
    return shelf


def run():
    start, tick = screen.START(), screen.STOP()
    deadline = time.process_time() + CAP
    note = screen.NOTE.read_bytes().split(b"### Follow-up 14 protocol", 1)[1]
    definition = note.split(b"\n### ", 1)[0].split(b"\n## ", 1)[0].strip()
    stored = json.loads((screen.RESULTS / "historical_closure.json").read_bytes())
    assert stored["qualifies"]
    notches = screen.gaps(screen.SCREWS)
    teeth = stored["candidates"][0]["schedule"]
    calibration = tiny(deadline)
    replayed = supplied(notches, teeth)
    raw, panels, _, book, inputs = screen.read_inputs()
    physical = [screen.extract_geometry(screen.precedent.replay.rendered_rows(panel)) for panel in panels]
    text = screen.precedent.ATLAS.read_text(encoding="utf-8")
    documented = {row: int(length) for row, length in
                  re.findall(r"^\| (P\d{2}) \| (\d+) \| (?:mismatch|boundary)", text, re.M)}
    assert len(documented) == 18
    cases = {kind: scan(steps, weights, raw, physical, book, documented, deadline)
             for kind, steps, weights in (("notches", notches, None), ("teeth", teeth, source.fine_weights(teeth)))}
    result = {
        "command": "python3 -B scripts/work/W175/opening_copy.py",
        "start": start, "end": screen.START(), "elapsed_seconds": screen.STOP() - tick,
        "protocol": screen.precedent.pin(definition), "inputs": inputs,
        "controls": {**calibration, "full_replayed_plants": replayed}, "cpu_cap": CAP,
        "phase_pairs_per_case": 26 * 26, "results": cases,
    }
    print(json.dumps(screen.precedent.write_json(screen.RESULTS / "opening_copy.json", result)))


if __name__ == "__main__":
    run()
