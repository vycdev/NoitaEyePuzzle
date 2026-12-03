#!/usr/bin/env python3
"""Independent endpoint, rotation, literal pairing and eye-cell replays for W119."""

import csv
import itertools
from collections import Counter

from boundary import BODY_ORDER, HALO, EXTENT, MESSAGES, RESULTS, ROOT, digest, load, read_atlas_columns, save


def physical_cells():
    messages = load(MESSAGES)['messages']
    physical = {}
    with (ROOT / 'data/derived/trigrams.csv').open(newline='') as stream:
        csv_rows = list(csv.DictReader(stream))
    csv_index = {(row['message'], int(row['index'])): row for row in csv_rows}
    assert len(csv_index) == len(csv_rows)
    for name in BODY_ORDER:
        key = ('east' if name[0] == 'E' else 'west') + name[1:]
        message = messages[key]
        rows = message['rows']
        rebuilt = []
        used = set()
        for row, (upper, lower) in enumerate(zip(rows[::2], rows[1::2])):
            # Independently consume three-column tiles of two physical rows.
            for k, (t, b) in enumerate(itertools.zip_longest(
                    (upper[i:i + 3] for i in range(0, len(upper), 3)),
                    (lower[i:i + 3] for i in range(0, len(lower), 3)), fillvalue=[])):
                assert (len(t), len(b)) in {(2, 1), (3, 3)}
                x, y = 3 * k, 2 * row
                pieces = [('up', [(y, x), (y, x + 1), (y + 1, x)], [t[0], t[1], b[0]])]
                if len(t) == 3:
                    pieces += [('down', [(y + 1, x + 2), (y + 1, x + 1), (y, x + 2)], [b[2], b[1], t[2]])]
                for direction, coords, digits in pieces:
                    numeric = 0
                    for digit in digits:
                        numeric = 5 * numeric + digit
                    i = len(rebuilt)
                    tr = message['trigrams'][i]
                    c = csv_index.pop((key, i))
                    assert tr['index'] == i and tr['row_pair'] == int(c['row_pair']) == row
                    assert tr['type'] == c['type'] == direction
                    assert tr['digits'] == digits and ''.join(map(str, digits)) == c['digits_base5']
                    assert tr['value'] == message['values'][i] == int(c['value']) == numeric
                    assert tr['coordinates'] == [list(pair) for pair in coords]
                    assert used.isdisjoint(coords)
                    used.update(coords)
                    rebuilt.append({'value': numeric, 'triangle': direction, 'glyph_coordinates': coords})
        assert len(used) == sum(map(len, rows)) and len(rebuilt) == len(message['values'])
        physical[name] = rebuilt[1:]
    assert not csv_index
    return physical


def kernel(arrows):
    seen_a, seen_b = {}, {}
    for pos, (a, b) in enumerate(arrows):
        if seen_a.setdefault(a, pos) != seen_b.setdefault(b, pos):
            return False
    return True


def independently_movable(packet, entries):
    marks = {name: set(range(24)) for name in BODY_ORDER}
    for _, first, second in entries:
        for name, lo, hi in (first, second):
            marks[name].update(range(lo, hi))
        for offset in (-1, 0):
            ends = [(name, lo - 1 if offset < 0 else hi) for name, lo, hi in (first, second)]
            if all(0 <= cell < len(packet[name]) for name, cell in ends):
                for name, cell in ends:
                    marks[name].add(cell)
    movable = {name: set() for name in BODY_ORDER}
    for name, seq in packet.items():
        for is_free, adjacent in itertools.groupby(range(len(seq)), key=lambda i: i not in marks[name]):
            if not is_free:
                continue
            indices = list(adjacent)
            lo, hi = indices[0], indices[-1] + 1
            for start in range(lo, hi):
                wrapped = seq[start:hi] + seq[lo:start]
                bounded = seq[max(0, lo - 1):lo] + wrapped + seq[hi:hi + 1]
                if all(a != b for a, b in zip(bounded, bounded[1:])):
                    movable[name].update(i for i, value in zip(indices, wrapped) if value != seq[i])
    return movable


