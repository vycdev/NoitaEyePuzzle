"""Opportunity-preserving crossed and split controls, plus tail-shape nulls."""

import argparse
from collections import Counter, defaultdict
from itertools import combinations, permutations, product
import json
from random import Random
from time import perf_counter

import replay
import screen


def keys_for(wire, chart, alternate=None, span=None):
    primary = {glyph: (letter, i) for letter, bank in chart.items() for i, glyph in enumerate(bank)}
    tokens = [primary[glyph] for glyph in wire]
    charts = [chart] * len(wire)
    if alternate is not None:
        start, end = span
        secondary = {glyph: (letter, i) for letter, bank in alternate.items() for i, glyph in enumerate(bank)}
        tokens[start:end] = [secondary[glyph] for glyph in wire[start:end]]
        charts[start:end] = [alternate] * (end - start)
    return tokens, charts


def matched_cross(base, declared, keys, menu, palette, rng):
    packet = list(base)
    new_keys = list(keys)
    new_declarations = []
    for row in declared:
        panel = base[row.panel]
        row_chart = keys[row.panel][1][0]
        longer_start = row.start
        crossed = next(candidate for candidate in menu
                       if (candidate.panel, candidate.anchor, candidate.arm) == (row.panel, row.anchor, "crossed"))
        sequence = list(panel.glyphs)
        head_seen = set(sequence[row.head : row.head + len(screen.HEAD)])
        tail = screen.TAILS["crossed"]
        following = sequence[crossed.end] if crossed.end < len(sequence) else None
        previous = None
        for i, letter in enumerate(tail):
            after = following if i == len(tail) - 1 else None
            legal = tuple(g for g in row_chart[letter] if g not in (previous, after))
            familiar = tuple(g for g in legal if g in head_seen)
            previous = rng.choice(familiar or legal)
            sequence[crossed.start + i] = previous
        for i in range(longer_start, crossed.start):
            after = sequence[crossed.start] if i + 1 == crossed.start else None
            sequence[i] = rng.choice([g for g in palette if g not in (sequence[i - 1], after)])
        packet[row.panel] = screen.Panel(tuple(sequence), panel.pair_starts)
        new_keys[row.panel] = keys_for(sequence, row_chart)
        new_declarations.append(crossed)
    return tuple(packet), new_declarations, new_keys


def matched_split(base, declared, keys):
    packet = list(base)
    new_keys = list(keys)
    changes = []
    for row in declared:
        panel = base[row.panel]
        wire = panel.glyphs
        head = wire[row.head : row.head + len(screen.HEAD)]
        tail = wire[row.start : row.end]
        head_letters = dict(zip(head, screen.HEAD))
        row_chart = keys[row.panel][1][0]
        counts = Counter(tail)
        shared = sorted(head_letters.keys() & counts.keys())
        options = sorted((counts[a] + counts[b], a, b) for a, b in combinations(shared, 2)
                         if head_letters[a] != head_letters[b])
        for cost, a, b in options:
            change = {a: b, b: a}
            changed = tuple(change.get(glyph, glyph) for glyph in tail)
            sequence = wire[:row.start] + changed + wire[row.end:]
            if not screen.has_double(sequence):
                break
        else:
            raise AssertionError(("unable to construct minimal split", row))
        local_chart = {letter: tuple(change.get(g, g) for g in bank) for letter, bank in row_chart.items()}
        new_keys[row.panel] = keys_for(sequence, row_chart, local_chart, (row.start, row.end))
        packet[row.panel] = screen.Panel(sequence, panel.pair_starts)
        assert partition(changed) == partition(tail)
        assert tuple(g in head_letters for g in changed) == tuple(g in head_letters for g in tail)
        assert sum(x != y for x, y in zip(changed, tail)) == cost
        changes.append({"panel": screen.NAMES[row.panel], "swapped_classes": [a, b],
                        "changed_cells": cost, "same_histogram": Counter(changed) == counts})
    return tuple(packet), declared, new_keys, changes


