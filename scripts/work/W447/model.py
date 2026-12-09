"""One-swap pair composition and independent chronological card traces."""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts/work/W424"))
from calibrate import emit_physical, emit_trace, inverse, read_trace, utc
from openings import pair_depths, prefixes_from_edges


def index_steps(base, reset, left, right):
    """Yield the two readers, left guard and right glyph in left naming."""
    deck = list(reset)
    delta = list(range(len(base)))
    for x, y in zip(left, right):
        z = delta.index(y)
        shuffled = [deck[site] for site in base]
        guard = shuffled[0]
        left_reader = shuffled.index(x)
        right_reader = shuffled.index(z)
        delta[guard], delta[z] = delta[z], delta[guard]
        delta[guard], delta[x] = delta[x], delta[guard]
        shuffled[0], shuffled[left_reader] = shuffled[left_reader], shuffled[0]
        deck = shuffled
        yield left_reader, right_reader, guard, z, delta, deck


def probe(base, reset, left, right, head_count, first_width):
    assert len(left) == len(right) > head_count + first_width + 1
    steps = list((r, s, g, z) for r, s, g, z, _, _ in index_steps(base, reset, left, right))
    left_reads, right_reads, guards, right_names = zip(*steps)
    branch = head_count + first_width
    misses = tuple(t for t, (r, s) in enumerate(zip(left_reads, right_reads)) if r != s)
    first = (head_count == 0 or 0 in misses) and not any(head_count <= t < branch for t in misses)
    second = branch in misses and not any(t > branch for t in misses)
    return left_reads, right_reads, guards, right_names, misses, (first, second, first and second)


def verify(base, inverse_base, reset, inverse_reset, left, right, head_count, first_width, scored):
    """Replay each target card through earlier individual inverse moves."""
    actual_left = read_trace(inverse_base, inverse_reset, left)
    actual_right = read_trace(inverse_base, inverse_reset, right)
    assert list(scored[0]) == actual_left and list(scored[1]) == actual_right
    assert emit_trace(base, reset, actual_left) == list(left)
    assert emit_trace(base, reset, actual_right) == list(right)
    branch = head_count + first_width
    equal_at = tuple(a == b for a, b in zip(actual_left, actual_right))
    assert scored[4] == tuple(t for t, equal in enumerate(equal_at) if not equal)
    first = all(equal_at[head_count:branch]) and (head_count == 0 or not equal_at[0])
    second = not equal_at[branch] and all(equal_at[branch + 1:])
    assert scored[5] == (first, second, first and second)
