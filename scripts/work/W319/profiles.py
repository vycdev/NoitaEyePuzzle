"""Certify plaintext-palette exceptions for unknown reciprocal permutations."""

import json
import random
import time
from collections import Counter, defaultdict
from itertools import groupby, permutations

from trial import (ALPHABET, FIXED, HEAD, N_NULLS, PREFIX, RESULTS, SEED, SIZE, ranks,
                   read_eyes, shuffle_packet, write_json)

PALETTES = (HEAD, HEAD + '"\'(),-.:;!?', HEAD + '"\'(),-.:;!?0123456789',
            HEAD + '"\'(),-.:;!?0123456789abcdefghijklmno')
DECLARATIONS = tuple(s for s in FIXED if not s.reverse)


def missing_ranks(alphabet, palettes):
    return [tuple(i for i, char in enumerate(alphabet) if char not in palette) for palette in palettes]


def locations(bodies, setting):
    for details in bodies:
        for ordinal, group in groupby(range(len(details.row_ids)), key=details.row_ids.__getitem__):
            positions = list(group)
            clock = ordinal if setting.clock == 'ordinal' else positions[0]
            reverse = details.name.startswith('W') if setting.routing == 'side' else ordinal % 2 == 1
            yield [(clock, reverse)] * len(positions)


def from_geometry(bodies, setting):
    for details in bodies:
        row_starts = {}
        for position, glyph in enumerate(details.stencil[1:]):
            ordinal = glyph.row_pair
            start = row_starts.setdefault(ordinal, position)
            shift = ordinal if setting.clock == 'ordinal' else start
            outbound = details.name[0] == 'E' if setting.routing == 'side' else ordinal % 2 == 0
            yield shift, not outbound


def unpack(groups):
    return [cell for group in groups for cell in group]


def cost_forward(cells, missing, n):
    by_group = defaultdict(Counter)
    for shift, reverse, rank in cells:
        by_group[shift % n, reverse][rank] += 1
    boxes = [(shift, reverse, [histogram[(rank + shift) % n] for rank in range(n)])
             for (shift, reverse), histogram in by_group.items()]
    costs = []
    independent = []
    for outside in missing:
        forward = [[0] * n for _ in range(n)]
        backward = [[0] * n for _ in range(n)]
        for shift, reverse, histogram in boxes:
            matrix = backward if reverse else forward
            for rank in outside:
                x = (rank - shift) % n
                matrix[x] = [a + b for a, b in zip(matrix[x], histogram)]
        costs.append([[a + b for a, b in zip(row, col)] for row, col in zip(forward, zip(*backward))])
        width = n - len(outside)
        independent.append(sum(sum(sorted(hist.values(), reverse=True)[width:]) for hist in by_group.values()))
    return costs, independent


def cost_by_plain_rank(cells, missing, n):
    """Place each hypothetical plaintext value against each observed glyph."""
    shifts = Counter((s % n, rev, c) for s, rev, c in cells)
    costs = []
    for outside in missing:
        target = [[0] * n for _ in range(n)]
        for (shift, reverse, rank), count in shifts.items():
            ciphertext_wire = (rank - shift) % n
            if reverse:
                row = target[ciphertext_wire]
                for plain in outside:
                    row[(plain - shift) % n] += count
            else:
                for plain in outside:
                    target[(plain - shift) % n][ciphertext_wire] += count
        costs.append(target)
    return costs


def verify_groups(cells, missing, n):
    result = [0] * len(missing)
    by_group = defaultdict(list)
    for shift, reverse, rank in cells:
        by_group[shift % n, reverse].append(rank)
    for row in by_group.values():
        hist = sorted(row.count(rank) for rank in set(row))
        for i, outside in enumerate(missing):
            # Keep the largest counts, up to the number of eligible ranks.
            result[i] += len(row) - sum(hist[-(n - len(outside)):])
    return result