def outward(endpoint, side, size):
    name, lo, hi = endpoint
    if side == 'left':
        return [(name, j) for j in reversed(range(lo - size, lo))]
    return [(name, j) for j in range(hi, hi + size)]


def in_bounds(packet, physical):
    return all(0 <= pos < len(packet[name]) for name, pos in physical)


def value_pair(packet, a, b):
    return packet[a[0]][a[1]], packet[b[0]][b[1]]


def selected_sites(packet, entries, moves):
    selected = []
    dispositions = {}
    for id_, first, second in entries:
        for side in ('left', 'right'):
            a = outward(first, side, HALO)
            b = outward(second, side, HALO)
            key = id_, side
            if not in_bounds(packet, a + b):
                dispositions[key] = 'short_inner'
            elif not any(pos in moves[name] for name, pos in a + b):
                dispositions[key] = 'invariant_inner'
            else:
                core = list(zip(packet[first[0]][first[1]:first[2]], packet[second[0]][second[1]:second[2]]))
                old = [value_pair(packet, i, j) for i, j in zip(a, b)]
                assert kernel(core)
                if kernel(core + old[:1]):
                    dispositions[key] = 'no_first_cell_defect'
                elif kernel(core + old[1:]):
                    dispositions[key] = 'selected'
                    selected.append((id_, first, second, side, core))
                else:
                    dispositions[key] = 'multiple_defects'
    return dispositions, selected


def literal_indices(kind, at, size):
    i = j = 0
    paired = []
    gap_consumed = kind == 'none'
    while i < size and j < size:
        if not gap_consumed:
            if kind == 'deletion' and i == at:
                i += 1
                gap_consumed = True
                continue
            if kind == 'insertion' and j == at:
                j += 1
                gap_consumed = True
                continue
            if kind == 'substitution' and i == at:
                i += 1
                j += 1
                gap_consumed = True
                continue
        paired.append((i, j))
        i += 1
        j += 1
    return paired


def test_literal(packet, a, b, core, kind, at, positive):
    pairs = literal_indices(kind, at, len(a))
    edges = [value_pair(packet, a[i], b[j]) for i, j in pairs]
    if not kernel(core + [edge for (i, j), edge in zip(pairs, edges) if max(i, j) < HALO]):
        return 'inner_conflict', [], None, None
    if not kernel(core + edges):
        return 'outer_conflict', [], None, None
    preknown = set(core)
    outer = [(i, j, edge) for (i, j), edge in zip(pairs, edges) if min(i, j) >= HALO and edge in preknown]
    novel = [(i, j, edge) for i, j, edge in outer if positive.isdisjoint({a[i], b[j]})]
    return ('supported' if len(novel) >= 2 else 'too_few_predictions', novel, pairs, len(outer))


