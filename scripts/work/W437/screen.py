"""Frozen W437 three-line atlas crib screen. Run from the repository root."""

from __future__ import annotations

import hashlib
import json
import random
from collections import Counter, defaultdict
from itertools import product
from time import perf_counter
from typing import NamedTuple

from scripts.work.W399.screen import ATLAS, CSV, ROOT, SOURCE, digest, extend_chart
from scripts.work.W399.screen import letters, read_atlas, write_json
from scripts.work.W416.screen import MESSAGES, read_carrier, tags


RESULT = ROOT / "results/work/W437/PRIMARY.json"
PACKETS = ROOT / "generated/work_W437/PRIMARY_PACKETS.json"
EXPECTED = ("Mist' on siihen silmät luotu", "Lemmon liinan siemenistä", "tuolle silmät siunoaisi")
PRINT_LINES = (13271, 13272, 13246)
RANKS = range(83)
MODES = ("literal", "repeat")
LAYOUTS = ("adjacent", "row_pair")
CONTROL_SEED = 43720261209
NULL_SEED = 437225322


class Placement(NamedTuple):
    key: tuple
    spans: tuple
    error: str


def canonical_digest(value):
    return hashlib.sha256(json.dumps(value, ensure_ascii=False, sort_keys=True,
                                    separators=(",", ":")).encode()).hexdigest()


def read_source():
    text = SOURCE.read_text(encoding="utf-8").splitlines()
    if (text[12529].strip(), text[13311].strip()) != ("Kuudeskolmatta runo", "Seitsemäskolmatta runo"):
        raise ValueError("Runo XXVI boundaries differ")
    printed = tuple(text[number - 1].strip() for number in PRINT_LINES)
    if tuple(line.strip('"\'?.') for line in printed) != EXPECTED:
        raise ValueError("Printed W437 source differs")
    return printed, tuple(map(letters, printed))


def tokenize(lines, mode):
    if mode == "literal":
        return tuple(tuple((letter, 0) for letter in line) for line in lines)
    return tuple(map(tags, lines))


def declarations(lines, atlas, bodies, seams):
    q, a, creator = map(len, lines)
    for (name, legs), reverse, mode, layout in product(atlas.items(), (0, 1), MODES, LAYOUTS):
        (teacher, start, _), (second, other, _) = legs[::-1] if reverse else legs
        after = start + q if layout == "adjacent" else next((seam for seam in seams[teacher] if seam > start), None)
        spans = ((teacher, start, start + q),
                 (teacher, after, after + a if after is not None else None),
                 (second, other, other + creator))
        if after is None:
            error = "no_row_start"
        elif any(not 0 <= begin < end <= len(bodies[panel]) for panel, begin, end in spans):
            error = "body_limit"
        elif any(p == r and max(begin, left) < min(end, right)
                 for i, (p, begin, end) in enumerate(spans) for r, left, right in spans[i + 1:]):
            error = "span_overlap"
        else:
            error = ""
        yield Placement((name, reverse, mode, layout), spans, error)


def opportunities(source):
    learned = set(source[0] + source[1])
    cells = tuple(i for i, token in enumerate(source[2]) if token in learned)
    return cells, len({source[2][i] for i in cells})


def score(placement, source, bodies):
    record = {"key": placement.key, "spans": placement.spans, "error": placement.error}
    if placement.error:
        return dict(record, stage="geometry")
    observed = tuple(bodies[panel][begin:end] for panel, begin, end in placement.spans)
    teacher_cells = tuple(zip(source[0] + source[1], tuple(observed[0]) + tuple(observed[1])))
    learned, inverse = {}, {}
    conflict = extend_chart(teacher_cells, learned, inverse)
    if conflict is not None:
        return dict(record, stage="teacher_conflict", conflict=conflict)
    exposed, types = opportunities(source)
    predictions = tuple((index, learned[source[2][index]], observed[2][index]) for index in exposed)
    record.update(predictions=predictions, opportunity_types=types)
    conflict = extend_chart(zip(source[2], observed[2]), learned, inverse)
    if conflict is not None:
        return dict(record, stage="holdout_conflict", conflict=conflict)
    roundtrip = tuple([learned[token] for token in line] for line in source)
    decoded = tuple(tuple(inverse[rank] for rank in line) for line in observed)
    if roundtrip != observed or decoded != source:
        raise ValueError("Extended chart did not round trip")
    stage = "hit" if len(exposed) >= 5 and types >= 3 else "low_exposure"
    return dict(record, stage=stage, chart=tuple(sorted(learned.items())))


def census(menu, lines, bodies):
    tokens = {mode: tokenize(lines, mode) for mode in MODES}
    return [score(place, tokens[place.key[2]], bodies) for place in menu]


def summarize(rows):
    hits = [row for row in rows if row["stage"] == "hit"]
    return {"counts": dict(Counter(row["stage"] for row in rows)),
            "hit_keys": [row["key"] for row in hits],
            "unique_hit_spans": len({row["spans"] for row in hits}),
            "trace_sha256": canonical_digest(rows)}


def fill_bodies(lengths, pinned, rng):
    filled = {}
    for panel, size in lengths.items():
        tape = []
        for i in range(size):
            if (panel, i) in pinned:
                tape.append(pinned[panel, i])
                continue
            blocked = {tape[-1] if tape else None, pinned.get((panel, i + 1))}
            tape.append(rng.choice([rank for rank in RANKS if rank not in blocked]))
        filled[panel] = tape
    return filled


def repeat_cells(bodies):
    return tuple((panel, i) for panel, tape in bodies.items() for i in range(1, len(tape))
                 if tape[i] == tape[i - 1])