def partition(glyphs):
    first = {}
    return tuple(first.setdefault(glyph, i) for i, glyph in enumerate(glyphs))


def shape_groups(glyphs, blocks, union):
    movable = {i for start, end in blocks for i in range(start, end)}
    fixed_names = {glyphs[i] for i in union if i not in movable}
    counts = [Counter(glyphs[start:end]) for start, end in blocks]
    by_vector = defaultdict(list)
    for glyph in sorted({glyphs[i] for i in movable} - fixed_names):
        by_vector[tuple(c[glyph] for c in counts)].append(glyph)
    return tuple(tuple(names) for names in by_vector.values() if len(names) >= 2)


def proposal(glyphs, movable, relabeling):
    wire = list(glyphs)
    for i in movable:
        wire[i] = relabeling.get(wire[i], wire[i])
    return tuple(wire)


def test_shape_sampler():
    rng = Random(4047266399)
    sizes = Counter()
    for i in range(64):
        blocks = ((1, 3), (4, 7)) if i % 2 == 0 else ((1, 4), (4, 7))
        union = tuple(range(1, 8))
        movable = tuple(j for a, b in blocks for j in range(a, b))
        wire = [rng.randrange(5)]
        for _ in range(8):
            wire.append(rng.choice([g for g in range(5) if g != wire[-1]]))
        original = tuple(wire)
        groups = shape_groups(original, blocks, union)
        relabel_options = [tuple(permutations(group)) for group in groups]
        expected = set()
        for orders in product(*relabel_options):
            relabeling = {a: b for group, order in zip(groups, orders) for a, b in zip(group, order)}
            changed = proposal(original, movable, relabeling)
            if not screen.has_double(changed):
                expected.add(changed)
        original_shape = partition(original[j] for j in union)
        actual = set()
        for blocks_permuted in product(*(set(permutations(original[a:b])) for a, b in blocks)):
            buffer = list(original)
            for (a, b), block in zip(blocks, blocks_permuted):
                buffer[a:b] = block
            if partition(buffer[j] for j in union) == original_shape and not screen.has_double(buffer):
                actual.add(tuple(buffer))
        assert expected == actual
        sizes[len(expected)] += 1
    assert max(sizes) > 1
    return dict(sizes)


def plans(packet, menu, blocks):
    output = []
    for i, (panel, spans) in enumerate(zip(packet, blocks)):
        union = tuple(sorted({j for row in menu if row.panel == i for j in range(row.start, row.end)}))
        mutable = tuple(j for a, b in spans for j in range(a, b))
        output.append((union, mutable, shape_groups(panel.glyphs, spans, union)))
    return tuple(output)


def shape_draw(packet, plan, rng):
    shuffled = []
    attempts = []
    for panel, (_, movable, groups) in zip(packet, plan):
        for attempt in range(1, 1025):
            relabeling = {}
            for group in groups:
                order = list(group)
                rng.shuffle(order)
                relabeling.update(zip(group, order))
            wire = proposal(panel.glyphs, movable, relabeling)
            if not screen.has_double(wire):
                shuffled.append(screen.Panel(wire, panel.pair_starts))
                attempts.append(attempt)
                break
        else:
            raise RuntimeError("tail-equality shuffle exceeded its proposal cap")
    return tuple(shuffled), attempts


def shape_null(packet, menu, blocks, rng, threshold):
    plan = plans(packet, menu, blocks)
    count_hist = Counter()
    max_proposals = 0
    changed = Counter()
    for _ in range(399):
        shuffled, attempts = shape_draw(packet, plan, rng)
        replay.verify_shuffle(packet, shuffled, menu, blocks)
        for i, (before, after, (union, _, _)) in enumerate(zip(packet, shuffled, plan)):
            assert partition(before.glyphs[j] for j in union) == partition(after.glyphs[j] for j in union)
            changed[screen.NAMES[i]] += before != after
        outcomes = screen.tally(screen.scan(shuffled, menu, certify=True))
        count_hist[outcomes["linked"], outcomes["crossed"]] += 1
        max_proposals = max(max_proposals, *attempts)
    exceed = sum(count for scores, count in count_hist.items() if max(scores) >= threshold)
    return {"counts": [[*scores, count] for scores, count in sorted(count_hist.items())], "exceed": exceed,
            "inclusive_tail": (1 + exceed) / 400, "max_proposals_per_panel": max_proposals,
            "changed_draws": dict(changed), "movable_group_sizes": [[len(g) for g in row[2]] for row in plan]}


