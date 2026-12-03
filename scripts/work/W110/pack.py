"""Exact injective comparison embedding by offset and component packing."""

import time

from audit import LimitReached, forbidden_hyperplanes, variable_buckets
from graph import graph_components


def normalized_shapes(components, modulus):
    """Fix the scale using a difference within the largest component."""
    largest = list(components[0].values())
    if len(largest) < 2:
        return [[{modulus: 0}] for _ in components]
    difference = [(right - left) % modulus for left, right in zip(*largest[:2])]
    pivot = next(index for index, coefficient in enumerate(difference) if coefficient)
    inverse = pow(difference[pivot], -1, modulus)
    normalized = []
    for component in components:
        shapes = []
        for form in component.values():
            multiplier = form[pivot] * inverse % modulus
            terms = {index + int(index >= modulus): (coefficient - multiplier * difference[index]) % modulus
                     for index, coefficient in enumerate(form) if index != pivot}
            terms[modulus] = multiplier
            shapes.append({index: coefficient for index, coefficient in terms.items() if coefficient})
        normalized.append(shapes)
    return normalized


def pack_components(shapes, modulus, check):
    """Try every nonintersecting translate, with global origin fixed once."""
    placements = [0] * len(shapes)
    all_residues = (1 << modulus) - 1
    baseline = [sum(1 << position for position in shape) for shape in shapes]
    translations = [[((value << offset) | (value >> (modulus - offset))) & all_residues
                     for offset in range(modulus)] for value in baseline]
    nonsingletons = tuple(i for i, shape in enumerate(shapes) if len(shape) > 1 and i != 0)

    def fill(unplaced, occupied):
        check()
        if not unplaced:
            remaining = iter(position for position in range(modulus) if not occupied & (1 << position))
            for i, shape in enumerate(shapes):
                if i != 0 and len(shape) == 1:
                    placements[i] = (next(remaining) - shape[0]) % modulus
            return True
        available = {i: [offset for offset, bits in enumerate(translations[i]) if not occupied & bits]
                     for i in unplaced}
        selected = min(unplaced, key=lambda i: (len(available[i]), -len(shapes[i]), i))
        remaining = tuple(i for i in unplaced if i != selected)
        for offset in available[selected]:
            placements[selected] = offset
            if fill(remaining, occupied | translations[selected][offset]):
                return True
        return False

    return placements if fill(nonsingletons, baseline[0]) else None


def find_packing(families, masks, modulus, wall_deadline, cpu_deadline):
    counts = {'offset_nodes': 0, 'packing_nodes': 0}

    def check_deadline():
        if time.monotonic() >= wall_deadline or time.process_time() >= cpu_deadline:
            raise LimitReached

    def check_packing():
        counts['packing_nodes'] += 1
        check_deadline()

    try:
        check_deadline()
        _, components = graph_components(families, masks, modulus)
        components.sort(key=lambda component: -len(component))
        for component in components:
            if len(set(component.values())) != len(component):
                return 'infeasible', None, counts
        shapes = normalized_shapes(components, modulus)
        forbidden = set()
        variables = set()
        for component in shapes:
            conditions = forbidden_hyperplanes(component, modulus)
            if conditions is None:
                return 'infeasible', None, counts
            forbidden.update(conditions)
            for form in component:
                variables.update(index for index in form if index != modulus)
        order, buckets = variable_buckets(variables, sorted(forbidden), modulus)
        assigned = [0] * len(order)

        def visit(depth):
            counts['offset_nodes'] += 1
            check_deadline()
            if depth == len(order):
                values = {**dict(zip(order, assigned)), modulus: 1}
                coordinates = [[sum(values[index] * coefficient for index, coefficient in form.items())
                                % modulus for form in component] for component in shapes]
                assert all(len(shape) == len(set(shape)) for shape in coordinates)
                translates = pack_components(coordinates, modulus, check_packing)
                if translates is None:
                    return None
                wheel = [None] * modulus
                for component, positions, offset in zip(components, coordinates, translates):
                    for label, slot in zip(component, positions):
                        wheel[label] = (slot + offset) % modulus
                assert len(set(wheel)) == modulus
                return wheel
            banned = {(bias + sum(assigned[i] * c for i, c in terms)) % modulus
                      for terms, bias in buckets[depth]}
            for guess in range(modulus):
                if guess not in banned:
                    assigned[depth] = guess
                    wheel = visit(depth + 1)
                    if wheel is not None:
                        return wheel
            return None

        witness = visit(0)
        return ('injective' if witness is not None else 'infeasible'), witness, counts
    except LimitReached:
        return 'cap', None, counts
