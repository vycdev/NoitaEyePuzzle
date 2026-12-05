"""Exhaust arbitrary seams and up to one opaque inner cell per clause."""

import argparse
import json
import random
from bisect import bisect_left, bisect_right
from collections import Counter
from dataclasses import dataclass
from string import ascii_uppercase
from time import perf_counter
from typing import Union

from run import ORDER, insert, load_inputs, plant_plans, write_receipt
from screen import FIRST, MIN_FORECASTS, SECOND, register, rename_clauses, shuffle_clauses

SEEDS = (382221471, 382221472, 382221473, 382221474)
REPLICATES = 199
STRATA = ((False, False), (False, True), (True, False), (True, True))


@dataclass(frozen=True)
class Fragment:
    start: int
    stop: int
    cut: Union[int, tuple]
    glyphs: tuple


def fragments(body, width):
    """Enumerate by right endpoint. Cut zero represents a contiguous fragment."""
    for stop in range(width, len(body) + 1):
        yield Fragment(stop - width, stop, 0, body[stop - width:stop])
        if stop > width:
            start = stop - width - 1
            for cut in range(1, width):
                skip = start + cut
                yield Fragment(start, stop, cut, body[start:skip] + body[skip + 1:stop])


def dense_fragments(body, width, marker):
    """Enumerate independently by left endpoint and explicit physical coordinates."""
    for start in range(len(body) - width - marker + 1):
        row = tuple(body[start + i] for i in range(width + marker))
        for cut in (range(1, width) if marker else (0,)):
            indices = [i + int(marker and i >= cut) for i in range(width)]
            yield Fragment(start, start + width + marker, cut, tuple(row[i] for i in indices))


def prepare_panel(body, n, m):
    return index_fragments(tuple(fragments(body, n)), tuple(fragments(body, m)), n)


def index_fragments(left, right, n):
    stops = [item.stop for item in left]
    bits_by_column = [{} for _ in range(n)]
    masks = [0, 0]
    for index, item in enumerate(left):
        bit = 1 << index
        masks[bool(item.cut)] |= bit
        for channel, glyph in zip(bits_by_column, item.glyphs):
            channel[glyph] = channel.get(glyph, 0) | bit
    return left, right, stops, masks, bits_by_column


def bit_max(planes, eligible):
    maximum = 0
    for i, mask in reversed(tuple(enumerate(planes))):
        at_bit = eligible & mask
        if at_bit:
            maximum |= 1 << i
            eligible = at_bit
    return maximum, eligible


def overlap_panel(first, second, prepared, on_candidate=None):
    left, right, stops, masks, bits_by_column = prepared
    by_equation = {}
    for c, channel in zip(first, bits_by_column):
        for glyph, mask in channel.items():
            name = (c, glyph)
            by_equation[name] = by_equation.get(name, 0) | mask
    active_positions = [(i, c) for i, c in enumerate(second) if c in first]
    counts = dict.fromkeys(STRATA, 0)
    maxima = dict.fromkeys(STRATA, 0)
    examples = {}
    for b in right:
        preceding = (1 << bisect_right(stops, b.start)) - 1
        if not preceding:
            continue
        planes = [0] * max(1, len(second).bit_length())
        for i, letter in active_positions:
            carry = by_equation.get((letter, b.glyphs[i]), 0) & preceding
            plane = 0
            while carry:
                planes[plane], carry = planes[plane] ^ carry, planes[plane] & carry
                plane += 1
        for left_marker, mask in enumerate(masks):
            key = (bool(left_marker), bool(b.cut))
            eligible = preceding & mask
            counts[key] += eligible.bit_count() if hasattr(int, "bit_count") else bin(eligible).count("1")
            if not eligible:
                continue
            maximum, tied = bit_max(planes, eligible)
            if maximum > maxima[key] or key not in examples:
                maxima[key] = maximum
                examples[key] = (left[(tied & -tied).bit_length() - 1], b)
            if on_candidate and maximum >= MIN_FORECASTS:
                # The eight-place cutoff is a power of two.
                floor_mask = 0
                for plane in planes[MIN_FORECASTS.bit_length() - 1:]:
                    floor_mask |= plane
                contenders = eligible & floor_mask
                while contenders:
                    bit = contenders & -contenders
                    on_candidate(left[bit.bit_length() - 1], b)
                    contenders ^= bit
    return counts, maxima, examples