def reduce(cost):
    row = [min(values) for values in cost]
    column = [min(value - offset for value, offset in zip(values, row)) for values in zip(*cost)]
    return row, column


def dual(cost, reverse):
    if reverse:
        col, row = reduce(tuple(zip(*cost)))
    else:
        row, col = reduce(cost)
    return {'lower_bound': sum(row) + sum(col), 'row': row, 'column': col}


def analyze(cells, independent_cells, missing, n, keep_certificate=False):
    costs, groups = cost_forward(cells, missing, n)
    direct = cost_by_plain_rank(independent_cells, missing, n)
    assert costs == direct
    assert groups == verify_groups(independent_cells, missing, n)
    results = []
    for cost, other_cost, group in zip(costs, direct, groups):
        forward_cert, reverse_cert = dual(cost, False), dual(cost, True)
        for cert in (forward_cert, reverse_cert):
            row, col = cert['row'], cert['column']
            assert sum(row) + sum(col) == cert['lower_bound']
            assert all(offset + value <= entry
                       for offset, entries in zip(row, other_cost) for value, entry in zip(col, entries))
        best = max(group, forward_cert['lower_bound'], reverse_cert['lower_bound'])
        data = {'independent_row_groups': group,
                'row_then_column': forward_cert['lower_bound'], 'column_then_row': reverse_cert['lower_bound'],
                'bound': best}
        if keep_certificate:
            data['certificate'] = {'row_then_column': forward_cert, 'column_then_row': reverse_cert}
        results.append(data)
    return costs, results


def encode_cells(positions, plain, table):
    inverse = [table.index(rank) for rank in range(len(table))]
    n = len(table)
    return [(shift, reverse, ((inverse if reverse else table)[(p - shift) % n] + shift) % n)
            for (shift, reverse), p in zip(positions, plain)]


def tiny_checks():
    rng = random.Random(20261203323)
    alphabet = 'ABCDE'
    missing = missing_ranks(alphabet, ('AB', 'ABC', 'ABCD'))
    all_tables = list(permutations(range(5)))
    positive = tight = strict = 0
    for trial in range(96):
        positions = [(rng.randrange(13), rng.choice((False, True)))
                     for _ in range(6)]
        positions = [pair for pair in positions for _ in range(rng.randint(2, 6))]
        if trial % 2 == 0:
            palette = [0, 1]
            text = [rng.choice(palette) for _ in positions]
            cells = encode_cells(positions, text, rng.choice(all_tables))
        else:
            cells = [(s, reverse, rng.randrange(5)) for s, reverse in positions]
        cost, result = analyze(cells, list(reversed(cells)), missing, len(alphabet))
        for index, row in enumerate(result):
            totals = []
            for table in all_tables:
                count = 0
                for shift, reverse, rank in cells:
                    for p in range(len(alphabet)):
                        if reverse:
                            matches = table[(rank - shift) % 5] == (p - shift) % 5
                        else:
                            matches = table[(p - shift) % 5] == (rank - shift) % 5
                        if matches:
                            count += p in missing[index]
                assert count == sum(cost[index][x][y] for x, y in enumerate(table))
                totals.append(count)
            exact = min(totals)
            assert row['bound'] <= exact
            if trial % 2 == 0:
                assert exact == 0
            positive += row['bound'] > 0
            tight += row['bound'] == exact
            strict += 0 < row['bound'] < exact
    return {'packets': 96, 'palette_cases': 288, 'positive_bounds': positive, 'tight_bounds': tight,
            'positive_nontight_bounds': strict}


def supplied_checks(layouts, missing):
    rng = random.Random(20261203320)
    count = 0
    for primary, independent in layouts:
        assert primary == independent
        for index, outside in enumerate(missing):
            table = rng.sample(range(SIZE), SIZE)
            chosen = rng.choices([i for i in range(SIZE) if i not in outside], k=len(primary))
            cells = encode_cells(primary, chosen, table)
            costs, results = analyze(cells, list(reversed(cells)), missing, SIZE)
            assert results[index]['bound'] == 0
            assert sum(costs[index][x][y] for x, y in enumerate(table)) == 0
            count += 1
    return count


