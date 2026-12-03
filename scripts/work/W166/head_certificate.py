"""Localize the equality constraints that rule out the intact place crib."""

import json
import random
import time
from itertools import groupby

from screen import LINES, RESULT_DIR, bodies_from_csv, bodies_from_physical_rows, crib, incidence_crib, letters
from shifted import SHIFTED_LAWS, windows

WIDTHS = (7, 8)
LAGS = range(8, 25)


def equal_runs(packet, lag):
    runs = [sum(1 for _ in group) for body in packet
            for matched, group in groupby(a == b for a, b in zip(body, body[lag:])) if matched]
    return max(runs, default=0), [sum(max(0, length - width + 1) for length in runs) for width in WIDTHS]


def direct_equalities(packet, lag, width):
    return sum(body[start:start + width] == body[start + lag:start + lag + width]
               for body in packet for start in range(len(body) - lag - width + 1))


def exact_prefix_counts(packet, other, pairs):
    direct = []
    for width in range(1, len(pairs) + 1):
        types = len(set(pairs[:width]))
        direct.append(sum(len(set(zip(pairs[:width], labels))) == types for _, labels in windows(packet, width)))

    independent = [0] * len(pairs)
    for body in other:
        for start in range(len(body)):
            bindings = {}
            for i, (pair, glyph) in enumerate(zip(pairs, body[start:])):
                if bindings.setdefault(pair, glyph) != glyph:
                    break
                independent[i] += 1
    assert direct == independent
    return {
        "first_impossible_width": next((i for i, count in enumerate(direct, 1) if count == 0), None),
        "width_counts": [{"width": width, "windows": sum(len(body) - width + 1 for body in packet),
                          "compatible": count} for width, count in enumerate(direct, 1)],
    }


def run():
    start = time.perf_counter()
    rng = random.Random(166051)
    for lag in LAGS:
        for index, width in enumerate(WIDTHS):
            unique = tuple(rng.sample(range(83), lag))
            packet = (unique + unique[:width],)
            maximum, counts = equal_runs(packet, lag)
            assert maximum == width and counts[index] == direct_equalities(packet, lag, width) == 1

    packet = bodies_from_csv(with_frame=True)
    other = bodies_from_physical_rows(with_frame=True)
    assert packet == other
    head = []
    for lag in LAGS:
        maximum, counts = equal_runs(packet, lag)
        assert counts == [direct_equalities(other, lag, width) for width in WIDTHS]
        assert direct_equalities(other, lag, maximum + 1) == 0
        if maximum:
            assert direct_equalities(other, lag, maximum) > 0
        head.append({"lag": lag, "longest_equal_run": maximum, "matches_7": counts[0], "matches_8": counts[1]})

    prefix = {}
    lines = tuple(map(letters, LINES))
    for law in SHIFTED_LAWS:
        pairs = crib(lines, law).training
        assert pairs == incidence_crib(lines, law).training
        prefix[law] = exact_prefix_counts(packet, other, pairs)
    output = {"head": head, "training_prefix": prefix, "seed": 166051, "positive_controls": 34,
              "wall_seconds": time.perf_counter() - start}
    (RESULT_DIR / "head_certificate.json").write_text(json.dumps(output, indent=2) + "\n")
    print(json.dumps({"head": head, "first_impossible_widths":
                      {law: result["first_impossible_width"] for law, result in prefix.items()},
                      "wall_seconds": output["wall_seconds"]}, indent=2))


if __name__ == "__main__":
    run()
