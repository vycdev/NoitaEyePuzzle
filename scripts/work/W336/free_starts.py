#!/usr/bin/env python3
"""Exhaust all ordered placements of the same three Sampo lines."""

from collections import Counter, defaultdict
from itertools import permutations, product
from math import comb
import json
import random
import time
from typing import NamedTuple

import replay
import screen


class Window(NamedTuple):
    start: tuple
    ranks: tuple
    symbols: dict
    mask: int


def rank_mask(values):
    return sum(1 << value for value in set(values))


def complete_windows(bodies, width, law):
    result = []
    for ordinal, name in enumerate(screen.NAMES):
        ranks = tuple(screen.rank(raw, ix, law) for ix, raw in enumerate(bodies[name]))
        result.extend(((ordinal, ix), ranks[ix:ix + width]) for ix in range(len(ranks) - width + 1))
    return result


def line_windows(windows, line):
    positions = {symbol: line.index(symbol) for symbol in set(line)}
    repeated = [(offset, positions[token]) for offset, token in enumerate(line) if positions[token] != offset]
    result = []
    for start, ranks in windows:
        if any(ranks[offset] != ranks[first] for offset, first in repeated):
            continue
        symbols = {token: ranks[first] for token, first in positions.items()}
        if len(set(symbols.values())) == len(positions):
            result.append(Window(start, ranks, symbols, rank_mask(symbols.values())))
    return result


def grouped(windows, shared):
    groups = defaultdict(list)
    for window in windows:
        groups[tuple(window.symbols[token] for token in shared)].append(window)
    return groups


def scope(starts):
    return len({panel for panel, _ in starts})


def validate_record(bodies, lines, unit, law, starts):
    where = tuple((screen.NAMES[ordinal], index) for ordinal, index in starts)
    geometry = screen.Geometry('free', where)
    record = screen.grade(bodies, geometry, lines, unit, law)
    assert record['stage'] == 'pass'
    return record


def scan_arm(bodies, lines, unit, law):
    windows = complete_windows(bodies, len(lines[0]), law)
    first, second, third = (line_windows(windows, line) for line in lines)
    overlap = sorted(set(lines[0]) & set(lines[1]))
    forecasts = sorted((set(lines[0]) | set(lines[1])) & set(lines[2]))
    second_by_key = grouped(second, overlap)
    third_by_key = grouped(third, forecasts)
    passes = []
    pair_count = 0
    keyed_pairs = 0
    prediction_joins = 0
    for left in first:
        shared = tuple(left.symbols[x] for x in overlap)
        shared_mask = rank_mask(shared)
        for middle in second_by_key.get(shared, ()):
            if left.start >= middle.start:
                continue
            keyed_pairs += 1
            if left.mask & middle.mask != shared_mask:
                continue
            pair_count += 1
            assigned = {**left.symbols, **middle.symbols}
            key = tuple(assigned[token] for token in forecasts)
            training_mask = left.mask | middle.mask
            predicted = rank_mask(key)
            for right in third_by_key.get(key, ()):
                if middle.start >= right.start:
                    continue
                prediction_joins += 1
                if right.mask & training_mask == predicted:
                    starts = (left.start, middle.start, right.start)
                    validate_record(bodies, lines, unit, law, starts)
                    passes.append(starts)
    return {
        'windows': len(windows), 'logical_triples': comb(len(windows), 3),
        'local': [len(first), len(second), len(third)], 'keyed_training_pairs': keyed_pairs,
        'training_pairs': pair_count, 'prediction_joins': prediction_joins, 'passes': passes,
        'pass_scopes': dict(Counter(scope(starts) for starts in passes)),
    }


def census(bodies, parts, orders):
    return {f'{unit}/{law}': scan_arm(bodies, replay.word_lines(parts, orders, unit), unit, law)
            for unit, law in product(screen.UNITS, screen.LAWS)}


def direct_arm(bodies, lines, unit, law):
    """Use direct comparisons across every independently shape-legal window."""
    positions = []
    width = len(lines[0])
    for i, panel in enumerate(screen.NAMES):
        for start in range(len(bodies[panel]) - width + 1):
            raw = bodies[panel][start:start + width]
            observed = tuple((value - (start + j) * (law == 'clock')) % 83 for j, value in enumerate(raw))
            positions.append(((i, start), observed, replay.signature(observed)))
    local = [[(at, values) for at, values, pattern in positions if pattern == replay.signature(line)]
             for line in lines]
    training_pattern = replay.signature(lines[0] + lines[1])
    complete_pattern = replay.signature(lines[0] + lines[1] + lines[2])
    comparable = tuple((i, j) for i in range(width) for j in range(width) if lines[0][i] == lines[1][j])
    lead_i, lead_j = comparable[0]
    keyed = compatible = forecasts = 0
    output = []
    heldout = tuple((j, i) for j, symbol in enumerate(lines[2]) if symbol in lines[0] + lines[1]
                    for i in ((lines[0] + lines[1]).index(symbol),))
    for left_at, left in local[0]:
        for middle_at, middle in local[1]:
            if left_at >= middle_at or left[lead_i] != middle[lead_j]:
                continue
            if any(left[i] != middle[j] for i, j in comparable[1:]):
                continue
            keyed += 1
            training = left + middle
            if replay.signature(training) != training_pattern:
                continue
            compatible += 1
            for right_at, right in local[2]:
                if middle_at >= right_at or any(right[j] != training[i] for j, i in heldout):
                    continue
                forecasts += 1
                if replay.signature(training + right) == complete_pattern:
                    starts = (left_at, middle_at, right_at)
                    geometry = screen.Geometry('free', tuple((screen.NAMES[panel], ix) for panel, ix in starts))
                    assert replay.oracle(bodies, geometry, lines, unit, law)[0] == 'pass'
                    output.append(starts)
    return {
        'windows': len(positions), 'logical_triples': comb(len(positions), 3),
        'local': list(map(len, local)), 'keyed_training_pairs': keyed, 'training_pairs': compatible,
        'prediction_joins': forecasts, 'passes': output,
        'pass_scopes': dict(Counter(scope(starts) for starts in output)),
    }