def relabel_packet(bodies, rng):
    rows = []
    for body in bodies:
        counts = Counter(body.glyphs)
        fixed = set(body.glyphs[:PREFIX])
        buckets = defaultdict(list)
        for rank, count in sorted(counts.items()):
            if rank not in fixed:
                buckets[count].append(rank)
        mapping = {rank: rank for rank in fixed}
        for _, bucket in sorted(buckets.items()):
            permuted = list(bucket)
            rng.shuffle(permuted)
            mapping.update(zip(bucket, permuted))
        assert len(mapping) == len(set(mapping.values())) == len(counts)
        out = [mapping[rank] for rank in body.glyphs]
        assert out[:PREFIX] == body.glyphs[:PREFIX] and Counter(out) == counts
        assert all(a != b for a, b in zip(out, out[1:]))
        rows.append(out)
    return rows


def analyze_packet(packet, layouts, inventory, missing, certificate=False):
    ranking = ranks(inventory)
    packet = [ranking[value] for row in packet for value in row]
    reports = []
    for declaration, (primary, independent) in zip(DECLARATIONS, layouts):
        assert len(packet) == len(primary) == len(independent)
        input_cells = [(s, reverse, rank) for (s, reverse), rank in zip(primary, packet)]
        independent_cells = [(s, reverse, rank) for (s, reverse), rank in zip(independent, packet)]
        _, result = analyze(input_cells, independent_cells, missing, SIZE, certificate)
        reports.append({'declaration': declaration.label, 'palettes': result})
    return reports


def main():
    import signal

    signal.alarm(600)
    began = time.perf_counter()
    missing = missing_ranks(ALPHABET, PALETTES)
    assert [SIZE - len(ranks) for ranks in missing] == [30, 41, 51, 66]
    tiny = tiny_checks()
    bodies = read_eyes()
    layouts = [(unpack(locations(bodies, setting)), list(from_geometry(bodies, setting)))
               for setting in DECLARATIONS]
    supplied = supplied_checks(layouts, missing)
    trial = json.loads((RESULTS / 'trial.json').read_text(encoding='utf-8'))
    inventory = trial['inventory']
    original = [body.glyphs for body in bodies]
    eye = analyze_packet(original, layouts, inventory, missing, certificate=True)
    state_hist = random.Random(SEED)
    state_relabel = random.Random(20261203321)
    nulls = []
    for draw in range(N_NULLS):
        shuffled, metadata = shuffle_packet(bodies, state_hist)
        assert all(trial['nulls'][draw][key] == value for key, value in metadata.items())
        relabeled = relabel_packet(bodies, state_relabel)
        histogram_checks = analyze_packet(shuffled, layouts, inventory, missing)
        relabel_checks = analyze_packet(relabeled, layouts, inventory, missing)
        changed = sum(a != b for ref, row in zip(original, relabeled) for a, b in zip(ref, row))
        nulls.append({'draw': draw + 1, 'relabel_changed': changed,
                      'histogram': [[p['bound'] for p in r['palettes']] for r in histogram_checks],
                      'relabel': [[p['bound'] for p in r['palettes']] for r in relabel_checks]})
    write_json(RESULTS / 'profiles.json', {'command': 'python3 -B scripts/work/W319/profiles.py',
                                           'palettes': PALETTES, 'supplied_packets': supplied,
                                           'tiny': tiny, 'eyes': eye, 'nulls': nulls,
                                           'elapsed_seconds': time.perf_counter() - began})
    for setting in eye:
        print(setting['declaration'], [(p['independent_row_groups'], p['row_then_column'],
                                       p['column_then_row'], p['bound']) for p in setting['palettes']])
    print(tiny)


if __name__ == '__main__':
    main()
