"""W176 follow-up E: exhaustive position slack for two complete verse lines."""

import itertools
import json
import sys
import time
from collections import Counter

from scripts.work.W176 import replay, resets, screen


def frontier(placements, role, bodies, widths):
    by_slack = Counter()
    samples = {}
    for (body, first, second) in placements:
        gap = second - first - widths[0]
        if role == "head":
            boundary_slack = min(abs(first - target) for target in screen.OFFSETS)
        else:
            unassigned_end = len(bodies[body]) - second - widths[1]
            boundary_slack = min(abs(unassigned_end - target) for target in screen.DISTANCES)
        setting = gap, boundary_slack
        by_slack[setting] += 1
        samples.setdefault(setting, [screen.SHORT[body], first, second])
    nondominated = []
    best_prior_slack = float("inf")
    for (gap, slack), count in sorted(by_slack.items()):
        if slack < best_prior_slack:
            nondominated.append({"internal_gap": gap, "boundary_slack": slack, "ties": count,
                                 "example_panel_and_line_starts": samples[gap, slack]})
            best_prior_slack = slack
    return nondominated


def binding_check(bodies, physical, cribs, physical_lines, ids, role):
    words = cribs.head if role == "head" else cribs.unnamed
    text = "".join(words)
    a, b = map(len, words)
    assert tuple(words) == tuple(physical_lines)
    separate, shared = [], []
    checked = 0
    for panel in ids:
        line0 = [screen.bind(bodies[panel][pos:pos + a], words[0])
                 for pos in range(len(bodies[panel]) - a + 1)]
        line1 = [screen.bind(bodies[panel][pos:pos + b], words[1])
                 for pos in range(len(bodies[panel]) - b + 1)]
        regions = [line0, line1]
        seq = physical[panel]
        for line, width, bindings in zip(physical_lines, (a, b), regions):
            for position, binding in enumerate(bindings):
                inverted = replay.combine([replay.groups(line, seq[position:position + width])], 83)
                assert (binding is not None) == (inverted is not None)
        possible_pairs = 0
        for start0, part0 in enumerate(line0):
            for start1 in range(start0 + a, len(line1)):
                possible_pairs += 1
                if part0 is not None and line1[start1] is not None:
                    placement = (panel, start0, start1)
                    separate.append(placement)
                    joined = screen.join(part0, line1[start1], 83)
                    physical_glyphs = seq[start0:start0 + a] + seq[start1:start1 + b]
                    physically_ok = replay.closure([(text, physical_glyphs)], 83)
                    assert (joined is not None) == physically_ok
                    if physically_ok:
                        shared.append(placement)
        edge = len(seq) - a - b + 1
        assert possible_pairs == edge * (edge + 1) // 2
        checked += possible_pairs
    return checked, separate, shared


def project(placements, bodies, words, role):
    size0, size1 = map(len, words)
    gaps = []
    for panel, start0, start1 in placements:
        valid = (start0 in screen.OFFSETS if role == "head"
                 else len(bodies[panel]) - start1 - size1 in screen.DISTANCES)
        if valid:
            gaps.append(start1 - start0 - size0)
    return sum(gap == 0 for gap in gaps), sum(gap <= 8 for gap in gaps)


def confirm_projection(bodies, cribs, lines, role, separate, shared, facts_a, facts_d):
    kind, id = (("head", 0) if role == "head" else ("unnamed", 2))
    partial_pairs = facts_d[id]
    d_local = sum(key[-1] == 0 and None not in pair for key, pair in partial_pairs.items())
    d_gaps = sum(None not in pair for pair in partial_pairs.values())
    projected_separate = project(separate, bodies, lines, role)
    projected_shared = project(shared, bodies, lines, role)
    assert projected_separate == (d_local, d_gaps)
    baseline_bindings = screen.local_bindings(bodies, cribs)[id]
    assert projected_shared == (sum(row is not None for row in baseline_bindings.values()),
                                facts_a["gaps"]["83"]["local_counts"][id])
    return {"independent_lines": projected_separate, "shared_chart": projected_shared, "role": kind}


