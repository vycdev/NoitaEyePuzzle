#!/usr/bin/env python3
"""Join the complete abbreviated manuscript fields with bounded separators."""

import itertools
import json
import random
import string
import time
from collections import Counter, defaultdict

from manuscript import FIELDS, MARKS, TAIL_WORDS, WIDTHS, chart_text, equations, suffixes, verify_suffixes
from replay import physical_packet, relation_degree
from scan import CSV, JSON, NAMES, RESULT, load_csv
from titles import merge

HEAD = ("IN", "D?I", "NOMINE", "S?CTISSIMO", "AC", "REUERENTISSIMO", "FRATRE")
TITLE = FIELDS[1]
assert "".join(HEAD) == FIELDS[0]


def spell(word, mark):
    return word if mark else word.replace("?", "")


def choices(word):
    if "?" in word:
        return ((False, spell(word, False)), (True, word))
    return ((None, word),)


def plan(words, marks, gaps, start):
    marks = iter(marks)
    for word, gap in zip(words, gaps + (0,)):
        text = spell(word, next(marks)) if "?" in word else word
        yield start, text
        start += len(text) + gap


def forward_heads(cells):
    """Grow each compatible head from its opening, retaining the exact positions."""
    word_charts = [
        [(mark, text, {i: chart for i in range(len(cells) - len(text) + 1)
                       if (chart := chart_text(text, cells[i:i + len(text)])) is not None})
         for mark, text in choices(word)] for word in HEAD
    ]
    ends = defaultdict(list)

    def visit(word, start, end, marks, gaps, chart):
        if word == len(HEAD):
            ends[end].append((start, marks, gaps, chart))
            return
        for gap in (range(3) if word else (0,)):
            k = end + gap
            for flag, text, placements in word_charts[word]:
                sub = placements.get(k)
                if sub is None:
                    continue
                new = merge(chart, sub)
                if new is not None:
                    visit(word + 1, start, k + len(text), marks + ((flag,) if flag is not None else ()),
                          gaps + ((gap,) if word else ()), new)

    for i in range(len(cells)):
        visit(0, i, i, (), (), {})
    return ends


def backward_heads(cells, end, opening):
    """Walk directly from the first title towards the head, using relation sets."""
    found = []

    def visit(word, end, marks, gaps, relation):
        if word < 0:
            found.append((end, marks, gaps))
            return
        w = HEAD[word]
        for gap in ((0,) if word == len(HEAD) - 1 else range(3)):
            cut = end - gap
            for flag, text in choices(w):
                start = cut - len(text)
                if start < 0:
                    continue
                complete = relation.union(equations(text, cells, start))
                if relation_degree(complete) is not None:
                    visit(word - 1, start, ((flag,) if flag is not None else ()) + marks,
                          ((gap,) if word != len(HEAD) - 1 else ()) + gaps, complete)

    visit(len(HEAD) - 1, end, (), (), opening)
    return found


def source_fields(start, widths, marks, gaps):
    head = list(plan(HEAD, marks[:2], gaps[:6], start))
    previous, text = head[-1]
    title_at = previous + len(text) + widths[0]
    middle = spell(TITLE, marks[2])
    suffix_at = title_at + len(middle) + widths[1]
    return head + [(title_at, middle)] + list(plan(TAIL_WORDS, marks[3:], gaps[6:], suffix_at))


def suffix_relation(packet, name, start, marks, gaps):
    return {pair for offset, text in plan(TAIL_WORDS, marks, gaps, start)
            for pair in equations(text, packet[name], offset)}


def solve(packet, suffix_hits):
    heads = {name: forward_heads(cells) for name, cells in packet.items()}
    row = {name: sum(map(len, ends.values())) for name, ends in heads.items()}
    compatible = []
    for name, right, right_marks, right_gaps in suffix_hits:
        cells = packet[name]
        tail = dict((glyph, letter) for letter, glyph in suffix_relation(packet, name, right, right_marks, right_gaps))
        for widths in WIDTHS:
            for title_flag, title in choices(TITLE):
                left = right - widths[1] - len(title)
                end = left - widths[0]
                if end not in heads[name]:
                    continue
                middle = chart_text(title, cells[left:left + len(title)])
                if middle is None:
                    continue
                last = merge(tail, middle)
                if last is None:
                    continue
                for start, marks, gaps, chart in heads[name][end]:
                    complete = merge(last, chart)
                    if complete is not None:
                        record = name, start, widths, marks + (title_flag,) + right_marks, gaps + right_gaps
                        compatible.append(record)
                        for i, text in source_fields(*record[1:]):
                            assert all(complete[value] == letter for letter, value in equations(text, cells, i))
    return row, sorted(compatible)


