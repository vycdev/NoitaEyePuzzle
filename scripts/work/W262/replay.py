"""Verify direct equality relations and original-coordinate proof clauses."""

from itertools import combinations

from solver import check_limit


def pairwise_periods(word):
    periods = []
    for p in range(1, len(word)):
        if all((word[i] == word[j]) == (word[i + p] == word[j + p])
               for i, j in combinations(range(len(word) - p), 2)):
            periods.append(p)
    return tuple(periods)


def offset_rows(length, p):
    """Equate each XOR offset with the offset at position zero."""
    first = 1 ^ (1 << p)
    return [first ^ (1 << i) ^ (1 << (i + p)) for i in range(1, length - p)]


def reduce_row(row, basis):
    while row:
        pivot = row.bit_length() - 1
        if pivot not in basis:
            break
        row ^= basis[pivot]
    return row


def add_row(row, basis):
    reduced = reduce_row(row, basis)
    if reduced:
        basis[reduced.bit_length() - 1] = reduced


def verify(length, periods, result, deadline):
    check_limit(deadline)
    if result["status"] == "SAT":
        bits = result["bits"]
        assert len(bits) == length and bits[0] == "0" and set(bits) <= {"0", "1"}
        assert pairwise_periods(bits) == periods, (bits, periods)
        check_limit(deadline)
        return 0

    assert result["status"] == "UNSAT"
    # Bit 0 is the affine constant. Remaining mask positions are x[0], x[1], ...
    basis = {}
    add_row(2, basis)
    for period in periods:
        for row in offset_rows(length, period):
            add_row(row << 1, basis)

    def visit(proof, rows, path):
        check_limit(deadline)
        if type(proof) is int:
            assert 0 < proof < length and proof not in periods
            inconsistent = reduce_row(1, rows) == 0
            assert inconsistent or all(reduce_row(row << 1, rows) == 0
                                       for row in offset_rows(length, proof)), (proof, periods)
            return 1
        position, left, right = proof
        assert type(position) is int and 0 <= position < length - 1 and position not in path
        pair = (1 << (position + 1)) | (1 << (position + 2))
        left_rows = rows.copy()
        right_rows = rows.copy()
        add_row(pair, left_rows)
        add_row(pair | 1, right_rows)
        return visit(left, left_rows, path | {position}) + visit(right, right_rows, path | {position})

    return visit(result["proof"], basis, set())