def dense_panel(first, second, body, build_first=dense_fragments, build_second=dense_fragments):
    """Walk A rows and sum per-B byte lookups, using one byte per count."""
    counts, maxima = {}, {}
    width = len(second)
    held = tuple((i, c) for i, c in enumerate(second) if c in first)
    for right_marker in (False, True):
        right = tuple(build_second(body, width, right_marker))
        starts = [item.start for item in right]
        columns = {i: bytes(item.glyphs[i] for item in right) for i, _ in held}
        for left_marker in (False, True):
            count = maximum = 0
            for a in build_first(body, len(first), left_marker):
                boundary = bisect_left(starts, a.stop)
                if boundary == len(right):
                    continue
                tables = {c: bytearray(256) for c in set(first)}
                for c, g in zip(first, a.glyphs):
                    tables[c][g] = 1
                packed = sum(int.from_bytes(columns[i].translate(tables[c]), "little") for i, c in held)
                # Each byte accumulates at most 29. No carry crosses window lanes.
                scores = packed.to_bytes(len(right), "little")[boundary:]
                count += len(scores)
                maximum = max(maximum, max(scores))
            counts[left_marker, right_marker] = count
            maxima[left_marker, right_marker] = maximum
    return counts, maxima


def literal_support(first, second, a, b):
    return tuple(i for i, (c, g) in enumerate(zip(second, b.glyphs))
                 if any(c == letter and g == glyph for letter, glyph in zip(first, a.glyphs)))


def audit_tiny():
    rng = random.Random(SEEDS[3])
    total = 0
    for _ in range(64):
        first = "".join(rng.choices("ABCD", k=rng.randrange(2, 6)))
        second = "".join(rng.choices("ABCD", k=rng.randrange(2, 7)))
        body = tuple(rng.choices(range(5), k=rng.randrange(7, 18)))
        counts = dict.fromkeys(STRATA, 0)
        maxima = dict.fromkeys(STRATA, 0)
        for a_marker, b_marker in STRATA:
            for a in dense_fragments(body, len(first), a_marker):
                for b in dense_fragments(body, len(second), b_marker):
                    if a.stop <= b.start:
                        counts[a_marker, b_marker] += 1
                        n = len(literal_support(first, second, a, b))
                        maxima[a_marker, b_marker] = max(maxima[a_marker, b_marker], n)
        assert (counts, maxima) == dense_panel(first, second, body)
        assert (counts, maxima) == overlap_panel(first, second, prepare_panel(body, len(first), len(second)))[:2]
        total += sum(counts.values())
    return total


def physical_mask(body, fragment, width):
    relative_skips = fragment.cut if isinstance(fragment.cut, tuple) else (fragment.cut,) if fragment.cut else ()
    ignored = tuple(fragment.start + i for i in relative_skips)
    indices = tuple(i for i in range(fragment.start, fragment.stop) if i not in ignored)
    selected = tuple(body[i] for i in indices)
    assert len(indices) == width and selected == fragment.glyphs
    assert set(ignored) | set(indices) == set(range(fragment.start, fragment.stop))
    return indices, ignored


