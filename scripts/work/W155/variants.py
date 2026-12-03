#!/usr/bin/env python3
"""W155's expanded fixed-source menu and reverse-chart transfer."""

import itertools
import json
import random
import string
import time
from collections import Counter, defaultdict
from functools import lru_cache

from replay import physical_packet, verify_variants
from scan import CSV, JSON, NAMES, RESULT, SOURCE, WIDTHS, load_csv, spans

CAPS = (1, 2, 125)
LABELS = ("literal", "collapsed", "folded", "folded_collapsed")
SEED = 20261203158000


def collapse(text):
    return "".join(char for char, _ in itertools.groupby(text))


FOLDED = tuple(text.replace("V", "U") for text in SOURCE)
VARIANTS = (SOURCE, tuple(map(collapse, SOURCE)), FOLDED, tuple(map(collapse, FOLDED)))
GAPS = tuple(sum(widths) for widths in WIDTHS)


def bind(chart, letters, glyphs):
    assert len(letters) == len(glyphs)
    bound = chart.copy()
    for letter, glyph in zip(letters, glyphs):
        if bound.setdefault(glyph, letter) != letter:
            return None
    return bound


def degree(chart):
    return max(Counter(chart.values()).values(), default=0)


def isolated(cells, text):
    return {
        start: chart for start in range(len(cells) - len(text) + 1)
        if (chart := bind({}, text, cells[start:start + len(text)])) is not None
    }


@lru_cache(maxsize=None)
def layout_menu(lengths, fixed_cells):
    layouts = pairs = 0
    pair_counts = []
    for start in range(max(lengths) - fixed_cells - min(GAPS) + 1):
        gap_counts = [Counter(width for width in GAPS if start + fixed_cells + width <= length)
                      for length in lengths]
        layouts += sum(sum(counts.values()) for counts in gap_counts)
        available = sum(sum(a.values()) * sum(b.values()) - sum(k * b[g] for g, k in a.items())
                        for a, b in itertools.combinations(gap_counts, 2))
        pairs += available
        pair_counts.append(available)
    return layouts, pairs, pair_counts


def grade(first, second, greeting):
    left_chart, left_end = first
    right_chart, right_end = second
    opening = bind(left_chart, right_chart.values(), right_chart.keys())
    if opening is None:
        return None
    after_left = bind(opening, greeting, left_end)
    complete = None if after_left is None else bind(after_left, greeting, right_end)
    reverse = min(sum(glyph in opening for glyph in row) for row in (left_end, right_end))
    forward = sum(letter in opening.values() for letter in greeting)
    return degree(opening), reverse, forward, complete


def scan_variant(packet, source):
    head_hits = {name: isolated(body, source[0]) for name, body in packet.items()}
    head_degrees = Counter(degree(chart) for windows in head_hits.values() for chart in windows.values())
    greeting_hits = {name: isolated(body, source[-1]) for name, body in packet.items()}
    greeting_degrees = Counter(degree(chart) for windows in greeting_hits.values() for chart in windows.values())
    layouts = defaultdict(list)
    training_counts = Counter()
    complete_counts = Counter()
    for name, firsts in head_hits.items():
        cells = packet[name]
        for start, head in firsts.items():
            for width in WIDTHS:
                _, middle, last, ending = spans(start, width, source)
                if ending.stop > len(cells):
                    continue
                prelude = bind(head, source[1] + source[2], cells[middle] + cells[last])
                if prelude is None:
                    continue
                training_counts[degree(prelude)] += 1
                end_cells = cells[ending]
                full = bind(prelude, source[-1], end_cells)
                if full is not None:
                    complete_counts[degree(full)] += 1
                    layouts[start].append((name, width, prelude, end_cells))

    counts = {cap: Counter() for cap in CAPS}
    hits = {cap: [] for cap in CAPS}
    for start, placements in layouts.items():
        for left, right in itertools.combinations(placements, 2):
            if left[0] == right[0] or sum(left[1]) == sum(right[1]):
                continue
            result = grade(left[2:], right[2:], source[-1])
            if result is None:
                continue
            before, reverse, forward, complete = result
            for cap in CAPS:
                if before > cap:
                    continue
                counts[cap]["joint_training_among_full_local"] += 1
                if (forward if cap == 1 else reverse) < 8:
                    continue
                counts[cap]["enough_forced_among_full_local"] += 1
                if complete is not None and degree(complete) <= cap:
                    counts[cap][start] += 1
                    hits[cap].append((start, left[:2], right[:2]))
    total_layouts, total_pairs, pairs_per_start = layout_menu(tuple(map(len, packet.values())), sum(map(len, source)))
    return {
        "menu": (total_layouts, total_pairs, pairs_per_start),
        "head_degrees": dict(head_degrees), "greeting_degrees": dict(greeting_degrees),
        "training_degrees": dict(training_counts), "complete_degrees": dict(complete_counts),
        "counts": {cap: dict(count) for cap, count in counts.items()},
        "hits": {cap: sorted(options) for cap, options in hits.items()},
    }


def scan_all(packet, sources):
    return [scan_variant(packet, source) for source in sources]


def maximum(scans):
    return max((count for row in scans for cap in CAPS for start, count in row["counts"][cap].items()
                if isinstance(start, int)), default=0)