def declarations(packet, declared, menu, keys, physical, arm):
    replay.verify_plant(packet, declared, keys, physical)
    results = screen.scan(packet, menu, certify=True)
    first_stages = [results[row].stage for row in declared]
    forecasts = [len(results[row].forecast) for row in declared]
    terminal = [len(results[row].terminal) for row in declared]
    hits = {row for row, result in results.items() if result.stage == "hit"}
    if arm is not None:
        passed = hits == set(declared) and all(row.arm == arm for row in hits)
        screen.hits(packet, results)
    else:
        passed = not hits and all(stage == "wrong_forecast" for stage in first_stages)
    return {"passed": passed, "counts": screen.tally(results), "stages": first_stages,
            "forecasts": forecasts, "terminal": terminal, "anchors": [screen.ANCHORS[row.anchor] for row in declared]}


def main(utc):
    started = perf_counter()
    truth = test_shape_sampler()
    eye, records = screen.load_csv()
    physical = replay.audit_carriers(records, eye)
    menu = screen.placements(eye)
    blocks = screen.null_blocks(eye, menu)
    palette = sorted({glyph for panel in eye for glyph in panel.glyphs})
    rng = Random(4047266399)
    results = []
    trials = []
    for case in range(24, 48):
        (plant, exact, keys), _ = screen.generate_pair(eye, menu, palette, case)
        cross, switched, cross_keys = matched_cross(plant, exact, keys, menu, palette, Random(404626600 + case))
        split, split_spans, split_keys, changes = matched_split(plant, exact, keys)
        assert all({g for panel in candidate for g in panel.glyphs} == set(palette) for candidate in (plant, cross, split))
        base_result = declarations(plant, exact, menu, keys, physical, "linked")
        cross_result = declarations(cross, switched, menu, cross_keys, physical, "crossed")
        split_result = declarations(split, split_spans, menu, split_keys, physical, None)
        assert split_result["forecasts"] == base_result["forecasts"] and split_result["terminal"] == base_result["terminal"]
        results.append({"case": case, "linked": base_result, "crossed": cross_result, "split": split_result,
                        "split_changes": changes})
        trials.append((plant, cross))
    for result, (plant, cross) in zip(results, trials):
        result["linked_null"] = shape_null(plant, menu, blocks, rng, 2)
        result["crossed_null"] = shape_null(cross, menu, blocks, rng, 2)
        print("case", result["case"], "linked", result["linked_null"]["inclusive_tail"],
              "crossed", result["crossed_null"]["inclusive_tail"], flush=True)
    observed = screen.tally(screen.scan(eye, menu, certify=True))["linked"]
    eye_null = shape_null(eye, menu, blocks, Random(4048266399), observed)
    totals = {name: sum(row[name]["passed"] for row in results) for name in ("linked", "crossed", "split")}
    specificity = {name: sum(row[name + "_null"]["inclusive_tail"] <= 0.05 for row in results)
                   for name in ("linked", "crossed")}
    receipt = {"utc": utc, "seed_cases": [24, 47], "menu_size": len(menu), "tiny_support_sizes": truth,
               "case_receipts": results, "passing_controls": totals, "passing_specificity": specificity,
               "eye_null": eye_null, "elapsed_seconds": perf_counter() - started}
    output = screen.ROOT / "results/work/W404/closing_controls.json"
    output.write_text(json.dumps(receipt, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print("qualification", totals, "specificity", specificity, "runtime", receipt["elapsed_seconds"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--utc", required=True, help="UTC timestamp from date -u")
    main(parser.parse_args().utc)
