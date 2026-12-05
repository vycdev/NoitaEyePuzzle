#!/usr/bin/env python3
"""Test a common substitution with a different additive phase for each Sampo line."""

from collections import Counter, defaultdict
from itertools import chain, permutations, product
from math import comb
import json
import random
import time

import free_starts
import replay
import screen


CONTEXT = (
    'sii tä jau hoi uu si sam po'.split(),
    'kir jo kan si kii kut te li'.split(),
    'jau hoi pur nun puh te hes sa'.split(),
)
ANCHORS = {'syllable': ('on', 'myl'), 'letter': ('o', 'm')}
CONTEXT_LIMITS = {'syllable': 4, 'letter': 5}


def context_source(unit):
    printed = screen.BOOK.read_text(encoding='utf-8').splitlines()[4102:4105]
    for syllables, verse in zip(CONTEXT, printed):
        assert ''.join(syllables) == ''.join(char.lower() for char in verse if char.isalpha())
    return tuple(chain.from_iterable(CONTEXT)) if unit == 'syllable' else tuple(''.join(chain.from_iterable(CONTEXT)))


def translation_key(table, common, anchor):
    value = table[anchor]
    return tuple((table[token] - value) % 83 for token in common if token != anchor)


def translations(windows, common, anchor):
    grouped = defaultdict(list)
    for window in windows:
        grouped[translation_key(window.symbols, common, anchor)].append(window)
    return grouped


def shifted(table, delta):
    return {token: (value - delta) % 83 for token, value in table.items()}


def decode_fit(bodies, starts, lines, unit, law):
    """Independent direct fit in the fixed first-line additive gauge."""
    train_anchor, money_anchor = ANCHORS[unit]
    all_raw = []
    corrected = []
    for (number, ix), line in zip(starts, lines):
        body = bodies[screen.NAMES[number]]
        raw = body[ix:ix + len(line)]
        if len(raw) != len(line):
            return 'short', (), ()
        all_raw.extend(raw)
        corrected.append(tuple((raw[j] - (ix + j) * (law == 'clock')) % 83 for j in range(len(line))))
    phases = [0, (corrected[1][lines[1].index(train_anchor)] - corrected[0][lines[0].index(train_anchor)]) % 83]
    training = corrected[0] + tuple((rank - phases[1]) % 83 for rank in corrected[1])
    source_train = lines[0] + lines[1]
    if replay.signature(training) != replay.signature(source_train):
        return 'train', tuple(phases), ()
    phases.append((corrected[2][lines[2].index(money_anchor)] - training[source_train.index(money_anchor)]) % 83)
    source = source_train + lines[2]
    full = training + tuple((rank - phases[2]) % 83 for rank in corrected[2])
    if replay.signature(full) != replay.signature(source):
        return 'money', tuple(phases), ()
    chart = dict(zip(source, full))
    inverse = dict(zip(full, source))
    assert tuple(inverse[rank] for rank in full) == source
    regenerated = []
    for (panel, start), line, phase in zip(starts, lines, phases):
        regenerated.extend((chart[token] + (start + off) * (law == 'clock') + phase) % 83
                           for off, token in enumerate(line))
    assert regenerated == all_raw
    forecasts = tuple((off, token) for off, token in enumerate(lines[2])
                      if token in source_train and token != money_anchor)
    if len(forecasts) < screen.LIMITS[unit]:
        return 'low_forecast', tuple(phases), forecasts
    return 'pass', tuple(phases), forecasts


def context_grade(bodies, starts, lines, chart, phase, unit, law, context):
    panel, start = starts[2]
    start += len(lines[2])
    raw = bodies[screen.NAMES[panel]][start:start + len(context)]
    if len(raw) != len(context):
        return 'short', []
    ranks = tuple((value - phase - (start + j) * (law == 'clock')) % 83 for j, value in enumerate(raw))
    forecasts = [(off, token, chart[token], ranks[off]) for off, token in enumerate(context) if token in chart]
    if any(want != seen for _, _, want, seen in forecasts):
        return 'forecast', forecasts
    if len(forecasts) < CONTEXT_LIMITS[unit]:
        return 'low_forecast', forecasts
    source = tuple(chart) + context
    observed = tuple(chart.values()) + ranks
    if replay.signature(source) != replay.signature(observed):
        return 'injection', forecasts
    extended = dict(zip(source, observed))
    assert tuple((extended[token] + phase + (start + j) * (law == 'clock')) % 83
                 for j, token in enumerate(context)) == raw
    return 'pass', forecasts


