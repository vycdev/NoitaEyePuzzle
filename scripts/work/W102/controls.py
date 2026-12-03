"""Known-text and exact mechanics controls for W102."""

from itertools import product
import random

import dial
import mechanical


def require_failure(action):
    try:
        action()
    except ValueError:
        return
    raise AssertionError("Expected an illegal encoding")


def edge_controls(ring, direction):
    for implementation in (dial.encode, mechanical.encode):
        require_failure(lambda: implementation([0, 0], ring, direction))
        require_failure(lambda: implementation([83], ring, direction))

    # From the sentinel: first advance 1 or 2 teeth, then go the rest of
    # the outer revolution. Both hit the sentinel at the second emission.
    for distance in (1, 2):
        ciphertext = [ring[(82 + direction * distance) % 83], ring[(82 + direction) % 83]]
        expected = [(83 + direction * distance) % 84, 83]
        assert dial.decode(ciphertext, ring, direction) == expected
        assert mechanical.decode(ciphertext, ring, direction) == expected
        assert (ciphertext[0] == ciphertext[1]) == (distance == 1)

    valid_double = [ring[(82 + direction * 2) % 83]] * 2
    expected = [(83 + direction * 2) % 84, (83 + direction) % 84]
    assert dial.decode(valid_double, ring, direction) == expected
    assert mechanical.decode(valid_double, ring, direction) == expected
    assert dial.encode(expected, ring, direction)[0] == valid_double
    assert mechanical.encode(expected, ring, direction) == valid_double


def draw_text(heldout, lengths, seed):
    rng = random.Random(seed)
    bodies, intervals, proposals = [], [], []
    for length in lengths:
        for attempt in range(1, 4097):
            start = rng.randrange(len(heldout) - length + 1)
            end = start + length
            if any(start < high and end > low for low, high in intervals):
                continue
            body = list(heldout[start:end])
            if any(a == b for a, b in zip(body, body[1:])):
                continue
            bodies.append(body)
            intervals.append((start, end))
            proposals.append(attempt)
            break
        else:
            raise AssertionError("A known-text window exceeded 4,096 proposals")
    return bodies, intervals, proposals


def supplied_reset_controls(ring, direction, lengths):
    rng = random.Random(102084)
    min_gap = len(ring) + 1
    max_cover = 0
    positions_checked = 0
    first_inner = len(ring) // 2
    first_glyph = ring[first_inner]
    for initial_outer in range(len(ring)):
        pooled = set()
        for length in lengths:
            outer = initial_outer
            inner = first_inner
            path = [outer]
            cipher = [first_glyph]
            for _ in range(1, length):
                next_outer = rng.randrange(len(ring) - 1)
                if next_outer >= outer:
                    next_outer += 1
                while outer != next_outer:
                    outer = mechanical.one_tooth(outer, len(ring) + 1, direction)
                    inner = mechanical.one_tooth(inner, len(ring), direction)
                path.append(outer)
                cipher.append(ring[inner])
            steps = dial.cumulative_steps(cipher, ring, direction)
            assert steps == mechanical.cumulative_steps(cipher, ring, direction)
            expected = [(initial_outer + direction * n) % (len(ring) + 1) for n in steps]
            assert expected == path
            pooled.update(n % (len(ring) + 1) for n in steps)
            positions_checked += len(path)
        forbidden = {(len(ring) - direction * n) % (len(ring) + 1) for n in pooled}
        assert initial_outer not in forbidden
        min_gap = min(min_gap, len(ring) + 1 - len(pooled))
        max_cover = max(max_cover, len(pooled))
    return {"initial_positions": len(ring), "min_unseen": min_gap,
            "max_cover": max_cover, "emissions": positions_checked}


def exhaustive_tiny():
    streams = states = rejected = 0
    for width in range(2, 6):
        ring = list(range(width - 1, -1, -1))
        for length in range(1, 6):
            for ciphertext in product(range(width), repeat=length):
                first_inner = ring.index(ciphertext[0])
                for direction in (1, -1):
                    steps = dial.cumulative_steps(ciphertext, ring, direction)
                    assert steps == mechanical.cumulative_steps(ciphertext, ring, direction)
                    predicted = {(width - direction * step) % (width + 1) for step in steps}
                    observed = {width}
                    for outer in range(width):
                        seen = mechanical.decode(ciphertext[1:], ring, direction, outer, first_inner)
                        if width in seen:
                            observed.add(outer)
                        states += 1
                    assert observed == predicted
                    rejected += len(observed) == width + 1
                    streams += 1
    assert rejected > 0
    return {"stream_direction_cases": streams, "nonsentinel_start_states": states,
            "all_starts_rejected": rejected}
