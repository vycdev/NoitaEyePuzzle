"""Distinguish a real four-cell unit boundary from even data phase alone."""

from collections import Counter
from time import perf_counter

import screen


SEEDS = range(829001, 829129)
RUNGS = (6, 16, 24)
TRUTHS = {"unit_boundary": 8, "even_phase": 6, "no_switch": 0}


def encode(text, charts, boundary, law):
    duration = TRUTHS[law]
    data = [charts[boundary <= pos < boundary + duration][letter] for pos, letter in enumerate(text)]
    inside = boundary + (3 if law == "even_phase" else 2)
    next_trigger = boundary + (2 if law == "even_phase" else 4)
    data[inside] = screen.MARKER
    data.insert(next_trigger, screen.MARKER)
    data.insert(boundary, screen.MARKER)
    return data


def unit_parse(printed):
    aligned, active, standalone = [], [], []
    left = 0
    changed = False
    for physical, glyph in enumerate(printed):
        if left == 0:
            if glyph == screen.MARKER:
                left, changed = 4, True
                standalone.append(physical)
                continue
            left, changed = 2, False
        aligned.append(glyph)
        active.append(changed)
        left -= 1
    assert left == 0
    return aligned, active, standalone


def phase_parse(printed):
    aligned, active, standalone = [], [], []
    expiry = 0
    for physical, glyph in enumerate(printed):
        pos = len(aligned)
        if glyph == screen.MARKER and pos % 2 == 0:
            expiry = pos + 4
            standalone.append(physical)
            continue
        aligned.append(glyph)
        active.append(pos < expiry)
    return aligned, active, standalone


def physical_parse(printed, boundary, law):
    deleted = boundary + (3 if law == "even_phase" else 5)
    data = [glyph for pos, glyph in enumerate(printed) if pos not in (boundary, deleted)]
    return data, [boundary <= pos < boundary + TRUTHS[law] for pos in range(40)], [boundary, deleted]


def marker_geometry(printed):
    markers = [pos for pos, glyph in enumerate(printed) if glyph == screen.MARKER]
    boundary = markers[0]
    assert len(printed) == 42 and boundary in screen.BOUNDARIES
    assert markers == [boundary, boundary + 3, boundary + 5]
    unit, phase = unit_parse(printed), phase_parse(printed)
    assert unit == physical_parse(printed, boundary, "unit_boundary")
    assert phase == physical_parse(printed, boundary, "even_phase")
    assert {pos for pos, (u, p) in enumerate(zip(unit[1], phase[1])) if u != p} == {boundary + 6, boundary + 7}
    return boundary, unit, phase


def runtime_geometry_control():
    for boundary in screen.BOUNDARIES:
        literal = list(range(42))
        for marker in (boundary, boundary + 3, boundary + 5):
            literal[marker] = screen.MARKER
        given, unit, phase = marker_geometry(literal)
        assert given == boundary
        assert unit[0].index(screen.MARKER) == boundary + 2
        assert phase[0].index(screen.MARKER) == boundary + 3
    return len(screen.BOUNDARIES)


def anchors(train, count, work):
    tables = [{}, {}]
    relations = [set(), set()]
    for text, printed in train[:count]:
        boundary, unit, phase = marker_geometry(printed)
        for chart, positions in enumerate((list(range(boundary)) + list(range(boundary + 9, 40)),
                                           (boundary, boundary + 1, boundary + 4, boundary + 5))):
            for pos in positions:
                assert unit[0][pos] == phase[0][pos] and unit[1][pos] == phase[1][pos] == bool(chart)
                tables[chart][text[pos]] = unit[0][pos]
                work["replayed_anchor_positions"] += 1
        relations[0].update(zip(text[:boundary], printed[:boundary]))
        relations[0].update(zip(text[boundary + 9:], printed[boundary + 11:]))
        for pos, physical in ((boundary, boundary + 1), (boundary + 1, boundary + 2),
                              (boundary + 4, boundary + 6), (boundary + 5, boundary + 7)):
            relations[1].add((text[pos], printed[physical]))
    for table, rows in zip(tables, relations):
        assert len(rows) == len({letter for letter, _ in rows}) == len({glyph for _, glyph in rows})
        assert table == dict(rows)
    return tables