def exact_candidate(first, second, a, b, carrier, references):
    a_indices, a_ignored = physical_mask(carrier, a, len(first))
    b_indices, b_ignored = physical_mask(carrier, b, len(second))
    assert a.stop <= b.start
    cells = tuple(zip(first + second, a.glyphs + b.glyphs, a_indices + b_indices))
    bound, clash = {}, ()
    for letter, glyph, index in cells:
        if glyph in bound and bound[glyph][0] != letter:
            clash = (bound[glyph][1], index, glyph, bound[glyph][0], letter)
            break
        bound.setdefault(glyph, (letter, index))
    grouped = {glyph: [letter for letter, g, _ in cells if g == glyph] for _, glyph, _ in cells}
    assert bool(clash) == any(len(set(matches)) > 1 for matches in grouped.values())
    if clash:
        conflicts = [(i, j, glyph) for left, glyph, i in cells for right, g, j in cells
                     if i < j and g == glyph and left != right]
        earlier, later, glyph = min(conflicts, key=lambda row: (row[1], row[0]))
        assert clash[:3] == (earlier, later, glyph)
    frozen = {}
    legal_training = not clash or clash[1] >= a.stop
    if legal_training:
        frozen = {glyph: letter for letter, glyph in zip(first, a.glyphs)}
    checked = tuple((i, frozen[g], c) for i, (c, g) in enumerate(zip(second, b.glyphs)) if g in frozen)
    count = sum(predicted == c for _, predicted, c in checked)
    support = literal_support(first, second, a, b)
    assert count <= len(support)
    if legal_training:
        assert count == len(support)
    witnesses = []
    if not clash:
        restored = list(carrier[a.start:b.stop])
        for letter, glyph, i in cells:
            assert grouped[glyph] and set(grouped[glyph]) == {letter}
            restored[i - a.start] = glyph
        assert tuple(restored) == carrier[a.start:b.stop]
        for panel, copy in references:
            if all(frozen.get(g) == c for g, c in zip(copy.glyphs, first)):
                witnesses.append((panel, copy.start, copy.cut))
    passed = {i: carrier[i] for i in (*a_ignored, *range(a.stop, b.start), *b_ignored)}
    return {"first_start": a.start, "second_start": b.start, "first_cut": a.cut, "second_cut": b.cut,
            "support": len(support), "clash": clash, "correct": count, "witnesses": witnesses,
            "forecast_positions": support, "passed_through": passed, "tested_forecasts": checked}


def plant_marker(body, start, cut, values, marker):
    if cut:
        values = values[:cut] + (marker,) + values[cut:]
    return insert({"p": body}, "p", start, values)["p"]


