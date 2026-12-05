"""Independent physical and equality-partition replay of the apostrophe follow-up."""

from __future__ import annotations

import json
import re
from bisect import bisect_right
from collections import Counter
from itertools import product
from time import perf_counter

from scripts.work.W416 import replay as audit


def recompute_tags():
    literals, _, original = audit.verse_text()
    joined = ()
    # Separate groups at the printed apostrophe before removing any other punctuation.
    for group in literals[1][0].upper().split("'"):
        keep = re.sub("[^A-ZÅÄÖ]", "", group)
        joined += tuple((letter, int(letter == predecessor)) for predecessor, letter in zip(" " + keep, keep))
    return (original[0], (joined, *original[1][1:]))


def solo_table(verse, raw, seams, atlas):
    solo = {}
    linked = []
    total = geometric = 0
    for passage, legs in atlas:
        for reverse, ordering in enumerate((legs, legs[::-1])):
            left, right = ordering
            total += ((left[2] - left[1]) * 2) * ((right[2] - right[1]) * 2)
            book_spans = [[], []]
            for book, (p, a, b) in enumerate(ordering):
                a_width, b_width, c_width = map(len, verse[book])
                for i in range(a, b):
                    mid = bisect_right(seams[p], i)
                    candidates = [("contiguous", i + a_width, i + a_width + b_width)]
                    if mid + 1 < len(seams[p]):
                        candidates.append(("native", seams[p][mid], seams[p][mid + 1]))
                    for layout, j, k in candidates:
                        if i + a_width <= j and j + b_width <= k and k + c_width <= len(raw[p]):
                            key = (book, p, i, layout)
                            solo[key] = ((p, i, i + a_width), (p, j, j + b_width), (p, k, k + c_width))
                            book_spans[book].append(key)
            geometric += len(book_spans[0]) * len(book_spans[1])
            linked.append((passage, reverse, *book_spans))
    return solo, linked, total, geometric


def all_rows(source, body, physical, solo, linked):
    eligible = set()
    for key, spans in solo.items():
        first, second = source[key[0]][:2]
        tokens = first + second
        observed = sum((body[p][i:j] for p, i, j in spans[:2]), [])
        if [tokens.index(t) for t in tokens] == [observed.index(rank) for rank in observed]:
            eligible.add(key)
    rows = []
    for passage, reverse, left, right in linked:
        for a, b in product(left, right):
            if a not in eligible or b not in eligible:
                continue
            if audit.occupied((solo[a],), physical).isdisjoint(audit.occupied((solo[b],), physical)):
                key = (passage, reverse, a[2], b[2], a[3], b[3])
                rows.append(audit.audit_row((key, (solo[a], solo[b]), ("", "")), source, body))
    rows.sort(key=lambda row: row["key"])
    return sorted(eligible), rows, audit.census(rows, physical)


def check_first_lines(source, raw, expected):
    compared = []
    for book, verse in enumerate(source):
        line = verse[0]
        for panel, ranks in raw.items():
            for begin in range(len(ranks) - len(line) + 1):
                observed = ranks[begin:begin + len(line)]
                pair_checks = [(j, a == b, observed[i] == observed[j])
                               for i, a in enumerate(line) for j, b in enumerate(line) if i < j]
                exact = min((j for j, pattern, actual in pair_checks if pattern != actual), default=len(line))
                relaxed = min((j for j, pattern, actual in pair_checks if pattern and not actual), default=len(line))
                compared.append([book, panel, begin, exact, relaxed])
    assert compared == expected
    return len(compared)


