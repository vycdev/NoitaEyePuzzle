"""Check which constraints survive weaker registration and independent charts."""

from __future__ import annotations

import json
from collections import Counter
from itertools import product
from random import Random
from time import perf_counter

from . import replay, screen


def qualify_geometry(lines):
    rng = Random(2631802)
    letters = "ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ"
    rotate = str.maketrans(letters, letters[1:] + letters[0])
    mutation_categories = Counter()
    for label, spacing, chart, replicate in product(lines, screen.SPACING, screen.CHARTS, range(2)):
        left = lines[label]
        right = [word.translate(rotate) for word in left]
        a = replay.decode_text(left, spacing, chart)
        b = replay.decode_text(right, spacing, chart)
        first = (screen.SPACING.index(spacing) + 2 * replicate) % 4
        size = len(a)
        fingerprint = replay.signature(a)
        if a == b or fingerprint != replay.signature(b) or first + size > 34:
            raise RuntimeError("Positive kernel control is invalid")
        pads = iter(range(max(fingerprint) + 1, 83))
        pattern = tuple(next(pads) for _ in range(first)) + fingerprint
        pattern += tuple(next(pads) for _ in range(34 - len(pattern)))
        left_map, right_map = (rng.sample(range(83), max(pattern) + 1) for _ in range(2))
        x, y = (tuple(mapping[token] for token in pattern) for mapping in (left_map, right_map))
        x_slice, y_slice = x[first:first + size], y[first:first + size]
        if (replay.first_inequality(x, y) is not None
                or replay.first_inequality(a, x_slice) is not None
                or replay.first_inequality(b, y_slice) is not None):
            raise RuntimeError("Synthetic atlas placement does not fit")
        raw = screen.normalize(right, spacing)
        site = next(j for j in range(len(b)) if b[j] in b[:j])
        replacement = next(letter for letter in letters if letter not in raw)
        mutant = raw[:site] + replacement + raw[site + 1:]
        mutated = screen.tokens(mutant, chart)
        if replay.first_inequality(a, mutated) is None or replay.first_inequality(mutated, y_slice) is None:
            raise RuntimeError("Matched one-letter kernel mutation was accepted")
        mutation_categories[chart] += 1
    return mutation_categories


def scan_legs(lines, physical, csv_bodies):
    totals, found = Counter(), set()
    conflict_causes = {chart: Counter() for chart in screen.CHARTS}
    detail = {}
    for label, spacing, chart in product(lines, screen.SPACING, screen.CHARTS):
        word_set = lines[label]
        tokens = replay.decode_text(word_set, spacing, chart)
        kernel = replay.signature(tokens)
        independent = screen.tokens(screen.normalize(word_set, spacing), chart)
        if tokens != independent:
            raise ValueError(f"Tag constructors disagree for {label}/{spacing}/{chart}")
        n = len(tokens)
        for panel, body in physical.items():
            tested, fits = len(body) - n + 1, 0
            for start in range(tested):
                window = body[start:start + n]
                physical_fit = kernel == replay.signature(window)
                conflict = replay.first_inequality(independent, csv_bodies[panel][start:start + n])
                if physical_fit != (conflict is None):
                    raise ValueError(f"Disagreement at {label}/{spacing}/{chart}/{panel}/{start}")
                if physical_fit:
                    found.add((label, spacing, chart, panel, start))
                    fits += 1
                else:
                    cause = "source_repeat_splits" if tokens[conflict[0]] == tokens[conflict[1]] else "glyph_repeat_collides"
                    conflict_causes[chart][cause] += 1
            totals[chart] += tested
            detail[f"{label}/{spacing}/{chart}/{panel}"] = [tested, fits]
    return totals, found, detail, conflict_causes


def core_pairs(lines, atlas, found):
    counts = {chart: Counter() for chart in screen.CHARTS}
    surviving, leg_fits = [], set()
    for passage, legs in atlas.items():
        for labels, spacing, chart in product(screen.ORDER, screen.SPACING, screen.CHARTS):
            lengths = [len(screen.normalize(lines[label], spacing)) for label in labels]
            offsets = [range(stop - begin - n + 1) for (_, begin, stop), n in zip(legs, lengths)]
            for which, (leg, label, positions) in enumerate(zip(legs, labels, offsets)):
                panel, begin, _ = leg
                for shift in positions:
                    leg_fits.add((passage, which, label, spacing, chart, shift,
                                  (label, spacing, chart, panel, begin + shift) in found))
            for pair in product(*offsets):
                same_start = pair[0] == pair[1]
                both_fit = all((label, spacing, chart, panel, begin + shift) in found
                               for label, (panel, begin, _), shift in zip(labels, legs, pair))
                counts[chart]["all_placements"] += 1
                counts[chart]["same_start"] += int(same_start)
                counts[chart]["both_fit"] += int(both_fit)
                if both_fit:
                    surviving.append([passage, labels, spacing, chart, pair])
    return counts, surviving, {chart: {"leg_placements": sum(row[4] == chart for row in leg_fits),
                                      "leg_fits": sum(row[4] == chart and row[-1] for row in leg_fits)}
                               for chart in screen.CHARTS}


def aligned_certificates(lines, atlas, bodies):
    kernels, anchors = [], []
    for labels, spacing, chart in product(screen.ORDER, screen.SPACING, screen.CHARTS):
        left, right = [screen.tokens(screen.normalize(lines[label], spacing), chart) for label in labels]
        n = min(len(left), len(right))
        conflict = replay.first_inequality(left[:n], right[:n])
        if (conflict is None) != (replay.signature(left[:n]) == replay.signature(right[:n])):
            raise ValueError("Source isomorphism checks disagree")
        kernels.append({"lines": labels, "spacing": spacing, "chart": chart,
                        "overlap": n, "first_conflict": conflict})
    for placement in screen.compile_menu(lines, atlas, bodies):
        if placement.glyphs is None:
            continue
        boundary = len(screen.normalize(lines[placement.lines[0]], placement.spacing))
        if placement.glyphs[0] == placement.glyphs[boundary]:
            anchors.append(placement.label() + [placement.glyphs[0]])
    return kernels, anchors


def main():
    start = perf_counter()
    atlas, lines = replay.load_atlas(), screen.load_lines()
    controls = qualify_geometry(lines)
    physical, _ = replay.physical_bodies()
    raw = screen.load_csv()
    csv_bodies = {label: raw[key][1:] for label, key in replay.PANELS.items()}
    certificates, anchors = aligned_certificates(lines, atlas, csv_bodies)
    totals, found, detail, causes = scan_legs(lines, physical, csv_bodies)
    pair_counts, core_fits, core_legs = core_pairs(lines, atlas, found)
    report = {"geometry_controls_positive_and_negative": controls,
              "aligned_source_certificates": certificates, "aligned_first_glyph_survivors": anchors,
              "whole_body_placements": totals, "whole_body_fits": sorted(found),
              "whole_body_first_conflict_causes": causes, "whole_body_context_counts": detail,
              "core_pairs": pair_counts, "compatible_core_pairs": core_fits, "core_legs": core_legs,
              "wall_seconds": perf_counter() - start}
    screen.write_json("REGISTRATION.json", report)
    print(json.dumps({key: value for key, value in report.items() if key != "whole_body_context_counts"},
                     ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
