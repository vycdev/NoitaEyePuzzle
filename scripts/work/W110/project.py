"""Independently replay exhausted component packings as finite field covers."""

from collections import defaultdict
from itertools import combinations, product
import json
import time

from audit import affine_expressions, offset_rows
from followups import drop_family
from primary import MODULUS, RESULTS, eye_families, layout_from_receipt, write_json


def components_of(families, masks, modulus):
    groups = [{label} for label in range(modulus)]
    for windows, omitted in zip(families, masks):
        reference, *alternatives = windows
        for other in alternatives:
            for clock, (left, right) in enumerate(zip(reference, other)):
                if clock not in omitted and groups[left] is not groups[right]:
                    joined = groups[left] | groups[right]
                    for label in joined:
                        groups[label] = joined
    return sorted({tuple(sorted(group)) for group in groups}, key=lambda group: (-len(group), group))


def projected_shapes(families, masks, modulus):
    groups = components_of(families, masks, modulus)
    labels = [label for component in groups for label in component]
    rename = {old: new for new, old in enumerate(labels)}
    rows = [{'coefficients': {rename[label]: value for label, value in row['coefficients'].items()}}
            for row in offset_rows(families, masks, modulus)]
    affine = affine_expressions(rows, modulus)
    assert affine is not None
    _, expressions = affine
    basis = {}
    result = []
    for group in groups:
        origin = expressions[rename[group[0]]]
        shape = []
        for label in group:
            form = expressions[rename[label]]
            relative = {i: (form.get(i, 0) - origin.get(i, 0)) % modulus
                        for i in form.keys() | origin.keys()}
            constant = relative.pop(modulus, 0)
            row = {i: value for i, value in relative.items() if value}
            combination = {}
            while row:
                pivot = min(row)
                factor = row[pivot]
                if pivot not in basis:
                    index = len(basis)
                    inverse = pow(factor, -1, modulus)
                    basis[pivot] = index, {i: value * inverse % modulus for i, value in row.items()}
                    combination[index] = factor
                    break
                index, reduced = basis[pivot]
                combination[index] = factor
                for i, value in reduced.items():
                    remaining = (row.get(i, 0) - factor * value) % modulus
                    if remaining:
                        row[i] = remaining
                    else:
                        row.pop(i, None)
            shape.append((constant, combination))
        result.append(shape)
    return len(basis), result


def cover(families, masks, modulus, cpu_deadline, wall_deadline):
    rank, shapes = projected_shapes(families, masks, modulus)
    hyperplanes = set()
    for component in shapes:
        for (c1, a), (c2, b) in combinations(component, 2):
            coefficients = tuple((a.get(i, 0) - b.get(i, 0)) % modulus for i in range(rank))
            constant = (c1 - c2) % modulus
            first = next((value for value in coefficients if value), None)
            if first is None:
                if not constant:
                    return {'rank': rank, 'all_checked': True, 'tested': modulus ** rank,
                            'collision_free': 0, 'forced_collision': True}
                continue
            inverse = pow(first, -1, modulus)
            hyperplanes.add((tuple(value * inverse % modulus for value in coefficients),
                             constant * inverse % modulus))
    always_bad = defaultdict(set)
    forbidden_last = defaultdict(set)
    for coefficients, constant in hyperplanes:
        if rank and coefficients[-1]:
            inverse = pow(-coefficients[-1], -1, modulus)
            horizontal = tuple((i, value * inverse % modulus)
                               for i, value in enumerate(coefficients[:-1]) if value)
            forbidden_last[horizontal].add(constant * inverse % modulus)
        else:
            horizontal = tuple((i, value) for i, value in enumerate(coefficients) if value)
            always_bad[horizontal].add(-constant % modulus)
    width = max(0, rank - 1)
    swept = modulus if rank else 1
    collision_free = tested = 0
    for prefix in product(range(modulus), repeat=width):
        if time.process_time() >= cpu_deadline or time.monotonic() >= wall_deadline:
            break
        tested += swept
        if any(sum(prefix[i] * c for i, c in key) % modulus in constants
               for key, constants in always_bad.items()):
            continue
        banned = set()
        for key, biases in forbidden_last.items():
            value = sum(prefix[i] * c for i, c in key) % modulus
            banned.update((value + bias) % modulus for bias in biases)
            if len(banned) == modulus:
                break
        collision_free += swept - len(banned)
    return {'rank': rank, 'hyperplanes': len(hyperplanes), 'all_checked': tested == modulus ** rank,
            'tested': tested, 'collision_free': collision_free,
            'component_sizes': [len(component) for component in shapes if len(component) > 1]}


def main():
    start = time.process_time()
    wall_start = time.monotonic()
    negative = (((0, 1), (2, 3)), ((0, 3), (3, 4)))
    positive = (((0, 1, 2), (1, 2, 3)),)
    controls = [cover(families, ((),) * len(families), 5, start + 5, wall_start + 5)
                for families in (negative, positive)]
    assert all(result['all_checked'] for result in controls)
    assert controls[0]['collision_free'] == 0 < controls[1]['collision_free']
    packed = json.loads((RESULTS / 'copy_embeddings.json').read_text(encoding='utf-8'))
    receipt, layout = layout_from_receipt()
    _, independent = eye_families(receipt, layout)
    available = min(90, packed['remaining_budget_at_start'] - packed['cpu_seconds'])
    cases = []
    for case in packed['cases']:
        if case['status'] != 'infeasible' or case['packing_nodes']:
            continue
        reduced = drop_family(independent, case['family_removed'])
        result = cover(reduced, case['masks'], MODULUS, start + available, wall_start + 90)
        cases.append({'family_removed': case['family_removed'], 'masks': case['masks'], **result})
    write_json(RESULTS / 'cover_replay.json', {'cases': cases, 'controls': controls,
                                              'cpu_seconds': time.process_time() - start,
                                              'wall_seconds': time.monotonic() - wall_start})
    print(json.dumps(cases))


if __name__ == '__main__':
    main()
