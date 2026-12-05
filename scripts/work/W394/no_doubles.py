"""Measure and supply the repeat-free W394 wire without reading Eye payloads."""

from array import array
from fractions import Fraction
import json
from math import prod
import random
import resource
from time import perf_counter, process_time

import calibration
import repeat_masks as mask
import w394_model as model
from repeat_census import held_out_streams
from repeat_reference import adjacency_prefixes
from w394_replay import emit
from work.W383.physical_replay import replace_values, synthetic_wire

CPU_LIMIT = 1200
SOURCE_SEEDS = {"EN": 394120551, "FI": 394120552}
LABEL_SEED = 394120553
TRAIL_SEED = 394120554
DRAWS = 4


def phase_maps(lengths, law):
    state = 0
    schedule = []
    for pair, length in enumerate(lengths):
        material = model.MATERIALS[law.order[pair % 4]]
        initial = material.suffix + (state if law.carry else 0)
        chart = model.chart(material)
        schedule.append(tuple(tuple(chart[(rank + initial + t * material.room) % 83]
                                    for rank in model.IDENTITY) for t in range(length)))
        state = (initial + material.room * length) % 83
    return tuple(schedule)


def literal_maps(wire, law):
    n = len(wire.slots) - 2
    return tuple(zip(*(emit(wire, char * n, law)[2:] for char in model.ALPHABET)))


def forbidden_adjacencies(source, mapping):
    flags = bytearray(mask.bitmap_size(len(source)))
    for i, (a, b) in enumerate(zip(source, source[1:])):
        if mapping[a] == b:
            flags[i >> 3] |= 1 << (i & 7)
    return int.from_bytes(flags, "little")


def first_mask(source, rank):
    flags = bytearray(mask.bitmap_size(len(source)))
    for i, value in enumerate(source):
        if value == rank:
            flags[i >> 3] |= 1 << (i & 7)
    return int.from_bytes(flags, "little")


def count_by_bitmap(source, lengths, law, adjacency, seams, indicators):
    starts = len(source) - sum(lengths) + 1
    full = (1 << starts) - 1
    maps = phase_maps(lengths, law)
    interior = full
    offset = 0
    for i, n in enumerate(lengths):
        room = model.MATERIALS[law.order[i % 4]].room
        forbidden = adjacency[1][-room % 83]
        for j in range(n - 1):
            interior &= ~(forbidden >> (offset + j))
        offset += n
    joined = interior
    offset = 0
    for prev, curr in zip(maps, maps[1:]):
        offset += len(prev)
        after = {glyph: rank for rank, glyph in enumerate(curr[0])}
        rule = tuple(after[glyph] for glyph in prev[-1])
        if rule not in seams:
            seams[rule] = forbidden_adjacencies(source, rule)
        joined &= ~(seams[rule] >> (offset - 1))
    first = maps[0][0].index(66)
    if first not in indicators:
        indicators[first] = first_mask(source, first)
    admitted = joined & ~indicators[first]
    return (interior, joined, admitted), tuple(row for group in maps for row in group)


def count_by_prefix(source, lengths, law, wire, prefixes):
    total = sum(lengths)
    starts = len(source) - total + 1
    raw = literal_maps(wire, law)
    stops = []
    p = 0
    for pair, length in enumerate(lengths):
        rate = model.MATERIALS[law.order[pair % 4]].room
        stops.append((p, p + length - 1, prefixes[rate]))
        p += length
    seam_comparisons = tuple((right + 1, raw[right], raw[right + 1])
                             for _, right, _ in stops[:-1])
    width = mask.bitmap_size(starts)
    stage = [bytearray(width) for _ in range(3)]
    passed = array("I")
    for start in range(starts):
        if any(prefix[start + last] != prefix[start + first] for first, last, prefix in stops):
            continue
        byte = start >> 3
        bit = 1 << (start & 7)
        stage[0][byte] |= bit
        if any(left[source[start + index - 1]] == right[source[start + index]]
               for index, left, right in seam_comparisons):
            continue
        stage[1][byte] |= bit
        if raw[0][source[start]] == 66:
            continue
        stage[2][byte] |= bit
        passed.append(start)
    return tuple(int.from_bytes(flags, "little") for flags in stage), raw, passed


def complete_census(templates, pair_sizes):
    report, admitted = {}, {}
    for stream_name, source in held_out_streams():
        started = perf_counter()
        report[stream_name] = {}
        adjacency = mask.source_differences(source, 1)
        prefixes = adjacency_prefixes(source)
        seams, indicators = {}, {}
        for law in model.LAWS:
            rows = {}
            fractions = []
            for panel, wire in templates.items():
                lengths = pair_sizes[panel].copy()
                lengths[0] -= 2
                nstarts = len(source) - sum(lengths) + 1
                a, matrix_a = count_by_bitmap(source, lengths, law, adjacency, seams, indicators)
                b, matrix_b, survived = count_by_prefix(source, lengths, law, wire, prefixes)
                if a != b or matrix_a != matrix_b:
                    raise AssertionError((stream_name, law.name, panel, "independent no-double sets differ"))
                rows[panel] = {"windows": nstarts, "stages": [mask.fingerprint(s, nstarts) for s in a]}
                fractions.append(Fraction(len(survived), nstarts))
                if stream_name.endswith("-spaced"):
                    admitted[stream_name[:2], law.name, panel] = survived
            joint = prod(fractions)
            report[stream_name][law.name] = {"panels": rows, "independent_joint_rate": float(joint),
                                             "joint_rate_exact_ratio": [joint.numerator, joint.denominator]}
        print(model.utc(), stream_name, "enumerated", perf_counter() - started, flush=True)
    return report, admitted


