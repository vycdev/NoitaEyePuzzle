"""Literal 84/83 Wheatstone adaptation and reset-independent certificate."""

from itertools import combinations


def directed_step(previous, target, width, direction):
    return (direction * (target - previous)) % width or width


def encode(source, ring, direction):
    width = len(ring)
    inner = width - 1
    outer = width
    ciphertext = []
    steps = 0
    for target in source:
        if not 0 <= target < width:
            raise ValueError(f"Illegal source stop {target}")
        distance = directed_step(outer, target, width + 1, direction)
        if distance == width + 1:
            raise ValueError("Full outer turn is forbidden")
        inner = (inner + direction * distance) % width
        ciphertext.append(ring[inner])
        steps += distance
        outer = target
    return ciphertext, steps


def decode(ciphertext, ring, direction):
    width = len(ring)
    index = {glyph: position for position, glyph in enumerate(ring)}
    outer, inner = width, width - 1
    path = []
    for glyph in ciphertext:
        target = index[glyph]
        distance = directed_step(inner, target, width, direction)
        outer = (outer + direction * distance) % (width + 1)
        inner = target
        path.append(outer)
    return path


def cumulative_steps(body, ring, direction):
    index = {glyph: position for position, glyph in enumerate(ring)}
    stops = [index[glyph] for glyph in body]
    steps = [0]
    for previous, target in zip(stops, stops[1:]):
        steps.append(steps[-1] + directed_step(previous, target, len(ring), direction))
    return steps


def summarize_cover(arcs, modulus):
    """Arcs start at a common first observed glyph. Cell indices are body-based."""
    arc_sets = [{step % modulus for step in row} for row in arcs]
    full = set(range(modulus))
    occupied = set.union(*arc_sets)
    subset_counts = {}
    first_subset = None
    for size in range(1, len(arcs) + 1):
        count = 0
        for subset in combinations(range(len(arcs)), size):
            if set.union(*(arc_sets[i] for i in subset)) == full:
                count += 1
                if first_subset is None:
                    first_subset = list(subset)
        subset_counts[size] = count

    witness = {}
    for cell in range(max(map(len, arcs))):
        for body_index, row in enumerate(arcs):
            if cell < len(row):
                residue = row[cell] % modulus
                witness.setdefault(residue, (body_index, cell, row[cell]))
    assert set(witness) == occupied
    depth = max(cell for _, cell, _ in witness.values()) + 1 if occupied == full else None
    return {
        "per_body": list(map(len, arc_sets)),
        "pooled": len(occupied),
        "first_cover_depth": depth,
        "first_cover_subset": first_subset,
        "cover_subsets_by_size": subset_counts,
        "residue_witnesses": witness,
    }