def score(withheld, tables, totals, work):
    exact, errors, phase_errors = 0, 0, 0
    for text, skeleton, printed in withheld:
        boundary, unit, phase = marker_geometry(skeleton)
        positions = [boundary + offset for offset in (0, 1, 6, 7, 8)]
        up = [tables[unit[1][pos]].get(text[pos]) for pos in positions]
        pp = [tables[phase[1][pos]].get(text[pos]) for pos in positions]
        switched, ordinary = tables[1], tables[0]
        first = [switched.get(text[boundary]), switched.get(text[boundary + 1])]
        tail = [ordinary.get(text[boundary + 8])]
        assert up == first + [switched.get(text[boundary + 6]), switched.get(text[boundary + 7])] + tail
        assert pp == first + [ordinary.get(text[boundary + 6]), ordinary.get(text[boundary + 7])] + tail
        actual = [printed[boundary + offset] for offset in (1, 2, 8, 9, 10)]
        assert actual == [physical_parse(printed, boundary, "unit_boundary")[0][pos] for pos in positions]
        assert actual == [physical_parse(printed, boundary, "even_phase")[0][pos] for pos in positions]
        exact += up == actual
        errors += sum(x is not None and x != y for x, y in zip(up, actual))
        phase_errors += sum(x is not None and x != y for x, y in zip(pp[2:4], actual[2:4]))
        work["replayed_target_positions_two_parses"] += 10
    totals.update({"qualified": exact >= 4 and errors == 0 and phase_errors > 0, "exact_windows": exact,
                   "has_rival_contradiction": phase_errors > 0, "unit_predictions_wrong": errors})


def run():
    started = perf_counter()
    source = screen.verse()
    totals = {count: {law: Counter() for law in TRUTHS} for count in RUNGS}
    work = Counter({"finite_marker_layouts": runtime_geometry_control()})
    for seed in SEEDS:
        charts, recipes = screen.draw(source, seed, 30)
        for law in TRUTHS:
            train, withheld = [], []
            for index, recipe in enumerate(recipes):
                start, boundary = recipe["start"], recipe["boundary"]
                text = source[start:start + 40]
                printed = encode(text, charts, boundary, law)
                placed, unit, phase = marker_geometry(printed)
                assert placed == boundary
                model = phase if law == "even_phase" else unit
                active = physical_parse(printed, boundary, law)[1]
                interior = boundary + (3 if law == "even_phase" else 2)
                assert model[0] == [screen.MARKER if p == interior else charts[active[p]][c] for p, c in enumerate(text)]
                masked = text[:boundary + 2] + "??" + text[boundary + 4:]
                if index >= 6:
                    train.append((masked, printed))
                else:
                    withheld.append((masked, [c if c == screen.MARKER else None for c in printed], printed))
                work["physical_glyphs"] += 42
            for count in RUNGS:
                tables = anchors(train, count, work)
                score(withheld, tables, totals[count][law], work)
    counts = {n: {law: m["qualified"] for law, m in arms.items()} for n, arms in totals.items()}
    passed = [n for n, m in counts.items() if m["unit_boundary"] >= 96 and m["even_phase"] <= 16 and m["no_switch"] <= 16]
    screen.write(screen.RESULTS / "unit_midpoint.json", {
        "qualifying": counts, "target_rungs": passed, "matrix": totals, "work_replayed": work,
        "seeds": [SEEDS.start, SEEDS.stop - 1], "training_rungs": RUNGS,
        "runtime_seconds": round(perf_counter() - started, 6), "recipe": "python3 -B scripts/work/W082/unit_midpoint.py",
    })
    print({"qualifying": counts, "target_rungs": passed, "work_replayed": dict(work)})


if __name__ == "__main__":
    run()