def scan_arm(bodies, lines, unit, law, want_records=False, with_context=True):
    width = len(lines[0])
    windows = free_starts.complete_windows(bodies, width, law)
    first, second, third = (free_starts.line_windows(windows, line) for line in lines)
    shared = sorted(set(lines[0]) & set(lines[1]))
    known = sorted((set(lines[0]) | set(lines[1])) & set(lines[2]))
    train_anchor, money_anchor = ANCHORS[unit]
    middle_keys = translations(second, shared, train_anchor)
    money_keys = translations(third, known, money_anchor)
    counts = Counter()
    records = []
    aliases = Counter()
    for flour in first:
        signature = translation_key(flour.symbols, shared, train_anchor)
        shared_mask = free_starts.rank_mask(flour.symbols[token] for token in shared)
        for salt in middle_keys.get(signature, ()):
            if flour.start >= salt.start:
                continue
            counts['training_phase_joins'] += 1
            salt_delta = (salt.symbols[train_anchor] - flour.symbols[train_anchor]) % 83
            normalized = shifted(salt.symbols, salt_delta)
            if free_starts.rank_mask(normalized.values()) & flour.mask != shared_mask:
                if not salt_delta:
                    counts['zero_phase_aliases'] += 1
                    if want_records:
                        both_open = all(ix + width <= 24 for _, ix in (flour.start, salt.start))
                        aligned_aliases = sum(a != b and p == q for a, b, p, q in
                                              zip(lines[0], lines[1], flour.ranks, salt.ranks))
                        aliases[f'opening={both_open}/same_body={flour.start[0] == salt.start[0]}'
                                f'/aligned_aliases={aligned_aliases}'] += 1
                continue
            counts['training_compatible'] += 1
            chart = {**flour.symbols, **normalized}
            key = translation_key(chart, known, money_anchor)
            chart_mask = free_starts.rank_mask(chart.values())
            forecast_mask = free_starts.rank_mask(chart[token] for token in known)
            for money in money_keys.get(key, ()):
                if salt.start >= money.start:
                    continue
                counts['money_phase_joins'] += 1
                money_delta = (money.symbols[money_anchor] - chart[money_anchor]) % 83
                normalized_money = shifted(money.symbols, money_delta)
                if free_starts.rank_mask(normalized_money.values()) & chart_mask != forecast_mask:
                    continue
                starts = (flour.start, salt.start, money.start)
                stage, phases, forecasts = decode_fit(bodies, starts, lines, unit, law)
                assert phases == (0, salt_delta, money_delta)
                assert stage == 'pass'
                counts['passes'] += 1
                if want_records:
                    record = {'starts': starts, 'phases': phases, 'forecasts': forecasts}
                    if with_context:
                        context, predicted = context_grade(bodies, starts, lines, {**chart, **normalized_money},
                                                           money_delta, unit, law, context_source(unit))
                        record.update(context=context, context_forecasts=predicted)
                    records.append(record)
    return {'logical_triples': comb(len(windows), 3), 'counts': counts, 'records': records, 'aliases': aliases}


def direct_arm(bodies, lines, unit, law):
    """Check every pair of locally legal readings by direct differences."""
    width = len(lines[0])
    source_shape = [replay.signature(line) for line in lines]
    local = [[], [], []]
    for ordinal, name in enumerate(screen.NAMES):
        for start in range(len(bodies[name]) - width + 1):
            glyphs = bodies[name][start:start + width]
            corrected = tuple((glyph - (start + j) * (law == 'clock')) % 83 for j, glyph in enumerate(glyphs))
            shape = replay.signature(corrected)
            for leg, expected in enumerate(source_shape):
                if shape == expected:
                    local[leg].append(((ordinal, start), corrected))
    train_anchor, money_anchor = ANCHORS[unit]
    train, full = lines[0] + lines[1], lines[0] + lines[1] + lines[2]
    training_pattern, full_pattern = replay.signature(train), replay.signature(full)
    ai, bi, ci = (lines[0].index(train_anchor), lines[1].index(train_anchor), lines[2].index(money_anchor))
    cross = tuple((i, j) for i, a in enumerate(lines[0]) for j, b in enumerate(lines[1])
                  if a == b and a != train_anchor)
    known = tuple((train.index(symbol), j) for j, symbol in enumerate(lines[2])
                  if symbol in train and symbol != money_anchor)
    counts = Counter()
    records = []
    for left_at, left in local[0]:
        for middle_at, middle in local[1]:
            if left_at >= middle_at:
                continue
            delta = middle[bi] - left[ai]
            if any((middle[j] - left[i] - delta) % 83 for i, j in cross):
                continue
            counts['training_phase_joins'] += 1
            projected = left + tuple((value - delta) % 83 for value in middle)
            if replay.signature(projected) != training_pattern:
                if not delta % 83:
                    counts['zero_phase_aliases'] += 1
                continue
            counts['training_compatible'] += 1
            anchor = projected[train.index(money_anchor)]
            for right_at, right in local[2]:
                if middle_at >= right_at:
                    continue
                ending_delta = right[ci] - anchor
                if any((right[j] - projected[i] - ending_delta) % 83 for i, j in known):
                    continue
                counts['money_phase_joins'] += 1
                complete = projected + tuple((value - ending_delta) % 83 for value in right)
                if replay.signature(complete) == full_pattern:
                    counts['passes'] += 1
                    records.append(((left_at, middle_at, right_at), (0, delta % 83, ending_delta % 83)))
    return counts, records