def draw_geometry(rng, template, width, kind, twin, old_menu):
    for _ in range(256):
        names = sorted(rng.sample(screen.NAMES, kind), key=screen.NAMES.index)
        if kind == 1:
            names *= 3
        elif kind == 2:
            names.insert(twin, names[twin])
        locations = [(name, rng.randrange(len(template[name]) - width + 1)) for name in names]
        locations.sort(key=lambda pair: (screen.NAMES.index(pair[0]), pair[1]))
        if any(a == b and j - i < width for ((a, i), (b, j)) in zip(locations, locations[1:])):
            continue
        if tuple(locations) in old_menu:
            continue
        return screen.Geometry('free', tuple(locations))
    raise RuntimeError('geometry draw cap')


def controls(template, parts, identity, old_menu):
    rng = random.Random(336488)
    results = []
    for unit, law, groups, twin in product(screen.UNITS, screen.LAWS, (1, 2, 3), range(2)):
        lines = replay.word_lines(parts, identity, unit)
        geo = draw_geometry(rng, template, len(lines[0]), groups, twin, old_menu)
        kind = 'ending' if twin == 0 else 'independent'
        positive, adverse, supplied, _ = screen.plant_pair(template, geo, unit, law, kind, groups, rng)
        goal = tuple((screen.NAMES.index(name), start) for name, start in geo.starts)
        stats = []
        for body in (positive, adverse):
            grid = census(body, parts, identity)
            nominated = grid[f'{unit}/{law}']
            assert nominated == direct_arm(body, lines, unit, law)
            hit = goal in nominated['passes']
            counts = {arm: len(receipt['passes']) for arm, receipt in grid.items()}
            stats.append({'nominated': hit, 'menu_counts': counts})
        exact = screen.grade(positive, geo, lines, unit, law).get('chart') == supplied
        results.append({'unit': unit, 'law': law, 'starts': geo.starts, 'kind': kind,
                        'chart_exact': exact, 'results': stats})
    return results


def relabel(bodies, rng):
    result = {}
    for name in screen.NAMES:
        values = bodies[name]
        locked = set(values[:24])
        free = [rank for rank in range(83) if rank not in locked]
        chart = dict(zip(free, rng.sample(free, len(free))))
        result[name] = tuple(chart.get(rank, rank) for rank in values)
        assert result[name][:24] == values[:24]
        assert replay.signature(result[name]) == replay.signature(values)
    return result


def sum_passes(grid):
    return sum(len(arm['passes']) for arm in grid.values())


def main():
    t0 = time.monotonic()
    template, primary_starts = screen.load_csv()
    parts = replay.independent_word_parts()
    identity = tuple(tuple(range(len(row))) for row in parts)
    old_menu = {geometry.starts for geometry in screen.load_menu(primary_starts)}
    plant_stats = controls(template, parts, identity, old_menu)
    physical, _ = replay.physical()
    eye = {name: tuple(cell[-1] for cell in physical[name]) for name in screen.NAMES}
    assert eye == template
    grid = census(template, parts, identity)
    eye_count = sum_passes(grid)
    for unit, law in product(screen.UNITS, screen.LAWS):
        plain = replay.word_lines(parts, identity, unit)
        assert grid[f'{unit}/{law}'] == direct_arm(eye, plain, unit, law)
    source_null = []
    for orders in product(*(permutations(order) for order in identity)):
        source_null.append(sum_passes(census(template, parts, orders)))
    rng = random.Random(336199)
    physical_null = [sum_passes(census(relabel(template, rng), parts, identity)) for _ in range(199)]
    report = {
        'eye': grid, 'eye_count': eye_count, 'plants': plant_stats,
        'null_source_counts': source_null, 'null_relabel_counts': physical_null,
        'null_source_tail': [sum(count >= eye_count for count in source_null), len(source_null)],
        'null_relabel_tail': [1 + sum(count >= eye_count for count in physical_null), len(physical_null) + 1],
        'elapsed_seconds': time.monotonic() - t0,
    }
    (screen.OUTPUT / 'free_starts.json').write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({key: value for key, value in report.items()
                      if key not in ('plants', 'null_source_counts', 'null_relabel_counts')}))


if __name__ == '__main__':
    main()
