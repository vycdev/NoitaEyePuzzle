"""Position-by-position reconstruction, independent feasibility and crop replay."""

from dataclasses import dataclass
from functools import cache
from itertools import combinations, product


@dataclass(frozen=True)
class Projection:
    complete: frozenset
    forced: frozenset
    domains: frozenset


@cache
def words(radix):
    return tuple(product(range(radix), repeat=3))


@cache
def alternatives(known, radix):
    return frozenset(word_id for word_id, word in enumerate(words(radix))
                     if all(word[row] == digit for row, digit in known))


def project(digits, width, phase, radix=5):
    block_size = width * 3
    slots = {}
    for location, digit in enumerate(digits, start=phase):
        block_index, in_block = divmod(location, block_size)
        row, column = divmod(in_block, width)
        slots.setdefault((block_index, column), []).append((row, digit))
    complete, forced, partial = set(), set(), set()
    for (block_index, _), cells in slots.items():
        if len(cells) == 3:
            a, b, c = (digit for _, digit in cells)
            word_id = a * radix**2 + b * radix + c
            forced.add(word_id)
            block_start = block_index * block_size
            if phase <= block_start and block_start + block_size <= phase + len(digits):
                complete.add(word_id)
        else:
            partial.add(alternatives(tuple(cells), radix))
    return Projection(frozenset(complete), frozenset(forced), frozenset(partial))


def feasible(rows_by_body, cap, budget):
    """Second Boolean solver using explicit sets and suffix intersections."""
    filtered = [[phase for phase in body if len(phase.forced) <= cap] for body in rows_by_body]
    if not all(filtered):
        return False
    bodies = sorted(filtered, key=len)
    necessary = [frozenset()] * (len(bodies) + 1)
    for i in reversed(range(len(bodies))):
        necessary[i] = necessary[i + 1] | frozenset.intersection(
            *(phase.forced for phase in bodies[i])
        )

    @cache
    def finish(catalogue, unmet):
        budget.check()
        if not unmet:
            return True
        if len(catalogue) == cap:
            return False
        narrowest = min(unmet, key=lambda group: (len(group), sorted(group)))
        for word_id in sorted(narrowest):
            pending = frozenset(group for group in unmet if word_id not in group)
            if finish(catalogue | {word_id}, pending):
                return True
        return False

    @cache
    def search(depth, catalogue, unmet):
        budget.check()
        if depth == len(bodies):
            return finish(catalogue, unmet)
        for row in bodies[depth]:
            forced = catalogue | row.forced | necessary[depth + 1]
            if len(forced) > cap:
                continue
            pending = frozenset(group for group in unmet | row.domains if forced.isdisjoint(group))
            if search(depth + 1, forced, pending):
                return True
        return False

    return search(0, necessary[0], frozenset())


def serialize(source, width, radix=5):
    """Build literal rows from whole blocks of supplied source words."""
    assert len(source) % width == 0
    emitted = bytearray()
    for first in range(0, len(source), width):
        matrix = [words(radix)[word] for word in source[first:first + width]]
        for row in zip(*matrix):
            emitted.extend(row)
    return bytes(emitted)


def replay(digits, width, phase, catalogue, radix=5):
    """Construct full columns, emit row strings, then compare the cropped bytes."""
    assert 0 <= phase < 3 * width
    assert catalogue and len(set(catalogue)) == len(catalogue)
    assert all(0 <= word_id < radix**3 for word_id in catalogue)
    tail = phase + len(digits)
    source = []
    for start in range(0, tail, 3 * width):
        for column in range(width):
            for candidate in catalogue:
                triple = words(radix)[candidate]
                if all(
                    triple[k] == digits[location - phase]
                    for k, location in enumerate(range(start + column, start + column + 3 * width, width))
                    if phase <= location < tail
                ):
                    source.append(candidate)
                    break
            else:
                raise AssertionError(("catalogue cannot match a column", width, phase, start, column))
    assert serialize(source, width, radix)[phase:tail] == digits
    return len(source)


def literal_oracle(width, cap):
    """All binary crops of lengths 1..6 indexed by exact-size catalogue ID."""
    ranges = range(1, 7)
    any_phase = {n: {} for n in ranges}
    fixed_phase = {n: {} for n in ranges}
    for index, catalogue in enumerate(combinations(range(8), cap)):
        mark = 1 << index
        for n in ranges:
            for phase in range(3 * width):
                full_blocks = (phase + n + 3 * width - 1) // (3 * width)
                for source in product(catalogue, repeat=width * full_blocks):
                    crop = serialize(source, width, radix=2)[phase:phase + n]
                    any_phase[n][crop] = any_phase[n].get(crop, 0) | mark
                    key = (phase, crop)
                    fixed_phase[n][key] = fixed_phase[n].get(key, 0) | mark
    # Exact-size catalogues suffice: a smaller nonempty catalogue can be padded.
    return any_phase, fixed_phase