def verify_packet(packet, entries, scored, moves=None):
    if moves is None:
        moves = independently_movable(packet, entries)
    dispositions, selected = selected_sites(packet, entries, moves)
    assert dispositions == scored['status']
    assert [(id_, side) for id_, _, _, side, _ in selected] == [
        (row['id'], row['side']) for row in scored['selected']]
    positive = set()
    for _, first, second, side, _ in selected:
        positive.update(outward(first, side, HALO) + outward(second, side, HALO))
    count = 0
    pairs_passing = set()
    for (_, first, second, side, core), row in zip(selected, scored['selected']):
        a, b = outward(first, side, EXTENT), outward(second, side, EXTENT)
        if not in_bounds(packet, a + b):
            assert row['status'] == 'short_outer' and not row['candidates']
            continue
        outcomes = set()
        assert len(row['candidates']) == 25
        for candidate in row['candidates']:
            kind, at = candidate['type'], candidate['at']
            status, predictions, pairs, raw_count = test_literal(packet, a, b, core, kind, at, positive)
            assert candidate['status'] == status
            count += 1
            if pairs is None:
                continue
            assert tuple(pairs) == candidate['paired_indices']
            assert raw_count == candidate['raw_prediction_occurrences']
            assert candidate['seam'] == [(i, j) for i, j in pairs if min(i, j) < HALO <= max(i, j)]
            orphaned_sides = [side for side in range(2) if pairs[-1][side] < len(a) - 1]
            assert orphaned_sides == ([] if candidate['terminal_orphan'] is None else [candidate['terminal_orphan']])
            assert [(tuple(p['cells']), tuple(p['arrow'])) for p in candidate['predictions']] == [
                ((a[i][1], b[j][1]), edge) for i, j, edge in predictions]
            assert len({edge for _, _, edge in predictions}) == candidate['distinct_arrows']
            if status == 'supported':
                outcomes.add(kind)
        assert sorted(outcomes) == row['supported_types']
        expected = 'unique_type' if len(outcomes) == 1 else 'ambiguous_type' if outcomes else 'no_supported_type'
        assert row['status'] == expected
        if len(outcomes) == 1:
            pairs_passing.add((first[0], second[0]))
    assert scored['statistic'] == len(pairs_passing)
    return count


def independent_catalogue(brute, packet, cuts, rows):
    framed = [packet[name] for name in BODY_ORDER]
    replay = brute(framed, list(range(len(framed))))
    direct_cuts = []
    for i, seq in enumerate(framed):
        overlaps = [sum(1 for _ in itertools.takewhile(lambda xy: xy[0] == xy[1], zip(seq, old)))
                    for old in framed[:i]]
        direct_cuts.append(max(overlaps, default=0))
    assert replay == rows and tuple(direct_cuts) == cuts


def check_histograms(packet, reference):
    for name, seq in packet.items():
        assert Counter(seq) == reference[name]
        assert all(a != b for a, b in zip(seq, seq[1:])), name


def original_physical_receipt():
    physical = physical_cells()
    historical = load(ROOT / 'results/work/W074/catalogue.json')
    endpoints = {id_: (a, b) for id_, a, b in read_atlas_columns()}
    records = []
    for witness in historical['repairs']:
        id_ = witness['id']
        first, second = endpoints[id_]
        names = first[0], second[0]

        def replay_pair(indices, values):
            cells = [physical[name][pos] for name, pos in zip(names, indices)]
            assert [cell['value'] for cell in cells] == values
            return {'body_positions': indices, 'literal_cells': cells, 'arrow': values}

        core = [(physical[first[0]][i]['value'], physical[second[0]][j]['value'])
                for i, j in zip(range(first[1], first[2]), range(second[1], second[2]))]
        assert len(core) == 33 and kernel(core)
        retained = []
        for cell in witness['retained_arrows_by_cell']:
            row = replay_pair(cell['cells'], cell['arrow'])
            row['original_core_arrow'] = tuple(cell['arrow']) in core
            assert row['original_core_arrow'] == cell['core_arrow']
            retained.append(row)
        bad = replay_pair(witness['drop_cells'], witness['drop_arrow'])
        assert kernel(core + [tuple(row['arrow']) for row in retained])
        assert not kernel(core + [tuple(bad['arrow'])])
        conflicts = []
        for item in witness['core_conflicts']:
            check = replay_pair(item['cells'], item['arrow'])
            (a, b), (x, y) = check['arrow'], bad['arrow']
            assert (a == x) != (b == y)
            conflicts.append(check)
        records.append({'id': id_, 'side': witness['side'], 'body_names': names, 'core_length': len(core),
                        'rejected_pair': bad, 'retained_pairs': retained, 'core_conflicts': conflicts})
    return {'scope': 'original eight-cell W074 halo only', 'original_receipt_sha256': digest(historical),
            'entries': records}


if __name__ == '__main__':
    print(save(RESULTS / 'historical_physical_replay.json', original_physical_receipt()))
