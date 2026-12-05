#!/usr/bin/env python3
"""Frozen Sampo flour/salt training and money-line forecast screen."""

import csv
import hashlib
import json
from collections import Counter, defaultdict
from itertools import chain, product
from pathlib import Path
import random
import re
import time
from typing import NamedTuple

ROOT = Path(__file__).resolve().parents[3]
CSV = ROOT / 'data/derived/trigrams.csv'
MESSAGES = ROOT / 'data/derived/messages.json'
BOOK = ROOT / 'data/reference_texts/kalevala_finnish_pg7000.txt'
ATLAS = ROOT / 'notes/EYE_PASSAGE_CONTEXT_ATLAS_20261029.md'
OUTPUT = ROOT / 'results/work/W336'
NAMES = ('E1', 'W1', 'E2', 'W2', 'E3', 'W3', 'E4', 'W4', 'E5')
WORDS = (
    (('lai', 'ta', 'han'), ('on',), ('jau', 'ho', 'myl', 'lyn')),
    (('toi', 'se', 'hen'), ('on',), ('suo', 'la', 'myl', 'lyn')),
    (('ra', 'ha', 'myl', 'lyn'), ('kol', 'man', 'te', 'hen')),
)
UNITS = ('syllable', 'letter')
LAWS = ('raw', 'clock')
IDENTITY = ((0, 1, 2), (0, 1, 2), (0, 1))
LIMITS = {'syllable': 2, 'letter': 5}


class Geometry(NamedTuple):
    family: str
    starts: tuple


class Cell(NamedTuple):
    line: int
    offset: int
    panel: str
    index: int
    token: str
    raw: int
    corrected: int


def load_csv():
    pairs = defaultdict(list)
    with CSV.open(encoding='utf-8', newline='') as handle:
        for row in csv.DictReader(handle):
            name = row['message'][0].upper() + row['message'][-1]
            item = (int(row['index']), int(row['row_pair']), int(row['value']))
            assert item[0] == len(pairs[name])
            assert int(row['digits_base5'], 5) == item[2] < 83
            pairs[name].append(item)
    assert tuple(pairs) == NAMES
    assert all(values[0][:2] == (0, 0) and values[1] == (1, 0, 66)
               for values in pairs.values())
    bodies = {}
    starts = {}
    for name in NAMES:
        body = pairs[name][1:]
        bodies[name] = tuple(item[2] for item in body)
        starts[name] = tuple(
            index - 1 for index, pair, _ in body
            if index == 1 or pairs[name][index - 1][1] != pair
        )
    return bodies, starts


def source_lines(unit, orders=IDENTITY):
    lines = tuple(
        tuple(chain.from_iterable(words[index] for index in order))
        for words, order in zip(WORDS, orders)
    )
    if unit == 'letter':
        return tuple(tuple(''.join(line)) for line in lines)
    return lines


def verify_source():
    lines = BOOK.read_text(encoding='utf-8').splitlines()
    runo = lines.index('    Kymmenes runo')
    next_runo = lines.index('    Yhdestoista runo')
    printed = [tuple(re.findall(r'[a-z]+', line)) for line in lines[runo:next_runo]]
    expected = [tuple(''.join(word) for word in group) for group in WORDS]
    index = printed.index(expected[0])
    assert printed[index:index + 3] == expected
    return list(range(runo + index + 1, runo + index + 4))


def load_menu(starts):
    geometries = [
        Geometry('native', tuple((name, offset) for offset in offsets[i:i + 3]))
        for name, offsets in starts.items() for i in range(len(offsets) - 2)
    ]
    atlas = {}
    for line in ATLAS.read_text(encoding='utf-8').splitlines():
        parts = line.split('|')
        if len(parts) > 3 and parts[1].strip() in ('P06', 'P07', 'P08') and '[' in parts[2]:
            positions = re.findall(r'([EW]\d) \[(\d+),(\d+)\)', parts[2])
            assert len(positions) == 2 and all(int(hi) - int(lo) == 28 for _, lo, hi in positions)
            atlas[parts[1].strip()] = tuple((name, int(lo)) for name, lo, _ in positions)
    for passage in ('P07', 'P08'):
        assert atlas['P06'][0] == atlas[passage][0]
        geometries.append(Geometry('P06/' + passage, (*atlas['P06'], atlas[passage][1])))
    return tuple(geometries)


def cell_specs(geometry, lines):
    return tuple(
        (leg, offset, panel, start + offset, token)
        for leg, ((panel, start), line) in enumerate(zip(geometry.starts, lines))
        for offset, token in enumerate(line)
    )


def rank(raw, index, law):
    return raw if law == 'raw' else (raw - index) % 83


