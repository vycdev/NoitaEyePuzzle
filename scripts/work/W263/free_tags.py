"""Compute exact local chart capacity when tags can vary arbitrarily."""

from __future__ import annotations

import json
from collections import Counter, defaultdict
from itertools import product
from time import perf_counter

from . import replay, screen, spelling


def classes(pattern):
    groups = defaultdict(list)
    for position, identifier in enumerate(pattern):
        groups[identifier].append(position)
    return tuple(tuple(positions) for positions in groups.values())


def capacity(base_pattern, glyph_classes):
    representatives = Counter()
    for first, *rest in glyph_classes:
        source = base_pattern[first]
        if any(base_pattern[i] != source for i in rest):
            return None
        representatives[source] += 1
    return max(representatives.values())


def mask(positions):
    return sum(1 << position for position in positions)


def sparse_masks(glyph_classes):
    return (mask(group[0] for group in glyph_classes if len(group) == 1),
            tuple(mask(group) for group in glyph_classes if len(group) > 1))


def intersection_capacity(base_masks, glyph_masks):
    singles, repeated = glyph_masks
    counts = []
    for base_mask in base_masks:
        intersections = [base_mask & repeated_mask for repeated_mask in repeated]
        if any(overlap not in (0, repeated_mask) for overlap, repeated_mask in zip(intersections, repeated)):
            return None
        counts.append(bin(base_mask & singles).count("1") + sum(bool(overlap) for overlap in intersections))
    return max(counts)


def check_witness(text, glyphs, count):
    index = defaultdict(dict)
    for base, glyph in zip(text, glyphs):
        index[base].setdefault(glyph, len(index[base]))
    symbols = tuple((base, index[base][glyph]) for base, glyph in zip(text, glyphs))
    chart = dict(zip(symbols, glyphs))
    if (len(text) != len(glyphs) or max(tag for _, tag in symbols) + 1 != count
            or len(chart) != len(set(chart.values()))
            or [chart[tagged] for tagged in symbols] != list(glyphs)):
        raise ValueError("Invalid free-tag re-encryption witness")
    return [[*tagged, glyph] for tagged, glyph in chart.items()]


def exhaustive_toy():
    checked, binary_fits = 0, 0
    for width in range(1, 6):
        assigned = tuple(product(range(2), repeat=width))
        for word in product("AB", repeat=width):
            signature = replay.signature(word)
            masks = tuple(mask(group) for group in classes(signature))
            reachable = {replay.signature(tuple(zip(word, tags))) for tags in assigned}
            for glyphs in product(range(3), repeat=width):
                targets = classes(glyphs)
                minimum = capacity(signature, targets)
                independent = intersection_capacity(masks, sparse_masks(targets))
                fits = replay.signature(glyphs) in reachable
                if minimum != independent or (minimum is not None and minimum <= 2) != fits:
                    raise ValueError("Exhaustive binary-tag criterion disagreement")
                checked += 1
                binary_fits += fits
    return checked, binary_fits


def group_windows(physical, csv, widths):
    index = defaultdict(list)
    for width, (panel, body) in product(sorted(widths), physical.items()):
        for first in range(len(body) - width + 1):
            last = first + width
            glyphs = body[first:last]
            pattern = replay.signature(glyphs)
            groups = classes(csv[panel][first:last])
            if groups != classes(pattern):
                raise ValueError(f"Window equality-class disagreement for {panel}/{first}/{width}")
            index[width, pattern].append((panel, first))
    grouped = defaultdict(list)
    for (width, pattern), coordinates in index.items():
        groups = classes(pattern)
        grouped[width].append((groups, sparse_masks(groups), coordinates))
    return grouped


