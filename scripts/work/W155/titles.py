#!/usr/bin/env python3
"""Check the exact titles and greeting with the long opening left unconstrained."""

import itertools
import json
import random
import sys
import time
from collections import Counter

from replay import physical_packet, relation_degree
from scan import CSV, JSON, NAMES, RESULT, ROOT, SOURCE, load_csv, plant, spans
from variants import VARIANTS, bind, plant as alias_plant

sys.path.append(str(ROOT / "scripts/work/W060"))
from gate import euler_draw

TAIL = SOURCE[1:]
WIDTHS = tuple(range(6, 17))
PREFIX = 25
N_DRAWS = 199


def merge(left, right):
    return bind(left, right.values(), right.keys())


def menus(packet, source):
    a, b, d = map(len, source)
    greeting = [len(cells) - d + 1 for cells in packet.values()]
    by_width = [{width: max(0, len(cells) - d - b - a - width + 1) for width in WIDTHS}
                for cells in packet.values()]
    count = lambda rows: sum(x * y for x, y in itertools.combinations(rows, 2))
    return dict(greeting_windows=sum(greeting), greeting_pairs=count(greeting),
                tail_layouts=sum(sum(row.values()) for row in by_width),
                tail_pairs=count([sum(row.values()) for row in by_width]),
                tail_pairs_different_width=count([sum(row.values()) for row in by_width]) -
                sum(count([row[width] for row in by_width]) for width in WIDTHS))


def scan(packet, source=TAIL):
    a, b, d = map(len, source)
    endings, last_matches, full_matches = [], [], []
    title_count = 0
    for name, cells in packet.items():
        for g in range(len(cells) - d + 1):
            ending = bind({}, source[2], cells[g:g + d])
            if ending is not None:
                endings.append((name, g, ending))
            if g < b:
                continue
            closest = bind({}, source[1], cells[g - b:g])
            if closest is None:
                continue
            if ending is not None and merge(closest, ending) is not None:
                last_matches.append((name, g))
            for width in WIDTHS:
                left = g - b - width - a
                if left < 0:
                    break
                two_titles = bind(closest, source[0], cells[left:left + a])
                if two_titles is None:
                    continue
                title_count += 1
                if ending is not None and merge(two_titles, ending) is not None:
                    full_matches.append(((name, g, width), two_titles, cells[g:g + d]))

    greeting_pairs = []
    for (name, g, x), (other, h, y) in itertools.combinations(endings, 2):
        if name != other and merge(x, y) is not None:
            greeting_pairs.append(((name, g), (other, h)))
    pairs = []
    for (leg1, x, g1), (leg2, y, g2) in itertools.combinations(full_matches, 2):
        if leg1[0] == leg2[0]:
            continue
        training = merge(x, y)
        if training is None:
            continue
        if min(sum(value in training for value in cells) for cells in (g1, g2)) < 8:
            continue
        extension = bind(training, source[2] * 2, g1 + g2)
        if extension is not None:
            for (name, greeting, width), expected in ((leg1, g1), (leg2, g2)):
                closest = greeting - b
                earliest = closest - width - a
                assert "".join(extension[glyph] for glyph in packet[name][earliest:earliest + a]) == source[0]
                assert "".join(extension[glyph] for glyph in packet[name][closest:greeting]) == source[1]
                assert "".join(extension[glyph] for glyph in expected) == source[2]
            pairs.append((leg1, leg2))
    return {"menu": menus(packet, source), "greetings": [(name, g) for name, g, _ in endings],
            "greeting_pairs": greeting_pairs, "second_title_and_greeting": last_matches,
            "both_title_layouts": title_count, "full_local": [row[0] for row in full_matches],
            "transfers": pairs, "different_width": sum(x[-1] != y[-1] for x, y in pairs)}


def verify(packet, source, result):
    """Enumerate layouts by the first title position rather than by greeting."""
    a, b, d = map(len, source)
    isolated, title_and_greeting, full = {}, [], {}
    trained = available = 0
    width_counts = {}
    for name, cells in packet.items():
        width_counts[name] = Counter()
        for g, _ in enumerate(cells[:len(cells) - d + 1]):
            relation = set(zip(source[2], cells[g:g + d]))
            if relation_degree(relation) is None:
                continue
            isolated[name, g] = relation
            if g >= b:
                before = zip(source[1], cells[g - b:g])
                if relation_degree(relation.union(before)) is not None:
                    title_and_greeting.append((name, g))

        for width in range(6, 17):
            for left in range(len(cells) - (a + width + b + d) + 1):
                available += 1
                width_counts[name][width] += 1
                middle = left + a + width
                g = middle + b
                titles = set(zip(source[0], cells[left:left + a]))
                titles.update(zip(source[1], cells[middle:g]))
                if relation_degree(titles) is None:
                    continue
                trained += 1
                if (name, g) in isolated and relation_degree(titles | isolated[name, g]) is not None:
                    full[name, g, width] = titles, tuple(zip(source[2], cells[g:g + d]))

    greeting_pairs = [(p, q) for p, q in itertools.combinations(isolated, 2)
                      if p[0] != q[0] and relation_degree(isolated[p] | isolated[q]) is not None]
    pairs = []
    for x, y in itertools.combinations(full, 2):
        if x[0] == y[0]:
            continue
        a1, g1 = full[x]
        a2, g2 = full[y]
        opening = a1 | a2
        if relation_degree(opening) is None:
            continue
        bound = {glyph for _, glyph in opening}
        if all(sum(glyph in bound for _, glyph in ending) >= 8 for ending in (g1, g2)):
            if relation_degree(opening.union(g1, g2)) is not None:
                pairs.append((x, y))

    both, unequal = 0, 0
    for x, y in itertools.combinations(width_counts.values(), 2):
        for p, q in itertools.product(x, y):
            both += x[p] * y[q]
            if p != q:
                unequal += x[p] * y[q]
    n_greeting = [max(0, len(cells) - len(source[2]) + 1) for cells in packet.values()]
    assert result["menu"] == dict(greeting_windows=sum(n_greeting),
                                  greeting_pairs=sum(p * q for p, q in itertools.combinations(n_greeting, 2)),
                                  tail_layouts=available, tail_pairs=both, tail_pairs_different_width=unequal)
    assert list(isolated) == result["greetings"]
    assert title_and_greeting == result["second_title_and_greeting"]
    assert set(full) == set(result["full_local"])
    assert trained == result["both_title_layouts"]
    assert greeting_pairs == result["greeting_pairs"]
    assert sorted(pairs) == sorted(result["transfers"])
    assert sum(x[-1] != y[-1] for x, y in pairs) == result["different_width"]


