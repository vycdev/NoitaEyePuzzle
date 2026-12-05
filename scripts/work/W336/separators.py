#!/usr/bin/env python3
"""Allow one cell at a printed word break while keeping the Sampo chart shared."""

from bisect import bisect_left, bisect_right
from collections import Counter
from itertools import accumulate, chain, permutations, product
import json
import random
import time
from typing import NamedTuple

import free_starts
import replay
import screen


GAP = '<space>'
LAYOUTS = tuple(layout for layout in product(range(3), range(3), range(2)) if any(layout))
MODES = ('shared', 'unkeyed')


class Pattern(NamedTuple):
    tokens: tuple
    offsets: tuple
    width: int
    gap: int


def patterns(parts, orders, unit, layout, mode):
    result = []
    for words, order, after in zip(parts, orders, layout):
        blocks = [words[i] if unit == 'syllable' else tuple(''.join(words[i])) for i in order]
        visible = tuple(chain.from_iterable(blocks))
        gap = sum(map(len, blocks[:after])) if after else -1
        width = len(visible) + bool(after)
        offsets = tuple(i for i in range(width) if i != gap)
        if after and mode == 'shared':
            visible = visible[:gap] + (GAP,) + visible[gap:]
            offsets = tuple(range(width))
        result.append(Pattern(visible, offsets, width, gap))
    return tuple(result)


def numbered(where):
    panel, ix = where
    return panel * 256 + ix


def logical_count(positions, widths, disjoint):
    first, second, third = [tuple(numbered(at) for at in leg) for leg in positions]
    if disjoint:
        paired = list(accumulate((bisect_right(first, at - widths[0]) for at in second), initial=0))
        return sum(paired[bisect_right(second, at - widths[1])] for at in third)
    paired = list(accumulate((bisect_left(first, at) for at in second), initial=0))
    return sum(paired[bisect_left(second, at)] for at in third)


def project(windows, pattern):
    return [(at, tuple(ranks[j] for j in pattern.offsets)) for at, ranks in windows]


def literal_grade(bodies, starts, layout, unit, law):
    source = tuple(chain.from_iterable(pattern.tokens for pattern in layout))
    digits = []
    for (number, ix), pattern in zip(starts, layout):
        body = bodies[screen.NAMES[number]]
        digits.extend((body[ix + j] - (ix + j) * (law == 'clock')) % 83 for j in pattern.offsets)
    if replay.signature(digits) != replay.signature(source):
        return False
    source_train = set(layout[0].tokens) | set(layout[1].tokens)
    fixed_forecasts = sum(token != GAP and token in source_train for token in layout[2].tokens)
    if fixed_forecasts < screen.LIMITS[unit]:
        return False
    backward = dict(zip(digits, source))
    assert tuple(backward[value] for value in digits) == source
    forward = dict(zip(source, digits))
    for (number, ix), pattern in zip(starts, layout):
        assert tuple((forward[token] + (ix + j) * (law == 'clock')) % 83
                     for j, token in zip(pattern.offsets, pattern.tokens)) == tuple(
                         bodies[screen.NAMES[number]][ix + j] for j in pattern.offsets)
    return True


def join_leads(bodies, layout, local, unit, law):
    tokens = tuple(pattern.tokens for pattern in layout)
    shared = sorted(set(tokens[0]) & set(tokens[1]))
    known = sorted((set(tokens[0]) | set(tokens[1])) & set(tokens[2]))
    salt_keys = free_starts.grouped(local[1], shared)
    money_keys = free_starts.grouped(local[2], known)
    training = forecasts = 0
    passes = []
    for flour in local[0]:
        match = tuple(flour.symbols[x] for x in shared)
        occupied = free_starts.rank_mask(match)
        for salt in salt_keys.get(match, ()):
            if flour.start >= salt.start or flour.mask & salt.mask != occupied:
                continue
            training += 1
            chart = {**flour.symbols, **salt.symbols}
            key = tuple(chart[x] for x in known)
            known_ranks = free_starts.rank_mask(key)
            used = flour.mask | salt.mask
            for money in money_keys.get(key, ()):
                if salt.start >= money.start:
                    continue
                forecasts += 1
                if used & money.mask != known_ranks:
                    continue
                starts = (flour.start, salt.start, money.start)
                assert literal_grade(bodies, starts, layout, unit, law)
                passes.append(starts)
    return len(local[0]), len(local[1]), len(local[2]), training, forecasts, passes


