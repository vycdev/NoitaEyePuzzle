"""Exhaustive placements and independently checked bounded erasures for W404."""

import argparse
from collections import Counter, defaultdict
from itertools import combinations, groupby
import json
from random import Random
from time import perf_counter

import replay
import screen


def erasures(glyphs, text):
    groups = defaultdict(Counter)
    for glyph, letter in zip(glyphs, text):
        groups[glyph][letter] += 1
    return len(text) - sum(max(counts.values()) for counts in groups.values())


def sort_erasures(glyphs, text):
    majorities = []
    for _, group in groupby(sorted(zip(glyphs, text)), key=lambda cell: cell[0]):
        majorities.append(max(sum(1 for _ in run) for _, run in groupby(group, key=lambda cell: cell[1])))
    return len(text) - sum(majorities)


def qualifies(glyphs, text, head_width, terminal_start, removed, minimum):
    named = {glyphs[i]: text[i] for i in range(head_width) if i not in removed}
    ballots = [i for i in range(head_width, len(text)) if i not in removed and named.get(glyphs[i]) == text[i]]
    return len(ballots) >= minimum and any(i >= terminal_start for i in ballots)


def cover_repair(glyphs, text, head_width, terminal_start, budget=2, minimum=10):
    conflicts = tuple((i, j) for i, j in combinations(range(len(text)), 2)
                      if glyphs[i] == glyphs[j] and text[i] != text[j])

    def cover(pending, removed):
        if not pending:
            return len(removed) if qualifies(glyphs, text, head_width, terminal_start, removed, minimum) else None
        if len(removed) == budget:
            return None
        children = [cover(tuple(edge for edge in pending if endpoint not in edge), removed | {endpoint})
                    for endpoint in pending[0]]
        return min((value for value in children if value is not None), default=None)

    return cover(conflicts, set())


def dynamic_repair(glyphs, text, head_width, terminal_start, budget=2, minimum=10):
    groups = defaultdict(list)
    for i, glyph in enumerate(glyphs):
        groups[glyph].append(i)
    table = {(0, False): 0}
    for positions in groups.values():
        options = []
        for letter in {text[i] for i in positions}:
            kept = [i for i in positions if text[i] == letter]
            cost = len(positions) - len(kept)
            observes_head = any(i < head_width for i in kept)
            forecasts = sum(i >= head_width for i in kept) if observes_head else 0
            terminal = observes_head and any(i >= terminal_start for i in kept)
            options.append((cost, forecasts, terminal))
        updated = {}
        for (total, final), spent in table.items():
            for cost, count, last in options:
                if spent + cost <= budget:
                    state = min(minimum, total + count), final or last
                    updated[state] = min(updated.get(state, budget + 1), spent + cost)
        table = updated
        if not table:
            return None
    return table.get((minimum, True))


def brute_repair(glyphs, text, head_width, terminal_start, budget, minimum):
    for size in range(budget + 1):
        for erased in combinations(range(len(text)), size):
            erased = set(erased)
            remaining = [(g, c) for i, (g, c) in enumerate(zip(glyphs, text)) if i not in erased]
            if len(set(remaining)) == len({g for g, _ in remaining}):
                if qualifies(glyphs, text, head_width, terminal_start, erased, minimum):
                    return size
    return None


def certified_repair(glyphs, text, head_width, terminal_start, budget=2, minimum=10):
    cover = cover_repair(glyphs, text, head_width, terminal_start, budget, minimum)
    dynamic = dynamic_repair(glyphs, text, head_width, terminal_start, budget, minimum)
    assert cover == dynamic, (cover, dynamic)
    return cover


def validate_tiny():
    rng = Random(4042266100)
    expected_counts = Counter()
    for i in range(512):
        width = 4 + i % 9
        head = width // 2
        after = head + 1
        text = "".join(rng.choice("ABC") for _ in range(width))
        glyphs = tuple(rng.randrange(5) for _ in range(width))
        expected = brute_repair(glyphs, text, head, after, 2, 2)
        assert expected == certified_repair(glyphs, text, head, after, 2, 2)
        expected_counts["infeasible" if expected is None else str(expected)] += 1
    assert all(expected_counts[str(i)] > 0 for i in range(3))
    return dict(expected_counts)


