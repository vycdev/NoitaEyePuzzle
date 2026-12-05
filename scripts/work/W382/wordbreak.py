"""Reproduce the punctuation- and word-break alignment envelope."""

import argparse
import json
import random
from itertools import accumulate, islice, product
from string import ascii_uppercase
from time import perf_counter

from markers import (STRATA, Fragment, dense_panel, exact_candidate, index_fragments, literal_support, null,
                     overlap_panel, physical_mask, whole_menu)
from run import ORDER, insert, load_inputs, plant_plans, write_receipt
from screen import FIRST, SECOND, register, rename_clauses, shuffle_clauses

FIRST_WORDS = ("SEEKING", "TRUTH", "THE", "WISE")
SECOND_WORDS = ("FIND", "INSTEAD", "ITS", "PROFOUND", "ABSENCE")
FIRST_LAYOUT = (tuple(map(len, FIRST_WORDS)), (1, 2, 1))
SECOND_LAYOUT = (tuple(map(len, SECOND_WORDS)), (1, 1, 1, 1))
SEEDS = (382221481, 382221482, 382221483, 382221484)


def masks(layout):
    widths, limits = layout
    boundaries = tuple(accumulate(widths))[:-1]
    output = []
    for allocation in product(*(range(limit + 1) for limit in limits)):
        skipped = []
        for boundary, count in zip(boundaries, allocation):
            i = boundary + len(skipped)
            skipped.extend(range(i, i + count))
        output.append(tuple(skipped))
    return tuple(output)


def word_fragments(body, layout):
    width = sum(layout[0])
    layouts = masks(layout)
    for stop in range(width, len(body) + 1):
        for setting in layouts:
            start = stop - width - len(setting)
            if start >= 0:
                labels = tuple(body[start + i] for i in range(stop - start) if i not in setting)
                assert len(labels) == width
                yield Fragment(start, stop, setting, labels)


def dense_builder(layout):
    widths, limits = layout

    def build(body, width, marked):
        assert width == sum(widths)
        choices = tuple(allocation for allocation in product(*(range(limit + 1) for limit in limits))
                        if any(allocation) == marked)
        for start in range(len(body) - width + 1):
            for allocation in choices:
                selections, skips = [], []
                index = start
                for word, after in zip(widths, (*allocation, 0)):
                    selections.extend(range(index, index + word))
                    index += word
                    skips.extend(range(index - start, index + after - start))
                    index += after
                if index <= len(body):
                    yield Fragment(start, index, tuple(skips), tuple(body[i] for i in selections))

    return build


def prepare_panel(body, left_layout, right_layout):
    a = tuple(word_fragments(body, left_layout))
    b = tuple(word_fragments(body, right_layout))
    return index_fragments(a, b, sum(left_layout[0]))


def word_dense(first, second, body):
    return dense_panel(first, second, body, dense_builder(FIRST_LAYOUT), dense_builder(SECOND_LAYOUT))


def audit_tiny():
    rng = random.Random(SEEDS[3])
    total = 0
    for i in range(48):
        a_layout = ((1, 2, 1), (2, 1)) if i % 2 else ((2, 1), (1,))
        b_layout = ((1, 1, 2), (1, 1))
        first = "".join(rng.choices("ABCD", k=sum(a_layout[0])))
        second = "".join(rng.choices("ABCD", k=sum(b_layout[0])))
        body = tuple(rng.choices(range(6), k=rng.randrange(7, 18)))
        a_build, b_build = dense_builder(a_layout), dense_builder(b_layout)
        counts = dict.fromkeys(STRATA, 0)
        maxima = dict.fromkeys(STRATA, 0)
        for a_mark, b_mark in STRATA:
            for a in a_build(body, len(first), a_mark):
                for b in b_build(body, len(second), b_mark):
                    if a.stop <= b.start:
                        counts[a_mark, b_mark] += 1
                        n = len(literal_support(first, second, a, b))
                        maxima[a_mark, b_mark] = max(maxima[a_mark, b_mark], n)
        assert (counts, maxima) == dense_panel(first, second, body, a_build, b_build)
        assert (counts, maxima) == overlap_panel(first, second, prepare_panel(body, a_layout, b_layout))[:2]
        total += sum(counts.values())
    return total


def framed(glyphs, skipped, markers):
    letters = iter(glyphs)
    punctuation = iter(markers)
    return tuple(next(punctuation) if i in skipped else next(letters) for i in range(len(glyphs) + len(skipped)))