def emit(chart_rank, index, law):
    return chart_rank if law == 'raw' else (chart_rank + index) % 83


def grade(bodies, geometry, lines, unit, law):
    if any(start + len(line) > len(bodies[name]) for (name, start), line in zip(geometry.starts, lines)):
        return {'stage': 'short'}
    cells = tuple(
        Cell(leg, off, panel, ix, token, bodies[panel][ix], rank(bodies[panel][ix], ix, law))
        for leg, off, panel, ix, token in cell_specs(geometry, lines)
    )
    by_token, by_rank = {}, {}
    forecasts = []
    for cell in cells:
        if cell.line == 2 and cell.offset == 0:
            forecasts = [(tail, by_token[tail.token]) for tail in cells
                         if tail.line == 2 and tail.token in by_token]
        prior_token = by_token.get(cell.token, cell)
        prior_rank = by_rank.get(cell.corrected, cell)
        if prior_token.corrected != cell.corrected or prior_rank.token != cell.token:
            forward = prior_token.corrected != cell.corrected
            return {
                'stage': 'money' if cell.line == 2 else 'train',
                'conflict': ('forward' if forward else 'inverse', prior_token if forward else prior_rank, cell),
                'forecasts': forecasts,
            }
        by_token.setdefault(cell.token, cell)
        by_rank.setdefault(cell.corrected, cell)
    assert all(tail.corrected == witness.corrected for tail, witness in forecasts)
    decoded = tuple(by_rank[cell.corrected].token for cell in cells)
    assert decoded == tuple(chain.from_iterable(lines))
    assert all(emit(by_token[cell.token].corrected, cell.index, law) == cell.raw for cell in cells)
    return {
        'stage': 'pass' if len(forecasts) >= LIMITS[unit] else 'low_forecast',
        'forecasts': forecasts,
        'chart': {token: cell.corrected for token, cell in by_token.items()},
        'cells_reemitted': len(cells),
    }


def scan(bodies, menu, orders=IDENTITY, detail=False):
    stages = defaultdict(Counter)
    records = []
    passes = 0
    for unit in UNITS:
        lines = source_lines(unit, orders)
        for law, geometry in product(LAWS, menu):
            result = grade(bodies, geometry, lines, unit, law)
            family = geometry.family if geometry.family == 'native' else 'atlas'
            stages[f'{unit}/{law}/{family}'][result['stage']] += 1
            passes += result['stage'] == 'pass'
            if detail:
                records.append({'unit': unit, 'law': law, 'geometry': geometry, **result})
    return {'stages': stages, 'passes': passes, 'records': records}


def feasible(bodies, geometry, lines):
    if any(start + len(line) > len(bodies[name]) for (name, start), line in zip(geometry.starts, lines)):
        return False
    demands = {}
    for _, _, panel, ix, token in cell_specs(geometry, lines):
        previous = demands.setdefault((panel, ix), token)
        if previous != token:
            return False
    return True


def separate_money(geometry, lines):
    specs = cell_specs(geometry, lines)
    training = {(panel, ix) for leg, _, panel, ix, _ in specs if leg < 2}
    money = {(panel, ix) for leg, _, panel, ix, _ in specs if leg == 2}
    return not training.intersection(money)


def sample_chart(rng, tokens):
    symbols = sorted(set(tokens))
    return dict(zip(symbols, rng.sample(range(83), len(symbols))))


def fixed_values(specs, chart, law):
    return {(name, ix): emit(chart[token], ix, law) for _, _, name, ix, token in specs}


def allowed_joins(specs, law):
    if law == 'clock':
        return set()
    tokens = {(name, ix): token for _, _, name, ix, token in specs}
    return {(name, ix) for (name, ix), token in tokens.items() if tokens.get((name, ix - 1)) == token}


def no_extra_joins(fixed, joins):
    return all(fixed.get((name, ix - 1)) != value or (name, ix) in joins
               for (name, ix), value in fixed.items())


def seed_body(template, rng, fixed):
    bodies = {}
    for name, original in template.items():
        values = []
        for ix in range(len(original)):
            if (name, ix) in fixed:
                value = fixed[name, ix]
            else:
                blocked = {values[-1]} if values else set()
                blocked.add(fixed.get((name, ix + 1)))
                value = rng.choice([rank for rank in range(83) if rank not in blocked])
            values.append(value)
        bodies[name] = tuple(values)
    return bodies


