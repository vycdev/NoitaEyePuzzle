"""Finite joint support of the W449 Euler and row-phase constraints."""

import random
import time
from collections import Counter
from itertools import product

from row_phase import SIZE, geometry
from screen import RESULTS, utc, write

PREFIX_CAP = 200_000


def edges(word):
    return Counter(zip(word, word[1:]))


def support(word, bounds, size, deadline):
    target = edges(word)
    first_end = bounds[0][1]
    first = word[:first_end]
    active = target - edges(first)
    options = []
    for left, end in bounds[1:]:
        admissible = []
        for phase in range(size):
            row = tuple((phase + rank) % size for rank in word[left:end])
            needed = edges(row)
            if (end != len(word) or row[-1] == word[-1]) and all(
                    used <= active[key] for key, used in needed.items()):
                admissible.append((row, needed))
        assert any(row == tuple(word[left:end]) for row, _ in admissible)
        options.append(admissible)
    assignment = []
    accepted = []
    visited = 0

    def visit(depth, previous):
        nonlocal visited
        if depth == len(options):
            assert all(count == 0 for count in active.values())
            accepted.append(tuple(assignment))
            return
        for row, needed in options[depth]:
            visited += 1
            if visited > PREFIX_CAP or time.monotonic() > deadline:
                raise TimeoutError(f"joint support cap after {visited} visited prefixes")
            join = previous, row[0]
            if active[join] < 1:
                continue
            active[join] -= 1
            if all(used <= active[key] for key, used in needed.items()):
                active.subtract(needed)
                assignment.append(row[0])
                visit(depth+1, row[-1])
                assignment.pop()
                active.update(needed)
            active[join] += 1

    visit(0, first[-1])
    assert tuple(word[left] for left, _ in bounds[1:]) in accepted
    return accepted, [len(row) for row in options], visited


def brute(word, bounds, size):
    target = edges(word)
    retained = set()
    for offsets in product(range(size), repeat=len(bounds)-1):
        output = word[:bounds[0][1]]
        for (left, end), phase in zip(bounds[1:], offsets):
            output += [(v+phase) % size for v in word[left:end]]
        if output[-1] == word[-1] and edges(output) == target:
            retained.add(tuple(output[left] for left, _ in bounds[1:]))
    return retained


def main():
    start, tick = utc(), time.monotonic()
    deadline = tick + 60
    rng = random.Random(4491517)
    tiny = Counter()
    for k in range(96):
        size = 3 + k % 5
        row_widths = [rng.randint(2, 4) for _ in range(2 + k % 4)]
        bounds = []
        for width in row_widths:
            left = bounds[-1][1] if bounds else 0
            bounds.append((left, left+width))
        word = [rng.randrange(size) for _ in range(bounds[-1][1])]
        actual, _, _ = support(word, bounds, size, deadline)
        assert set(actual) == brute(word, bounds, size)
        tiny[len(actual)] += 1
    receipt = dict(start_utc=start, tiny_cases=96, tiny_support_histogram=tiny, panels=[])
    total = 1
    for name, g in zip(("E1", "W1", "E2", "W2", "E3", "W3", "E4", "W4", "E5"), geometry()):
        try:
            actual, choices, visited = support(g["word"], g["bounds"], SIZE, deadline)
        except TimeoutError as error:
            receipt["panels"].append(dict(panel=name, cap=str(error)))
            total = None
        else:
            receipt["panels"].append(dict(panel=name, available_rotations=choices, visited=visited,
                                          support=len(actual), admitted_row_starts=actual))
            if total is not None:
                total *= len(actual)
    receipt.update(end_utc=utc(), wall_seconds=time.monotonic()-tick, joint_support=total)
    write(RESULTS / "joint.json", receipt)
    print(f"Joint phase support: {total}; {receipt['wall_seconds']:.2f}s", flush=True)


if __name__ == "__main__":
    main()