def draw_case(template, geometry, lines, law, unit, rng, fault, context=()):
    starts = tuple((screen.NAMES.index(name), ix) for name, ix in geometry.starts)
    phases = (0, *rng.sample(range(1, 83), 2))
    extended = (lines[0], lines[1], lines[2] + context)
    specs = screen.cell_specs(geometry, extended)
    joins = screen.allowed_joins(specs, law)
    all_symbols = tuple(chain.from_iterable(extended))

    def emit(target):
        return {(name, ix): (target[leg][token] + ix * (law == 'clock') + phases[leg]) % 83
                for leg, _, name, ix, token in specs}

    for _ in range(256):
        source_chart = screen.sample_chart(rng, all_symbols)
        fixed = emit([source_chart] * 3)
        if screen.no_extra_joins(fixed, joins):
            break
    else:
        raise RuntimeError('phase plant cap')
    positive = screen.seed_body(template, rng, fixed)
    panel, start = geometry.starts[2]
    changed = list(positive[panel])
    if fault == 'independent':
        symbol = ANCHORS[unit][1]
        keys = sorted(set(lines[2]) - {symbol})
        others = [rank for rank in range(83) if rank != source_chart[symbol]]
        for _ in range(256):
            money_chart = {symbol: source_chart[symbol], **dict(zip(keys, rng.sample(others, len(keys))))}
            altered = [(money_chart[token] + (start + j) * (law == 'clock') + phases[2]) % 83
                       for j, token in enumerate(lines[2])]
            changed[start:start + len(altered)] = altered
            if all(left != right or (panel, ix + 1) in joins
                   for ix, (left, right) in enumerate(zip(changed, changed[1:]))):
                break
        else:
            raise RuntimeError('independent phase plant cap')
    else:
        if fault == 'context':
            token = 'jau' if unit == 'syllable' else 'j'
            j = len(lines[2]) + context.index(token)
        else:
            token = 'lyn' if unit == 'syllable' else 'n'
            j = lines[2].index(token)
        at = start + j
        avoid = {changed[at - 1], changed[at + 1]}
        allowed = [(candidate + at * (law == 'clock') + phases[2]) % 83 for candidate in range(83)
                   if candidate not in source_chart.values()]
        changed[at] = rng.choice([candidate for candidate in allowed if candidate not in avoid])
    adverse = dict(positive)
    adverse[panel] = tuple(changed)
    assert all({(name, ix) for name, body in packet.items() for ix in range(1, len(body))
                if body[ix] == body[ix - 1]} == joins for packet in (positive, adverse))
    return positive, adverse, starts, phases, source_chart


