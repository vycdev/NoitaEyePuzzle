"""Frozen apostrophe-aware follow-up at all atlas-core starts."""

from __future__ import annotations

import json
import random
import unicodedata
from collections import Counter, defaultdict
from itertools import combinations, product
from time import perf_counter

from scripts.work.W416 import screen as run

CONTROL_SEED = 41620261206
NULL_SEED = 416225323


def alternate_verse():
    literals, initial = run.read_verse()
    literal = unicodedata.normalize("NFC", literals[1][0]).upper()
    previous = None
    rebuilt = []
    for character in literal:
        if character == "'":
            previous = None
        elif character in run.ALPHABET:
            rebuilt.append((character, int(character == previous)))
            previous = character
    verses = (initial[0], (tuple(rebuilt), *initial[1][1:]))
    changes = [(i, old, new) for i, (old, new) in enumerate(zip(initial[1][0], rebuilt)) if old != new]
    assert changes == [(12, ("A", 1), ("A", 0))]
    return verses, changes


def audit_first_lines(verses, bodies):
    rows = []
    for book, verse in enumerate(verses):
        line = verse[0]
        for panel, body in bodies.items():
            for begin in range(len(body) - len(line) + 1):
                ranks = body[begin:begin + len(line)]
                conflict = run.extend_chart(zip(line, ranks), {}, {})
                repeated_conflict = next((i for i, token in enumerate(line)
                                          if ranks[i] != ranks[line.index(token)]), len(line))
                rows.append([book, panel, begin, len(line) if conflict is None else conflict[0], repeated_conflict])
    return rows


def geometry_index(verses, atlas, bodies, seams):
    placements = {}
    logical = available = 0
    for passage, legs in atlas.items():
        for reverse in (0, 1):
            order = legs[::-1] if reverse else legs
            choices = []
            for book, (panel, left, right) in enumerate(order):
                widths = tuple(map(len, verses[book]))
                possible = []
                for start, mode in product(range(left, right), run.MODES):
                    key = (book, panel, start, mode)
                    if key not in placements:
                        spans, reason = run.line_geometry(panel, start, widths, seams[panel], len(bodies[panel]), mode)
                        placements[key] = spans if not reason else None
                    if placements[key] is not None:
                        possible.append(key)
                choices.append(possible)
            logical += 4 * (order[0][2] - order[0][1]) * (order[1][2] - order[1][1])
            available += len(choices[0]) * len(choices[1])
            yield passage, reverse, choices, placements, logical, available


def eligible_teachers(available_spans, verses, bodies):
    matching = set()
    for key, spans in available_spans.items():
        if spans is None:
            continue
        teacher = verses[key[0]][:2]
        cells = [(token, rank) for line, (panel, begin, end) in zip(teacher, spans[:2])
                 for token, rank in zip(line, bodies[panel][begin:end])]
        if run.extend_chart(cells, {}, {}) is None:
            matching.add(key)
    return matching


def joined_menu(index, verses, bodies):
    eligible = eligible_teachers(index[-1][3], verses, bodies)
    scored = []
    for passage, reverse, choices, coordinates, _, _ in index:
        for left, right in product(*(set(choices_on_leg) & eligible for choices_on_leg in choices)):
            if not run.disjoint(coordinates[left], coordinates[right]):
                continue
            key = (passage, reverse, left[2], right[2], left[3], right[3])
            placement = run.Placement(key, (coordinates[left], coordinates[right]), ("", ""))
            scored.append(run.score(placement, verses, bodies))
    scored.sort(key=lambda row: row["key"])
    return sorted(eligible), scored, run.summary(scored)


def euler_twin(body, rng):
    outgoing = defaultdict(list)
    for vertex, successor in zip(body, body[1:]):
        outgoing[vertex].append(successor)
    for vertex in sorted(outgoing):
        rng.shuffle(outgoing[vertex])
    circular = []
    stack = [body[0]]
    while stack:
        outgoing_here = outgoing[stack[-1]]
        if outgoing_here:
            stack.append(outgoing_here.pop())
        else:
            circular.append(stack.pop())
    twin = circular[::-1]
    if (twin[0], twin[-1]) != (body[0], body[-1]) or Counter(zip(twin, twin[1:])) != Counter(zip(body, body[1:])):
        raise ValueError("Euler construction failed to preserve carrier transitions and endpoints")
    return twin