def plant_pair(template, geometry, unit, law, kind, choice, rng):
    lines = source_lines(unit)
    specs = cell_specs(geometry, lines)
    joins = allowed_joins(specs, law)
    tokens = tuple(chain.from_iterable(lines))
    for _ in range(256):
        chart = sample_chart(rng, tokens)
        fixed = fixed_values(specs, chart, law)
        if no_extra_joins(fixed, joins):
            break
    else:
        raise RuntimeError('positive draw cap')
    positive = seed_body(template, rng, fixed)
    adverse = dict(positive)
    panel, start = geometry.starts[2]
    changed = list(positive[panel])
    if kind == 'ending':
        candidates = (2, 3) if unit == 'syllable' else (4, 9)
        offset = candidates[choice % 2]
        index = start + offset
        assert (panel, index) not in {(name, ix) for leg, _, name, ix, _ in specs if leg < 2}
        adjacent = {v for i, v in enumerate(changed) if abs(index - i) == 1}
        pool = [emit(r, index, law) for r in range(83)
                if r not in chart.values() and emit(r, index, law) not in adjacent]
        changed[index] = rng.choice(pool)
    else:
        for _ in range(256):
            other_chart = sample_chart(rng, lines[2])
            altered = [emit(other_chart[token], start + ix, law) for ix, token in enumerate(lines[2])]
            changed[start:start + len(altered)] = altered
            if all(left != right or (panel, i + 1) in joins
                   for i, (left, right) in enumerate(zip(changed, changed[1:]))):
                break
        else:
            raise RuntimeError('independent chart draw cap')
    adverse[panel] = tuple(changed)
    assert {(name, ix) for name, body in positive.items() for ix in range(1, len(body))
            if body[ix] == body[ix - 1]} == joins
    assert {(name, ix) for name, body in adverse.items() for ix in range(1, len(body))
            if body[ix] == body[ix - 1]} == joins
    return positive, adverse, chart, len(joins)


def plants(template, menu):
    rng = random.Random(336225317)
    for unit, law in product(UNITS, LAWS):
        lines = source_lines(unit)
        available = [g for g in menu if feasible(template, g, lines) and separate_money(g, lines)]
        native = [g for g in available if g.family == 'native']
        atlas = [g for g in available if g.family != 'native']
        for i in range(6):
            group = native if native and i % 2 == (i // 2) % 2 else atlas
            geometry = group[(i // 2) % len(group)]
            kind = 'ending' if i % 2 == 0 else 'independent'
            pair = plant_pair(template, geometry, unit, law, kind, i // 2, rng)
            yield unit, law, geometry, kind, pair


def word_draws():
    rng = random.Random(336399)
    for _ in range(399):
        yield tuple(tuple(rng.sample(order, len(order))) for order in IDENTITY)


def hashes():
    return {str(path.relative_to(ROOT)): hashlib.sha256(path.read_bytes()).hexdigest()
            for path in (CSV, MESSAGES, BOOK, ATLAS)}


def main():
    started = time.monotonic()
    source_at = verify_source()
    bodies, starts = load_csv()
    menu = load_menu(starts)
    controls = []
    for unit, law, geometry, kind, (positive, adverse, chart, doubles) in plants(bodies, menu):
        lines = source_lines(unit)
        good = grade(positive, geometry, lines, unit, law)
        bad = grade(adverse, geometry, lines, unit, law)
        controls.append({
            'unit': unit, 'law': law, 'geometry': geometry, 'kind': kind,
            'positive_nominated': good['stage'], 'positive_chart_exact': good.get('chart') == chart,
            'positive_menu_passes': scan(positive, menu)['passes'],
            'adverse_nominated': bad['stage'], 'adverse_menu_passes': scan(adverse, menu)['passes'],
            'prescribed_raw_doubles': doubles,
        })
    eye = scan(bodies, menu, detail=True)
    draws = [[order, scan(bodies, menu, order)['passes']] for order in word_draws()]
    numerator = 1 + sum(value >= eye['passes'] for _, value in draws)
    elapsed = time.monotonic() - started
    report = {
        'source_lines': source_at, 'input_sha256': hashes(), 'row_pair_starts': starts,
        'body_lengths': {name: len(body) for name, body in bodies.items()},
        'geometries': menu, 'settings': len(menu) * len(UNITS) * len(LAWS),
        'plants': controls, 'eye': eye, 'word_permutations': draws,
        'tail': [numerator, len(draws) + 1], 'wall_seconds': elapsed,
    }
    (OUTPUT / 'primary.json').write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({
        'eye_stages': eye['stages'],
        'p': report['tail'],
        'positive': sum(row['positive_nominated'] == 'pass' and row['positive_chart_exact'] for row in controls),
        'adverse': sum(row['adverse_nominated'] == 'pass' for row in controls),
        'seconds': elapsed,
    }))


if __name__ == '__main__':
    main()