def plants(registered, atlas):
    rng = random.Random(SEEDS[2])
    controls = []
    for i, (site, copy, _) in enumerate(plant_plans(registered, atlas)):
        a_mark, b_mark = STRATA[i % len(STRATA)]
        a_cut = 1 + i % (len(FIRST) - 1) if a_mark else 0
        b_cut = 1 + i % (len(SECOND) - 1) if b_mark else 0
        chart = dict(zip(ascii_uppercase, rng.sample(range(83), 26)))
        marker, *background = [g for g in range(83) if g not in chart.values()]
        labels_a = tuple(chart[c] for c in FIRST)
        labels_b = tuple(chart[c] for c in SECOND)
        body = tuple(rng.choices(background, k=172))
        seam = 0 if (i // 4) % 4 == 0 else 1 + i % 17
        start_b = site.start + len(FIRST) + bool(a_cut) + seam
        body = plant_marker(body, site.start, a_cut, labels_a, marker)
        body = plant_marker(body, start_b, b_cut, labels_b, marker)
        decoy = start_b - 1 if seam else start_b + len(SECOND) + bool(b_cut)
        body = insert({"p": body}, "p", decoy, (marker,))["p"]
        reference = tuple(rng.choices(background, k=172))
        reference = plant_marker(reference, copy.start, a_cut, labels_a, marker)
        reverse = {glyph: c for c, glyph in chart.items()}
        assert "".join(reverse[g] for g in labels_a + labels_b) == FIRST + SECOND

        a = next(f for f in fragments(body, len(FIRST)) if (f.start, f.cut) == (site.start, a_cut))
        b = next(f for f in fragments(body, len(SECOND)) if (f.start, f.cut) == (start_b, b_cut))
        copy_a = next(f for f in dense_fragments(reference, len(FIRST), bool(a_cut))
                      if (f.start, f.cut) == (copy.start, a_cut))
        trained = exact_candidate(FIRST, SECOND, a, b, body, [(copy.panel, copy_a)])
        assert not trained["clash"] and trained["correct"] == 17 and trained["witnesses"]
        first_forecast = start_b + 1 + int(bool(b_cut) and b_cut <= 1)
        mutant = insert({"p": body}, "p", first_forecast, (chart["E"],))["p"]
        changed = next(f for f in dense_fragments(mutant, len(SECOND), bool(b_cut))
                       if (f.start, f.cut) == (start_b, b_cut))
        rejection = exact_candidate(FIRST, SECOND, a, changed, mutant, [(copy.panel, copy_a)])
        assert rejection["clash"][1] == first_forecast and rejection["correct"] == 16
        controls.append({"markers": [a_mark, b_mark], "start_class": site.start_class, "seam": seam, "decoy": decoy,
                         "positive": trained["correct"], "mutant": rejection["clash"]})
    assert set(Counter(tuple(item["markers"]) for item in controls).values()) == {8}
    return controls


def whole_menu(first, second, data, csv_bodies, class_at, audit_dense=False, keep=False, dense_scorer=dense_panel):
    stats = []
    qualifying = max_overlap = 0
    above_floor = local_exact = 0
    for panel in ORDER:
        found = []

        def candidate(a, b):
            body = csv_bodies[panel]
            start_class = class_at.get((panel, a.start), "unregistered")
            references = ((other, option) for other in ORDER if other != panel for option in data[other][0]
                          if class_at.get((other, option.start), "unregistered") == start_class)
            case = exact_candidate(first, second, a, b, body, references)
            assert case["support"] >= MIN_FORECASTS
            found.append(case)

        counts, maxima, examples = overlap_panel(first, second, data[panel], candidate)
        if audit_dense:
            assert (counts, maxima) == dense_scorer(first, second, csv_bodies[panel])
        for key, (a, b) in examples.items():
            physical_mask(csv_bodies[panel], a, len(first))
            physical_mask(csv_bodies[panel], b, len(second))
            assert maxima[key] == len(literal_support(first, second, a, b))
        eligible = [case for case in found if not case["clash"]]
        above_floor += len(found)
        local_exact += len(eligible)
        qualifying = max(qualifying, max((case["correct"] for case in eligible if case["witnesses"]), default=0))
        max_overlap = max(max_overlap, max(maxima.values()))
        if keep:
            stats.append({"panel": panel, "rows": [{"markers": key, "count": counts[key],
                                                    "maximum": maxima[key],
                                                    "example": [(x.start, x.stop, x.cut) for x in examples[key]]}
                                                   for key in STRATA if key in examples],
                          "at_floor": found})
    return (qualifying, max_overlap, above_floor, local_exact), stats


def null(transform, seed, data, csv_bodies, class_at, observed, dense_scorer=dense_panel):
    rng = random.Random(seed)
    peaks = Counter()
    for draw in range(REPLICATES):
        a, b = transform(rng, FIRST, SECOND)
        dense = draw < 2 or observed[0] > 0
        result, _ = whole_menu(a, b, data, csv_bodies, class_at, audit_dense=dense, dense_scorer=dense_scorer)
        peaks[result] += 1
    return {"seed": seed, "draws": REPLICATES, "maxima": sorted(peaks.items()),
            "qualified_tail": [1 + sum(n for key, n in peaks.items() if key[0] >= observed[0]), 1 + REPLICATES],
            "overlap_tail": [1 + sum(n for key, n in peaks.items() if key[1] >= observed[1]), 1 + REPLICATES]}


def main(started_utc):
    start = perf_counter()
    tiny = audit_tiny()
    hashes = {}
    atlas, physical, csv_bodies, _ = load_inputs(hashes)
    registered = register(ORDER, atlas)
    controls = plants(registered, atlas)
    class_at = {(site.panel, site.start): site.start_class for site in registered}
    data = {panel: prepare_panel(physical[panel], len(FIRST), len(SECOND)) for panel in ORDER}
    observed, details = whole_menu(FIRST, SECOND, data, csv_bodies, class_at, audit_dense=True, keep=True)
    eye_seconds = perf_counter() - start
    print(json.dumps({"eye": observed, "controls": len(controls), "tiny_rows": tiny,
                      "eye_and_controls_seconds": eye_seconds}), flush=True)
    nulls = {kind: null(transform, seed, data, csv_bodies, class_at, observed)
             for kind, transform, seed in zip(("identity", "positions"), (rename_clauses, shuffle_clauses), SEEDS)}
    receipt = {"started_utc": started_utc, "sha256": hashes, "eye": observed, "panels": details, "nulls": nulls,
               "controls": controls, "tiny_rows": tiny, "seconds": perf_counter() - start}
    write_receipt("markers.json", receipt)
    print(json.dumps({key: value for key, value in receipt.items() if key not in {"panels", "controls"}}))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--started-utc", required=True, help="Record of date -u at launch")
    main(parser.parse_args().started_utc)
