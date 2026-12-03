"""W176 follow-up A: cap-free placements, line gaps, and ending assignments."""

import itertools
import json
import random
import time
from collections import Counter

from scripts.work.W176 import replay, screen


GAPS = range(9)
CAPS = (3, 83)


def starts_census(bodies, cribs, physical, physical_lines):
    head, named, unnamed = screen.clips(cribs)
    tasks = [(head, range(6), "head"), (unnamed, range(6, 9), "unnamed")]
    tasks += [(line, range(6, 9), f"named_{i + 1}") for i, line in enumerate(named)]
    independent_texts = {
        "head": "".join(physical_lines[0]),
        "unnamed": "".join(physical_lines[2]),
        **{f"named_{i + 1}": line for i, line in enumerate(physical_lines[1])},
    }
    report = {}
    for text, panels, role in tasks:
        rows = []
        placements = 0
        physical_text = independent_texts[role]
        assert text == physical_text
        for panel in panels:
            length = len(bodies[panel])
            for start in range(length - len(text) + 1):
                placements += 1
                right = start + len(text)
                partial = screen.bind(bodies[panel][start:right], text)
                independent = replay.combine([replay.groups(physical_text, physical[panel][start:right])], 83)
                assert (partial is None) == (independent is None)
                if partial is not None:
                    cap = max(Counter(partial.values()).values())
                    assert cap == max(map(len, independent.values()))
                    rows.append((screen.SHORT[panel], start, length - right, cap))
        report[role] = {"placements": placements, "compatible": rows}
    return report


def registrations(bodies, cribs):
    heads, named, unnamed = {}, {}, {}
    head = "".join(cribs.head)
    un = "".join(cribs.unnamed)
    head_split, un_split = len(cribs.head[0]), len(cribs.unnamed[0])
    for panel, start, gap in itertools.product(range(6), screen.OFFSETS, GAPS):
        body = bodies[panel]
        seq = body[start:start + head_split] + body[start + head_split + gap:start + len(head) + gap]
        heads[panel, start, gap] = screen.bind(seq, head)
    for panel, dist in itertools.product(range(6, 9), screen.DISTANCES):
        body = bodies[panel]
        end = len(body) - dist
        for number, line in enumerate(cribs.named):
            named[panel, number, dist] = screen.bind(body[end - len(line):end], line)
        for gap in GAPS:
            left = end - len(un) - gap
            join = left + un_split
            seq = body[left:join] + body[join + gap:end]
            unnamed[panel, dist, gap] = screen.bind(seq, un)
    return heads, named, unnamed


def gap_menu(registered):
    report = {}
    for cap in CAPS:
        heads, named, unnamed = ({key: chart for key, chart in role.items() if screen.within_cap(chart, cap)}
                                 for role in registered)
        local = [len(heads), len(named), len(unnamed)]
        anchored = [0, 0]
        peak = [0, 0]
        exact = {}
        for (train, start, head_gap), head in heads.items():
            good = [{key: outcome for key, tail in arm.items()
                     for outcome in [screen.join(head, tail, cap)] if outcome is not None}
                    for arm in (named, unnamed)]
            for role, arm in enumerate(good):
                anchored[role] += len(arm)
                peak[role] = max(peak[role], max((score for _, score in arm.values()), default=0))
            for (panel, number, dist), (left, score_left) in good[0].items():
                for (other, second_dist, un_gap), (right, score_right) in good[1].items():
                    if panel == other or second_dist != dist:
                        continue
                    if screen.join(left, right, cap) is not None:
                        exact[train, start, head_gap, panel, other, number, dist, un_gap] = (
                            score_left, score_right
                        )
        report[cap] = {"local_counts": local, "anchored_counts": anchored, "role_maxima": peak, "exact": exact}
    return report


def gapped_segments(bodies, lines, layout):
    train, start, head_gap, named, unnamed, number, distance, un_gap = layout
    head_lengths = list(map(len, lines[0]))
    un_lengths = list(map(len, lines[2]))
    named_text = lines[1][number]
    named_start = len(bodies[named]) - distance - len(named_text)
    un_start = len(bodies[unnamed]) - distance - sum(un_lengths) - un_gap
    offsets = (
        (train, start, lines[0][0]),
        (train, start + head_lengths[0] + head_gap, lines[0][1]),
        (named, named_start, named_text),
        (unnamed, un_start, lines[2][0]),
        (unnamed, un_start + un_lengths[0] + un_gap, lines[2][1]),
    )
    return [(line, bodies[panel][pos:pos + len(line)]) for panel, pos, line in offsets]