def replay_train(projected, layout):
    tokens = tuple(pattern.tokens for pattern in layout)
    local = []
    for window, line in zip(projected, tokens):
        shape = replay.signature(line)
        local.append([(at, values) for at, values in window if replay.signature(values) == shape])
    train, full = tokens[0] + tokens[1], tokens[0] + tokens[1] + tokens[2]
    train_shape, full_shape = replay.signature(train), replay.signature(full)
    shared = tuple((i, tokens[1].index(token)) for i, token in enumerate(tokens[0]) if token in tokens[1])
    known = tuple((train.index(token), j) for j, token in enumerate(tokens[2]) if token in train)
    return local, train_shape, full_shape, shared, known


def independent_join(check, trained_cache):
    local, train_shape, full_shape, shared, known = check
    if trained_cache is None:
        trained_cache = []
        lead_i, lead_j = shared[0]
        for flour_at, flour in local[0]:
            for salt_at, salt in local[1]:
                if flour_at >= salt_at or flour[lead_i] != salt[lead_j]:
                    continue
                if any(flour[i] != salt[j] for i, j in shared[1:]):
                    continue
                values = flour + salt
                if replay.signature(values) == train_shape:
                    trained_cache.append((flour_at, salt_at, values))
    forecasts = 0
    passes = []
    for flour_at, salt_at, values in trained_cache:
        for money_at, money in local[2]:
            if salt_at >= money_at or any(values[i] != money[j] for i, j in known):
                continue
            forecasts += 1
            if replay.signature(values + money) == full_shape:
                passes.append((flour_at, salt_at, money_at))
    lengths = tuple(map(len, local))
    return trained_cache, (*lengths, len(trained_cache), forecasts, passes)


def full_scan(bodies, parts, orders, physical=None):
    totals = Counter()
    details = []
    logical = Counter()
    for unit, law in product(screen.UNITS, screen.LAWS):
        ruled = {}
        width = 8 if unit == 'syllable' else 21
        windows = {length: free_starts.complete_windows(bodies, length, law) for length in (width, width + 1)}
        placements = {length: tuple(at for at, _ in rows) for length, rows in windows.items()}
        local = {}
        independent_cache = {}
        for gaps, mode in product(LAYOUTS, MODES):
            layout = patterns(parts, orders, unit, gaps, mode)
            for pattern in layout:
                if pattern not in local:
                    observed = project(windows[pattern.width], pattern)
                    local[pattern] = free_starts.line_windows(observed, pattern.tokens)
            stages = join_leads(bodies, layout, [local[pattern] for pattern in layout], unit, law)
            arm = f'{unit}/{law}/{mode}'
            totals[arm] += len(stages[-1])
            if physical is not None:
                widths = tuple(pattern.width for pattern in layout)
                if widths not in ruled:
                    available = [placements[length] for length in widths]
                    ruled[widths] = (logical_count(available, widths, False), logical_count(available, widths, True))
                whole, separated = ruled[widths]
                logical[arm] += whole
                rebuilt = [free_starts.complete_windows(physical, pattern.width, law) for pattern in layout]
                check = replay_train([project(windows, pattern) for windows, pattern in zip(rebuilt, layout)], layout)
                train_key = layout[:2]
                cache, reproduced = independent_join(check, independent_cache.get(train_key))
                independent_cache[train_key] = cache
                assert stages == reproduced
                details.append({'arm': arm, 'gaps': gaps, 'eligible': whole, 'disjoint': separated,
                                'local_counts': stages[:3], 'training': stages[3], 'forecasts': stages[4],
                                'passes': stages[5]})
    return totals, details, logical


