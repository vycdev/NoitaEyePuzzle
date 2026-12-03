#!/usr/bin/env python3
"""Replay W155 with the abbreviated words of Paris BnF Lat. 4627, fol. 143r."""

import itertools
import json
import random
import string
import time
from collections import Counter, defaultdict

from replay import physical_packet, relation_degree
from scan import CSV, JSON, NAMES, RESULT, load_csv
from titles import merge
from variants import bind

FIELDS = ("IND?INOMINES?CTISSIMOACREUERENTISSIMOFRATRE", "EP?O",
          "URBISEP?S", "IND?NOSEMPITERNAMSALUTEM")
TAIL_WORDS = ("URBIS", "EP?S", "IN", "D?NO", "SEMPITERNAM", "SALUTEM")
MARKS = tuple(itertools.product((False, True), repeat=5))
WIDTHS = tuple(itertools.product(range(3, 9), repeat=2))


def shapes(fields):
    for mask in MARKS:
        choices = iter(mask)
        yield tuple("".join(c for c in field if c != "?" or next(choices)) for field in fields)


def chart_text(text, cells):
    return bind({}, "".join(c for c in text if c != "?"),
                tuple(value for c, value in zip(text, cells) if c != "?"))


def windows(start, widths, lengths):
    a, b, c, d = lengths
    j = start + a + widths[0]
    k = j + b + widths[1]
    return (start, j, k, k + c)


def packed(packet, fields):
    placements = 0
    local = defaultdict(list)
    heads = set()
    for mask, patterns in enumerate(shapes(fields)):
        lengths = tuple(map(len, patterns))
        for name, cells in packet.items():
            n = len(cells) - sum(lengths) + 1
            placements += sum(max(0, n - sum(widths)) for widths in WIDTHS)
            for start in range(n - 6):
                first = chart_text(patterns[0], cells[start:start + lengths[0]])
                if first is None:
                    continue
                heads.add((name, start, patterns[0]))
                for widths in WIDTHS:
                    if start + sum(widths) >= n:
                        continue
                    starts = windows(start, widths, lengths)
                    rest = {i: chart_text(patterns[i], cells[starts[i]:starts[i] + lengths[i]]) for i in (1, 2, 3)}
                    if any(chart is None for chart in rest.values()):
                        continue
                    joined = merge(first, rest[1])
                    if joined is None:
                        continue
                    train = merge(joined, rest[2])
                    if train is None or merge(train, rest[3]) is None:
                        continue
                    greeting = tuple((c, cells[starts[3] + i]) for i, c in enumerate(patterns[3]) if c != "?")
                    local[start].append(((name, start, widths, mask), train, greeting))
    pairs = []
    for legs in local.values():
        for (x, a, g), (y, b, h) in itertools.combinations(legs, 2):
            if x[0] == y[0] or sum(x[2]) == sum(y[2]):
                continue
            opening = merge(a, b)
            if opening is None or min(sum(value in opening for _, value in t) for t in (g, h)) < 8:
                continue
            complete = bind(opening, [c for c, _ in g + h], [value for _, value in g + h])
            if complete is not None:
                pairs.append(tuple(sorted((x, y))))
    return dict(n_layouts=placements, heads=sorted(heads),
                local=sorted(x for legs in local.values() for x, _, _ in legs), pairs=sorted(pairs))


def equations(text, body, start):
    return tuple((char, body[start + i]) for i, char in enumerate(text) if char != "?")


def verify_packed(packet, fields, out):
    menu = 0
    heads = set()
    local = defaultdict(dict)
    for name, cells in packet.items():
        for mask, patterns in enumerate(shapes(fields)):
            a, b, c, d = map(len, patterns)
            for start in range(len(cells) - (a + b + c + d + 6) + 1):
                e = set(equations(patterns[0], cells, start))
                ok = relation_degree(e) is not None
                if ok:
                    heads.add((name, start, patterns[0]))
                for first, last in WIDTHS:
                    end = start + a + b + c + d + first + last
                    if end > len(cells):
                        continue
                    menu += 1
                    if not ok:
                        continue
                    title2 = end - d - c
                    title1 = title2 - last - b
                    rules = e.union(equations(patterns[1], cells, title1), equations(patterns[2], cells, title2))
                    post = equations(patterns[3], cells, end - d)
                    if relation_degree(rules.union(post)) is not None:
                        local[start][name, start, (first, last), mask] = rules, post
    pairs = []
    for options in local.values():
        for x, y in itertools.combinations(options, 2):
            if x[0] == y[0] or sum(x[2]) == sum(y[2]):
                continue
            (c1, g1), (c2, g2) = options[x], options[y]
            opening = c1 | c2
            bound = {v for _, v in opening}
            if relation_degree(opening.union(g1, g2)) is not None:
                if all(sum(v in bound for _, v in greeting) >= 8 for greeting in (g1, g2)):
                    pairs.append(tuple(sorted((x, y))))
    assert menu == out["n_layouts"]
    assert sorted(heads) == out["heads"]
    assert sorted(x for pool in local.values() for x in pool) == out["local"]
    assert sorted(pairs) == out["pairs"]


def suffixes(packet):
    words = TAIL_WORDS
    menu = 0
    matches = set()
    for mark_a, mark_b in itertools.product((False, True), repeat=2):
        spec = (words[0], words[1] if mark_a else words[1].replace("?", ""), words[2],
                words[3] if mark_b else words[3].replace("?", ""), *words[4:])
        for spaces in itertools.product(range(3), repeat=5):
            text = spec[0] + "".join("?" * n + word for n, word in zip(spaces, spec[1:]))
            for name, cells in packet.items():
                stop = len(cells) - len(text) + 1
                menu += max(0, stop)
                for start in range(stop):
                    if chart_text(text, cells[start:start + len(text)]) is not None:
                        matches.add((name, start, (mark_a, mark_b), spaces))
    return menu, matches


