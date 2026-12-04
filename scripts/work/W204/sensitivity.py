"""Relax equality premises on the frozen pair and plant matched alternatives."""

import argparse
import json
from pathlib import Path
from random import Random
from time import perf_counter

from family import analyze


DEGREE = 83
SEED = 20420261204
PACKETS = 48
DRAW_LIMIT = 4096
KERNEL = (0, 1, 2, 3, 4, 3, 5, 6, 7, 8, 9, 10, 11, 0)
SWAP = (6, 7)


def pattern(values):
    codes = {}
    return tuple(codes.setdefault(value, len(codes)) for value in values)


def minimizing_drops(compatible):
    best = len(compatible)
    minima = []
    for keep in range(1 << len(compatible)):
        used = [i for i in range(len(compatible)) if keep & (1 << i)]
        if any(not compatible[i] for i in used):
            continue
        dropped = [i for i in range(len(compatible)) if not keep & (1 << i)]
        if len(dropped) < best:
            best, minima = len(dropped), []
        if len(dropped) == best:
            minima.append(dropped)
    return {"minimum_dropped": best, "minimizing_sets": minima}


def trace_rows(left, right):
    return list(zip(zip(left, left[1:]), zip(right, right[1:])))


def transport(pairs, p):
    edges = list(dict.fromkeys(
        edge
        for (x, y), (u, v) in pairs
        for edge in ((x, u), (y, v))
    ))
    result = analyze(p, edges)
    return {"transport_edges": edges, "C_compatible": result["groups"]["C"],
            "nonidentity_cycle_compatible": (p,) in result.get("compatible_cycle_types", {}).get("C", [])}


def eye_sensitivity(eye):
    paired_moves = [[row["edge"] for row in letter["transitions"]] for letter in eye["letters"]]
    pairs = [((x, y), (u, v)) for (x, y), (u, v) in paired_moves]
    forward = minimizing_drops([x != u or y == v for (x, y), (u, v) in pairs])
    reversible = minimizing_drops([(x == u) == (y == v) for (x, y), (u, v) in pairs])
    cyclic = [
        {"drop": dropped, **transport([pair for i, pair in enumerate(pairs) if i not in dropped], DEGREE)}
        for dropped in reversible["minimizing_sets"]
    ]
    return {"masks": 1 << len(pairs), "forward": forward, "reversible": reversible,
            "common_cyclic_transport": cyclic}


def walk(initial, steps):
    values = [initial]
    for step in steps:
        values.append((values[-1] + step) % DEGREE)
    return values


def packet(rng):
    for attempt in range(1, DRAW_LIMIT + 1):
        labels = rng.sample(range(DEGREE), 13)
        left = [labels[-1]] + [labels[i] for i in KERNEL]
        steps = [(y - x) % DEGREE for x, y in zip(left, left[1:])]
        if len(set(steps)) != len(steps) or 0 in steps:
            continue
        x, y = SWAP
        offset = (steps[x] - steps[y]) % DEGREE
        other_steps = steps.copy()
        other_steps[x], other_steps[y] = other_steps[y], other_steps[x]
        right = walk((left[0] + offset) % DEGREE, other_steps)
        if pattern(right[1:]) != KERNEL:
            continue
        if [i for i, (a, b) in enumerate(zip(left[1:], right[1:])) if a == b] != [x]:
            continue

        spare = next(shift for shift in range(1, DEGREE) if shift not in steps)
        word = list(range(len(steps)))
        changed_word = word.copy()
        changed_word[x], changed_word[y] = changed_word[y], changed_word[x]
        assert walk(left[0], steps) == left
        assert walk(right[0], [steps[a] for a in changed_word]) == right
        assert walk(right[0], other_steps) == right

        return {"attempts": attempt, "traces_with_predecessor": [left, right],
                "one_state_source_ids": [word, changed_word], "one_state_shifts": steps + [spare],
                "two_state_common_source_ids": word, "two_state_shifts_by_track": [
                    steps + [spare], other_steps + [spare]], "two_state_flip_letter": len(steps)}
    raise RuntimeError(f"matched case exhausted {DRAW_LIMIT} draws")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("eye_receipt", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    started = perf_counter()
    eye = json.loads(args.eye_receipt.read_text(encoding="utf-8"))
    rng = Random(SEED)
    packets = [packet(rng) for _ in range(PACKETS)]
    output = {"eye_sensitivity": eye_sensitivity(eye), "synthetic": {"degree": DEGREE, "seed": SEED,
              "packets": packets, "max_draws_per_case": DRAW_LIMIT}}
    output["seconds"] = perf_counter() - started
    args.output.write_text(json.dumps(output, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
