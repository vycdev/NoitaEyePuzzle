"""Independent graph test of the constant-offset mask constraints."""

from collections import Counter


def graph_profile(families, masks, modulus):
    rank, components = graph_components(families, masks, modulus)
    forced_pairs = 0
    for component in components:
        classes = Counter(component.values())
        forced_pairs += sum(count * (count - 1) // 2 for count in classes.values())
    return rank, forced_pairs


def graph_components(families, masks, modulus):
    """Use edge offsets, rooted path sums and closed-walk consistency.

    A label's coordinate is its component's arbitrary origin plus its path sum.
    Closed walks impose equations on the pair offsets. Two distinct labels can
    be forced together only in the same component, when their reduced path
    sums agree modulo all closed-walk equations.
    """
    adjacency = [[] for _ in range(modulus)]
    comparisons = 0
    for windows, omitted in zip(families, masks):
        assert len(omitted) < len(windows[0])
        reference, *alternatives = windows
        for alternative in alternatives:
            for clock, (left, right) in enumerate(zip(reference, alternative)):
                if clock not in omitted:
                    adjacency[left].append((right, comparisons, 1))
                    adjacency[right].append((left, comparisons, -1))
            comparisons += 1
    basis = {}

    def reduce_offsets(terms):
        for pivot, equation in sorted(basis.items()):
            factor = terms[pivot]
            if factor:
                terms = [(value - factor * coefficient) % modulus
                         for value, coefficient in zip(terms, equation)]
        return terms

    potentials = [None] * modulus
    components = []
    for label in range(modulus):
        if potentials[label] is not None:
            continue
        potentials[label] = [0] * comparisons
        component = [label]
        for source in component:
            for target, offset, sign in adjacency[source]:
                propagated = potentials[source].copy()
                propagated[offset] = (propagated[offset] + sign) % modulus
                if potentials[target] is None:
                    potentials[target] = propagated
                    component.append(target)
                    continue
                cycle = reduce_offsets([(a - b) % modulus for a, b in zip(propagated, potentials[target])])
                pivot = next((index for index, value in enumerate(cycle) if value), None)
                if pivot is not None:
                    inverse = pow(cycle[pivot], -1, modulus)
                    assert pivot not in basis
                    basis[pivot] = [value * inverse % modulus for value in cycle]
        components.append(component)
    rank = modulus - len(components) + len(basis) - comparisons
    return rank, [{label: tuple(reduce_offsets(potentials[label])) for label in component}
                  for component in components]