def plants(registered, atlas):
    rng = random.Random(SEEDS[2])
    left_masks, right_masks = masks(FIRST_LAYOUT), masks(SECOND_LAYOUT)
    out = []
    for i, (site, copy, _) in enumerate(islice(plant_plans(registered, atlas), 24)):
        a_mask = left_masks[i % len(left_masks)]
        b_mask = right_masks[i % len(right_masks)]
        drawn = rng.sample(range(83), 28)
        letter_chart = dict(zip(ascii_uppercase, drawn))
        label_a, label_b = (tuple(letter_chart[c] for c in text) for text in (FIRST, SECOND))
        marker_cycle = tuple(drawn[-2:]) * 3
        fill = sorted(set(range(83)) - set(drawn))
        initial = {panel: tuple(rng.choices(fill, k=172)) for panel in (site.panel, copy.panel)}
        first_block = framed(label_a, a_mask, marker_cycle)
        second_block = framed(label_b, b_mask, marker_cycle[::-1])
        initial = insert(initial, site.panel, site.start, first_block)
        initial = insert(initial, copy.panel, copy.start, first_block)
        seam = 0 if i % 4 == 0 else 1 + i % 16
        start_b = site.start + len(first_block) + seam
        packet = insert(initial, site.panel, start_b, second_block)
        carrier = packet[site.panel]
        a = next(f for f in word_fragments(carrier, FIRST_LAYOUT) if (f.start, f.cut) == (site.start, a_mask))
        b = next(f for f in word_fragments(carrier, SECOND_LAYOUT) if (f.start, f.cut) == (start_b, b_mask))
        copy_a = next(f for f in dense_builder(FIRST_LAYOUT)(packet[copy.panel], len(FIRST), bool(a_mask))
                      if (f.start, f.cut) == (copy.start, a_mask))
        true_chart_inverse = {glyph: c for c, glyph in letter_chart.items()}
        read = "".join(true_chart_inverse[g] for g in a.glyphs + b.glyphs)
        assert read == FIRST + SECOND
        fit = exact_candidate(FIRST, SECOND, a, b, carrier, [(copy.panel, copy_a)])
        assert fit["correct"] == 17 and not fit["clash"] and fit["witnesses"]
        mutant_position = physical_mask(carrier, b, len(SECOND))[0][1]
        mutant = insert(packet, site.panel, mutant_position, (letter_chart["E"],))[site.panel]
        bad = next(f for f in dense_builder(SECOND_LAYOUT)(mutant, len(SECOND), bool(b_mask))
                   if (f.start, f.cut) == (start_b, b_mask))
        bad_fit = exact_candidate(FIRST, SECOND, a, bad, mutant, [(copy.panel, copy_a)])
        assert bad_fit["correct"] == 16 and bad_fit["clash"][1] == mutant_position
        out.append({"first_mask": a_mask, "second_mask": b_mask, "start_class": site.start_class,
                    "seam": seam, "positive": fit["correct"], "mutant_clash": bad_fit["clash"]})
    assert {tuple(row["first_mask"]) for row in out} == set(left_masks)
    assert {tuple(row["second_mask"]) for row in out} == set(right_masks)
    return out


def main(started_utc):
    start = perf_counter()
    assert "".join(FIRST_WORDS) == FIRST and "".join(SECOND_WORDS) == SECOND
    assert len(set(masks(FIRST_LAYOUT))) == 12 and len(set(masks(SECOND_LAYOUT))) == 16
    tiny = audit_tiny()
    hashes = {}
    atlas, physical, csv_bodies, _ = load_inputs(hashes)
    registered = register(ORDER, atlas)
    controls = plants(registered, atlas)
    class_at = {(site.panel, site.start): site.start_class for site in registered}
    data = {panel: prepare_panel(physical[panel], FIRST_LAYOUT, SECOND_LAYOUT) for panel in ORDER}
    observed, details = whole_menu(FIRST, SECOND, data, csv_bodies, class_at, audit_dense=True, keep=True,
                                   dense_scorer=word_dense)
    print(json.dumps({"eye": observed, "controls": len(controls), "tiny_rows": tiny,
                      "eye_and_controls_seconds": perf_counter() - start}), flush=True)
    nulls = {kind: null(transform, seed, data, csv_bodies, class_at, observed, dense_scorer=word_dense)
             for kind, transform, seed in zip(("identity", "positions"), (rename_clauses, shuffle_clauses), SEEDS)}
    receipt = {"started_utc": started_utc, "sha256": hashes, "eye": observed, "panels": details,
               "first_masks": masks(FIRST_LAYOUT), "second_masks": masks(SECOND_LAYOUT),
               "nulls": nulls, "controls": controls, "tiny_rows": tiny, "seconds": perf_counter() - start}
    write_receipt("wordbreak.json", receipt)
    print(json.dumps({key: value for key, value in receipt.items() if key not in {"panels", "controls"}}))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--started-utc", required=True, help="Record of date -u at launch")
    main(parser.parse_args().started_utc)
