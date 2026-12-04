"""Independently replay swap certificates from physical trigrams and atlas rows."""

import csv
import hashlib
import json
import random
import re
import signal
import time
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
ATLAS = ROOT / 'notes/EYE_PASSAGE_CONTEXT_ATLAS_20261029.md'
DERIVED = ROOT / 'data/derived'
RECEIPTS = ROOT / 'results/work/W222'
NAMES = ('E1', 'W1', 'E2', 'W2', 'E3', 'W3', 'E4', 'W4', 'E5')
SIZE = 83
SEED = 20261203231
LIMIT = 420


def read_physical_corpus():
    actual = json.loads((DERIVED / 'messages.json').read_text(encoding='utf-8'))['messages']
    by_name = defaultdict(list)
    with (DERIVED / 'trigrams.csv').open(encoding='utf-8', newline='') as fp:
        for line in csv.DictReader(fp):
            by_name[line['message']].append(line)
    bodies, mates = {}, {}
    for i, short in enumerate(NAMES):
        name = ('east' if short[0] == 'E' else 'west') + short[1:]
        panel = actual[name]
        used, glyphs = set(), []
        assert len(panel['trigrams']) == len(by_name[name])
        per_row = defaultdict(list)
        for position, (triangle, line) in enumerate(zip(panel['trigrams'], by_name[name])):
            assert position == triangle['index'] == int(line['index'])
            row = 2 * int(line['row_pair'])
            col = min(c for _, c in triangle['coordinates']) - int(line['type'] == 'down')
            assert col % 3 == 0
            coords = (((row, col), (row, col + 1), (row + 1, col)) if line['type'] == 'up'
                      else ((row + 1, col + 2), (row + 1, col + 1), (row, col + 2)))
            assert tuple(tuple(x) for x in triangle['coordinates']) == coords and used.isdisjoint(coords)
            used.update(coords)
            digits = ''.join(str(panel['rows'][r][c]) for r, c in coords)
            glyph = int(digits, 5)
            assert digits == line['digits_base5'] and glyph == int(line['value']) == triangle['value']
            if position:
                per_row[row].append((i, position - 1))
                glyphs.append(glyph)
        assert used == {(r, c) for r, row in enumerate(panel['rows']) for c in range(len(row))}
        bodies[i] = glyphs
        for part in per_row.values():
            iterator = iter(part)
            for first, second in zip(iterator, iterator):
                mates[first] = second
                mates[second] = first
    return bodies, mates


def read_windows():
    reader = re.compile(r'([EW][1-5]) \[(\d+),(\d+)\)')
    windows = {}
    for line in ATLAS.read_text(encoding='utf-8').splitlines():
        if not re.match(r'^\| P\d\d \| ', line):
            continue
        name, specification = line.split('|')[1:3]
        spans = [[NAMES.index(body), int(first), int(last)] for body, first, last in reader.findall(specification)]
        if not spans:
            continue
        (a, first, last), (b, other, end) = spans
        assert last - first == end - other
        windows[name.strip()] = [((a, t), (b, u)) for t, u in zip(range(first, last), range(other, end))]
    assert len(windows) == 18
    rows = tuple(windows.values())
    scopes = {name: tuple(dict.fromkeys(edge for row in group for edge in row))
              for name, group in zip(('P01–P05', 'P06–P18', 'pooled'), (rows[:5], rows[5:], rows))}
    return windows, scopes


def indicator_table(k):
    full = (1 << (1 << k)) - 1
    columns = []
    for i in range(k):
        half = 1 << i
        repeated = full // ((1 << (2 * half)) - 1)
        columns.append((((1 << half) - 1) << half) * repeated)
    return full, columns


def indicator(mask, value, full, columns):
    result = full
    assert value & mask == value
    for i, column in enumerate(columns):
        if (mask >> i) & 1:
            result &= column if (value >> i) & 1 else full ^ column
    return result


def verify_indicators():
    rng = random.Random(SEED)
    for _ in range(96):
        n = rng.randrange(10)
        full, columns = indicator_table(n)
        raw = []
        union = 0
        for _ in range(rng.randrange(1, 16)):
            mask = rng.randrange(1 << n)
            value = rng.randrange(1 << n) & mask
            raw.append((mask, value))
            union |= indicator(mask, value, full, columns)
        assert union == sum(1 << i for i in range(1 << n) if any(i & a == b for a, b in raw))


