"""Independent integer proof-size replay from CSV geometry and glyph reads."""

from itertools import combinations, permutations, product
from time import monotonic, process_time

from run414 import independent_inventory, load, save
from follow414 import union_mask


def read_column(rows, endpoints):
    return tuple(rows[p][t - 1] for p, t in endpoints)


def signed_differences(cells, glyph, sign, weights):
    values = {c: weights[glyph[c][1]] - sign * weights[glyph[c][0]] for c in cells}
    return [(frozenset((a, b)), values[a] - values[b]) for a, b in combinations(cells, 2)]


def reflection_conflicts(cells, glyph):
    for pair in combinations(cells, 2):
        others = {}
        for column in pair:
            a, b = glyph[column]
            others.setdefault(a, set()).add(b)
            others.setdefault(b, set()).add(a)
        if any(len(partners) > 1 for partners in others.values()):
            yield frozenset(pair)


def main():
    began, wall = process_time(), monotonic()
    csv, shape, _ = independent_inventory()
    union = union_mask(shape)
    receipt = load('short_inventory')
    keys, run_ids = shape[1], shape[2]
    glyph = {c: read_column(csv.rows, endpoints) for c, endpoints in enumerate(keys)
             if not any(loc in union for loc in endpoints)}
    # A nonzero leading digit cannot cancel against the smaller digits, even
    # after subtracting one target equality from a candidate coefficient sum.
    weights = [16 ** g for g in range(83)]
    equalities = {weights[a] - weights[b] for a, b in permutations(range(83), 2)}
    reports = []
    for proof in receipt['explanations']:
        a, b = proof['runs']
        a_cols, b_cols = [[c for c in run_ids[r] if c in glyph] for r in (a, b)]
        b_rotation = signed_differences(b_cols, glyph, 1, weights)
        options = [set(), set()]
        for out, sign in zip(options, (1, -1)):
            for (p, x), (q, y) in product(signed_differences(a_cols, glyph, sign, weights), b_rotation):
                if x + y in equalities or x - y in equalities:
                    out.add(p | q)
        obstructions = tuple(reflection_conflicts(b_cols, glyph))
        minima = []
        for pos, neg, obs in product(*options, obstructions):
            premises = pos | neg | obs
            coords = {location for c in premises for location in keys[c]}
            minima.append((len(coords), tuple(sorted(premises))))
        minimum, columns = min(minima)
        assert minimum == proof['retained_coordinates'] and list(columns) == proof['physical_columns']
        reports.append({'runs': [a + 1, b + 1], 'coordinates': minimum, 'columns': list(columns),
                        'positive_supports': len(options[0]), 'negative_supports': len(options[1]),
                        'reflection_obstructions': len(obstructions), 'combinations': len(minima)})
    save('short_minimum_audit', {'pairs': reports, 'cpu_seconds': process_time() - began,
                                 'wall_seconds': monotonic() - wall})
    print(reports, flush=True)


if __name__ == '__main__':
    main()
