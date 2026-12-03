"""Independent raw-CSV, literal-offset, and signed-proof checks for W110."""

from collections import defaultdict
from itertools import combinations
import csv


def csv_windows(path, layout):
    messages = defaultdict(list)
    with path.open(newline='', encoding='utf-8') as stream:
        for row in csv.DictReader(stream):
            symbols = messages[row['message']]
            digits = row['digits_base5']
            assert len(digits) == 3 and all(digit in '01234' for digit in digits)
            assert int(row['index']) == len(symbols)
            assert int(row['value']) == int(digits, 5)
            symbols.append(int(digits, 5))
    independent = []
    for family in layout:
        pattern = family['pattern']
        expected = {(i, j) for i, j in combinations(range(len(pattern)), 2)
                    if pattern[i] == pattern[j] != '-'}
        placements = []
        values = []
        for message, symbols in messages.items():
            for start in range(len(symbols) - len(pattern) + 1):
                window = tuple(symbols[start:start + len(pattern)])
                equal = {(i, j) for i, j in combinations(range(len(window)), 2)
                         if window[i] == window[j]}
                if equal == expected:
                    placements.append((message, start))
                    values.append(window)
        assert placements == family['locations']
        independent.append(tuple(values))
    return tuple(independent), dict(messages)


def discordant_clocks(windows, wheel, modulus):
    """Use direct observed differences, with relative zero as baseline."""
    reference, *others = windows
    return tuple(frozenset(clock for clock, (left, right) in enumerate(zip(reference, other))
                           if (wheel[right] - wheel[left] - wheel[other[0]] + wheel[reference[0]])
                           % modulus)
                 for other in others)


def respects_offsets(families, masks, wheel, modulus):
    if sorted(wheel) != list(range(modulus)):
        return False
    for windows, omitted in zip(families, masks):
        reference, *others = windows
        for other in others:
            offsets = {(wheel[right] - wheel[left]) % modulus
                       for clock, (left, right) in enumerate(zip(reference, other))
                       if clock not in omitted}
            if len(offsets) != 1:
                return False
    return True


def replay_proof(families, record, modulus):
    """Sum the terms as signed integer counts by reading raw window cells."""
    proof = record['proof']
    left, right = proof['labels']
    if not (0 <= left < right < modulus):
        raise ValueError(f'Invalid collision labels: {left}, {right}')
    accumulated = [0] * modulus
    seen = set()
    for family, other_index, anchor, clock, signed in proof['terms']:
        if not (0 <= family < len(families) and 0 < other_index < len(families[family])):
            raise ValueError('Equation refers to a nonexistent comparison')
        reference = families[family][0]
        other = families[family][other_index]
        omitted = record['masks'][family]
        if not (0 <= anchor < clock < len(reference) and anchor not in omitted and clock not in omitted):
            raise ValueError('Equation refers to an omitted or nonexistent clock')
        origin = (family, other_index, anchor, clock)
        if origin in seen or not (0 < abs(signed) <= modulus // 2):
            raise ValueError('Repeated equation or invalid signed coefficient')
        seen.add(origin)
        accumulated[other[clock]] += signed
        accumulated[reference[clock]] -= signed
        accumulated[other[anchor]] -= signed
        accumulated[reference[anchor]] += signed
    expected = [0] * modulus
    expected[left], expected[right] = 1, -1
    assert all((got - target) % modulus == 0 for got, target in zip(accumulated, expected))
    return len(seen)


def explicit_offset_profile(families, masks, modulus):
    """Use a dense matrix with an explicit variable for each pair's offset."""
    comparisons = sum(len(windows) - 1 for windows in families)
    columns = modulus + comparisons
    matrix = []
    offset = modulus
    for windows, omitted in zip(families, masks):
        reference, *others = windows
        for other in others:
            for clock, (left, right) in enumerate(zip(reference, other)):
                if clock not in omitted:
                    row = [0] * columns
                    row[right] += 1
                    row[left] -= 1
                    row[offset] = -1
                    matrix.append([value % modulus for value in row])
            offset += 1
    assert offset == columns
    rank = 0
    pivots = {}
    for column in range(columns - 1, -1, -1):
        pivot = next((i for i in range(rank, len(matrix)) if matrix[i][column]), None)
        if pivot is None:
            continue
        matrix[rank], matrix[pivot] = matrix[pivot], matrix[rank]
        inverse = pow(matrix[rank][column], -1, modulus)
        normalized = [value * inverse % modulus for value in matrix[rank]]
        matrix[rank] = normalized
        support = [(i, value) for i, value in enumerate(normalized) if value]
        for i, row in enumerate(matrix):
            multiplier = row[column]
            if i != rank and multiplier:
                for j, value in support:
                    row[j] = (row[j] - multiplier * value) % modulus
        pivots[column] = rank
        rank += 1
    free = [column for column in range(columns) if column not in pivots]
    expressions = []
    for label in range(modulus):
        if label in pivots:
            expressions.append(tuple(-matrix[pivots[label]][i] % modulus for i in free))
        else:
            expressions.append(tuple(int(i == label) for i in free))
    assert rank >= comparisons
    forced_pairs = sum(expressions[a] == expressions[b] for a, b in combinations(range(modulus), 2))
    return rank - comparisons, forced_pairs
