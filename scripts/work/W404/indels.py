"""Finite shifted literal census with one optional indel per field."""

import argparse
from collections import Counter
from dataclasses import dataclass
from itertools import product
import json
from time import perf_counter

import erasures
import replay
import screen


@dataclass(frozen=True)
class Alignment:
    start: int
    stop: int
    mode: str
    gap: int
    glyphs: tuple
    text: str
    terminal: int
    cost: int


def fields(wire, text):
    variants = [(len(text) - 1, "missing_glyph", range(len(text))),
                (len(text), "intact", (-1,)),
                (len(text) + 1, "extra_glyph", range(len(text) + 1))]
    retained = []
    counts = Counter()
    fixed_terminal = len(text) - screen.TERMINAL_WIDTH
    for (width, mode, gaps) in variants:
        for start in range(2, len(wire) - width + 1):
            observed = wire[start : start + width]
            for gap in gaps:
                glyphs, literal = observed, text
                terminal = fixed_terminal
                if mode == "missing_glyph":
                    literal = text[:gap] + text[gap + 1:]
                    terminal -= int(gap < fixed_terminal)
                if mode == "extra_glyph":
                    glyphs = observed[:gap] + observed[gap + 1:]
                cost = erasures.erasures(glyphs, literal)
                assert cost == erasures.sort_erasures(glyphs, literal)
                counts[mode, cost] += 1
                if cost <= 1:
                    retained.append(Alignment(start, start + width, mode, gap, glyphs, literal, terminal, cost))
    assert sum(counts.values()) == sum(max(0, len(wire) - width - 1) * len(gaps) for width, _, gaps in variants)
    return retained, counts


def full_count(size, lead, close):
    count = 0
    for x, y in product((-1, 0, 1), repeat=2):
        room = size - 2 - (lead + x) - (close + y)
        if room >= 0:
            n_head = 1 if x == 0 else lead + int(x == 1)
            n_tail = 1 if y == 0 else close + int(y == 1)
            count += ((room + 1) * (room + 2) // 2) * n_head * n_tail
    return count


def paired(head, tail):
    glyphs = head.glyphs + tail.glyphs
    text = head.text + tail.text
    cost = erasures.erasures(glyphs, text)
    assert cost == erasures.sort_erasures(glyphs, text)
    assert cost >= head.cost + tail.cost
    if cost > 1:
        return cost, None
    return cost, erasures.certified_repair(glyphs, text, len(head.text), len(head.text) + tail.terminal, budget=1)


def census(packet):
    output = {}
    for name, panel in zip(screen.NAMES, packet):
        head, head_counts = fields(panel.glyphs, screen.HEAD)
        summary = {"head": [[mode, cost, n] for (mode, cost), n in sorted(head_counts.items())]}
        for arm, literal in screen.TAILS.items():
            tail, tail_counts = fields(panel.glyphs, literal)
            lower = 0
            same_reader = Counter()
            qualified = Counter()
            first = None
            for h, t in product(head, tail):
                if h.stop <= t.start and h.cost + t.cost <= 1:
                    lower += 1
                    cost, repair = paired(h, t)
                    if cost <= 1:
                        same_reader[cost] += 1
                    if repair is not None:
                        qualified[repair] += 1
                        if first is None:
                            first = [[h.start, h.mode, h.gap], [t.start, t.mode, t.gap]]
            summary[arm] = {"tail": [[mode, cost, n] for (mode, cost), n in sorted(tail_counts.items())],
                            "all_pairs": full_count(len(panel.glyphs), len(screen.HEAD), len(literal)),
                            "lower_bound_eligible": lower, "same_reader": dict(same_reader),
                            "forecast_qualified": dict(qualified), "first": first}
        output[name] = summary
    return output


def remove_cell(wire):
    gap = next(i for i in range(1, len(wire) - 1) if wire[i - 1] != wire[i + 1])
    return gap, wire[:gap] + wire[gap + 1:]


def insert_cell(wire, palette):
    extra = next(g for g in palette if g not in wire[:2])
    return 1, wire[:1] + (extra,) + wire[1:]


def controls(packet, menu, palette, physical):
    output = []
    for case in range(24):
        (plant, declared, _), _ = screen.generate_pair(packet, menu, palette, case)
        for row in declared:
            wire = plant[row.panel].glyphs
            head_end = row.head + len(screen.HEAD)
            h_original = wire[row.head:head_end]
            t_original = wire[row.start:row.end]
            if case % 2 == 0:
                h_gap, h_mutated = remove_cell(h_original)
                t_gap, t_mutated = insert_cell(t_original, palette)
                head_mode, tail_mode = "missing_glyph", "extra_glyph"
            else:
                h_gap, h_mutated = insert_cell(h_original, palette)
                t_gap, t_mutated = remove_cell(t_original)
                head_mode, tail_mode = "extra_glyph", "missing_glyph"
            changed = wire[:row.head] + h_mutated + wire[head_end:row.start] + t_mutated + wire[row.end:]
            assert len(changed) == len(wire) and not screen.has_double(changed)
            physical_rows = replay.rebuild_rows(changed, physical[row.panel])
            assert tuple(t["value"] for t in replay.triangles(physical_rows)) == changed
            shift = len(h_mutated) - len(h_original)
            head, _ = fields(changed, screen.HEAD)
            tail, _ = fields(changed, screen.TAILS["linked"])
            h = next(x for x in head if (x.start, x.mode, x.gap) == (row.head, head_mode, h_gap))
            t = next(x for x in tail if (x.start, x.mode, x.gap) == (row.start + shift, tail_mode, t_gap))
            assert h.stop <= t.start and paired(h, t) == (0, 0)
            output.append({"case": case, "panel": screen.NAMES[row.panel], "head": [h.start, h.mode, h.gap],
                           "tail": [t.start, t.mode, t.gap]})
    return output


def main(utc):
    started = perf_counter()
    eye, records = screen.load_csv()
    physical = replay.audit_carriers(records, eye)
    palette = sorted({g for panel in eye for g in panel.glyphs})
    check = controls(eye, screen.placements(eye), palette, physical)
    output = census(eye)
    receipt = {"utc": utc, "eye": output, "controls": check, "runtime_seconds": perf_counter() - started}
    path = screen.ROOT / "results/work/W404/indels.json"
    path.write_text(json.dumps(receipt, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    for arm in screen.TAILS:
        print(arm, {"all_pairs": sum(row[arm]["all_pairs"] for row in output.values()),
                    "chart_pairs": sum(sum(row[arm]["same_reader"].values()) for row in output.values()),
                    "forecast_pairs": sum(sum(row[arm]["forecast_qualified"].values()) for row in output.values())})
    print("controls", len(check), "runtime", receipt["runtime_seconds"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--utc", required=True, help="UTC timestamp from date -u")
    main(parser.parse_args().utc)
