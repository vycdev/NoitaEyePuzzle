"""Independent scalar oracle for anchored relaxed-placement halves.

No repository/input reads. Unassigned token occurrences consume independently
chosen widths 1..width. Assigned token occurrences must consume their literal.
"""


def prefix_ending(body, assigned, text, boundary, width=3):
    """Whether body can emit a string ending exactly at text[boundary]."""
    if not 0 <= boundary <= len(text):
        return False

    def visit(i, end):
        if i < 0:
            return True
        label = body[i]
        if label in assigned:
            unit = assigned[label]
            start = end - len(unit)
            return start >= 0 and text[start:end] == unit and visit(i - 1, start)
        for size in range(1, width + 1):
            start = end - size
            if start >= 0 and visit(i - 1, start):
                return True
        return False

    return visit(len(body) - 1, boundary)


def suffix_starting(body, assigned, text, boundary, width=3):
    """Whether body can emit a string starting exactly at text[boundary]."""
    if not 0 <= boundary <= len(text):
        return False

    def visit(i, start):
        if i == len(body):
            return True
        label = body[i]
        if label in assigned:
            unit = assigned[label]
            end = start + len(unit)
            return end <= len(text) and text[start:end] == unit and visit(i + 1, end)
        for size in range(1, width + 1):
            end = start + size
            if end <= len(text) and visit(i + 1, end):
                return True
        return False

    return visit(0, boundary)


def both_halves(body, left, right, assigned, text, lo, hi, width=3):
    """Conjunction of the independent prefix and suffix relaxations."""
    return (prefix_ending(body[:left + 1], assigned, text, lo, width)
            and suffix_starting(body[right:], assigned, text, hi, width))


# Fixed synthetic menu. Expected outcomes follow from literal string lengths
# and boundary positions; no source corpus or solver result is used.
CASES = (
    # name, body, left, right, assignments, text, lo, hi, width, expected
    ('both_empty_at_eof', (7,), -1, 1, {}, '', 0, 0, 3, True),
    ('both_empty_inside', (7,), -1, 1, {}, 'abc', 2, 2, 3, True),
    ('empty_prefix_invalid_boundary', (7,), -1, 1, {}, 'abc', 4, 2, 3, False),
    ('empty_suffix_invalid_boundary', (7,), -1, 1, {}, 'abc', 1, -1, 3, False),
    ('prefix_assigned_literal', (1, 2, 3), 1, 3, {1: 'ab'}, 'zabQ', 3, 3, 3, True),
    ('prefix_assigned_wrong_literal', (1, 2), 1, 2, {1: 'ab'}, 'zabQ', 2, 2, 3, False),
    ('prefix_unassigned_widths', (1, 2), 1, 2, {}, 'abc', 3, 3, 3, True),
    ('prefix_too_short', (1, 2), 1, 2, {}, 'abc', 1, 1, 3, False),
    ('suffix_assigned_literal', (1, 2, 3), -1, 1, {3: 'xy'}, 'axyz', 1, 1, 3, True),
    ('suffix_assigned_wrong_literal', (1, 2), -1, 0, {2: 'xy'}, 'axyz', 0, 0, 3, False),
    ('suffix_unassigned_widths', (1, 2), -1, 0, {}, 'abc', 0, 0, 3, True),
    ('suffix_too_short', (1, 2), -1, 0, {}, 'abc', 3, 3, 3, False),
    ('combined_both_feasible', (1, 2, 3, 4), 1, 3, {1: 'a', 4: 'z'}, 'abcz', 1, 3, 3, True),
    ('combined_prefix_fails', (1, 2, 3, 4), 1, 3, {1: 'q', 4: 'z'}, 'abcz', 1, 3, 3, False),
    ('combined_suffix_fails', (1, 2, 3, 4), 1, 3, {1: 'a', 4: 'q'}, 'abcz', 1, 3, 3, False),
    ('prefix_exactly_source_start', (1,), 0, 1, {}, 'a', 0, 0, 3, False),
    ('suffix_exactly_source_end', (1,), -1, 0, {}, 'a', 1, 1, 3, False),
)


def main():
    for row in CASES:
        name, body, left, right, assigned, text, lo, hi, width, expected = row
        got = both_halves(body, left, right, assigned, text, lo, hi, width)
        if got != expected:
            raise AssertionError(f'{name}: expected {expected}, got {got}')
    print(f'PASS: {len(CASES)} fixed synthetic cases')


if __name__ == '__main__':
    main()