def compact(scans):
    return [{**row, "hits": {cap: len(options) for cap, options in row["hits"].items()}} for row in scans]


def targeted_controls():
    chart = {3: "A", 4: "B"}
    greeting = "AAAAAAAAAB"
    exact = (3,) * 9 + (4,)
    wrong = (4,) + exact[1:]
    new_alias = (5,) + exact[1:]
    assert grade((chart, exact), (chart, wrong), greeting) == (1, 10, 10, None)
    a, reverse, forward, full = grade((chart, exact), (chart, new_alias), greeting)
    assert a == 1 and reverse == 9 and forward == 10 and degree(full) == 2 and full == {**chart, 5: "A"}


def plant(case, variant, start, arm):
    rng = random.Random(SEED + 2 * case + arm)
    aliases = arm + 1
    glyphs = rng.sample(range(83), 26 * aliases)
    chart = {letter: glyphs[i * aliases:(i + 1) * aliases] for i, letter in enumerate(string.ascii_uppercase)}
    spare = sorted(set(range(83)).difference(glyphs))
    packet = {}
    true_spans = []
    for i, name in enumerate(NAMES):
        widths = WIDTHS[(9 * case + i) % len(WIDTHS)]
        true_spans.append((name, widths))
        cells = []
        for j in range(160):
            previous = cells[-1] if j else None
            cells.append(rng.choice([glyph for glyph in spare if glyph != previous]))
        counts = Counter()
        for text, indices in zip(variant, spans(start, widths, variant)):
            for position, letter in zip(range(indices.start, indices.stop), text):
                cells[position] = chart[letter][counts[letter] % aliases]
                counts[letter] += 1
        if arm:
            assert all(a != b for a, b in zip(cells, cells[1:]))
        packet[name] = tuple(cells)
    return packet, true_spans, chart


def replay_plant(packet, true_spans, chart, source, start, aliases):
    count = 0
    for name, (first, second) in true_spans:
        a, b, c, d = map(len, source)
        indices = list(range(start, start + a))
        middle = start + a + first
        indices.extend(range(middle, middle + b))
        suffix = middle + b + second
        indices.extend(range(suffix, suffix + c + d))
        sequence = "".join(source)
        for i, (index, letter) in enumerate(zip(indices, sequence)):
            assert packet[name][index] == chart[letter][sequence[:i].count(letter) % aliases]
            count += 1
    return count


def sources_for_null(draw):
    variants = []
    for index, variant in enumerate(VARIANTS):
        rng = random.Random(20261203157000 + 4 * draw + index)
        shuffled = []
        for span in variant:
            letters = list(span)
            rng.shuffle(letters)
            shuffled.append("".join(letters))
        variants.append(tuple(shuffled))
    return variants


def main():
    before = time.monotonic()
    report = {"variant_sources": dict(zip(LABELS, VARIANTS)), "plants": []}
    targeted_controls()
    for i, variant in enumerate(VARIANTS):
        for j, start in enumerate((4, 9, 17, 25)):
            for arm in (0, 1):
                packet, placements, chart = plant(4 * i + j, variant, start, arm)
                scans = scan_all(packet, VARIANTS)
                for source, scan in zip(VARIANTS, scans):
                    verify_variants(packet, source, scan)
                true_pairs = {(start, left, right) for left, right in itertools.combinations(placements, 2)
                              if sum(left[1]) != sum(right[1])}
                plant_hits = scans[i]["hits"]
                assert all(set(plant_hits[a]) <= set(plant_hits[b]) for a, b in zip(CAPS, CAPS[1:]))
                assert true_pairs <= set(plant_hits[arm + 1])
                assert (true_pairs <= set(plant_hits[1])) == (arm == 0)
                checked = replay_plant(packet, placements, chart, variant, start, arm + 1)
                report["plants"].append(dict(variant=LABELS[i], start=start, arm=arm + 1,
                                             true_pairs=len(true_pairs), checked_cells=checked,
                                             fit_counts={cap: len(plant_hits[cap]) for cap in CAPS}))
    report["plant_seconds"] = time.monotonic() - before

    physical, frame = physical_packet(JSON, CSV)
    assert physical == load_csv()
    scans = scan_all(physical, VARIANTS)
    for source, scan in zip(VARIANTS, scans):
        verify_variants(physical, source, scan)
    report["eye"] = dict(zip(LABELS, scans))
    statistic = maximum(scans)
    if statistic:
        nulls = []
        for draw in range(199):
            sources = sources_for_null(draw)
            scores = scan_all(physical, sources)
            for source, score in zip(sources, scores):
                verify_variants(physical, source, score)
            nulls.append(maximum(scores))
        report["nulls"] = nulls
        report["tail"] = (1 + sum(score >= statistic for score in nulls), 200)
    else:
        report["nulls"] = None
    report["frame"] = frame
    report["seconds"] = time.monotonic() - before
    RESULT.with_name("variants.json").write_text(json.dumps(report, indent=2) + "\n")

    print(json.dumps({"eye": dict(zip(LABELS, compact(scans))), "seconds": report["seconds"]}, indent=2))


if __name__ == "__main__":
    main()
