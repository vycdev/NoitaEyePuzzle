#!/usr/bin/env python3
"""Equality-partition and physical replay for the frozen Sampo screen."""

import csv
from importlib.util import module_from_spec, spec_from_file_location
from itertools import chain, permutations, product
from collections import Counter
import json
from pathlib import Path
import time

import screen

spec = spec_from_file_location('w318_physical', Path(__file__).resolve().parents[1] / 'W318/replay.py')
w318 = module_from_spec(spec)
spec.loader.exec_module(w318)


def physical():
    messages = json.loads(screen.MESSAGES.read_text(encoding='utf-8'))['messages']
    cells = w318.physical_bodies()
    name_by_key = {key: key[0].upper() + key[-1] for key in messages}
    metadata = {name_by_key[key]: value for key, value in messages.items()}
    with screen.CSV.open(encoding='utf-8', newline='') as handle:
        csv_rows = list(csv.DictReader(handle))
    seen = set()
    for row in csv_rows:
        index = int(row['index'])
        name = name_by_key[row['message']]
        if index:
            coords, digits, rank = cells[name][index - 1]
        else:
            top, bottom = metadata[name]['rows'][:2]
            coords = ((0, 0), (0, 1), (1, 0))
            digits = f'{top[0]}{top[1]}{bottom[0]}'
            rank = int(digits, 5)
        seen.add((name, index))
        assert row['digits_base5'] == digits and int(row['value']) == rank
        assert int(row['row_pair']) == min(r for r, _ in coords) // 2
        assert row['type'] == ('up' if coords[0][0] % 2 == 0 else 'down')
        assert metadata[name]['values'][index] == rank
    starts = {}
    for name, body in cells.items():
        lattice = {(glyph['row'], glyph['col']): (glyph['x2'], glyph['orientation'])
                   for glyph in metadata[name]['glyphs']}
        rebound = {coord for coords, _, _ in body for coord in coords}
        rebound.update(((0, 0), (0, 1), (1, 0)))
        assert rebound == set(lattice) and len(lattice) == 3 * (len(body) + 1)
        for (row, col), (x2, value) in lattice.items():
            assert x2 == 2 * col + row % 2 and value == metadata[name]['rows'][row][col]
        pair_starts = {}
        for index, (coords, _, _) in enumerate(body):
            pair_starts.setdefault(min(row for row, _ in coords) // 2, index)
        starts[name] = tuple(pair_starts.values())
    assert len(seen) == len(csv_rows) == sum(len(body) + 1 for body in cells.values())
    return cells, starts


def independent_word_parts():
    # Cut the printed words by frozen syllable lengths, separate from the
    # production constants and the source locator.
    raw = screen.BOOK.read_bytes().decode('utf-8').splitlines()
    lines = tuple(raw[number - 1].strip().rstrip(',.').split() for number in (4100, 4101, 4102))
    assert raw[4098].strip() == 'Takoi sammon taitavasti:'
    cuts = (((3, 2, 3), (2,), (3, 2, 3, 3)),
            ((3, 2, 3), (2,), (3, 2, 3, 3)),
            ((2, 2, 3, 3), (3, 3, 2, 3)))
    result = []
    for words, word_cuts in zip(lines, cuts):
        split_words = []
        for word, widths in zip(words, word_cuts):
            at = 0
            syllables = []
            for width in widths:
                syllables.append(word[at:at + width])
                at += width
            assert at == len(word)
            split_words.append(tuple(syllables))
        assert len(split_words) == len(words)
        result.append(tuple(split_words))
    return tuple(result)


def witnesses(physical_starts):
    menu = []
    for panel in screen.NAMES:
        positions = physical_starts[panel]
        menu += [screen.Geometry('native', tuple(zip((panel,) * 3, window)))
                 for window in zip(positions, positions[1:], positions[2:])]
    atlas_rows = w318.atlas_legs()
    left, middle = atlas_rows[5]
    for index in (6, 7):
        linked, right = atlas_rows[index]
        assert linked == left
        menu.append(screen.Geometry(f'P06/P{index + 1:02d}', (left, middle, right)))
    return tuple(menu)


def signature(values):
    representatives = {}
    return tuple(representatives.setdefault(value, i) for i, value in enumerate(values))


def oracle(bodies, geometry, lines, unit, law):
    arrays = []
    for (name, start), line in zip(geometry.starts, lines):
        raw = bodies[name][start:start + len(line)]
        if len(raw) != len(line):
            return 'short', ()
        if law == 'clock':
            raw = tuple((rank + 83 - ix % 83) % 83 for ix, rank in enumerate(raw, start))
        arrays.append(raw)
    width = len(lines[0]) + len(lines[1])
    source = tuple(chain.from_iterable(lines))
    emitted = tuple(chain.from_iterable(arrays))
    plaintext_partition = signature(source)
    observed_partition = signature(emitted)
    mismatches = [i for i, (a, b) in enumerate(zip(plaintext_partition, observed_partition)) if a != b]
    if mismatches and mismatches[0] < width:
        return 'train', ()
    heldout = tuple((i - width, first) for i, first in enumerate(plaintext_partition)
                    if i >= width and first < width)
    if mismatches:
        return 'money', heldout
    for leg, ((name, start), line) in enumerate(zip(geometry.starts, lines)):
        offset = sum(map(len, lines[:leg]))
        for j in range(len(line)):
            chart_rank = emitted[plaintext_partition[offset + j]]
            raw = (chart_rank + (start + j) * (law == 'clock')) % 83
            assert raw == bodies[name][start + j]
    threshold = 2 if unit == 'syllable' else 5
    return ('pass' if len(heldout) >= threshold else 'low_forecast'), heldout


def word_lines(parts, orders, unit):
    joined = tuple(tuple(chain.from_iterable(words[i] for i in order))
                   for order, words in zip(orders, parts))
    return joined if unit == 'syllable' else tuple(tuple(''.join(line)) for line in joined)


def profile(bodies, menu, parts, orders):
    results = []
    for unit in ('syllable', 'letter'):
        lines = word_lines(parts, orders, unit)
        for law, geometry in product(('raw', 'clock'), menu):
            results.append(oracle(bodies, geometry, lines, unit, law))
    return results


def check_conflict(record):
    kind, lhs, rhs = record['conflict']
    assert (lhs[0], lhs[1]) < (rhs[0], rhs[1])
    if kind == 'forward':
        assert lhs[4] == rhs[4] and lhs[6] != rhs[6]
    else:
        assert kind == 'inverse' and lhs[4] != rhs[4] and lhs[6] == rhs[6]


def main():
    t0 = time.monotonic()
    receipt = json.loads((screen.OUTPUT / 'primary.json').read_text(encoding='utf-8'))
    physical_cells, starts = physical()
    bodies = {name: tuple(cell[-1] for cell in physical_cells[name]) for name in screen.NAMES}
    assert dict((name, list(cells)) for name, cells in starts.items()) == receipt['row_pair_starts']
    menu = witnesses(starts)
    assert json.loads(json.dumps(menu)) == receipt['geometries']
    parts = independent_word_parts()
    assert parts == screen.WORDS
    identity = tuple(tuple(range(len(row))) for row in parts)
    eye = profile(bodies, menu, parts, identity)
    assert len(eye) == receipt['settings'] == len(receipt['eye']['records'])
    for record, (stage, heldout) in zip(receipt['eye']['records'], eye):
        assert stage == record['stage']
        if 'conflict' in record:
            check_conflict(record)
        # All three lines have the same unit width within each arm.
        width = len(word_lines(parts, identity, record['unit'])[0])
        seen = [(tail[1], anchor[0] * width + anchor[1]) for tail, anchor in record.get('forecasts', [])]
        assert list(heldout) == seen
    control_checks = 0
    for fixture, row in zip(screen.plants(bodies, menu), receipt['plants']):
        unit, law, geometry, _, (positive, adverse, supplied, _) = fixture
        lines = word_lines(parts, identity, unit)
        for case, key in ((positive, 'positive'), (adverse, 'adverse')):
            grade, _ = oracle(case, geometry, lines, unit, law)
            assert grade == row[key + '_nominated']
            grades = profile(case, menu, parts, identity)
            assert sum(grade == 'pass' for grade, _ in grades) == row[key + '_menu_passes']
            control_checks += len(grades)
        for (name, start), line in zip(geometry.starts, lines):
            assert [((supplied[token] + ix * (law == 'clock')) % 83) for ix, token in
                    enumerate(line, start)] == list(positive[name][start:start + len(line)])
    # Exhaust the exact permutation space and independently grade all repeated
    # sampled draws by lookup into this complete census.
    census = {}
    for orders in product(*(permutations(order) for order in identity)):
        grades = profile(bodies, menu, parts, orders)
        census[orders] = sum(stage == 'pass' for stage, _ in grades)
    assert all(census[tuple(map(tuple, orders))] == count for orders, count in receipt['word_permutations'])
    eye_count = sum(stage == 'pass' for stage, _ in eye)
    exact_tail = sum(count >= eye_count for count in census.values()), len(census)
    out = {'settings': len(eye), 'physical_triangles': sum(len(body) + 1 for body in physical_cells.values()),
           'physical_pupils': 3 * sum(len(body) + 1 for body in physical_cells.values()),
           'control_checks': control_checks, 'null_unique_menu_checks': len(census) * len(eye),
           'sampled_null_draws_verified': len(receipt['word_permutations']),
           'permutation_pass_histogram': Counter(census.values()), 'exact_tail': exact_tail,
           'wall_seconds': time.monotonic() - t0}
    (screen.OUTPUT / 'primary_replay.json').write_text(json.dumps(out, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(out))


if __name__ == '__main__':
    main()
