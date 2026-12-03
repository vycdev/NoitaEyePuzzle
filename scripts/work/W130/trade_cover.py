"""Search for a small Latin trade by completing a restricted exact cover."""

from collections import Counter
import json
from random import Random
from time import perf_counter

from algebra import latin_collisions
from latin_trade import MAX_TRADE, affine, test_mask
from screen import OUT, P, SEED as MAIN_SEED, draw_group


SEED = 20261263130
NODE_LIMIT = 15_000
TOTAL_SECONDS = 240


def signed(values):
    values = tuple(values)
    return tuple(sorted({0} | {sign * value % P for sign in (-1, 1) for value in values}))


def axis_menu():
    for axis in (signed(2**i for i in range(7)), signed(3**i for i in range(6)),
                 signed(5**i for i in range(5)), signed((1, 2, 3, 4, 8, 16, 19, 32, 41)),
                 signed((1, 2, 5, 7, 10, 20, 21, 40)), (0, 1, 2, 3, 4, 8, 16, 19, 32, 64, 67, 81, 82)):
        yield axis, axis
    rng = Random(SEED)
    base = {0, 1, 2, 4, 8, 16, 32, 64}
    eligible = [i for i in range(P) if i not in base]
    for _ in range(12):
        axis = tuple(sorted(base | set(rng.sample(eligible, 12))))
        yield axis, axis
    for _ in range(12):
        yield tuple(sorted(base | set(rng.sample(eligible, 12)))), tuple(sorted(base | set(rng.sample(eligible, 12))))


def exact_cover(rows, columns, deadline):
    options = {}
    by_requirement = {}
    required = {}
    row_outputs = {x: {affine(x, y) for y in columns} for x in rows}
    col_outputs = {y: {affine(x, y) for x in rows} for y in columns}
    for x in rows:
        for y in columns:
            required[0, x, y] = (x, y, affine(x, y))
            for z in sorted(row_outputs[x] & col_outputs[y]):
                triple = (x, y, z)
                options[triple] = ((0, x, y), (1, x, z), (2, y, z))
                for constraint in options[triple]:
                    by_requirement.setdefault(constraint, set()).add(triple)
    selected = []
    nodes = 0
    timed_out = False
    node_cap = False

    def cover(triple):
        removed = []
        for constraint in options[triple]:
            group = by_requirement.pop(constraint)
            for other in group:
                for second in options[other]:
                    if second != constraint:
                        by_requirement[second].remove(other)
            removed.append(group)
        return removed

    def uncover(triple, removed):
        for constraint, group in zip(reversed(options[triple]), reversed(removed)):
            for other in group:
                for second in options[other]:
                    if second != constraint:
                        by_requirement[second].add(other)
            by_requirement[constraint] = group

    def visit(support):
        nonlocal nodes, timed_out, node_cap
        if not by_requirement:
            return tuple(selected)
        if nodes >= NODE_LIMIT:
            node_cap = True
            return None
        if perf_counter() >= deadline:
            timed_out = True
            return None
        nodes += 1
        constraint = min(by_requirement, key=lambda group: (len(by_requirement[group]), group))
        available = by_requirement[constraint]
        if not available:
            return None
        forced = sum(group[0] == 0 and required[group] not in choices for group, choices in by_requirement.items())
        if support + forced > MAX_TRADE:
            return None
        for triple in sorted(available, key=lambda cell: (cell[2] != affine(*cell[:2]), cell)):
            change = int(triple[2] != affine(*triple[:2]))
            if support + change > MAX_TRADE:
                continue
            removed = cover(triple)
            selected.append(triple)
            solution = visit(support + change)
            selected.pop()
            uncover(triple, removed)
            if solution is not None or node_cap or timed_out:
                return solution
        return None

    anchor = (0, 0, 1)
    assert anchor in options
    cover(anchor)
    selected.append(anchor)
    result = visit(1)
    if result is not None:
        covered = Counter(constraint for triple in result for constraint in options[triple])
        assert len(covered) == 3 * len(rows) * len(columns) and set(covered.values()) == {1}
        status = 'found'
    else:
        status = 'global_cap' if timed_out else 'node_cap' if node_cap else 'exhausted'
    return result, {'nodes': nodes, 'status': status, 'candidate_triples': len(options)}


def main():
    start = perf_counter()
    deadline = start + TOTAL_SECONDS
    settings = []
    changes = None
    for rows, columns in axis_menu():
        solution, stats = exact_cover(rows, columns, deadline)
        settings.append({'rows': rows, 'columns': columns, **stats})
        if solution is not None:
            changes = {(x, y): z for x, y, z in solution if z != affine(x, y)}
            assert 0 < len(changes) <= MAX_TRADE
            table = [[changes.get((x, y), affine(x, y)) for y in range(P)] for x in range(P)]
            assert not list(latin_collisions(table))
            assert all(table[x][y] == z for x, y, z in solution)
            break
        if stats['status'] == 'global_cap':
            break
    result = {'seed': SEED, 'found': changes is not None, 'settings': settings}
    if changes is not None:
        assert P * P - len(changes) > 3 * P
        hyperbola = tuple((t, pow(t, -1, P)) for t in range(1, P))
        _, _, rows, columns, _, _ = draw_group(Random(MAIN_SEED))
        main_mask = tuple((x, y) for x in rows for y in columns if x in rows[:4] or y in columns[:4])
        masks = {'hyperbola_82': hyperbola, 'hyperbola_10': hyperbola[:10], 'main_cross_48': main_mask}
        result['masks'] = {name: test_mask(name, mask, changes) for name, mask in masks.items()}
        result['trade'] = [(x, y, z) for (x, y), z in sorted(changes.items())]
        assert 'miss' in result['masks']['hyperbola_82']['examples']
    result['seconds'] = perf_counter() - start
    (OUT / 'trade_cover.json').write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({key: value for key, value in result.items() if key not in ('settings', 'masks', 'trade')}, indent=2))


if __name__ == '__main__':
    main()
