"""Compare the two repair paths against complete order-five Latin censuses."""

from collections import defaultdict
from itertools import permutations
from time import process_time

from common import DIRECTIONS, RESULTS, charts, label_domains, repair_cells, shifted, stencil, write_json
from protocol import relabel
from tiny import constrained_rows, normalized_tables

P = 5
AXIS = tuple(range(P))
MENU = charts(P)
FIT = stencil(P, (1,), range(1, P))
HELD = stencil(P, (2,), range(1, P))


def complete_tables(reduced):
    row_orders = tuple((0, *tail) for tail in permutations(AXIS[1:]))
    for table in reduced:
        for rename in permutations(AXIS):
            rows = tuple(bytes(rename[z] for z in row) for row in table)
            for order in row_orders:
                yield b''.join(rows[i] for i in order)


def packet_suite(reduced):
    for i, (n, swap) in enumerate(zip((0, 17, 31, 55), ((), (0, 1), (2, 4), (1, 3)))):
        grid = reduced[n]
        flat = b''.join(map(bytes, grid))
        labels = relabel([grid[x][y] for x, y in FIT], swap)
        bad = FIT[:i] + (shifted(FIT[i], DIRECTIONS[i], P),) + FIT[i+1:]
        yield f'clean-{i}', FIT, labels, flat, 0, swap
        yield f'faulted-{i}', bad, labels, flat, 1 + 4*i + (i ^ 1), swap
        yield f'contradictions-{i}', (FIT[0], FIT[0], FIT[2], FIT[2]), tuple((i+j) % P for j in range(4)), None, None, None


def words_at(tables, cells, requested):
    mask = tuple(P*x+y for x, y in cells)
    found = defaultdict(list)
    for table in tables:
        word = bytes(table[i] for i in mask)
        if word in requested:
            found[word].append(table)
    return found


def independent_repairs(cells, labels):
    menu = [grid for grid in permutations(AXIS)
            if sum(z != i for i, z in enumerate(grid)) in (0, 2)]
    for renaming in menu:
        swap = tuple(i for i, z in enumerate(renaming) if z != i)
        word = tuple(renaming[z] for z in labels)
        yield (tuple(cells), word), (0, swap)
        for i, (x, y) in enumerate(cells):
            neighbors = (((x+1) % P, y), ((x-1) % P, y), (x, (y+1) % P), (x, (y-1) % P))
            for j, neighbor in enumerate(neighbors):
                exact = list(cells)
                exact[i] = neighbor
                # Several charts or repairs may have the same decoded evidence.
                yield (tuple(exact), word), (1 + 4*i + j, swap)


def main():
    start = process_time()
    reduced = normalized_tables()
    assert len(reduced) == 56
    full = sorted(set(complete_tables(reduced)))
    assert len(full) == 161_280
    assert all(sum(a*b for a, b in zip(row, (1, -4, 6, -4, 1))) % P == 0 for row in permutations(AXIS))
    suite = list(packet_suite(reduced))
    masks = defaultdict(set)
    trials = {}
    for key, cells, labels, _, _, _ in suite:
        trials[key] = [(repair_cells(cells, repair, P), bytes(relabel(labels, swap)), repair, swap)
                       for repair in range(17) for swap in MENU]
        for exact, decoded, _, _ in trials[key]:
            masks[exact].add(decoded)
    index = {cells: words_at(full, cells, words) for cells, words in masks.items()}
    secondary = {}
    summary = {}
    for key, cells, labels, truth, true_repair, true_swap in suite:
        primary = {(flat, repair, swap) for exact, word, repair, swap in trials[key]
                   for flat in index[exact].get(word, ())}
        alternate = set()
        for (exact, word), (repair, swap) in independent_repairs(cells, labels):
            descriptor = (exact, word)
            if descriptor not in secondary:
                secondary[descriptor] = constrained_rows(exact, word)
            alternate.update((flat, repair, swap) for flat in secondary[descriptor])
        assert primary == alternate
        if truth is not None:
            assert (truth, true_repair, true_swap) in primary
        else:
            assert not primary
        forecast = label_domains((relabel(tuple(table[P*x+y] for x, y in HELD), swap)
                                  for table, _, swap in primary), len(HELD))
        summary[key] = {'worlds': len(primary), 'tables': len({table for table, _, _ in primary}),
                        'repairs': sorted({repair for _, repair, _ in primary}), 'raw_forecasts': forecast}
    result = {'tables': len(full), 'reduced': len(reduced), 'trial_count': len(suite)*17*len(MENU),
              'exact_row_searches': len(secondary), 'evidence_masks': len(masks),
              'packets': summary, 'cpu_seconds': round(process_time() - start, 6)}
    digest = write_json(RESULTS / 'tiny.json', result)
    print(f'tiny {digest}, {len(full)} complete tables, {result["trial_count"]} paired hypotheses')


if __name__ == '__main__':
    main()
