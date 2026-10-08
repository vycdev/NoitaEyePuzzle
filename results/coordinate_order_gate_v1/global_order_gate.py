"""Order-independent necessary support bound for global coordinate blocks.

Input labels are base-5 triples encoded as integers 0..124. The checker reads
only the JSON file passed on its command line; this module has no project-data
lookup or implicit input path.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

PERMS: tuple[tuple[int, int, int], ...] = (
    (0, 1, 2), (0, 2, 1), (1, 0, 2),
    (1, 2, 0), (2, 0, 1), (2, 1, 0),
)


def _digits(value: int) -> tuple[int, int, int]:
    return value // 25, (value // 5) % 5, value % 5


def _validate(bodies: list[list[int]], width: int) -> None:
    if not isinstance(bodies, list) or not 1 <= len(bodies) <= 8:
        raise ValueError("bodies must be a list containing 1..8 bodies")
    if not isinstance(width, int) or isinstance(width, bool) or width < 1:
        raise ValueError("width must be a positive integer")
    for bi, body in enumerate(bodies):
        if not isinstance(body, list) or not body:
            raise ValueError(f"body {bi} must be a nonempty list")
        for ti, value in enumerate(body):
            if not isinstance(value, int) or isinstance(value, bool) or not 0 <= value <= 124:
                raise ValueError(f"body {bi}, token {ti}: label must be an integer in 0..124")


def factor_cache(bodies: list[list[int]], width: int) -> list[list[dict[str, int]]]:
    """Build f[body][prefix_residue] by visiting each local window once/axis.

    For a body prefix residue r, only width-token windows starting at local
    offsets t with (r+t) mod width == 0 are wholly inside that body. Each such
    output contributes to the body's singleton dependency group. The cache
    stores its minimum support over the body's six possible digit-slot axes.
    """
    all_factors: list[list[dict[str, int]]] = []
    for body in bodies:
        supports: list[list[set[int]]] = [
            [set() for _ in PERMS] for _ in range(width)
        ]
        body_digits = [_digits(value) for value in body]
        for axis, perm in enumerate(PERMS):
            # One flattened, already-axis-transformed digit stream per axis.
            stream: list[int] = []
            for triple in body_digits:
                stream.extend((triple[perm[0]], triple[perm[1]], triple[perm[2]]))
            for local_start in range(max(0, len(body) - width + 1)):
                residue = (-local_start) % width
                base = 3 * local_start
                target = supports[residue][axis]
                for column in range(width):
                    a = stream[base + column]
                    b = stream[base + width + column]
                    c = stream[base + 2 * width + column]
                    target.add(25 * a + 5 * b + c)
        body_factors: list[dict[str, int]] = []
        for residue in range(width):
            counts = [len(supports[residue][axis]) for axis in range(len(PERMS))]
            best_axis = min(range(len(PERMS)), key=lambda axis: (counts[axis], axis))
            body_factors.append({
                "prefix_residue": residue,
                "min_support": counts[best_axis],
                "min_axis": best_axis,
            })
        all_factors.append(body_factors)
    return all_factors


def minimize_over_orders(
    body_lengths: list[int], width: int, factors: list[list[dict[str, int]]]
) -> tuple[int, list[int], list[dict[str, int]]]:
    """Exact bottleneck DP over all body orders, returning one minimizer."""
    count = len(body_lengths)
    state_count = 1 << count
    prefix_length = [0] * state_count
    for mask in range(1, state_count):
        low = mask & -mask
        body = low.bit_length() - 1
        prefix_length[mask] = prefix_length[mask ^ low] + body_lengths[body]

    # Each entry is (best bottleneck, lexicographically first order attaining it).
    best: list[tuple[int, tuple[int, ...]] | None] = [None] * state_count
    best[0] = (0, ())
    for mask in range(state_count):
        current = best[mask]
        if current is None:
            continue
        current_bound, current_order = current
        residue = prefix_length[mask] % width
        for body in range(count):
            bit = 1 << body
            if mask & bit:
                continue
            candidate_bound = max(current_bound, factors[body][residue]["min_support"])
            candidate_order = current_order + (body,)
            next_mask = mask | bit
            incumbent = best[next_mask]
            if incumbent is None or (candidate_bound, candidate_order) < incumbent:
                best[next_mask] = (candidate_bound, candidate_order)

    final = best[-1]
    if final is None:
        raise AssertionError("subset DP failed to reach the full body set")
    bound, order = final
    prefix = 0
    witnesses = []
    for body in order:
        residue = prefix % width
        factor = factors[body][residue]
        witnesses.append({
            "body_index": body,
            "prefix_residue": residue,
            "min_support": factor["min_support"],
            "min_axis": factor["min_axis"],
        })
        prefix += body_lengths[body]
    if max((item["min_support"] for item in witnesses), default=0) != bound:
        raise AssertionError("minimizing-order witness does not attain DP bound")
    return bound, list(order), witnesses


def screen(bodies: list[list[int]], width: int) -> dict[str, Any]:
    """Return the exact order-minimum of a necessary singleton-group bound."""
    _validate(bodies, width)
    lengths = [len(body) for body in bodies]
    factors = factor_cache(bodies, width)
    bound, order, witness = minimize_over_orders(lengths, width, factors)
    return {
        "status": "computed",
        "scope": "necessary singleton-body-group support bound; all body orders",
        "body_count": len(bodies),
        "body_lengths": lengths,
        "width": width,
        "order_min_bound": bound,
        "minimizing_order_zero_based": order,
        "minimizing_order_witness": witness,
        "factor_cache": [
            [dict(item) for item in body_factors] for body_factors in factors
        ],
        "interpretation": "A codebook cap below order_min_bound is excluded for every body order under the declared forward phase-zero model. A bound at or below the cap is inconclusive.",
        "full_global_bound_claimed": False,
    }


def main(argv: list[str]) -> int:
    if len(argv) != 3:
        print("usage: global_order_gate.py INPUT.json OUTPUT.json", file=sys.stderr)
        return 2
    input_path, output_path = map(Path, argv[1:])
    payload = json.loads(input_path.read_text(encoding="utf-8"))
    result = screen(payload["bodies"], payload["width"])
    output_path.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "width": result["width"],
        "order_min_bound": result["order_min_bound"],
        "minimizing_order_zero_based": result["minimizing_order_zero_based"],
    }, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