def plant_control(template, parts, identity, unit, law, groups, mode, rng, old_menu):
    base_width = 8 if unit == 'syllable' else 21
    gaps = ((0, 0, 1), (1, 2, 1), (2, 0, 1))[groups - 1]
    charted = patterns(parts, identity, unit, gaps, 'shared')
    geometry = free_starts.draw_geometry(rng, template, base_width + 1, groups, 0, old_menu)
    starts = tuple((screen.NAMES.index(name), ix) for name, ix in geometry.starts)
    lines = tuple(pattern.tokens for pattern in charted)
    units = tuple(tuple(token if token != GAP or mode == 'shared' else f'{GAP}{leg}'
                        for token in line) for leg, line in enumerate(lines))
    specs = screen.cell_specs(geometry, units)
    joins = screen.allowed_joins(specs, law)
    for _ in range(256):
        chart = screen.sample_chart(rng, chain.from_iterable(units))
        fixed = screen.fixed_values(specs, chart, law)
        if screen.no_extra_joins(fixed, joins):
            break
    else:
        raise RuntimeError('separator draw cap')
    positive = screen.seed_body(template, rng, fixed)
    corrupt = dict(positive)
    panel, start = geometry.starts[2]
    chosen = units[2].index('lyn') if unit == 'syllable' else len(units[2]) - 1 - units[2][::-1].index('n')
    at = start + chosen
    body = list(positive[panel])
    avoid = set(body[max(0, at - 1):at + 2])
    body[at] = rng.choice([screen.emit(rank, at, law) for rank in range(83)
                           if rank not in chart.values() and screen.emit(rank, at, law) not in avoid])
    corrupt[panel] = tuple(body)
    grades = {}
    for variant in MODES:
        layout = patterns(parts, identity, unit, gaps, variant)
        grades[variant] = [literal_grade(body, starts, layout, unit, law) for body in (positive, corrupt)]
        for body, result in zip((positive, corrupt), grades[variant]):
            complete = [free_starts.complete_windows(body, pattern.width, law) for pattern in layout]
            local = [free_starts.line_windows(project(windows, pattern), pattern.tokens)
                     for windows, pattern in zip(complete, layout)]
            assert (starts in join_leads(body, layout, local, unit, law)[-1]) == result
    return {'unit': unit, 'law': law, 'starts': geometry.starts, 'gaps': gaps, 'mode': mode, 'grades': grades}


def main():
    t0 = time.monotonic()
    template, primary_starts = screen.load_csv()
    parts = replay.independent_word_parts()
    identity = tuple(tuple(range(len(row))) for row in parts)
    old_menu = {geometry.starts for geometry in screen.load_menu(primary_starts)}
    rng = random.Random(336301)
    controls = [plant_control(template, parts, identity, unit, law, groups, mode, rng, old_menu)
                for unit, law, groups, mode in product(screen.UNITS, screen.LAWS, (1, 2, 3), MODES)]
    physical, _ = replay.physical()
    eye = {name: tuple(cell[-1] for cell in physical[name]) for name in screen.NAMES}
    assert eye == template
    totals, details, logical = full_scan(template, parts, identity, physical=eye)
    for row in details:
        unit, law, mode = row['arm'].split('/')
        layout = patterns(parts, identity, unit, row['gaps'], mode)
        for starts in row['passes']:
            for (panel, start), pattern in zip(starts, layout):
                body = physical[screen.NAMES[panel]]
                for position in range(pattern.width):
                    _, digits, value = body[start + position]
                    assert int(digits, 5) == value == template[screen.NAMES[panel]][start + position]
    seen = sum(totals.values())
    print(json.dumps({'eye_passes': seen, 'logical': sum(logical.values())}), flush=True)
    source_null = [sum(full_scan(template, parts, orders)[0].values())
                   for orders in product(*(permutations(order) for order in identity))]
    rng = random.Random(3363199)
    structure_null = [sum(full_scan(free_starts.relabel(template, rng), parts, identity)[0].values())
                      for _ in range(199)]
    report = {'eye_counts': totals, 'eye_details': details, 'logical': logical, 'controls': controls,
              'source_null': source_null, 'structure_null': structure_null,
              'source_tail': [sum(count >= seen for count in source_null), len(source_null)],
              'structure_tail': [1 + sum(count >= seen for count in structure_null), len(structure_null) + 1],
              'wall_seconds': time.monotonic() - t0}
    (screen.OUTPUT / 'separators.json').write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({key: report[key] for key in ('source_tail', 'structure_tail', 'wall_seconds')}))


if __name__ == '__main__':
    main()
