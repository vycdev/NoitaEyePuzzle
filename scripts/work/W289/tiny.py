"""Finite small-field chart oracles and a deliberately unseen transposition."""

from itertools import permutations
from time import process_time

from protocol import DOSES, RESULTS, charts, relabel, stencil, write_json
from audit import exact_prefix_dependencies, first_repeat
from solver import Stencil, solve_dose

P = 5
AXIS = tuple(range(P))
PERMUTATIONS = tuple(permutations(AXIS))
ALL_LABELS = (1 << P) - 1


def normalized_tables():
    def extend(rows):
        if len(rows) == P:
            yield tuple(rows)
            return
        excluded = tuple(set(line) for line in zip(*rows))
        for row in PERMUTATIONS:
            if row[0] == len(rows) and all(z not in blocked for z, blocked in zip(row, excluded)):
                yield from extend([*rows, row])

    return tuple(extend([AXIS]))


def census_index(plants, masks):
    indices = {dose: {} for dose in DOSES}
    size = 0
    for table in plants:
        for rename in PERMUTATIONS:
            renamed = tuple(bytes(rename[z] for z in row) for row in table)
            for order in permutations(range(1, P)):
                flat = b''.join(renamed[x] for x in (0, *order))
                for dose, mask in masks.items():
                    word = bytes(flat[k] for k in mask)
                    indices[dose].setdefault(word, []).append(flat)
                size += 1
    assert size == 161_280
    return size, indices


def constrained_rows(cells, word):
    required = [[] for _ in AXIS]
    for (x, y), value in zip(cells, word):
        required[x].append((y, value))
    choices = tuple(tuple(bytes(row) for row in PERMUTATIONS if all(row[y] == z for y, z in observed))
                    for observed in required)
    scheduled = sorted(AXIS, key=lambda x: (len(choices[x]), x))
    grid = [b''] * P

    def search(depth, masks):
        if depth == P:
            assert all(mask == ALL_LABELS for mask in masks)
            yield b''.join(grid)
            return
        x = scheduled[depth]
        for row in choices[x]:
            bits = tuple(1 << value for value in row)
            if all(not b & used for b, used in zip(bits, masks)):
                grid[x] = row
                yield from search(depth + 1, tuple(b | used for b, used in zip(bits, masks)))

    return set(search(0, (0,) * P))


def tiny_census():
    plants = normalized_tables()
    assert len(plants) == 56
    cells = {dose: stencil(P, range(1, dose + 1), range(1, 5)) for dose in DOSES}
    masks = {dose: tuple(P * x + y for x, y in points) for dose, points in cells.items()}
    size, indices = census_index(plants, masks)
    stats = {}
    for dose in DOSES:
        rank, _ = exact_prefix_dependencies(cells[dose], P)
        assert rank == 4 * dose
        cache = {}
        menu = charts(P)
        accepted = unique_tables = chart_ambiguous_unique_table = 0
        for plant in plants:
            normalized = tuple(plant[x][y] for x, y in cells[dose])
            truth = b''.join(bytes(row) for row in plant)
            for fault in menu:
                disclosed = relabel(normalized, fault)
                survivors = set()
                surviving_charts = 0
                for correction in menu:
                    word = bytes(relabel(disclosed, correction))
                    if word not in cache:
                        candidates = constrained_rows(cells[dose], word)
                        assert candidates == set(indices[dose].get(word, ()))
                        cache[word] = candidates
                    candidates = cache[word]
                    survivors.update(candidates)
                    surviving_charts += bool(candidates)
                assert truth in survivors
                accepted += surviving_charts
                unique_tables += len(survivors) == 1
                chart_ambiguous_unique_table += len(survivors) == 1 and surviving_charts > 1
        stats[dose] = {'rank': rank, 'true_fault_packets': len(plants) * len(menu),
                       'chart_trials': len(plants) * len(menu)**2, 'distinct_projected_words': len(cache),
                       'accepted_charts': accepted, 'unique_tables': unique_tables,
                       'chart_ambiguous_unique_table': chart_ambiguous_unique_table}
    return {'size': size, 'normalized_plants': len(plants), 'doses': stats}


def unseen_swap():
    p = 11
    table = [[(x + y) % p for y in range(p)] for x in range(p)]
    cells = tuple((x, y) for x in range(p) for y in range(p) if table[x][y] <= 8)
    unseen = ((9, 0), (10, 0))
    word = [table[x][y] for x, y in cells]
    outcome = solve_dose(Stencil(cells, p), relabel(word, (9, 10)), unseen)
    rank, dependencies = exact_prefix_dependencies(cells, p)
    assert outcome['rank'] == rank == 16 and len(outcome['survivors']) == 1
    picked = outcome['survivors'][0]
    assert [list(line) for line in picked['table']] == table and first_repeat(table) is None
    checked = {}
    menu = charts(p)
    for i, swap in enumerate(menu):
        decoded = relabel(word, swap)
        if any(sum(a * decoded[k] for k, a in support) % p != decoded[j] for j, support in dependencies):
            continue
        # A legal degree-three table distinct from x+y can agree in at most 3p cells.
        # Each swap leaves at least len(cells)-2p unchanged, so compare directly to x+y.
        assert sum(a == b for a, b in zip(decoded, word)) >= len(cells) - 2 * p > 3 * p
        if decoded == tuple(word):
            checked[i] = relabel((9, 10), swap)
    assert dict(picked['chart_forecasts']) == checked
    return {'field': p, 'fitted': len(cells), 'rank': rank, 'chart_trials': len(menu),
            'normalized_tables': 1, 'charts': [menu[i] for i in checked], 'forecasts': list(checked.values())}


def main():
    start = process_time()
    receipt = {'f5': tiny_census(), 'unseen': unseen_swap(),
               'cpu_seconds': round(process_time() - start, 6)}
    digest = write_json(RESULTS / 'tiny.json', receipt)
    print(f'tiny {digest}  {receipt["f5"]["size"]} exhaustive order-five tables')


if __name__ == '__main__':
    main()
