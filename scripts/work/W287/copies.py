"""Check necessary registered-copy equations without choosing either chart."""

import json
import random
import re
import time
from collections import Counter, defaultdict
from itertools import combinations

import replay
from trial import (ALPHABET, ASSIGNMENTS, MENU, NAMES, NULL_SEED, RESULTS, ROOT, apply, digest,
                   forward, protocol_digest, read_eye, shifted, write_json)

ATLAS = ROOT / "notes/EYE_PASSAGE_CONTEXT_ATLAS_20261029.md"
SIZE = len(ALPHABET)
ABBREVIATIONS = tuple(name[0].upper() + name[-1] for name in NAMES)


def atlas_rows():
    encoded = ATLAS.read_bytes()
    pattern = (r"^\| (P\d\d) \| ([EW]\d) \[(\d+),(\d+)\) / "
               r"([EW]\d) \[(\d+),(\d+)\) \| -?\d+ \| (\d+) \|")
    rows = {}
    for label, left, start, stop, right, other_start, other_stop, stated_length in re.findall(
        pattern, encoded.decode("utf-8"), flags=re.MULTILINE
    ):
        start, stop = int(start), int(stop)
        other_start, other_stop = int(other_start), int(other_stop)
        assert stop - start == other_stop - other_start == int(stated_length)
        i, j = ABBREVIATIONS.index(left), ABBREVIATIONS.index(right)
        rows[label] = tuple(tuple(sorted(((i, t), (j, other)))) for t, other in
                            zip(range(start, stop), range(other_start, other_stop)))
    assert tuple(rows) == tuple(f"P{i:02}" for i in range(1, 19))
    return rows, digest(ATLAS, encoded)


def compile_physical(frames, setting):
    maps = []
    for frame in frames:
        quotient, sector = divmod(frame, 8)
        phase = quotient if setting.phased else 0
        sector = 7 - sector if setting.complement else sector
        maps.append([replay.permutation((phase + t) % SIZE, sector, setting.reverse)
                     for t in range(SIZE)])
    return maps


def relations(raw, physical, frames, setting, coordinates, chart):
    ranks = {glyph: rank for rank, glyph in enumerate(chart)}
    settings_by_panel = [setting.driver(frame) for frame in frames]
    paired_forward = compile_physical(frames, setting)
    result = {}
    for coordinate in coordinates:
        (i, t), (j, u) = coordinate
        glyph_a, glyph_b = raw[i][t + 1], raw[j][u + 1]
        if glyph_b < glyph_a:
            i, j, t, u, glyph_a, glyph_b = j, i, u, t, glyph_b, glyph_a
        assert (glyph_a, glyph_b) == (physical[i][t + 1], physical[j][u + 1])
        sector_a, phase_a = settings_by_panel[i]
        sector_b, phase_b = settings_by_panel[j]
        same = glyph_a == glyph_b
        permitted = []
        for wire_a in range(SIZE):
            latent = apply(wire_a, t + phase_a, sector_a, setting.order, inverse=True)
            wire_b = apply(latent, u + phase_b, sector_b, setting.order)
            if (wire_a == wire_b) == same:
                permitted.append(SIZE * wire_a + wire_b)
        checked_bits = 0
        for wire_a, wire_b in zip(paired_forward[i][t % SIZE], paired_forward[j][u % SIZE]):
            if (wire_a == wire_b) == same:
                checked_bits |= 1 << (SIZE * wire_a + wire_b)
        assert checked_bits == sum(1 << pair for pair in permitted)
        known_pair = SIZE * ranks[glyph_a] + ranks[glyph_b]
        result[coordinate] = ((glyph_a, glyph_b), tuple(permitted), checked_bits,
                              known_pair not in permitted)
    return result


def max_frequency(options):
    frequencies = Counter(value for allowed in options for value in allowed)
    return max(frequencies.values(), default=0)


def max_intersection_depth(masks):
    # levels[k] contains the rank pairs in at least k+1 of the relations processed.
    levels = [0] * len(masks)
    for last, mask in enumerate(masks):
        for depth in range(last, 0, -1):
            levels[depth] |= levels[depth - 1] & mask
        levels[0] |= mask
    return sum(bool(level) for level in levels)


def scope_evaluator(equations):
    cache = {}

    def evaluate(coordinates, certificate=False):
        grouped = defaultdict(list)
        literal = 0
        for coordinate in sorted(set(coordinates)):
            glyphs, _, _, wrong = equations[coordinate]
            grouped[glyphs].append(coordinate)
            literal += wrong
        lower = 0
        first = None
        for glyphs, group in sorted(grouped.items()):
            key = tuple(group)
            if key not in cache:
                max_agree = max_frequency([equations[c][1] for c in group])
                assert max_agree == max_intersection_depth([equations[c][2] for c in group])
                cache[key] = len(group) - max_agree
            lower += cache[key]
            if certificate and cache[key] and first is None:
                first = {"raw_glyphs": glyphs, "positions": key, "misses": cache[key]}
        return {"pairs": sum(map(len, grouped.values())), "sorted_chart_misses": literal,
                "at_least_misses_with_any_wire_chart": lower, "certificate": first}
    return evaluate