def collect_bodies(lines, physical, csv):
    grouped_words = {}
    all_widths = set()
    for label, spacing in product(lines, screen.SPACING):
        groups = defaultdict(list)
        candidates = dict(spelling.variants(lines[label], spacing, spelling.LETTERS))
        for text, edit in candidates.items():
            groups[edit[0] != "unchanged", replay.signature(text)].append(text)
            all_widths.add(len(text))
        grouped_words[label, spacing] = groups
    grouped_windows = group_windows(physical, csv, all_widths)
    histograms = defaultdict(Counter)
    binary = {False: defaultdict(set), True: defaultdict(set)}
    example = {}
    checked = 0
    for (label, spacing), groups in grouped_words.items():
        for (edited, pattern), words in groups.items():
            width = len(pattern)
            base_masks = tuple(mask(group) for group in classes(pattern))
            for glyph_classes, glyph_masks, coordinates in grouped_windows[width]:
                needed = capacity(pattern, glyph_classes)
                if needed != intersection_capacity(base_masks, glyph_masks):
                    raise ValueError(f"Free chart capacity disagreement for {label}/{spacing}/{width}")
                checked += 1
                key = "/".join((label, spacing, "one_edit" if edited else "exact"))
                level = str(needed) if needed is not None else "cross_base_collision"
                histograms[key][level] += len(words) * len(coordinates)
                if needed is None:
                    continue
                if (key, level) not in example:
                    panel, begin = coordinates[0]
                    witness_glyphs = csv[panel][begin:begin + width]
                    example[key, level] = {"case": key, "capacity": needed, "text": words[0],
                                           "panel": panel, "start": begin, "glyphs": witness_glyphs,
                                           "chart": check_witness(words[0], witness_glyphs, needed)}
                if needed <= 2:
                    for panel, start in coordinates:
                        binary[edited][label, spacing, panel].add((start, width))
    return histograms, binary, list(example.values()), checked


def core_pairs(atlas, binary):
    hits = []
    counts = Counter({"exact": 0, "at_most_one_edit_per_leg": 0})
    for passage, legs in atlas.items():
        for labels, spacing, allow_edits in product(screen.ORDER, screen.SPACING, (False, True)):
            candidates = []
            for label, (panel, begin, end) in zip(labels, legs):
                choices = binary[False][label, spacing, panel].copy()
                if allow_edits:
                    choices.update(binary[True][label, spacing, panel])
                candidates.append(sorted((start - begin, width) for start, width in choices
                                         if begin <= start and start + width <= end))
            mode = "at_most_one_edit_per_leg" if allow_edits else "exact"
            counts[mode] += len(candidates[0]) * len(candidates[1])
            for first, second in product(*candidates):
                hits.append([mode, passage, "".join(labels), spacing, first, second])
    if sum(counts.values()) != len(hits):
        raise ValueError("Pair count differs from enumerated witnesses")
    return counts, hits


def shared_chart(lines, atlas, bodies):
    counts, matched = Counter(), []
    for row in screen.compile_menu(lines, atlas, bodies):
        if row.glyphs is None:
            counts["length"] += 1
            continue
        source = "".join(screen.normalize(lines[label], row.spacing) for label in row.lines)
        pattern = replay.signature(source)
        groups = classes(row.glyphs)
        needed = capacity(pattern, groups)
        if needed != intersection_capacity(tuple(mask(group) for group in classes(source)), sparse_masks(groups)):
            raise ValueError(f"Shared free chart capacity disagrees for {row.label()}")
        counts[str(needed) if needed is not None else "cross_base_collision"] += 1
        if needed is not None and needed <= 2:
            matched.append({"cell": row.label(), "capacity": needed,
                            "chart": check_witness(source, row.glyphs, needed)})
    return counts, matched


def main():
    begin = perf_counter()
    lines, atlas = screen.load_lines(), replay.load_atlas()
    toy_comparisons, toy_fits = exhaustive_toy()
    physical, _ = replay.physical_bodies()
    values = screen.load_csv()
    csv = {label: values[key][1:] for label, key in replay.PANELS.items()}
    histograms, binary, witnesses, checked = collect_bodies(lines, physical, csv)
    pairs, hits = core_pairs(atlas, binary)
    shared, shared_hits = shared_chart(lines, atlas, physical)
    binary_counts = {"/".join((label, spacing, "one_edit" if edited else "exact")):
                     sum(len(starts) for (a, b, _), starts in binary[edited].items() if (a, b) == (label, spacing))
                     for label, spacing, edited in product(lines, screen.SPACING, (False, True))}
    report = {"toy_comparisons": toy_comparisons, "toy_binary_fits": toy_fits,
              "distinct_group_comparisons_replayed": checked, "whole_body_histograms": histograms,
              "whole_body_binary_window_counts": binary_counts, "re_encryption_examples": witnesses,
              "dual_core_pair_counts": pairs, "dual_core_pair_hits": hits, "shared_primary_menu": shared,
              "shared_primary_binary_fits": shared_hits, "wall_seconds": perf_counter() - begin}
    screen.write_json("FREE_TAGS.json", report)
    print(json.dumps({key: value for key, value in report.items()
                      if key not in ("re_encryption_examples", "dual_core_pair_hits")}, indent=2))


if __name__ == "__main__":
    main()