def corrupted(physical, text, row, budget):
    head_width = len(screen.HEAD)
    head_wire = physical[row.head : row.head + head_width]
    offset = row.start
    tail_wire = physical[offset : row.end]
    aligned = head_wire + tail_wire
    counts = Counter(aligned)
    same = dict(zip(aligned, text))
    for indices in combinations(range(len(tail_wire)), budget):
        for glyph in sorted(counts):
            if counts[glyph] < 3 or any(same[glyph] == text[head_width + i] for i in indices):
                continue
            wire = list(physical)
            for i in indices:
                wire[offset + i] = glyph
            if screen.has_double(wire):
                continue
            replacement = head_wire + tuple(wire[offset : row.end])
            assert tuple(j for j, (a, b) in enumerate(zip(wire, physical)) if a != b) == tuple(offset + i for i in indices)
            erased = set(head_width + i for i in indices)
            if qualifies(replacement, text, head_width, len(text) - screen.TERMINAL_WIDTH, erased, 10):
                return replacement, indices, glyph
    raise AssertionError((budget, row))


def validate_plants(packet, menu, palette):
    good = 0
    error_cases = []
    for case in range(24):
        (plant, declared, _), _ = screen.generate_pair(packet, menu, palette, case)
        for row in declared:
            wire = plant[row.panel].glyphs
            head = wire[row.head : row.head + len(screen.HEAD)]
            tail = wire[row.start : row.end]
            text = screen.HEAD + screen.TAILS[row.arm]
            terminal = len(text) - screen.TERMINAL_WIDTH
            assert certified_repair(head + tail, text, len(head), terminal) == 0
            good += 1
            if case < 11:
                for cost in (1, 2):
                    damaged, cells, glyph = corrupted(wire, text, row, cost)
                    assert erasures(damaged, text) == sort_erasures(damaged, text) == cost
                    assert certified_repair(damaged, text, len(head), terminal) == cost
                    error_cases.append({"case": case, "panel": screen.NAMES[row.panel], "erased": cost,
                                        "raw_cells": [row.start + i for i in cells], "replacement": glyph})
    return good, error_cases


def update(store, key, glyphs, text, coords, *, paired):
    cost = erasures(glyphs, text)
    assert cost == sort_erasures(glyphs, text)
    repair = None
    if paired and cost <= 2:
        repair = certified_repair(glyphs, text, len(screen.HEAD), len(text) - screen.TERMINAL_WIDTH)
    stat = store.setdefault(key, {"by_cost": Counter(), "by_forecast_preserving_cost": Counter(), "best": None})
    stat["by_cost"][cost] += 1
    if repair is not None:
        stat["by_forecast_preserving_cost"][repair] += 1
    if stat["best"] is None or cost < stat["best"]["erasures"]:
        stat["best"] = {"erasures": cost, "first_raw_starts": coords}


def survey(packet, menu):
    exact = {}
    wide_single = {}
    wide_pair = {}
    texts = {"head": screen.HEAD, **screen.TAILS}
    for i, panel in enumerate(packet):
        name = screen.NAMES[i]
        wire = panel.glyphs
        for field, text in texts.items():
            for start in range(2, len(wire) - len(text) + 1):
                update(wide_single, f"{name}:{field}", wire[start : start + len(text)], text, [start], paired=False)
        for arm, tail in screen.TAILS.items():
            for head in range(2, len(wire) - len(screen.HEAD) - len(tail) + 1):
                guard = head + len(screen.HEAD)
                for start in range(guard, len(wire) - len(tail) + 1):
                    update(wide_pair, f"{name}:{arm}", wire[head:guard] + wire[start : start + len(tail)],
                           screen.HEAD + tail, [head, start], paired=True)
    for row in menu:
        wire = packet[row.panel].glyphs
        update(exact, f"{screen.NAMES[row.panel]}:{row.arm}",
               wire[row.head : row.head + len(screen.HEAD)] + wire[row.start : row.end],
               screen.HEAD + screen.TAILS[row.arm], [row.head, row.start], paired=True)
    return {"wide_single": wide_single, "wide_pair": wide_pair, "anchored_pair": exact}


def main(utc):
    started = perf_counter()
    packet, records = screen.load_csv()
    replay.audit_carriers(records, packet)
    menu = screen.placements(packet)
    palette = sorted({glyph for panel in packet for glyph in panel.glyphs})
    tiny = validate_tiny()
    positives, damage = validate_plants(packet, menu, palette)
    survey_result = survey(packet, menu)
    receipt = {"utc": utc, "eye": survey_result, "controls": {"tiny": tiny, "intact": positives, "damaged": damage},
               "runtime_seconds": perf_counter() - started}
    path = screen.ROOT / "results/work/W404/erasures.json"
    path.write_text(json.dumps(receipt, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    for label, rows in survey_result.items():
        print(label, sum(sum(x["by_cost"].values()) for x in rows.values()), min(x["best"]["erasures"] for x in rows.values()))
    print("controls", tiny, positives, len(damage), "runtime", receipt["runtime_seconds"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--utc", required=True, help="UTC timestamp from date -u")
    main(parser.parse_args().utc)
