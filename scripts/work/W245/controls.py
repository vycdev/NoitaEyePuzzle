"""Synthetic boundary extensions paired with a count-preserving single-leg null."""

import random
from collections import Counter

from replay import audit_geometry, physical_triangles
from screen import Core, build_geometry, coordinates, ensure_core_patterns, equality_pattern, literal_hits, score


def base_five(value):
    first, rest = divmod(value, 25)
    second, third = divmod(rest, 5)
    return first, second, third


def render(body, panel):
    """Render alternating triangles, using both full and partial terminal blocks."""
    framed = (110 + panel, *body)
    rows = []
    for offset in range(0, len(framed), 12):
        top = []
        bottom = []
        group = framed[offset:offset + 12]
        for start in range(0, len(group), 2):
            a, b, c = base_five(group[start])
            top.extend((a, b))
            bottom.append(c)
            if start + 1 < len(group):
                d, e, f = base_five(group[start + 1])
                top.append(f)
                bottom.extend((e, d))
        rows.extend((top, bottom))
    return rows


def replay_packet(bodies):
    return tuple(tuple(t["value"] for t in physical_triangles(render(body, panel)))[1:]
                 for panel, body in enumerate(bodies))


def plant_case(rng, index):
    bodies = [[3 * panel + (i % 3) for i in range(86)] for panel in range(6)]
    rows = []
    truth = []
    first_cut = None
    for pair in range(2):
        a, b = 2 * pair, 2 * pair + 1
        size = 2 + (index + 2 * pair) % 4
        displacement = 1 if (index + pair) % 2 == 0 else -1
        left = (index // 2 + pair) % 2 == 0
        clipped = (index // 4 + pair) % 2 == 0
        width = rng.randrange(9, 14)
        if left and clipped:
            i = 24 + size + rng.randrange(2) - min(0, displacement)
        else:
            i = rng.randrange(40, 50)
        j = i + displacement
        label_base = 30 + 26 * pair
        glyphs = list(range(label_base, label_base + 26))
        rng.shuffle(glyphs)
        left_names, right_names, donors = glyphs[:5], glyphs[5:10], glyphs[10:10 + size]
        pattern = (0, 1, 2, 0, 3, 4, 2, 1, 4, 3)
        words = [pattern[k % len(pattern)] for k in range(width)]
        bodies[a][i:i + width] = [left_names[k] for k in words]
        bodies[b][j:j + width] = [right_names[k] for k in words]
        eligible_names = left_names.copy()
        rng.shuffle(eligible_names)
        inner = left_names[words[0 if left else -1]]
        touching = size - 1 if left else 0
        if eligible_names[touching] == inner:
            eligible_names[touching], eligible_names[1 if touching == 0 else 0] = (
                eligible_names[1 if touching == 0 else 0], eligible_names[touching])
        borrowed = eligible_names[:size]
        start = i - size if left else i + width
        other = start + displacement
        bodies[a][start:start + size] = borrowed
        bodies[b][other:other + size] = borrowed
        donor_start = 75 if left else 25
        bodies[b][donor_start:donor_start + size] = donors
        if not left and clipped:
            # Keep the whole planted run but truncate at least one of the eight flank cells.
            tail = size + rng.randrange(2)
            bodies[a] = bodies[a][:start + tail]
            bodies[b] = bodies[b][:other + tail + 1]
        rows.append(Core(f"main-{pair}", a, i, b, j, width))
        trim = 0 if index % 3 == 0 else 2
        rows.append(Core(f"nested-{pair}", a, i + trim, b, j + trim, width - 2 * trim))
        truth.append((a, start, b, other, size))
        if pair == index % 2:
            cut = {source: target for source, target in zip(borrowed, donors)}
            cut.update(zip(donors, borrowed))
            first_cut = b, cut
        assert all(glyph in bodies[a][i:i + width] for glyph in borrowed)
        assert all(glyph not in bodies[b][j:j + width] for glyph in borrowed)

    positives = tuple(tuple(body) for body in bodies)
    cut_panel, cut_chart = first_cut
    negatives = list(positives)
    negatives[cut_panel] = tuple(cut_chart.get(glyph, glyph) for glyph in positives[cut_panel])
    negatives = tuple(negatives)
    assert sum(a != b for a, b in zip(positives, negatives)) == 1
    assert positives[cut_panel][:24] == negatives[cut_panel][:24]
    assert Counter(positives[cut_panel]) == Counter(negatives[cut_panel])
    assert equality_pattern(positives[cut_panel]) == equality_pattern(negatives[cut_panel])
    assert all(x != y for body in positives for x, y in zip(body, body[1:]))
    return positives, negatives, tuple(rows), tuple(truth), cut_panel


def run_controls():
    rng = random.Random(24522026)
    trials = []
    for index in range(24):
        plants, negatives, rows, truth, cut_panel = plant_case(rng, index)
        geometry = build_geometry(tuple(map(len, plants)), rows, rows)
        for bodies in (plants, negatives):
            ensure_core_patterns(rows, bodies)
            physical = replay_packet(bodies)
            assert physical == bodies
            audit_geometry(physical, rows, rows, geometry)
        result, spans, selected = score(literal_hits(geometry.flank_cells, plants))
        negative, negative_spans, _ = score(literal_hits(geometry.flank_cells, negatives))
        recovered = result[0] == 2 and set(truth) <= set(spans)
        retained = tuple(span for span in truth if span[2] != cut_panel)
        assert negative[0] == 1 and negative_spans == retained
        trials.append({
            "index": index + 1, "planted": [coordinates(run) for run in truth],
            "positive_score": result, "recovered": recovered, "negative_score": negative,
            "positive_spans": [coordinates(run) for run in spans],
            "negative_spans": [coordinates(run) for run in negative_spans],
            "opportunities": len(geometry.flank_cells),
            "row_sides_in_bounds_then_masked_in": geometry.rows,
            "selected_pair_count": len(selected),
        })
    return {
        "seed": 24522026, "positive_pass": sum(trial["recovered"] for trial in trials),
        "negative_single_pair": sum(trial["negative_score"][0] == 1 for trial in trials),
        "negative_pass": sum(trial["negative_score"][0] >= 2 for trial in trials),
        "trials": trials,
    }
