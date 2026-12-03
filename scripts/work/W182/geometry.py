"""Verify the registered-copy displacement obstruction for period-16 routes."""

import csv
import math
import time
from collections import Counter
from itertools import permutations

from routes import EQUAL, UNEQUAL
from screen import CSV, ATLAS, NOTE, RESULTS, read_atlas, write_json, pin


def column_tape(length, heights, order):
    """Emit source indices after filling the physical lanes."""
    tape = []
    for base in range(0, length, 16):
        source = iter(range(base, min(base + 16, length)))
        lanes = [[] for _ in heights]
        for r in range(max(heights)):
            for c, height in enumerate(heights):
                if r < height:
                    value = next(source, None)
                    if value is not None:
                        lanes[c].append(value)
        tape.extend(value for c in order for value in lanes[c])
    return tape


def formula_tape(length, heights, order):
    if order is None:
        return list(range(length))
    one_block = [
        sum(min(r, height) for height in heights) + sum(heights[k] > r for k in range(c))
        for c in order for r in range(heights[c])
    ]
    return [base + cell for base in range(0, length, 16)
            for cell in one_block if base + cell < length]


def tiny_theorem():
    tested = 0
    counts = []
    for m in range(2, 9):
        offsets = [d for d in range(1 - m, m) if d]
        exact = Counter()
        for permutation in permutations(range(m)):
            tape = tuple(base + r for base in range(0, 4 * m, m) for r in permutation)
            correction = [r - i for i, r in enumerate(permutation)]
            for d in offsets:
                # Direct comparisons in two physical blocks, with an unaligned start.
                differences = {tape[i + d] - tape[i] for i in range(m + 1, 2 * m + 1)}
                g = math.gcd(m, d)
                periodic = all(correction[i] == correction[i % g] for i in range(m))
                assert (len(differences) == 1) == periodic
                assert len(differences) != 1 or differences == {d}
                exact[d] += periodic
                tested += 1
        assert all(exact[d] == math.factorial(math.gcd(m, d)) for d in offsets)
        counts.append([m, sorted(exact.items())])
    return {"permutation_offset_checks": tested, "counts_by_period": counts}


def main():
    start = time.perf_counter()
    assert "## Follow-up 1 as fixed before running" in NOTE.read_text(encoding="utf-8")
    tiny = tiny_theorem()
    menu = [("identity", (), None)]
    for family, heights in (("equal", EQUAL), ("unequal", UNEQUAL)):
        menu.extend((family, heights, order) for order in permutations(range(4)))
    assert len(menu) == 49
    for _, heights, order in menu:
        for tail in range(16):
            length = 96 + tail
            tape = formula_tape(length, heights, order)
            reference = list(range(length)) if order is None else column_tape(length, heights, order)
            assert tape == reference and sorted(tape) == list(range(length))
    # This stage needs only lengths and the registered coordinates.
    with CSV.open(encoding="utf-8", newline="") as stream:
        lengths = Counter(row["message"][0].upper() + row["message"][-1]
                          for row in csv.DictReader(stream))
    for panel in lengths:
        lengths[panel] -= 1
    rows = read_atlas()
    support = {}
    theorem = {}
    for passage, a, p, b, q in rows:
        d = q.start - p.start
        assert p.stop <= lengths[a] // 16 * 16 and q.stop <= lengths[b] // 16 * 16
        assert {i % 16 for i in p} == {j % 16 for j in q} == set(range(16))
        g = math.gcd(16, d)
        theorem[passage] = {
            "offset": d, "gcd": g, "period16_compatible_maps": math.factorial(g),
        }
        support[passage] = {}
        for family, heights, order in menu:
            tape_a = formula_tape(lengths[a], heights, order)
            tape_b = formula_tape(lengths[b], heights, order)
            if order is not None:
                assert tape_a == column_tape(lengths[a], heights, order)
                assert tape_b == column_tape(lengths[b], heights, order)
            differences = [tape_b[j] - tape_a[i] for i, j in zip(p, q)]
            corrections = [value - i for i, value in enumerate(tape_a[:16])]
            assert len(set(differences)) != 1 or set(differences) == {d}
            assert (len(set(differences)) == 1) == all(
                correction == corrections[i % g] for i, correction in enumerate(corrections)
            )
            label = family if order is None else f"{family}/" + "".join(str(c) for c in order)
            support[passage][label] = differences.count(d)
    receipt = {
        "command": "python3 -B scripts/work/W182/geometry.py",
        "inputs": [pin(CSV), pin(ATLAS)],
        "tiny": tiny, "tail_maps": len(menu) * 16, "body_lengths": dict(lengths),
        "theorem_by_passage": theorem, "raw_offset_support": support,
        "elapsed_seconds": time.perf_counter() - start,
    }
    write_json(RESULTS / "geometry.json", receipt)
    print(tiny["permutation_offset_checks"], "tiny permutation–offset checks")
    for passage, _, p, _, _ in rows:
        full = [label for label, count in support[passage].items() if count == len(p)]
        best_routed = max(count for label, count in support[passage].items() if label != "identity")
        print(passage, theorem[passage], "surviving", full, "best routed", best_routed, "/", len(p))
    print(f"{receipt['elapsed_seconds']:.3f} seconds")


if __name__ == "__main__":
    main()