def plant_packet(links, lengths, setting, rng):
    parent = {}

    def root(site):
        while site in parent:
            site = parent[site]
        return site

    for a, b in links:
        left, right = root(a), root(b)
        if left != right:
            parent[left] = right
    filled = {}
    bodies = []
    for i, length in enumerate(lengths):
        labels = []
        for t in range(length):
            name = root((i, t))
            if name not in filled:
                filled[name] = rng.randrange(SIZE)
            labels.append(ALPHABET[filled[name]])
        bodies.append("".join(labels))
    assert all(bodies[i][t] == bodies[j][u] for (i, t), (j, u) in links)
    wire = tuple(rng.sample(range(125), SIZE))
    frames = tuple(rng.randrange(83) for _ in lengths)
    return (tuple((frame,) + forward(body, frame, setting, wire)
                  for body, frame in zip(bodies, frames)), frames, wire)


def control_checks(links, lengths):
    rng = random.Random(NULL_SEED + 5)
    for setting in MENU:
        for _ in range(2):
            packet, frames, wire = plant_packet(links, lengths, setting, rng)
            equations = relations(packet, packet, frames, setting, links, wire)
            result = scope_evaluator(equations)(links)
            assert result["at_least_misses_with_any_wire_chart"] == result["sorted_chart_misses"] == 0
    # A same-glyph edge from x to x+1 in five ranks has no legal diagonal pair.
    contradiction = tuple(5 * x + (x + 1) % 5 for x in range(5) if x == (x + 1) % 5)
    assert max_frequency([contradiction]) == max_intersection_depth([0]) == 0
    for _ in range(128):
        options = [tuple(rng.sample(range(25), rng.randrange(26))) for _ in range(rng.randrange(1, 9))]
        expected = max(sum(pair in row for row in options) for pair in range(25))
        assert max_frequency(options) == max_intersection_depth(
            [sum(1 << pair for pair in row) for row in options]
        ) == expected
    return {"seed": NULL_SEED + 5, "packets": 16, "tiny_controls": 128,
            "same_glyph_no_fixed_point_control": "passed"}


def scan(raw, physical, rows, links):
    frames = tuple(row[0] for row in raw)
    physical_glyphs = tuple(panel.glyphs for panel in physical)
    chart = sorted({glyph for row in raw for glyph in row[1:]})
    scans = {}
    for assignment, drivers in zip(ASSIGNMENTS, (frames, shifted(frames))):
        for setting in MENU:
            label = "/".join((*setting.rule, assignment))
            equations = relations(raw, physical_glyphs, drivers, setting, links, chart)
            evaluate = scope_evaluator(equations)
            single = {name: evaluate(positions, certificate=True) for name, positions in rows.items()}
            robustness = {}
            for cardinality in range(3):
                attempts = []
                for omitted in combinations(rows, cardinality):
                    kept = {p for name, positions in rows.items() if name not in omitted for p in positions}
                    stats = evaluate(kept, certificate=True)
                    attempts.append({"omitted": omitted, **stats})
                robustness[cardinality] = attempts
            scans[label] = {"single_rows": single, "omission_checks": robustness}
    return scans


def main():
    begin = time.perf_counter()
    protocol = protocol_digest("## Follow-up 5 as fixed before running")
    rows, atlas_pin = atlas_rows()
    links = sorted(set(link for row in rows.values() for link in row))
    lengths = json.loads((RESULTS / "trial.json").read_text(encoding="utf-8"))["body_lengths"]
    controls = control_checks(links, lengths)
    raw, physical, pins = read_eye()
    assert lengths == [len(row) - 1 for row in raw]
    scans = scan(raw, physical, rows, links)
    write_json(RESULTS / "copies.json", {
        "command": "python3 -B scripts/work/W287/copies.py", "protocol_sha256": protocol,
        "pins": pins + [atlas_pin], "controls": controls, "body_order": NAMES,
        "comparisons_counting_overlap": sum(map(len, rows.values())),
        "distinct_comparisons": len(links), "scans": scans,
        "seconds": time.perf_counter() - begin,
    }, indent=None)
    for label, scenario in scans.items():
        misses = [item["at_least_misses_with_any_wire_chart"] for item in scenario["single_rows"].values()]
        omission_minima = [min(run["at_least_misses_with_any_wire_chart"] for run in runs)
                           for runs in scenario["omission_checks"].values()]
        print(label, "single survivors", misses.count(0), "out of", len(misses),
              "joint lower bounds by omissions", omission_minima)


if __name__ == "__main__":
    main()