def controls(menu, lines, bodies):
    rng = random.Random(CONTROL_SEED)
    lengths = {panel: len(tape) for panel, tape in bodies.items()}
    for mode in MODES:
        eligible = [place for place in menu if place.key[2] == mode and not place.error]
        if not eligible:
            raise ValueError(f"No geometrically eligible placements for {mode}")
        rng.shuffle(eligible)
        source = tokenize(lines, mode)
        all_types = sorted(set(sum(source, ())))
        held_types = sorted(set(source[2]))
        exposed, _ = opportunities(source)
        exposed_types = {source[2][index] for index in exposed}
        for index in range(12):
            place = eligible[index % len(eligible)]
            given = dict(zip(all_types, rng.sample(RANKS, len(all_types))))
            pinned = {(panel, 0): 66 for panel in bodies}
            for (panel, begin, _), line in zip(place.spans, source):
                for i, token in enumerate(line, begin):
                    if (panel, i) in pinned:
                        raise ValueError("Control would overwrite the anchor or another verse")
                    pinned[panel, i] = given[token]
            plant = fill_bodies(lengths, pinned, rng)
            intended = tuple((panel, i) for panel, tape in plant.items() for i in range(1, len(tape))
                             if (panel, i - 1) in pinned and pinned[panel, i - 1] == pinned.get((panel, i)))
            if repeat_cells(plant) != intended or (mode == "repeat" and intended):
                raise ValueError("Unexpected repeat in a positive control")
            panel, begin, end = place.spans[2]
            for attempt in range(1, 1001):
                separate = dict(zip(held_types, rng.sample(RANKS, len(held_types))))
                alternative = [separate[token] for token in source[2]]
                if any(separate[token] == given[token] for token in exposed_types):
                    continue
                if ((begin and alternative[0] == plant[panel][begin - 1])
                        or (end < lengths[panel] and alternative[-1] == plant[panel][end])):
                    continue
                twin = {key: tape.copy() for key, tape in plant.items()}
                twin[panel][begin:end] = alternative
                if repeat_cells(twin) != intended:
                    raise ValueError("Twin changed the repeat positions")
                yield {"key": place.key, "plant": plant, "twin": twin, "forced_repeats": intended,
                       "chart": sorted(given.items()), "separate_chart": sorted(separate.items()),
                       "twin_draws": attempt}
                break
            else:
                raise ValueError(f"No independent holdout chart for {place.key}")


def permute_types(text, rng, teacher=None):
    line = tags(text)
    types = {letter for letter, _ in line}
    groups = defaultdict(list)
    for letter in sorted(types - {text[0], text[-1]}):
        inventory = tuple((letter, repeat) in line for repeat in (0, 1))
        exposure = () if teacher is None else tuple((letter, repeat) in teacher for repeat in (0, 1))
        groups[inventory + exposure].append(letter)
    mapping = {}
    for group in groups.values():
        shuffled = group.copy()
        rng.shuffle(shuffled)
        mapping.update(zip(group, shuffled))
    return "".join(mapping.get(letter, letter) for letter in text)


def null_draws(lines):
    rng = random.Random(NULL_SEED)
    teacher = set(tags(lines[0]) + tags(lines[1]))
    for _ in range(399):
        yield tuple(permute_types(line, rng, teacher if index == 2 else None)
                    for index, line in enumerate(lines))


def main():
    started = perf_counter()
    printed, lines = read_source()
    bodies, seams = read_carrier()
    menu = tuple(declarations(lines, read_atlas(), bodies, seams))
    if len(menu) != 144 or len({place.key for place in menu}) != 144:
        raise ValueError("Incorrect menu size or duplicate declarations")
    packets = list(controls(menu, lines, bodies))
    positive = []
    negative = []
    for packet in packets:
        for mode, receipts in (("plant", positive), ("twin", negative)):
            result = summarize(census(menu, lines, packet[mode]))
            result.update(placement=packet["key"], intended_hit=packet["key"] in result["hit_keys"],
                          forced_repeat_count=len(packet["forced_repeats"]))
            receipts.append(result)
    null_lines = list(null_draws(lines))
    null = [summarize(census(menu, candidate, bodies)) for candidate in null_lines]
    eye = census(menu, lines, bodies)
    eye_summary = summarize(eye)
    eye_score = len(eye_summary["hit_keys"])
    exceed = sum(len(item["hit_keys"]) >= eye_score for item in null)
    write_json(PACKETS, {"controls": packets, "null_lines": null_lines})
    receipt = {"inputs": {str(path.relative_to(ROOT)): digest(path) for path in (SOURCE, ATLAS, CSV, MESSAGES)},
               "print_lines": PRINT_LINES, "printed": printed, "normalized": lines,
               "opportunities": {mode: opportunities(tokenize(lines, mode)) for mode in MODES},
               "seams": seams, "lengths": {panel: len(tape) for panel, tape in bodies.items()},
               "control_seed": CONTROL_SEED, "null_seed": NULL_SEED, "menu_size": len(menu),
               "eye": eye, "eye_summary": eye_summary, "positives": positive, "twins": negative,
               "null": null, "distinct_null_sources": len(set(null_lines)),
               "inclusive_tail": [exceed + 1, len(null) + 1],
               "packet_sha256": digest(PACKETS), "packet_bytes": PACKETS.stat().st_size,
               "wall_seconds": perf_counter() - started}
    write_json(RESULT, receipt)
    print(json.dumps({"eye": eye_summary, "positive": sum(item["intended_hit"] for item in positive),
                      "twins": sum(bool(item["hit_keys"]) for item in negative),
                      "tail": receipt["inclusive_tail"], "seconds": receipt["wall_seconds"]}))


if __name__ == "__main__":
    main()