def verify_suffixes(packet, menu, matches):
    expected = set()
    total = 0
    for name, cells in packet.items():
        def walk(i, start, right, marks, spaces, relation):
            if i == len(TAIL_WORDS):
                expected.add((name, start, marks, spaces))
                return
            word = TAIL_WORDS[i]
            spaces_options = (0,) if i == 0 else range(3)
            for space in spaces_options:
                for use in ((False, True) if "?" in word else (None,)):
                    text = word if use else word.replace("?", "")
                    left = right + space
                    finish = left + len(text)
                    if finish <= len(cells):
                        more = relation.union(equations(text, cells, left))
                        if relation_degree(more) is not None:
                            next_marks = marks if use is None else marks + (use,)
                            walk(i + 1, start, finish, next_marks, spaces + ((space,) if i else ()), more)

        for start in range(len(cells)):
            walk(0, start, start, (), (), set())
        base = sum(len(word.replace("?", "")) for word in TAIL_WORDS)
        total += sum(max(0, len(cells) - base - sum(choice) + 1)
                     for choice in itertools.product(range(2), range(2), *[range(3)] * 5))
    assert total == menu and expected == matches


def plant(case):
    rng = random.Random(20261203165000 + case)
    drawn = rng.sample(range(83), 52)
    codes = {c: drawn[2 * i:2 * i + 2] for i, c in enumerate(string.ascii_uppercase)}
    flipped = dict(zip(string.ascii_uppercase, list(codes.values())[1:] + list(codes.values())[:1]))
    filler = sorted(set(range(83)) - set(drawn))
    shared, split = {}, {}
    planted = []
    required_tails = set()
    patterns = list(shapes(FIELDS))
    start = 4 + case % 5
    for i, name in enumerate(NAMES):
        m = (9 * case + i) % 32
        widths = (3 + i % 6, 3 + (case + i) % 6)
        text = patterns[m]
        starts = windows(start, widths, tuple(map(len, text)))
        required_tails.add((name, starts[2], MARKS[m][3:], (0,) * 5))
        body = []
        for j in range(150):
            body.append(rng.choice([v for v in filler if not j or v != body[-1]]))
        alternate = body.copy()
        counts = Counter()
        for span_index, (left, letters) in enumerate(zip(starts, text)):
            for position, char in enumerate(letters, left):
                if char != "?":
                    rank = counts[char] % 2
                    body[position] = codes[char][rank]
                    alternate[position] = (flipped if span_index == 3 else codes)[char][rank]
                    counts[char] += 1
        shared[name], split[name] = tuple(body), tuple(alternate)
        planted.append((name, start, widths, m))
    for packet in (shared, split):
        assert all(x != y for body in packet.values() for x, y in zip(body, body[1:]))
    truth = {tuple(sorted((x, y))) for x, y in itertools.combinations(planted, 2) if sum(x[2]) != sum(y[2])}
    return shared, split, required_tails, truth


def source_null(draw):
    rng = random.Random(20261203166000 + draw)
    fields = []
    for field in FIELDS:
        letters = list(field.replace("?", ""))
        rng.shuffle(letters)
        sequence = iter(letters)
        fields.append("".join("?" if c == "?" else next(sequence) for c in field))
    return tuple(fields)


def max_by_start(result):
    return max(Counter(a[1] for a, _ in result["pairs"]).values(), default=0)


def main():
    before = time.monotonic()
    report = {"fields_with_optional_marks": FIELDS, "controls": []}
    for case in range(16):
        shared, split, tails, truth = plant(case)
        for label, packet in (("shared", shared), ("split", split)):
            result = packed(packet, FIELDS)
            verify_packed(packet, FIELDS, result)
            n = len(truth.intersection(result["pairs"]))
            assert n == (len(truth) if label == "shared" else 0), (case, label, n)
            report["controls"].append(dict(case=case, arm=label, injected=len(truth), recovered=n,
                                           pairs=len(result["pairs"])))
        # Walk the planted literal tails directly from their physical coordinates.
        for name, start, marks, _ in tails:
            text = FIELDS[2:]
            spec = tuple(x if mark else x.replace("?", "") for x, mark in zip(text, marks))
            tail = "".join(spec)
            assert chart_text(tail, shared[name][start:start + len(tail)]) is not None
            assert relation_degree(set(equations(tail, shared[name], start))) is not None
        if case in (0, 8):
            menu, matches = suffixes(shared)
            verify_suffixes(shared, menu, matches)
            assert tails <= matches
    report["control_seconds"] = time.monotonic() - before
    packet, frame = physical_packet(JSON, CSV)
    assert packet == load_csv()
    result = packed(packet, FIELDS)
    verify_packed(packet, FIELDS, result)
    menu, matches = suffixes(packet)
    verify_suffixes(packet, menu, matches)
    report["eye"] = result
    report["suffixes"] = {"menu": menu, "matches": sorted(matches)}
    observed = max_by_start(result)
    if observed:
        counts = []
        for draw in range(199):
            texts = source_null(draw)
            null = packed(packet, texts)
            verify_packed(packet, texts, null)
            counts.append(max_by_start(null))
        report["nulls"] = counts
        report["tail"] = (1 + sum(n >= observed for n in counts), 200)
    report["frame"] = frame
    report["seconds"] = time.monotonic() - before
    RESULT.with_name("manuscript.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({"complete_menu": result["n_layouts"], "heads": len(result["heads"]),
                      "complete": len(result["local"]), "pairs": len(result["pairs"]),
                      "suffix_menu": menu, "suffix_matches": len(matches), "seconds": report["seconds"]}, indent=2))


if __name__ == "__main__":
    main()