def draw_conditioned(templates, admitted, tables, old_cases):
    variants = []
    label_rng, trail_rng = random.Random(LABEL_SEED), random.Random(TRAIL_SEED)
    for lang in model.LANGUAGES:
        random_source = random.Random(SOURCE_SEEDS[lang])
        raw = model.halves(lang)[1]
        previous = {
            i for case in old_cases if case["language"] == lang
            for first, last in case["source_windows"].values() for i in range(first, last)
        }
        for law in model.LAWS:
            for draw in range(1, DRAWS + 1):
                for attempt in range(1, 65):
                    candidate = set()
                    text, windows, proposals = {}, {}, {}
                    for panel, size in zip(model.PANELS, model.LENGTHS):
                        for tries in range(1, 257):
                            start = random_source.choice(admitted[lang, law.name, panel])
                            selection = set(range(start, start + size))
                            if not selection & previous and not selection & candidate:
                                candidate.update(selection)
                                windows[panel] = (start, start + size)
                                proposals[panel] = tries
                                text[panel] = model.text_of((raw[start:start + size],))
                                break
                        else:
                            break
                    if len(text) != len(model.PANELS):
                        continue
                    wires = {name: calibration.straight_wire(wire, text[name], law)
                             for name, wire in templates.items()}
                    output_labels = {slot.cell.value for wire in wires.values() for slot in wire.slots[2:]}
                    if output_labels == set(model.IDENTITY):
                        previous.update(candidate)
                        break
                else:
                    raise RuntimeError(f"Fixed packet proposal cap at {lang} {law.name} {draw}")
                doubles, panels_free = calibration.double_counts(wires)
                if panels_free != 9 or any(doubles.values()):
                    raise AssertionError("A conditioned source did not give a repeat-free literal wire")
                relabel = calibration.label_map(label_rng)
                trail, trail_tries, changed = calibration.trail_wires(wires, trail_rng)
                arms = (("plant", wires, model.IDENTITY), ("label", wires, relabel),
                        ("euler", trail, model.IDENTITY))
                outcomes, checked = calibration.record_controls(wires, tables, arms, text, {})
                variants.append({"language": lang, "law": law.name, "draw": draw, "windows": windows,
                                 "packet_proposal": attempt, "window_proposals": proposals,
                                 "all_83": len(output_labels) == 83, "no_double_panels": panels_free,
                                 "euler_proposals": trail_tries, "euler_positions_moved": changed,
                                 "pupils_replayed": checked, "arms": outcomes})
    return variants


def results_by_cohort(variants):
    rows = {}
    for lang in model.LANGUAGES:
        rows[lang] = {}
        for law in model.LAWS:
            group = [v for v in variants if (v["language"], v["law"]) == (lang, law.name)]
            exact = sum(v["arms"]["plant"]["exact_source"] and
                        v["arms"]["plant"]["winner"]["law"] == law.name for v in group)
            paired = {arm: sum(v["arms"]["plant"]["winner"]["score"] > v["arms"][arm]["winner"]["score"]
                               for v in group) for arm in ("label", "euler")}
            rows[lang][law.name] = {"plants": len(group), "exact_selection": exact, "positive_gaps": paired,
                                    "qualification": len(group) == DRAWS and exact >= 3 and min(paired.values()) >= 3}
    return rows


def main():
    start, wall, cpu = model.utc(), perf_counter(), process_time()
    resource.setrlimit(resource.RLIMIT_CPU, (CPU_LIMIT, CPU_LIMIT + 1))
    source_receipt = model.RESULTS / "literal.json"
    geometry = json.loads(source_receipt.read_bytes())["geometry"]
    pair_sizes = {panel: geometry[panel]["pair_lengths_including_frame"] for panel in model.PANELS}
    templates = {}
    for i, (panel, lengths) in enumerate(pair_sizes.items()):
        template = synthetic_wire(lengths)
        templates[panel] = replace_values(template, (105 + i, 66) + (0,) * model.LENGTHS[i])
    tables, _ = model.diagnostic_tables()
    results, admitted = complete_census(templates, pair_sizes)
    comparison_path = model.BULK / "calibration_cases.json"
    old_cases = json.loads(comparison_path.read_bytes())
    variants = draw_conditioned(templates, admitted, tables, old_cases)
    cohorts = results_by_cohort(variants)
    data = {"utc_start": start, "literal_geometry": model.pin(source_receipt), "sources": [
        model.pin(path) for path in model.EDITIONS.values()],
        "code": model.pin(model.HERE / "no_doubles.py"), "census": results,
        "excluded_earlier_windows": model.pin(comparison_path),
        "cohorts": cohorts, "variants": variants,
        "seeds": {"sources": SOURCE_SEEDS, "fixed_label": LABEL_SEED, "euler": TRAIL_SEED},
        "cpu_limit": CPU_LIMIT, "wall_seconds": perf_counter() - wall,
        "cpu_seconds": process_time() - cpu, "utc_end": model.utc()}
    model.write_json(model.RESULTS / "no_doubles.json", data)
    print("rates", {lang: {arm: row["independent_joint_rate"] for arm, row in drives.items()}
                    for lang, drives in results.items()})
    print("conditions", cohorts)
    print(data["utc_end"], data["wall_seconds"])


if __name__ == "__main__":
    main()