def check_controls(path, source, raw, physical, atlas, seams, solo, linked):
    hits = errors = witnesses = 0
    for packet in audit.load_json(path):
        tape = packet["bodies"]
        for p, body in tape.items():
            assert body[0] == 66 and len(body) == len(raw[p])
            assert all(a != b for a, b in zip(body, body[1:]))
        eligible, rows, summary = all_rows(source, tape, physical, solo, linked)
        assert audit.canonical(eligible) == packet["teachers"]
        assert audit.canonical(rows) == packet["positive_rows"]
        assert audit.canonical(summary) == packet["positive_summary"]
        wrong = audit.thaw(packet["wrong_source"])
        for expected, observed in zip(source, wrong):
            assert observed[:2] == expected[:2]
            expected_third, observed_third = expected[2], observed[2]
            assert set(expected_third) == set(observed_third)
            assert [token[1] for token in expected_third] == [token[1] for token in observed_third]
            assert len(expected_third) == len(observed_third)
            for verse in source:
                tokens = set(verse[0] + verse[1])
                assert [t in tokens for t in expected_third] == [t in tokens for t in observed_third]
            taught = set(source[0][0] + source[0][1] + source[1][0] + source[1][1])
            assert any(a != b and a in taught for a, b in zip(expected_third, observed_third))
        neg_eligible, negative_rows, negative_summary = all_rows(wrong, tape, physical, solo, linked)
        assert neg_eligible == eligible
        assert audit.canonical(negative_rows) == packet["negative_rows"]
        assert audit.canonical(negative_summary) == packet["negative_summary"]
        original = {key: spans for key, spans, reasons in audit.rebuild(source, atlas, raw, seams) if not any(reasons)}
        planted_points = set()
        keys = set()
        eye_counts = 0
        for plant in packet["truth"]:
            key = tuple(plant["key"])
            spans = original[key]
            key6 = (*key[:2], spans[0][0][1], spans[1][0][1], *key[2:])
            keys.add(key6)
            points = audit.occupied(spans, physical)
            assert planted_points.isdisjoint(points)
            planted_points.update(points)
            chart = {tuple(token): rank for token, rank in plant["chart"]}
            for leg, (verse, intervals) in enumerate(zip(source, spans)):
                delta = plant["delta"] if leg else 0
                for line, (panel, a, b) in zip(verse, intervals):
                    for token, coordinate, observed_rank in zip(line, physical[panel][a:b], tape[panel][a:b]):
                        rank = (chart[token] + delta) % 83
                        assert rank == observed_rank and len(coordinate) == 3
                        digits = rank // 25, rank // 5 % 5, rank % 5
                        assert int("".join(map(str, digits)), 5) == observed_rank
                        eye_counts += len(coordinate)
        assert eye_counts == len(planted_points)
        passed = keys <= set(summary["hits"]) and summary["score"] == 2
        assert passed == packet["passed"]
        hits += passed
        errors += bool(negative_summary["hits"])
        witnesses += len(keys)
    return hits, errors, witnesses


def main():
    before = perf_counter()
    saved = audit.load_json(audit.RESULTS / "APOSTROPHE.json")
    source = recompute_tags()
    assert audit.canonical(source) == saved["tokens"]
    raw, physical, seams = audit.reconstruct()
    atlas = list(audit.atlas_rows(raw))
    comparisons = check_first_lines(source, raw, saved["first_lines"])
    solo, linked, total, geometric = solo_table(source, raw, seams, atlas)
    assert (total, geometric, len(solo)) == (saved["logical_menu"], saved["geometrically_supported_menu"],
                                            saved["solo_geometries"])
    eligible, rows, observed = all_rows(source, raw, physical, solo, linked)
    assert audit.canonical(eligible) == saved["observed_teachers"]
    assert audit.canonical(rows) == saved["observed_joins"]
    assert audit.canonical(observed) == saved["observed_summary"]
    hits, errors, witnesses = check_controls(audit.GENERATED / "release-controls.json", source, raw, physical,
                                             atlas, seams, solo, linked)
    assert (hits, errors) == (saved["positive_hits"], saved["negative_hits"])
    baseline = {p: Counter(zip(tape, tape[1:])) for p, tape in raw.items()}
    totals = Counter()
    unique = set()
    unchanged = 0
    for packet in audit.load_json(audit.GENERATED / "release-nulls.json"):
        simulated = packet["bodies"]
        unique.add(tuple(tuple(simulated[p]) for p in raw))
        unchanged += simulated == raw
        for p, body in simulated.items():
            assert len(raw[p]) == len(body) and raw[p][0] == body[0] and raw[p][-1] == body[-1]
            assert Counter(zip(body, body[1:])) == baseline[p]
            assert Counter(body) == Counter(raw[p])
        teachers, joins, summary = all_rows(source, simulated, physical, solo, linked)
        assert audit.canonical(teachers) == packet["teachers"]
        assert audit.canonical(joins) == packet["joins"]
        assert audit.canonical(summary) == packet["summary"]
        totals[summary["score"]] += 1
    assert audit.canonical(totals) == saved["null_scores"]
    assert (1 + sum(n for score, n in totals.items() if score >= observed["score"])) / 400 == saved["p_inclusive"]
    report = {
        "solo_first_line_checks": comparisons,
        "pair_geometries": geometric,
        "positive": hits, "wrong_third": errors, "disjoint_no_double_plants": witnesses,
        "null_scores": totals, "distinct_null_sets": len(unique), "unchanged_null_sets": unchanged,
        "runtime_seconds": perf_counter() - before,
    }
    (audit.RESULTS / "APOSTROPHE_REPLAY.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report))


if __name__ == "__main__":
    main()