def followup_controls(verses, index, anchored, lengths):
    rng = random.Random(CONTROL_SEED)
    legal = [entry for entry in anchored if not any(entry.geometry_error)
             and run.disjoint(entry.spans[0], entry.spans[1])]
    groups = [(a, b) for a, b in combinations(legal, 2)
              if run.disjoint(sum(a.spans, ()), sum(b.spans, ()))]
    rng.shuffle(groups)
    controls = []
    for i in range(24):
        group = groups[i % len(groups)]
        bodies, truth = run.plant_group(group, verses, lengths, rng)
        wrong = run.wrong_source(verses, rng)
        pos_teachers, pos_rows, pos_summary = joined_menu(index, verses, bodies)
        neg_teachers, neg_rows, neg_summary = joined_menu(index, wrong, bodies)
        assert pos_teachers == neg_teachers
        planted = {(*place.key[:2], place.spans[0][0][1], place.spans[1][0][1], *place.key[2:])
                   for place in group}
        passed = set(pos_summary["hits"]) >= planted and pos_summary["score"] == 2
        controls.append({"id": i + 1, "bodies": bodies, "truth": truth, "wrong_source": wrong,
                         "teachers": pos_teachers, "positive_rows": pos_rows, "positive_summary": pos_summary,
                         "negative_rows": neg_rows, "negative_summary": neg_summary, "passed": passed})
    return controls


def main():
    before = perf_counter()
    verses, changes = alternate_verse()
    bodies, seams = run.read_carrier()
    atlas = run.read_atlas()
    first_lines = audit_first_lines(verses, bodies)
    index = list(geometry_index(verses, atlas, bodies, seams))
    observed_teachers, observed, observed_summary = joined_menu(index, verses, bodies)
    anchored = list(run.placements(verses, atlas, bodies, seams))
    controls = followup_controls(verses, index, anchored, {p: len(tape) for p, tape in bodies.items()})
    rng = random.Random(NULL_SEED)
    nulls = []
    for _ in range(399):
        surrogate = {panel: euler_twin(body, rng) for panel, body in bodies.items()}
        teachers, rows, summary = joined_menu(index, verses, surrogate)
        nulls.append({"bodies": surrogate, "teachers": teachers, "joins": rows, "summary": summary})
    p = (1 + sum(n["summary"]["score"] >= observed_summary["score"] for n in nulls)) / 400
    paths = (run.GENERATED / "release-controls.json", run.GENERATED / "release-nulls.json")
    for path, packets in zip(paths, (controls, nulls)):
        run.write_json(path, packets)
    result = {
        "token_changes": changes, "tokens": verses, "opportunities": run.opportunity_counts(verses),
        "first_lines": first_lines, "first_line_starts": [sum(row[0] == book for row in first_lines) for book in range(2)],
        "first_line_max_prefix": [max(row[3] for row in first_lines if row[0] == book) for book in range(2)],
        "first_line_full": [sum(row[0] == book and row[3] == len(verses[book][0]) for row in first_lines) for book in range(2)],
        "first_line_full_noninjective": [sum(row[0] == book and row[4] == len(verses[book][0]) for row in first_lines)
                                       for book in range(2)],
        "logical_menu": index[-1][4], "geometrically_supported_menu": index[-1][5],
        "solo_geometries": sum(value is not None for value in index[-1][3].values()),
        "observed_teachers": observed_teachers, "observed_joins": observed, "observed_summary": observed_summary,
        "positive_hits": sum(control["passed"] for control in controls),
        "negative_hits": sum(bool(control["negative_summary"]["score"]) for control in controls),
        "null_scores": dict(Counter(null["summary"]["score"] for null in nulls)), "p_inclusive": p,
        "bulk": {path.name: {"sha256": run.digest(path), "bytes": path.stat().st_size} for path in paths},
        "runtime_seconds": perf_counter() - before,
    }
    run.write_json(run.RESULTS / "APOSTROPHE.json", result)
    print(json.dumps({key: value for key, value in result.items() if key not in ("first_lines", "tokens")}, indent=2))


if __name__ == "__main__":
    main()
