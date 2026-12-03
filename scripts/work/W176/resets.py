"""W176 follow-up D: exact minimum charts for five fixed source lines."""

import itertools
import json
import time
from collections import Counter, defaultdict
from functools import lru_cache

from scripts.work.W176 import boundaries, replay, screen


LINE_PAIRS = tuple(itertools.combinations(range(5), 2))
PHASES = (0, 1, 0, 0, 1)


def forward_edges(charts):
    return tuple((i, j) for i, j in LINE_PAIRS
                 if any(charts[i][glyph] != charts[j][glyph] for glyph in charts[i].keys() & charts[j].keys()))


def pooled_edges(pairs):
    demands = defaultdict(list)
    for line, (text, glyphs) in enumerate(pairs):
        meanings = set(zip(glyphs, text))
        assert len(meanings) == len(set(glyphs))
        for glyph, letter in meanings:
            demands[glyph].append((line, letter))
    edges = set()
    for values in demands.values():
        edges.update((a, b) for (a, x), (b, y) in itertools.combinations(values, 2) if x != y)
    return tuple(sorted(edges))


def fixed_phases_pass(edges):
    return all(PHASES[i] != PHASES[j] for i, j in edges)


@lru_cache(maxsize=1024)
def minimum_charts(edges):
    for k in range(1, 6):
        for colors in itertools.product(range(k), repeat=5):
            if all(colors[i] != colors[j] for i, j in edges):
                return k
    raise AssertionError("each of five internally compatible lines can have its own chart")


def partitions(items):
    if not items:
        yield ()
        return
    item, *tail = items
    for blocks in partitions(tail):
        yield ((item,), *blocks)
        for i, block in enumerate(blocks):
            yield (*blocks[:i], (item, *block), *blocks[i + 1:])


PARTITIONS = sorted(partitions(tuple(range(5))), key=len)


def inverse_minimum(edges):
    for blocks in PARTITIONS:
        if all(not any(a in block and b in block for a, b in edges) for block in blocks):
            return len(blocks)
    raise AssertionError("missing singleton partition")


def exhaustive_graphs():
    assert len(PARTITIONS) == 52
    for mask in range(1 << len(LINE_PAIRS)):
        edges = tuple(pair for bit, pair in enumerate(LINE_PAIRS) if (mask >> bit) & 1)
        assert minimum_charts(edges) == inverse_minimum(edges)
    return 1 << len(LINE_PAIRS)


def local_pairs(bodies, cribs):
    head, named, unnamed = cribs.head, cribs.named, cribs.unnamed
    heads = {}
    for i, start, gap in itertools.product(range(6), screen.OFFSETS, range(9)):
        middle = start + len(head[0]) + gap
        first = screen.bind(bodies[i][start:start + len(head[0])], head[0])
        second = screen.bind(bodies[i][middle:middle + len(head[1])], head[1])
        heads[i, start, gap] = first, second
    nameds, unnameds = {}, {}
    for i, distance in itertools.product(range(6, 9), screen.DISTANCES):
        end = len(bodies[i]) - distance
        for number, line in enumerate(named):
            nameds[i, number, distance] = screen.bind(bodies[i][end - len(line):end], line)
        start_second = end - len(unnamed[1])
        second = screen.bind(bodies[i][start_second:end], unnamed[1])
        for gap in range(9):
            end_first = start_second - gap
            first = screen.bind(bodies[i][end_first - len(unnamed[0]):end_first], unnamed[0])
            unnameds[i, distance, gap] = first, second
    return heads, nameds, unnameds


def summarize(fits):
    histograms = {"original": Counter(), "with_gaps": Counter()}
    fixed_phases = {"original": 0, "with_gaps": 0}
    for layout, edges in fits.items():
        k = minimum_charts(edges)
        two_phase = fixed_phases_pass(edges)
        histograms["with_gaps"][k] += 1
        fixed_phases["with_gaps"] += two_phase
        if layout[2] == layout[-1] == 0:
            histograms["original"][k] += 1
            fixed_phases["original"] += two_phase
    return {"minimum_chart_histograms": histograms, "fixed_two_phase_counts": fixed_phases}


def screen_graphs(registered):
    heads, nameds, unnameds = registered
    exact = {}
    for (i, start, head_gap), head in heads.items():
        if None in head:
            continue
        for (named, number, distance), named_chart in nameds.items():
            if named_chart is None:
                continue
            for other, gap in itertools.product(range(6, 9), range(9)):
                if named == other:
                    continue
                unnamed = unnameds[other, distance, gap]
                if None not in unnamed:
                    loc = (i, start, head_gap, named, other, number, distance, gap)
                    exact[loc] = forward_edges((*head, named_chart, *unnamed))
    return exact