def replay_block(block, selected, edges, bodies, mates):
    coefficients, origins, rhs = defaultdict(int), defaultdict(int), 0
    detail = block['certificate']
    support = frozenset(i for i, _ in detail['terms'])
    assert len(support) == len(detail['terms']) and support
    for i, weight in detail['terms']:
        assert 0 < weight < SIZE and 0 <= i < len(edges)
        left, right = edges[i]
        coefficients[left] -= weight
        coefficients[right] += weight
        origins[left[0]] += weight
        origins[right[0]] -= weight
        rhs += weight * (right[1] - left[1])
    assert not any(x % SIZE for x in origins.values())
    independently_required = 0
    swapped = {}
    named = set()
    for i, (left, right) in enumerate(selected):
        assert mates[left] == right and not named.intersection((left, right))
        named.update((left, right))
        if (coefficients[left] - coefficients[right]) % SIZE:
            independently_required |= 1 << i
        if (block['value'] >> i) & 1:
            swapped[left], swapped[right] = right, left
    assert independently_required == block['mask']
    for a, b in mates.items():
        if a not in named:
            assert b not in named and not (coefficients[a] - coefficients[b]) % SIZE
    chart = defaultdict(int)
    for point, weight in coefficients.items():
        body, offset = swapped.get(point, point)
        chart[bodies[body][offset]] += weight
    remaining = {g: weight % SIZE for g, weight in chart.items() if weight % SIZE}
    if detail['kind'] == 'inconsistent':
        assert not remaining and rhs % SIZE == detail['residue'] != 0
    else:
        assert detail['kind'] == 'tie'
        a, b = detail['same_rank']
        assert not rhs % SIZE and a != b and remaining == {a: SIZE - 1, b: 1}
    return support


def count_union(blocks, removed=frozenset()):
    union = 0
    for support, indicator_bits in blocks:
        if support.isdisjoint(removed):
            union |= indicator_bits
    return bin(union).count('1')


def sensitivity(windows, edges, blocks, mates, goal):
    by_edge = {edge: i for i, edge in enumerate(edges)}
    by_window = {name: {by_edge[edge] for edge in window} for name, window in windows.items()}
    entire = set(range(len(edges)))
    individual = [count_union(blocks, {i}) for i in sorted(entire)]
    touched = defaultdict(set)
    for i, edge in enumerate(edges):
        for cell in edge:
            touched[min(cell, mates.get(cell, cell))].add(i)
    by_site = [{'body': NAMES[b], 'start': t, 'edges_removed': len(removed),
                'certified': count_union(blocks, removed)} for (b, t), removed in sorted(touched.items())]
    by_omission = {}
    for gone in by_window:
        surviving = set().union(*(row for name, row in by_window.items() if name != gone))
        absent = entire - surviving
        by_omission[gone] = {'exclusive_edges_removed': len(absent), 'certified': count_union(blocks, absent)}
    keep = set(by_window)
    for label in by_window:
        candidate = keep - {label}
        surviving = set().union(*(row for name, row in by_window.items() if name in candidate))
        if count_union(blocks, entire - surviving) == goal:
            keep.remove(label)
    surviving = set().union(*(row for name, row in by_window.items() if name in keep))
    assert count_union(blocks, entire - surviving) == goal
    return {'single_edge': individual, 'single_window': by_omission, 'single_physical_block': by_site,
            'greedy_kept': sorted(keep), 'greedy_comparisons': len(surviving)}


class WallLimitReached(Exception):
    pass


def stop_at_cap(signum, frame):
    raise WallLimitReached()


def main():
    start = time.monotonic()
    signal.signal(signal.SIGALRM, stop_at_cap)
    signal.alarm(LIMIT)
    checked, perturbations = {}, {}
    try:
        verify_indicators()
        body, mates = read_physical_corpus()
        windows, scopes = read_windows()
        certificate_meta = json.loads((RECEIPTS / 'projected_swaps_anchored.json').read_text(encoding='utf-8'))
        proof_file = ROOT / certificate_meta['proofs']['path']
        contents = proof_file.read_bytes()
        assert len(contents) == certificate_meta['proofs']['bytes']
        assert hashlib.sha256(contents).hexdigest() == certificate_meta['proofs']['sha256']
        supplied = json.loads(contents)
        for scope, summary in certificate_meta['eye'].items():
            edges = scopes[scope]
            selected = tuple((tuple(a), tuple(b)) for a, b in summary['pairs'])
            full, columns = indicator_table(len(selected))
            blocks, kinds = [], Counter()
            for block in supplied[scope]:
                support = replay_block(block, selected, edges, body, mates)
                blocks.append((support, indicator(block['mask'], block['value'], full, columns)))
                kinds[block['certificate']['kind']] += 1
            count = count_union(blocks)
            assert count == summary['rejected'] and summary['union_replayed']
            checked[scope] = {'replayed': count, 'blocks': len(blocks), 'kinds': kinds,
                              'min_support': min((len(s) for s, _ in blocks), default=0),
                              'max_support': max((len(s) for s, _ in blocks), default=0)}
            if scope == 'pooled':
                assert count == 1 << len(selected)
                perturbations = sensitivity(windows, edges, blocks, mates, count)
    except WallLimitReached:
        capped = True
    else:
        capped = False
    finally:
        signal.alarm(0)
    receipt = {'command': 'python3 -B scripts/work/W222/audit_cover.py', 'seed': SEED,
               'verified': checked, 'sensitivity': perturbations, 'capped': capped,
               'wall_seconds': round(time.monotonic() - start, 6)}
    (RECEIPTS / 'cover_audit.json').write_text(json.dumps(receipt, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
    print(checked, 'cap', capped)


if __name__ == '__main__':
    main()