def positive_controls(plants, lines):
    count = 0
    for case in plants:
        pairs = replay.physical_clip_pairs(case["bodies"], lines, case["layout"])
        for i, words in ((0, lines[0]), (2, lines[2])):
            text, glyphs = pairs[i]
            cut = len(words[0])
            assert text == "".join(words)
            source_lines = [(words[0], glyphs[:cut]), (words[1], glyphs[cut:])]
            assert replay.closure(source_lines, 83)
            assert screen.join(screen.bind(glyphs[:cut], words[0]),
                               screen.bind(glyphs[cut:], words[1]), 83) is not None
            count += 1
    return count


def main():
    start = screen.utc()
    began = time.perf_counter()
    _, cribs = screen.read_source()
    source = replay.source_lines()
    bulk = json.loads((screen.GENERATED / "PRIMARY_INPUTS.json").read_text())
    boundary_receipt = json.loads((screen.RESULTS / "BOUNDARIES.json").read_text())
    controls = positive_controls(bulk["plants"], source)
    bodies = tuple(body[1:] for body in screen.read_csv())
    physical = tuple(body[1:] for body in replay.physical_bodies())
    reset_registrations = resets.local_pairs(physical, cribs)
    report = {}
    for role, lines, ids in (("head", source[0], range(6)), ("unnamed", source[2], range(6, 9))):
        tested, separate, shared = binding_check(bodies, physical, cribs, lines, ids, role)
        widths = tuple(map(len, lines))
        projection = confirm_projection(physical, cribs, lines, role, separate, shared, boundary_receipt,
                                        reset_registrations)
        report[role] = {
            "placements": tested,
            "independent_lines": len(separate),
            "shared_chart": len(shared),
            "independent_frontier": frontier(separate, role, bodies, widths),
            "shared_frontier": frontier(shared, role, bodies, widths),
            "earlier_projections": projection,
        }
    data = {"start": start, "end": screen.utc(), "wall_seconds": time.perf_counter() - began,
            "positive_clip_pairs": controls, "eye": report}
    screen.firm_write(screen.RESULTS / "FRONTIER.json", data)
    print(json.dumps(data, ensure_ascii=False))


def all_unnamed():
    start = screen.utc()
    began = time.perf_counter()
    _, cribs = screen.read_source()
    words = replay.source_lines()[2]
    csv_raw = screen.read_csv()
    physical = replay.physical_bodies()
    tested, separate, shared = binding_check(csv_raw, physical, cribs, words, range(9), "unnamed")
    separate_body = [placement for placement in separate if placement[1] > 0]
    shared_body = [placement for placement in shared if placement[1] > 0]
    earlier = json.loads((screen.RESULTS / "FRONTIER.json").read_text())["eye"]["unnamed"]
    assert sum(i >= 6 for i, _, _ in separate_body) == earlier["independent_lines"]
    assert sum(i >= 6 for i, _, _ in shared_body) == earlier["shared_chart"]
    widths = list(map(len, words))
    body_sizes = [len(body) - 1 for body in physical]
    body_count = sum((length - sum(widths) + 1) * (length - sum(widths) + 2) // 2 for length in body_sizes)
    shared_matches = [{
        "panel": screen.SHORT[i], "raw_starts": [left, right],
        "internal_gap": right - left - widths[0], "end_distance": len(physical[i]) - right - widths[1],
    } for i, left, right in shared]
    data = {
        "start": start, "end": screen.utc(), "wall_seconds": time.perf_counter() - began,
        "raw": {"placements": tested, "independent_lines": len(separate), "shared_chart": len(shared)},
        "body_only": {"placements": body_count, "independent_lines": len(separate_body),
                      "shared_chart": len(shared_body)},
        "all_shared_matches": shared_matches,
    }
    screen.firm_write(screen.RESULTS / "ALL_UNNAMED.json", data)
    print(json.dumps(data, ensure_ascii=False))


if __name__ == "__main__":
    if sys.argv[1:] == ["--all-unnamed"]:
        all_unnamed()
    elif not sys.argv[1:]:
        main()
    else:
        raise SystemExit("usage: frontier.py [--all-unnamed]")