def verify(packet, suffix_hits, actual):
    expected = []
    for name, right, right_marks, right_gaps in suffix_hits:
        cells = packet[name]
        ending = suffix_relation(packet, name, right, right_marks, right_gaps)
        for last in range(6):
            for flag in (False, True):
                title = spell(TITLE, flag)
                left = right - 3 - last - len(title)
                if left < 3 + len(FIELDS[0].replace("?", "")):
                    continue
                trained = ending.union(equations(title, cells, left))
                if relation_degree(trained) is None:
                    continue
                for first in range(3, 9):
                    for start, hm, hg in backward_heads(cells, left - first, trained):
                        expected.append((name, start, (first, last + 3), hm + (flag,) + right_marks, hg + right_gaps))
    assert sorted(expected) == actual


def nominal(packet):
    counts = {0: 1}
    choices_by_slot = [(0, 1)] * 5 + [(0, 1, 2)] * 11 + [range(3, 9)] * 2
    for widths in choices_by_slot:
        updated = Counter()
        for before, n in counts.items():
            for width in widths:
                updated[before + width] += n
        counts = updated
    assert sum(counts.values()) == 32 * 3**11 * 36
    fixed = sum(len(field.replace("?", "")) for field in FIELDS)
    return {name: sum(n * max(0, len(cells) - fixed - width + 1) for width, n in counts.items())
            for name, cells in packet.items()}


def plant(case):
    rng = random.Random(20261203167000 + case)
    greeting = sorted(set(FIELDS[-1].replace("?", "")))
    glyphs = rng.sample(range(83), 52 + 2 * len(greeting))
    chart = {letter: glyphs[2 * i:2 * i + 2] for i, letter in enumerate(string.ascii_uppercase)}
    alternate = {letter: glyphs[52 + 2 * i:54 + 2 * i] for i, letter in enumerate(greeting)}
    filler = sorted(set(range(83)) - set(glyphs))
    positive, disjoint, conflicting = {}, {}, {}
    planted = []
    for i, name in enumerate(NAMES[:2]):
        start, u, v = 4 + case, 3 + case % 6, 3 + i
        marks = MARKS[(9 * case + i) % 32]
        gaps = tuple((case + i + j) % 3 for j in range(11))
        coord = name, start, (u, v), marks, gaps
        planted.append(coord)
        body, wrong = [], []
        for j in range(125):
            body.append(rng.choice([v for v in filler if j == 0 or v != body[-1]]))
        wrong = body.copy()
        counts = Counter()
        known = []
        seen = {}
        ending = []
        fields = source_fields(*coord[1:])
        assert "".join(text.replace("?", "") for _, text in fields) == "".join(FIELDS).replace("?", "")
        for index, (left, text) in enumerate(fields):
            for position, letter in enumerate(text, left):
                if letter != "?":
                    rank = counts[letter] % 2
                    body[position] = chart[letter][rank]
                    wrong[position] = (alternate if index >= 10 else chart)[letter][rank]
                    counts[letter] += 1
                    known.append((letter, body[position]))
                    if index < 10:
                        seen[body[position]] = letter
                    else:
                        ending.append(position)
        assert relation_degree(set(known)) == 2
        corrupted = known.copy()
        corrupted[0] = next((known[0][0], v) for c, v in known if c != known[0][0])
        assert relation_degree(set(corrupted)) is None
        switched = body.copy()
        a = next(body[position] for position in ending if body[position] in seen)
        b = min(glyph for glyph, letter in seen.items() if letter != seen[a])
        exchange = {a: b, b: a}
        for position in ending:
            switched[position] = exchange.get(body[position], body[position])
        positive[name], disjoint[name], conflicting[name] = tuple(body), tuple(wrong), tuple(switched)
    return positive, disjoint, conflicting, set(planted)


def main():
    before = time.monotonic()
    report = {"controls": []}
    for case in range(8):
        shared, disjoint, conflicting, truth = plant(case)
        for arm, packet in (("shared", shared), ("disjoint_aliases", disjoint), ("conflicting", conflicting)):
            menu, ends = suffixes(packet)
            verify_suffixes(packet, menu, ends)
            n_heads, fits = solve(packet, sorted(ends))
            verify(packet, ends, fits)
            exact = len(truth.intersection(fits))
            assert exact == (0 if arm == "conflicting" else len(truth)), (case, arm, exact)
            report["controls"].append(dict(case=case, arm=arm, injected=len(truth), recovered=exact,
                                           heads=sum(n_heads.values()), suffixes=len(ends), local_fits=len(fits)))
    report["control_seconds"] = time.monotonic() - before
    packet, frame = physical_packet(JSON, CSV)
    assert packet == load_csv()
    prior = json.loads(RESULT.with_name("manuscript.json").read_text())
    assert prior["frame"] == frame
    suffix = [(name, start, tuple(marks), tuple(gaps)) for name, start, marks, gaps in prior["suffixes"]["matches"]]
    heads, fits = solve(packet, suffix)
    verify(packet, suffix, fits)
    report["eye"] = dict(complete_layout_menu=nominal(packet), heads=heads, suffixes=len(suffix), local_fits=fits)
    report["frame"] = frame
    report["seconds"] = time.monotonic() - before
    RESULT.with_name("manuscript_spaced.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report["eye"], indent=2))


if __name__ == "__main__":
    main()