def true_pairs(source, start, assignments):
    legs = [(name, spans(start, widths, source)[-1].start, widths[-1]) for name, widths in assignments]
    return set(itertools.combinations(legs, 2)), {(name, g) for name, g, _ in legs}


def seed_source(draw):
    rng = random.Random(20261203160000 + draw)
    source = []
    for field in TAIL:
        letters = list(field)
        rng.shuffle(letters)
        source.append("".join(letters))
    return tuple(source)


def euler_packet(packet, draw):
    rng = random.Random(20261203159000 + draw)
    null = {}
    for name, cells in packet.items():
        replacement = cells[:PREFIX - 1] + tuple(euler_draw(cells[PREFIX - 1:], rng))
        assert replacement[:PREFIX] == cells[:PREFIX] and replacement[-1] == cells[-1]
        assert len(replacement) == len(cells) and Counter(replacement) == Counter(cells)
        assert Counter(zip(replacement, replacement[1:])) == Counter(zip(cells, cells[1:]))
        null[name] = replacement
    return null


def compact(result):
    return {k: len(v) if isinstance(v, list) else v for k, v in result.items() if k != "menu"}


def controls():
    checked = []
    for case in range(16):
        start, widths, _, chart, _, common, split = plant(case)
        assignments = list(zip(NAMES, widths))
        expected, greetings = true_pairs(SOURCE, start, assignments)
        for label, packet in (("shared", common), ("split", split)):
            result = scan(packet)
            verify(packet, TAIL, result)
            assert greetings <= set(result["greetings"])
            recovered = len(expected.intersection(result["transfers"]))
            assert recovered == (len(expected) if label == "shared" else 0)
            checked.append(dict(case=case, arm=label, injected=len(expected), recovered=recovered, **compact(result)))
        if not case:
            name, layout = assignments[0]
            slices = spans(start, layout, SOURCE)
            title_glyphs = set(common[name][slices[1]] + common[name][slices[2]])
            cells = list(common[name])
            position = next(i for i in range(slices[3].start, slices[3].stop) if cells[i] in title_glyphs)
            replacement = min(title_glyphs.difference([cells[position]]))
            changed = {**common, name: tuple(cells[:position] + [replacement] + cells[position + 1:])}
            result = scan(changed)
            verify(changed, TAIL, result)
            keep = {p for p in expected if all(leg[0] != name for leg in p)}
            assert keep == set(result["transfers"]).intersection(expected)
            checked.append(dict(case=case, arm="one_wrong_known_glyph", injected=len(expected),
                                recovered=len(keep), **compact(result)))

        variant = VARIANTS[case // 4]
        start = (4, 9, 17, 25)[case % 4]
        packet, widths, _ = alias_plant(case, variant, start, 1)
        result = scan(packet)
        verify(packet, TAIL, result)
        expected, _ = true_pairs(variant, start, widths)
        assert expected <= set(result["transfers"])
        checked.append(dict(case=case, arm="no_double_two_aliases", injected=len(expected),
                            recovered=len(expected), **compact(result)))
    return checked


def main():
    before = time.monotonic()
    report = {"controls": controls(), "nulls": {"source": [], "euler": []}}
    report["control_seconds"] = time.monotonic() - before
    packet, frame = physical_packet(JSON, CSV)
    assert packet == load_csv()
    result = scan(packet)
    verify(packet, TAIL, result)
    report["eye"] = result
    report["frame"] = frame
    unique = set()
    changed = []
    for draw in range(N_DRAWS):
        source = seed_source(draw)
        shuffled = scan(packet, source)
        verify(packet, source, shuffled)
        report["nulls"]["source"].append(compact(shuffled))
        null = euler_packet(packet, draw)
        unique.add(tuple(null.values()))
        changed.append(sum(x != y for name in packet for x, y in zip(packet[name], null[name])))
        shuffled = scan(null)
        verify(null, TAIL, shuffled)
        report["nulls"]["euler"].append(compact(shuffled))
    report["euler_unique"] = len(unique)
    report["euler_changed_range"] = (min(changed), max(changed))
    report["tails"] = {name: (1 + sum(row["different_width"] >= result["different_width"] for row in records),
                             1 + N_DRAWS) for name, records in report["nulls"].items()}
    report["seconds"] = time.monotonic() - before
    RESULT.with_name("titles.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({key: report[key] for key in ("eye", "tails", "seconds")}, indent=2))


if __name__ == "__main__":
    main()