def control_census(template, parts, identity, primary_menu):
    rng = random.Random(336830)
    receipt = []
    context_receipt = []
    for unit, law in product(screen.UNITS, screen.LAWS):
        lines = replay.word_lines(parts, identity, unit)
        for body_count, twin in product((1, 2, 3), range(2)):
            geometry = free_starts.draw_geometry(rng, template, len(lines[0]), body_count, twin, primary_menu)
            fault = ('ending', 'independent')[twin]
            positive, adverse, starts, phases, chart = draw_case(template, geometry, lines, law, unit, rng, fault)
            grade = [decode_fit(packet, starts, lines, unit, law) for packet in (positive, adverse)]
            matches = all((positive[name][ix] - ix * (law == 'clock') - phases[leg]) % 83 == chart[token]
                          for leg, _, name, ix, token in screen.cell_specs(geometry, lines))
            stats = [scan_arm(packet, lines, unit, law, want_records=True) for packet in (positive, adverse)]
            nominated = [any(row['starts'] == starts for row in view['records']) for view in stats]
            assert nominated == [row[0] == 'pass' for row in grade]
            receipt.append({'unit': unit, 'law': law, 'starts': starts, 'fault': fault,
                            'phases_exact': grade[0][1] == phases, 'chart_exact': matches,
                            'nominated': nominated, 'arm_hits': [view['counts']['passes'] for view in stats]})
        for start in (8, 24):
            geometry = screen.Geometry('context', (('E1', start), ('W1', start), ('E5', start)))
            context = context_source(unit)
            good, bad, starts, phases, chart = draw_case(template, geometry, lines, law, unit, rng, 'context', context)
            trained = {token: chart[token] for token in chain.from_iterable(lines)}
            result = [context_grade(packet, starts, lines, trained, phases[2], unit, law, context)
                      for packet in (good, bad)]
            context_receipt.append({'unit': unit, 'law': law, 'start': start, 'forced': result})
    return receipt, context_receipt


def scan(bodies, parts, orders, want_records=False):
    return {f'{unit}/{law}': scan_arm(bodies, replay.word_lines(parts, orders, unit), unit, law, want_records)
            for unit, law in product(screen.UNITS, screen.LAWS)}


def count_hits(grid):
    return sum(value['counts']['passes'] for value in grid.values())


def main():
    t0 = time.monotonic()
    template, primary_starts = screen.load_csv()
    parts = replay.independent_word_parts()
    identity = tuple(tuple(range(len(row))) for row in parts)
    primary_menu = {geometry.starts for geometry in screen.load_menu(primary_starts)}
    controls, context_controls = control_census(template, parts, identity, primary_menu)
    assert all(row['forced'][0][0] == 'pass' and row['forced'][1][0] == 'forecast' for row in context_controls)
    physical, _ = replay.physical()
    eye = {name: tuple(cell[-1] for cell in physical[name]) for name in screen.NAMES}
    assert eye == template
    grid = scan(template, parts, identity, want_records=True)
    for unit, law in product(screen.UNITS, screen.LAWS):
        lines = replay.word_lines(parts, identity, unit)
        arm = grid[f'{unit}/{law}']
        direct, named = direct_arm(eye, lines, unit, law)
        assert direct == arm['counts']
        assert named == [(record['starts'], record['phases']) for record in arm['records']]
        for record in arm['records']:
            values = {}
            for (panel, start), line, phase in zip(record['starts'], lines, record['phases']):
                body = physical[screen.NAMES[panel]]
                for j, token in enumerate(line):
                    _, digits, raw = body[start + j]
                    offset = (start + j) * (law == 'clock') + phase
                    rank = values.setdefault(token, (int(digits, 5) - offset) % 83)
                    encoded = (rank + offset) % 83
                    first, rest = divmod(encoded, 25)
                    second, last = divmod(rest, 5)
                    assert f'{first}{second}{last}' == digits and encoded == raw
    eye_count = count_hits(grid)
    source_null = [count_hits(scan(template, parts, orders))
                   for orders in product(*(permutations(order) for order in identity))]
    rng = random.Random(3362199)
    physical_null = [count_hits(scan(free_starts.relabel(template, rng), parts, identity)) for _ in range(199)]
    report = {
        'eye': grid, 'eye_count': eye_count, 'plants': controls, 'context_plants': context_controls,
        'source_null': source_null, 'physical_null': physical_null,
        'null_source_tail': [sum(count >= eye_count for count in source_null), len(source_null)],
        'null_relabel_tail': [1 + sum(count >= eye_count for count in physical_null), len(physical_null) + 1],
        'wall_seconds': time.monotonic() - t0,
    }
    (screen.OUTPUT / 'phases.json').write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({arm: {'counts': value['counts'], 'aliases': value['aliases']}
                      for arm, value in grid.items()}))
    print(json.dumps({key: report[key] for key in ('null_source_tail', 'null_relabel_tail', 'wall_seconds')}))


if __name__ == '__main__':
    main()
