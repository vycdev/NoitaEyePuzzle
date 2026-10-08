"""Order-independent bound from all complete outputs whose 3 sources share a body."""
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


def _reachable_prefixes(body_lengths: list[int], body_index: int) -> list[int]:
    n = len(body_lengths)
    values = set()
    for mask in range(1 << n):
        if mask & (1 << body_index):
            continue
        values.add(sum(body_lengths[j] for j in range(n) if mask & (1 << j)))
    return sorted(values)


def _body_axis_supports(body: list[int], width: int, prefix_tokens: int,
                        total_tokens: int) -> list[set[int]]:
    """Literal singleton dependency support for one body placement and six axes.

    For each complete global block starting at G=3Bk, retain columns j in
    [max(0,A-G), min(B,E-G-2B)); these and only these have all three source
    digits inside the body's interval [A,E), where A=3*prefix_tokens.
    """
    start_digit = 3 * prefix_tokens
    end_digit = start_digit + 3 * len(body)
    complete_blocks = total_tokens // width
    source_digits = [_digits(value) for value in body]
    supports: list[set[int]] = []
    for perm in PERMS:
        local_stream: list[int] = []
        for triple in source_digits:
            local_stream.extend((triple[perm[0]], triple[perm[1]], triple[perm[2]]))
        found: set[int] = set()
        for block_index in range(complete_blocks):
            block_start = 3 * width * block_index
            column_start = max(0, start_digit - block_start)
            column_stop = min(width, end_digit - block_start - 2 * width)
            for column in range(column_start, column_stop):
                i0 = block_start + column - start_digit
                i1 = block_start + width + column - start_digit
                i2 = block_start + 2 * width + column - start_digit
                # The half-open interval formula must place every source in-body.
                if not (0 <= i0 < i1 < i2 < len(local_stream)):
                    raise AssertionError("singleton column escaped the body digit interval")
                found.add(25 * local_stream[i0] + 5 * local_stream[i1] + local_stream[i2])
        supports.append(found)
    return supports


def factor_cache(bodies: list[list[int]], width: int) -> list[dict[int, dict[str, Any]]]:
    """Cache exact singleton-group factors for every reachable body prefix.

    Each (body, prefix digit interval, axis) is visited once. Prefixes are the
    unique sums of subsets of the other body lengths, at most 128 per body.
    """
    lengths = [len(body) for body in bodies]
    total = sum(lengths)
    cache: list[dict[int, dict[str, Any]]] = []
    for body_index, body in enumerate(bodies):
        body_cache: dict[int, dict[str, Any]] = {}
        for prefix_tokens in _reachable_prefixes(lengths, body_index):
            supports = _body_axis_supports(body, width, prefix_tokens, total)
            counts = [len(symbols) for symbols in supports]
            min_axis = min(range(6), key=lambda axis: (counts[axis], axis))
            body_cache[prefix_tokens] = {
                "prefix_tokens": prefix_tokens,
                "start_digit": 3 * prefix_tokens,
                "end_digit": 3 * (prefix_tokens + len(body)),
                "axis_supports": counts,
                "min_support": counts[min_axis],
                "min_axis": min_axis,
                "min_axis_support_symbols": sorted(supports[min_axis]),
                "support_symbols_by_axis": [sorted(symbols) for symbols in supports],
            }
        cache.append(body_cache)
    return cache


def minimize_over_orders(body_lengths: list[int], width: int,
                         factors: list[dict[int, dict[str, Any]]]
                         ) -> tuple[int, list[int], list[dict[str, Any]]]:
    """Exact bottleneck subset DP over every body order."""
    count = len(body_lengths)
    state_count = 1 << count
    prefix_tokens = [0] * state_count
    for mask in range(1, state_count):
        low = mask & -mask
        body = low.bit_length() - 1
        prefix_tokens[mask] = prefix_tokens[mask ^ low] + body_lengths[body]

    best: list[tuple[int, tuple[int, ...]] | None] = [None] * state_count
    best[0] = (0, ())
    for mask in range(state_count):
        current = best[mask]
        if current is None:
            continue
        current_bound, current_order = current
        prefix = prefix_tokens[mask]
        for body in range(count):
            bit = 1 << body
            if mask & bit:
                continue
            candidate_bound = max(current_bound, factors[body][prefix]["min_support"])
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
    witness = []
    for body in order:
        factor = factors[body][prefix]
        witness.append({
            "body_index": body,
            "prefix_tokens": prefix,
            "digit_interval": [3 * prefix, 3 * (prefix + body_lengths[body])],
            "min_support": factor["min_support"],
            "min_axis": factor["min_axis"],
            "min_axis_support_symbols": factor["min_axis_support_symbols"],
        })
        prefix += body_lengths[body]
    if max((row["min_support"] for row in witness), default=0) != bound:
        raise AssertionError("minimizing-order witness does not attain DP bound")
    return bound, list(order), witness


def screen(bodies: list[list[int]], width: int) -> dict[str, Any]:
    _validate(bodies, width)
    lengths = [len(body) for body in bodies]
    factors = factor_cache(bodies, width)
    bound, order, witness = minimize_over_orders(lengths, width, factors)
    return {
        "status": "computed",
        "scope": "necessary support bound from every complete output whose three source digits lie in one body; all body orders",
        "body_count": len(bodies),
        "body_lengths": lengths,
        "total_tokens": sum(lengths),
        "width": width,
        "order_min_bound": bound,
        "minimizing_order_zero_based": order,
        "minimizing_order_witness": witness,
        "factor_cache": [
            {str(prefix): factor for prefix, factor in sorted(body_factors.items())}
            for body_factors in factors
        ],
        "factor_prefix_counts_by_body": [len(body_factors) for body_factors in factors],
        "complete_global_blocks": sum(lengths) // width,
        "singleton_possible_width_ceiling": (3 * max(lengths) - 1) // 2,
        "interpretation": "A cap below order_min_bound is excluded for every body order in this framing. A bound at or below the cap is inconclusive.",
        "full_global_bound_claimed": False,
    }


def main(argv: list[str]) -> int:
    if len(argv) != 3:
        print("usage: global_singleton_gate.py INPUT.json OUTPUT.json", file=sys.stderr)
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