def replay_gap_menu(bodies, lines, registered, report):
    # Independently build a table from the five per-line physical intervals.
    h0, h1 = lines[0]
    u0, u1 = lines[2]
    for cap in CAPS:
        inv_heads, inv_named, inv_unnamed = {}, {}, {}
        for i, j, gap in itertools.product(range(6), (0, 2, 5, 9, 20, 24), range(9)):
            body = bodies[i]
            start_next = j + len(h0) + gap
            inv_heads[i, j, gap] = replay.combine([
                replay.groups(h0, body[j:j + len(h0)]),
                replay.groups(h1, body[start_next:start_next + len(h1)]),
            ], cap)
        for panel, distance in itertools.product((6, 7, 8), range(5)):
            body = bodies[panel]
            e = len(body) - distance
            for name, line in enumerate(lines[1]):
                inv_named[panel, name, distance] = replay.combine([
                    replay.groups(line, body[e - len(line):e])
                ], cap)
            for gap in range(9):
                second_start = e - len(u1)
                first_end = second_start - gap
                inv_unnamed[panel, distance, gap] = replay.combine([
                    replay.groups(u0, body[first_end - len(u0):first_end]),
                    replay.groups(u1, body[second_start:e]),
                ], cap)
        good = []
        for reversed_charts, forward in zip((inv_heads, inv_named, inv_unnamed), registered):
            assert reversed_charts.keys() == forward.keys()
            assert all((chart is not None) == screen.within_cap(forward[key], cap)
                       for key, chart in reversed_charts.items())
            good.append({key: chart for key, chart in reversed_charts.items() if chart is not None})
        assert list(map(len, good)) == report[cap]["local_counts"]
        replayed = {}
        anchored_counts = [0, 0]
        maxima = [0, 0]
        for head_coords, head_chart in good[0].items():
            arms = [
                {key: replay.forced_count(head_chart, chart) for key, chart in role.items()
                 if replay.combine((head_chart, chart), cap) is not None}
                for role in good[1:]
            ]
            for idx, arm in enumerate(arms):
                anchored_counts[idx] += len(arm)
                maxima[idx] = max(maxima[idx], max(arm.values(), default=0))
            for (named_panel, un_panel), distance, index, gap in itertools.product(
                itertools.permutations((6, 7, 8), 2), range(5), range(8), range(9)
            ):
                nkey, ukey = (named_panel, index, distance), (un_panel, distance, gap)
                if nkey not in arms[0] or ukey not in arms[1]:
                    continue
                setting = (*head_coords, named_panel, un_panel, index, distance, gap)
                if replay.closure(gapped_segments(bodies, lines, setting), cap):
                    replayed[setting] = arms[0][nkey], arms[1][ukey]
        assert report[cap]["anchored_counts"] == anchored_counts
        assert report[cap]["role_maxima"] == maxima
        assert report[cap]["exact"] == replayed


def inserted(body, pos, count, rng, trim_start):
    filler = []
    previous = body[pos - 1]
    for i in range(count):
        blocked = {previous}
        if i + 1 == count:
            blocked.add(body[pos])
        previous = rng.choice([glyph for glyph in screen.GLYPHS if glyph not in blocked])
        filler.append(previous)
    enlarged = body[:pos] + filler + body[pos:]
    return enlarged[count:] if trim_start else enlarged[:len(body)]


def check_gapped_plants(plants, cribs, lines):
    rng = random.Random(1760089)
    verified = []
    for case in plants:
        i = case["case"]
        train, start, named, unnamed, number, distance = case["layout"]
        head_gap, un_gap = i % 9, (5 * i + 2) % 9
        body = list(case["bodies"])
        end = len(body[unnamed]) - distance
        body[train] = inserted(body[train], start + len(cribs.head[0]), head_gap, rng, trim_start=False)
        body[unnamed] = inserted(body[unnamed], end - len(cribs.unnamed[1]), un_gap, rng, trim_start=True)
        assert tuple(map(len, body)) == screen.LENGTHS
        assert not any(screen.adjacent_repeats(row) for row in body)
        key = {int(glyph): letter for glyph, letter in case["key"].items()}
        assert all(glyph in key for row in body for glyph in row)
        layout = (train, start, head_gap, named, unnamed, number, distance, un_gap)
        scores = gap_menu(registrations(body, cribs))[3]["exact"][layout]
        pairs = gapped_segments(body, lines, layout)
        assert replay.closure(pairs, 3)
        assert all("".join(key[glyph] for glyph in glyphs) == text for text, glyphs in pairs)
        assert scores == tuple(case["truth_scores"])
        verified.append({"layout": layout, "gaps": [head_gap, un_gap], "scores": scores})
    return verified


