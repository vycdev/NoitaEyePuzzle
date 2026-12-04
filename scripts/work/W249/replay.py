"""Independent prediction and corpus replay for the two Ukko clauses."""

from collections import defaultdict
from itertools import combinations, permutations

from scripts.corpus import NAMES, load, triangles
from scripts.work.W249.screen import FORKS, PANELS, Judgement, Placement, scan


def physical_corpus(csv_records):
    derived = load()
    physical = []
    for name, csv_panel in zip(NAMES, csv_records):
        message = derived[name]
        rows = message["rows"]
        assert "5".join("".join(map(str, row)) for row in rows) + "5" == message["rendered_stream"]
        glyphs = [(r, c, 2 * c + r % 2, orientation) for r, row in enumerate(rows)
                  for c, orientation in enumerate(row)]
        assert glyphs == [(g["row"], g["col"], g["x2"], g["orientation"]) for g in message["glyphs"]]
        rebuilt = triangles(rows)
        assert rebuilt == message["trigrams"]
        assert [cell["value"] for cell in rebuilt] == message["values"]
        assert len(rebuilt) == len(csv_panel)
        for cell, csv_cell in zip(rebuilt, csv_panel):
            observed = (int(csv_cell["index"]), int(csv_cell["row_pair"]), csv_cell["type"],
                        csv_cell["digits_base5"], int(csv_cell["value"]))
            expected = (cell["index"], cell["row_pair"], cell["type"], "".join(map(str, cell["digits"])), cell["value"])
            assert observed == expected
        physical.append(rebuilt)
    return tuple(physical)


def conflicting_pairs(cells):
    return [(i, j) for ((i, (letter_a, glyph_a)), (j, (letter_b, glyph_b))) in combinations(enumerate(cells), 2)
            if (letter_a == letter_b) != (glyph_a == glyph_b)]


def replay(bodies, variants):
    depths = {}
    for i, j in combinations(range(len(bodies)), 2):
        left, right = bodies[i], bodies[j]
        depth = 0
        while depth < min(len(left), len(right)) and left[depth] == right[depth]:
            depth += 1
        depths[i, j] = depth if depth < min(len(left), len(right)) else None

    outcomes = {}
    confirmed = defaultdict(list)
    for t in variants:
        for i, j in permutations(range(len(bodies)), 2):
            fork = depths[min(i, j), max(i, j)]
            if fork not in FORKS or fork < len(t.prefix):
                continue
            sample = tuple(bodies[panel][fork:fork + len(text)] for panel, text in zip((i, j), t.arms))
            if any(len(glyphs) != len(text) for glyphs, text in zip(sample, t.arms)):
                continue
            placement = Placement(t.spacing, fork, i, j)
            shared = bodies[j][fork - len(t.prefix):fork]
            assert shared == bodies[i][fork - len(t.prefix):fork]
            assert sample[0][0] != sample[1][0]
            prefix_cells = tuple(zip(t.prefix, shared))
            if conflicting_pairs(prefix_cells):
                outcomes[placement] = Judgement("prefix_conflict")
                continue

            chart = tuple(sorted(set(prefix_cells)))
            predictions = tuple(tuple((k, shared[t.prefix.index(c)], sub[k]) for k, c in enumerate(word)
                                      if c in t.prefix) for word, sub in zip(t.arms, sample))
            if min(map(len, predictions)) < 4:
                outcomes[placement] = Judgement("insufficient_forecasts", chart, predictions)
                continue
            if any(want != got for leg in predictions for _, want, got in leg):
                outcomes[placement] = Judgement("forecast_mismatch", chart, predictions)
                continue
            data = tuple(zip(t.arms[0] + t.arms[1], sample[0] + sample[1]))
            if conflicting_pairs(prefix_cells + data):
                outcomes[placement] = Judgement("extension_conflict", chart, predictions)
                continue
            novel = tuple(sorted({(c, v) for c, v in data if c not in t.prefix}))
            outcomes[placement] = Judgement("hit", chart, predictions, novel)
            confirmed[t.spacing, shared].append((placement, prefix_cells + data))

    best = ()
    for group in confirmed.values():
        for count in range(max(1, len(best)), min(len(group), len(bodies) // 2) + 1):
            for entries in combinations(group, count):
                panels = {p for slot, _ in entries for p in (slot.a_panel, slot.b_panel)}
                if len(panels) != 2 * count or conflicting_pairs(tuple(cell for _, data in entries for cell in data)):
                    continue
                slots = tuple(sorted(slot for slot, _ in entries))
                if len(slots) > len(best) or slots < best:
                    best = slots
    return depths, outcomes, best


def checked_scan(bodies, variants, independent=None):
    primary = scan(bodies, variants)
    actual = replay(bodies if independent is None else independent, variants)
    assert primary == actual
    return primary


def prefix_certificates(physical, variants, eye):
    certificates = []
    _, outcomes, _ = eye
    by_name = {v.spacing: v for v in variants}
    for slot, outcome in sorted(outcomes.items()):
        if outcome.status != "prefix_conflict" or slot.a_panel > slot.b_panel:
            # One certificate for both orientations when both were in bounds.
            swapped = Placement(slot.spacing, slot.fork, slot.b_panel, slot.a_panel)
            if outcome.status != "prefix_conflict" or swapped in outcomes:
                continue
        prefix = by_name[slot.spacing].prefix
        start = slot.fork - len(prefix)
        exemplars = [row[start + 1:slot.fork + 1] for row in (physical[slot.a_panel], physical[slot.b_panel])]
        glyphs = tuple(cell["value"] for cell in exemplars[0])
        assert glyphs == tuple(cell["value"] for cell in exemplars[1])
        conflicts = conflicting_pairs(tuple(zip(prefix, glyphs)))
        i, j = conflicts[0]
        certificates.append({
            "spacing": slot.spacing, "fork": slot.fork,
            "panels": [PANELS[slot.a_panel], PANELS[slot.b_panel]],
            "prefix_start": start, "prefix_glyphs": glyphs,
            "conflicts": len(conflicts), "first_conflicting_letters": prefix[i] + prefix[j],
            "first_conflicting_clocks": [start + i, start + j],
            "first_conflicting_physical_cells": [[cells[i], cells[j]] for cells in exemplars],
        })
    return certificates
