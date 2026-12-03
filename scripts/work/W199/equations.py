"""Independent direct multiplication, equation solve, and frame replay."""

from affine import FIELD, INDICATOR


def emit_pair(source, matrix, vector, swapped):
    ordered = source[::-1] if swapped else source
    return tuple(
        (sum(coef * value for coef, value in zip(row, ordered)) + offset) % FIELD
        for row, offset in zip((matrix[:2], matrix[2:]), vector)
    )


def equation_pair(wire, matrix, vector, swapped):
    equations = [
        [*matrix[:2], (wire[0] - vector[0]) % FIELD],
        [*matrix[2:], (wire[1] - vector[1]) % FIELD],
    ]
    for column in range(2):
        if equations[column][column] == 0:
            if column == 1 or equations[1][0] == 0:
                raise ValueError("dependent equations")
            equations[0], equations[1] = equations[1], equations[0]
        pivot = equations[column][column]
        multiplier = pow(pivot, FIELD - 2, FIELD)
        normalized = [value * multiplier % FIELD for value in equations[column]]
        equations[column] = normalized
        other = 1 - column
        factor = equations[other][column]
        equations[other] = [
            (value - factor * delta) % FIELD
            for value, delta in zip(equations[other], normalized)
        ]
    assert [row[:2] for row in equations] == [[1, 0], [0, 1]]
    ordered = tuple(row[2] for row in equations)
    return ordered[::-1] if swapped else ordered


def encode(plain, setting):
    even = plain[::2]
    odd = plain[1::2]
    wire = (INDICATOR,) if setting.phase else ()
    encoded = tuple(
        value
        for pair in zip(even, odd)
        for value in emit_pair(pair, setting.matrix, setting.vector, setting.swapped)
    )
    singleton = ((even[-1] + setting.vector[0]) % FIELD,) if len(even) != len(odd) else ()
    return wire + encoded + singleton


def verify(wire, plain, setting):
    beam = wire[setting.phase:]
    first, second = beam[::2], beam[1::2]
    solved = tuple(
        value
        for pair in zip(first, second)
        for value in equation_pair(pair, setting.matrix, setting.vector, setting.swapped)
    )
    if len(first) != len(second):
        solved += ((first[-1] - setting.vector[0]) % FIELD,)
    assert solved == plain
    assert encode(solved, setting) == tuple(wire)