def physical_layouts(physical, lines, provisional):
    # Build line opportunities by position before combining roles. This uses
    # the letter-first predicate and the second-line endpoint directly.
    h0, h1 = lines[0]
    u0, u1 = lines[2]
    left = {}
    for body, start, shift in itertools.product(range(6), (0, 2, 5, 9, 20, 24), range(9)):
        sequence = physical[body]
        second = start + len(h0) + shift
        pairs = [(h0, sequence[start:start + len(h0)]), (h1, sequence[second:second + len(h1)])]
        left[body, start, shift] = tuple(replay.closure([pair], 83) for pair in pairs)
    right, middle = {}, {}
    for body, distance in itertools.product((6, 7, 8), range(5)):
        sequence = physical[body]
        end = len(sequence) - distance
        for number, text in enumerate(lines[1]):
            middle[body, number, distance] = replay.closure([(text, sequence[end - len(text):end])], 83)
        for shift in range(9):
            second = end - len(u1)
            before = second - shift
            pairs = [(u0, sequence[before - len(u0):before]), (u1, sequence[second:end])]
            right[body, distance, shift] = tuple(replay.closure([pair], 83) for pair in pairs)
    for reference, actual in zip(provisional, (left, middle, right)):
        assert set(reference) == set(actual)
        assert all(actual[key] == (tuple(chart is not None for chart in value)
                                   if isinstance(value, tuple) else value is not None)
                   for key, value in reference.items())
    valid = {}
    for (left_panel, at, left_gap), clause in left.items():
        if all(clause):
            for (right_panel, distance, right_gap), closer in right.items():
                if all(closer):
                    for named_panel, number in itertools.product((6, 7, 8), range(8)):
                        if named_panel != right_panel and middle[named_panel, number, distance]:
                            layout = (left_panel, at, left_gap, named_panel, right_panel, number, distance, right_gap)
                            physical_pairs = boundaries.gapped_segments(physical, lines, layout)
                            valid[layout] = pooled_edges(physical_pairs)
    return valid


def controls(plants, lines):
    witnesses = []
    for case in plants:
        a, start, b, c, number, distance = case["layout"]
        layout = a, start, 0, b, c, number, distance, 0
        pairs = boundaries.gapped_segments(case["bodies"], lines, layout)
        assert replay.closure(pairs, 83)
        assert minimum_charts(pooled_edges(pairs)) == 1
        second_head = start + len(lines[0][0])
        second_unnamed = len(case["bodies"][c]) - distance - len(lines[2][1])
        spans = ((a, second_head, len(lines[0][1])), (c, second_unnamed, len(lines[2][1])))
        for x, y in itertools.combinations(screen.GLYPHS, 2):
            chosen = list(case["bodies"])
            transposition = {x: y, y: x}
            for panel, start, width in spans:
                body = chosen[panel]
                altered_line = [transposition.get(glyph, glyph) for glyph in body[start:start + width]]
                chosen[panel] = body[:start] + altered_line + body[start + width:]
            if any(screen.adjacent_repeats(row) for row in chosen):
                continue
            altered = boundaries.gapped_segments(chosen, lines, layout)
            edges = pooled_edges(altered)
            if not edges:
                continue
            assert fixed_phases_pass(edges)
            assert replay.closure([pair for phase, pair in zip(PHASES, altered) if phase == 0], 83)
            assert replay.closure([pair for phase, pair in zip(PHASES, altered) if phase == 1], 83)
            assert not replay.closure(altered, 83)
            assert minimum_charts(edges) == inverse_minimum(edges) == 2
            witnesses.append({"case": case["case"], "swap": [x, y], "conflict_edges": edges})
            break
        else:
            raise RuntimeError(f"No two-chart witness for plant {case['case']}")
    return witnesses


def main():
    start = screen.utc()
    began = time.perf_counter()
    _, cribs = screen.read_source()
    lines = replay.source_lines()
    tiny = exhaustive_graphs()
    bulk = json.loads((screen.GENERATED / "PRIMARY_INPUTS.json").read_text())
    transposed = controls(bulk["plants"], lines)
    bodies = tuple(body[1:] for body in screen.read_csv())
    physical = tuple(body[1:] for body in replay.physical_bodies())
    registered = local_pairs(bodies, cribs)
    forward = screen_graphs(registered)
    independent = physical_layouts(physical, lines, registered)
    assert forward == independent
    assert all(minimum_charts(edges) == inverse_minimum(edges) for edges in independent.values())
    data = summarize(forward)
    minimum_examples = {}
    for layout, edges in sorted(forward.items()):
        key = minimum_charts(edges)
        minimum_examples.setdefault(key, {"layout": layout, "edges": edges})
    data.update({
        "start": start, "end": screen.utc(), "wall_seconds": time.perf_counter() - began,
        "menu_sizes": {"original": 8640, "with_gaps": 8640 * 81},
        "local_replays": [len(arm) for arm in registered],
        "independently_replayed_graphs": len(independent), "tiny_graph_checks": tiny,
        "example_by_minimum_charts": minimum_examples, "two_chart_controls": transposed,
    })
    screen.firm_write(screen.RESULTS / "RESETS.json", data)
    print(json.dumps({key: data[key] for key in ("minimum_chart_histograms", "fixed_two_phase_counts",
                                                "wall_seconds")}))


if __name__ == "__main__":
    main()