def ending_assignment(bodies, cribs, physical, lines):
    tails = (*cribs.named, "".join(cribs.unnamed))
    edges = [dict() for _ in tails]
    for role, body, distance in itertools.product(range(9), range(9), range(5)):
        text = tails[role]
        start = screen.end_start(bodies[body], text, distance)
        seq = bodies[body][start:start + len(text)]
        ok = screen.bind(seq, text) is not None
        independent_text = lines[1][role] if role < 8 else "".join(lines[2])
        other = physical[body][start:start + len(independent_text)]
        assert ok == replay.closure([(independent_text, other)], 83)
        if ok:
            edges[role].setdefault(body, []).append(distance)
    masks = {0}
    for row in edges:
        masks = {bits | (1 << body) for bits in masks for body in row if not (bits & (1 << body))}
    deficient = []
    for k in range(1, 10):
        for roles in itertools.combinations(range(9), k):
            neighbors = sorted({body for role in roles for body in edges[role]})
            if len(neighbors) < k:
                deficient.append((roles, neighbors))
    assert bool(masks) == (not deficient)
    return {
        "registrations": 405,
        "edges": [{screen.SHORT[body]: distances for body, distances in row.items()} for row in edges],
        "perfect_matching_exists": bool(masks),
        "hall_witness": min(deficient) if deficient else None,
        "deficient_role_subsets": len(deficient),
    }


def collect_control_scores(bodies, cribs):
    source_rng, eye_rng = random.Random(1762399), random.Random(1763399)
    widths = screen.fixed_prefix_widths(bodies)
    controls = {"line_shuffles": [], "suffix_shuffles": []}
    for _ in range(399):
        other_bodies, _ = screen.shuffle_suffixes(bodies, widths, eye_rng)
        screen.validate_geometry(other_bodies)
        other_cribs = screen.shuffle_lines(cribs, source_rng)
        for name, packet, source in (
            ("line_shuffles", bodies, other_cribs), ("suffix_shuffles", other_bodies, cribs)
        ):
            local = registrations(packet, source)
            report = gap_menu(local)
            replay_gap_menu(packet, (source.head, source.named, source.unnamed), local, report)
            controls[name].append([max(out["role_maxima"][role] for out in report.values())
                                   for role in (0, 1)])
    return controls


def main():
    start = screen.utc()
    began = time.perf_counter()
    _, cribs = screen.read_source()
    lines = replay.source_lines()
    bulk = json.loads((screen.GENERATED / "PRIMARY_INPUTS.json").read_text())
    matched = check_gapped_plants(bulk["plants"], cribs, lines)
    bodies = tuple(body[1:] for body in screen.read_csv())
    physical = tuple(body[1:] for body in replay.physical_bodies())
    census = starts_census(bodies, cribs, physical, lines)
    registered = registrations(bodies, cribs)
    gaps = gap_menu(registered)
    replay_gap_menu(physical, lines, registered, gaps)
    assigned = ending_assignment(bodies, cribs, physical, lines)
    qualified = [(cap, layout, scores) for cap, out in gaps.items()
                 for layout, scores in out["exact"].items() if min(scores) >= 3]
    comparisons = []
    if qualified:
        nulls = collect_control_scores(bodies, cribs)
        for cap, layout, scores in qualified:
            ranks = {
                name: [1 + sum(row[role] >= scores[role] for row in bank) for role in (0, 1)]
                for name, bank in nulls.items()
            }
            comparisons.append({"cap": cap, "layout": layout, "scores": scores, "ranks_over_400": ranks,
                                "lead": all(rank <= 20 for row in ranks.values() for rank in row)})
    receipt = {
        "start": start, "end": screen.utc(), "wall_seconds": time.perf_counter() - began,
        "census": census, "gapped_placements_per_cap": 8640 * 81,
        "gaps": {cap: {**out, "exact": list(out["exact"].items())} for cap, out in gaps.items()},
        "qualified_gap_comparisons": comparisons,
        "nulls_run": 798 if qualified else 0,
        "all_panel_endings": assigned, "gapped_plants": matched,
    }
    screen.firm_write(screen.RESULTS / "BOUNDARIES.json", receipt)
    print(json.dumps({key: receipt[key] for key in ("gaps", "all_panel_endings", "wall_seconds")},
                     ensure_ascii=False))


if __name__ == "__main__":
    main()
