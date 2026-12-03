"""Construct and replay a small legal alternative to an affine Latin chart."""

from collections import Counter, deque
from itertools import product
import json
from random import Random
from time import perf_counter

from algebra import latin_collisions
from partial import two_completions
from screen import OUT, P, SEED, draw_group


DEPTH = 9
STATE_LIMIT = 100_000
MAX_TRADE = 40


def affine(x, y):
    return (x + y) % P


def put(changes, x, y, value):
    if value == affine(x, y):
        changes.pop((x, y), None)
    else:
        changes[x, y] = value


def switch_neighbors(state):
    x, y, positives, negative, changes = state
    before = dict(changes)
    rows = [r for r in range(P) if r != x and before.get((r, y), affine(r, y)) == negative]
    columns = [c for c in range(P) if c != y and before.get((x, c), affine(x, c)) == negative]
    assert len(rows) == len(columns) == 2
    for selected in positives:
        remaining = positives[0] if positives[1] == selected else positives[1]
        for r, c in product(rows, columns):
            after = before.copy()
            put(after, x, y, remaining)
            put(after, r, y, selected)
            put(after, x, c, selected)
            opposite = after.get((r, c), affine(r, c))
            assert opposite != negative
            if opposite == selected:
                put(after, r, c, negative)
                child = None
            else:
                after.pop((r, c), None)
                child = (r, c, tuple(sorted((opposite, negative))), selected, tuple(sorted(after.items())))
            yield child, (x, y, r, c, selected, negative), after


def find_trade():
    initial = (1, 1, (1, 2), 0, (((0, 0), 1), ((0, 1), 0), ((1, 0), 0)))
    initial_path = ((0, 0, 1, 1, 0, 1),)
    queue = deque([(initial, initial_path)])
    seen = {initial}
    expanded = 0
    terminal = Counter()
    while queue and expanded < STATE_LIMIT:
        state, path = queue.popleft()
        expanded += 1
        for child, step, after in switch_neighbors(state):
            if child is None:
                terminal[len(after)] += 1
                if 0 < len(after) <= MAX_TRADE:
                    return after, (*path, step), expanded, len(seen), dict(terminal)
            elif len(path) + 1 < DEPTH and child not in seen:
                seen.add(child)
                queue.append((child, (*path, step)))
    return None, (), expanded, len(seen), dict(terminal)


def replay_switches(changes, path):
    incidence = Counter((x, y, affine(x, y)) for x in range(P) for y in range(P))
    for i, (x, y, r, c, previous, following) in enumerate(path):
        assert x != r and y != c and previous != following
        for r1, c1, sign in ((x, y, 1), (r, c, 1), (x, c, -1), (r, y, -1)):
            incidence[r1, c1, previous] -= sign
            incidence[r1, c1, following] += sign
        negatives = [key for key, value in incidence.items() if value == -1]
        assert len(negatives) == int(i < len(path) - 1)
        if negatives:
            assert negatives[0] == (r, c, previous)
        assert all(value in (-1, 0, 1) for value in incidence.values())
    target = {(x, y, changes.get((x, y), affine(x, y))) for x in range(P) for y in range(P)}
    assert {key for key, value in incidence.items() if value} == target
    table = [[changes.get((x, y), affine(x, y)) for y in range(P)] for x in range(P)]
    assert not list(latin_collisions(table))
    return table


def shift_outcome(mask, translated):
    return tuple(translated.get((x, y), affine(x, y)) for x, y in mask)


def shift_trade(changes, a, b):
    return {((x + a) % P, (y + b) % P): (z + a + b) % P for (x, y), z in changes.items()}


def test_mask(name, mask, changes):
    by_pairs = Counter(((x - u) % P, (y - v) % P) for x, y in mask for u, v in changes)
    histogram = Counter()
    compatibility = Counter()
    memo = {}
    examples = {}
    for a, b in product(range(P), repeat=2):
        translated = shift_trade(changes, a, b)
        hits = sum(cell in translated for cell in mask)
        assert hits == by_pairs[a, b]
        histogram[hits] += 1
        outputs = shift_outcome(mask, translated)
        if outputs not in memo:
            if name.startswith('hyperbola') and hits and len(mask) - hits >= 7:
                # The unchanged hyperbola cells already identify the parent, which disagrees at a hit.
                status = 0
            elif not hits:
                status = 1  # At least the affine parent is an exact fit.
            else:
                status = int(bool(two_completions(tuple((x, y, z) for (x, y), z in zip(mask, outputs)), P)))
            memo[outputs] = status
        compatibility[f'{"hits" if hits else "misses"}_{"compatible" if memo[outputs] else "incompatible"}'] += 1
        example = 'hit' if hits else 'miss'
        if example not in examples:
            full = [[(changes.get(((x - a) % P, (y - b) % P), affine(x - a, y - b)) + a + b) % P
                     for y in range(P)] for x in range(P)]
            assert not list(latin_collisions(full))
            assert tuple(full[x][y] for x, y in mask) == outputs
            replay = two_completions(tuple((x, y, z) for (x, y), z in zip(mask, outputs)), P)
            assert bool(replay) == bool(memo[outputs])
            assert sum(full[x][y] != affine(x, y) for x in range(P) for y in range(P)) == len(changes)
            examples[example] = {'shift': (a, b), 'hits': hits, 'observations': outputs,
                                 'compatible': bool(replay)}
    assert sum(histogram.values()) == P * P
    assert sum(k * v for k, v in histogram.items()) == len(mask) * len(changes)
    return {'size': len(mask), 'intersection_histogram': dict(histogram),
            'compatibility': dict(compatibility), 'distinct_words': len(memo), 'examples': examples}


def main():
    start = perf_counter()
    changes, path, expanded, discovered, terminals = find_trade()
    receipt = {'found': changes is not None, 'expanded_states': expanded, 'discovered_states': discovered,
               'terminal_supports': terminals}
    if changes is not None:
        replay_switches(changes, path)
        assert P * P - len(changes) > 3 * P
        hyperbola = tuple((t, pow(t, -1, P)) for t in range(1, P))
        _, _, rows, columns, _, _ = draw_group(Random(SEED))
        main_mask = tuple((x, y) for x in rows for y in columns if x in rows[:4] or y in columns[:4])
        masks = {'hyperbola_82': hyperbola, 'hyperbola_10': hyperbola[:10], 'main_cross_48': main_mask}
        screens = {name: test_mask(name, mask, changes) for name, mask in masks.items()}
        assert 'miss' in screens['hyperbola_82']['examples']
        receipt.update({'trade_size': len(changes), 'trade': [(x, y, z) for (x, y), z in sorted(changes.items())],
                        'switch_path': path, 'masks': screens})
    receipt['seconds'] = perf_counter() - start
    (OUT / 'latin_trade.json').write_text(json.dumps(receipt, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({key: value for key, value in receipt.items() if key not in ('trade', 'switch_path', 'masks')}, indent=2))


if __name__ == '__main__':
    main()
