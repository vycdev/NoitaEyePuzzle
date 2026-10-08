"""Exhaustive synthetic validation; never reads project data or Eye inputs."""
from __future__ import annotations

import itertools
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
MENU = json.loads((ROOT / "frozen_menu.json").read_text(encoding="utf-8"))
PERMS = tuple(itertools.permutations(range(3)))
LENGTHS = tuple(MENU["synthetic_lengths"])
BODIES = tuple(
    tuple((17 * b + 29 * i + 7 * b * i + i * i) % 125 for i in range(n))
    for b, n in enumerate(LENGTHS)
)


def digits(x: int) -> tuple[int, int, int]:
    return x // 25, (x // 5) % 5, x % 5


def symbol(d: tuple[int, int, int]) -> int:
    return 25 * d[0] + 5 * d[1] + d[2]


def transformed_body(body: tuple[int, ...], axis: int) -> tuple[tuple[int, int, int], ...]:
    p = PERMS[axis]
    return tuple(tuple(digits(x)[p[k]] for k in range(3)) for x in body)


def decode_window(tokens: tuple[tuple[int, int, int], ...]) -> tuple[int, ...]:
    flat = tuple(d for token in tokens for d in token)
    b = len(tokens)
    return tuple(symbol((flat[j], flat[b + j], flat[2 * b + j])) for j in range(b))


def cached_factors(width: int) -> list[list[int]]:
    """Return f[body][prefix residue], minimizing only that body's six axes."""
    factors: list[list[int]] = []
    for body in BODIES:
        by_residue = []
        for residue in range(width):
            supports = []
            for axis in range(6):
                transformed = transformed_body(body, axis)
                outputs = []
                # Global body start is p mod B; local window starts t with p+t=0 mod B.
                first = (-residue) % width
                for start in range(first, len(body) - width + 1, width):
                    outputs.extend(decode_window(transformed[start : start + width]))
                supports.append(len(set(outputs)))
            by_residue.append(min(supports))
        factors.append(by_residue)
    return factors


def solo_for_order(order: tuple[int, ...], width: int, factors: list[list[int]]) -> int:
    prefix = 0
    bound = 0
    for b in order:
        bound = max(bound, factors[b][prefix % width])
        prefix += LENGTHS[b]
    return bound


def dp_min_order(width: int, factors: list[list[int]]) -> int:
    n = len(BODIES)
    full = (1 << n) - 1
    dp = [10**9] * (1 << n)
    dp[0] = 0
    prefix_lengths = [0] * (1 << n)
    for mask in range(1 << n):
        if mask:
            bit = mask & -mask
            b = bit.bit_length() - 1
            prefix_lengths[mask] = prefix_lengths[mask ^ bit] + LENGTHS[b]
        for b in range(n):
            bit = 1 << b
            if mask & bit:
                continue
            next_mask = mask | bit
            candidate = max(dp[mask], factors[b][prefix_lengths[mask] % width])
            if candidate < dp[next_mask]:
                dp[next_mask] = candidate
    return dp[full]


def exact_global_min_support(order: tuple[int, ...], width: int) -> int:
    best = 10**9
    for axes in itertools.product(range(6), repeat=len(BODIES)):
        stream = []
        for b in order:
            stream.extend(transformed_body(BODIES[b], axes[b]))
        outputs = []
        complete = (len(stream) // width) * width
        for start in range(0, complete, width):
            outputs.extend(decode_window(tuple(stream[start : start + width])))
        best = min(best, len(set(outputs)))
    return best


def verify_crossing_exists(order: tuple[int, ...], width: int) -> bool:
    prefix = 0
    boundaries = set()
    for b in order[:-1]:
        prefix += LENGTHS[b]
        boundaries.add(prefix)
    return any(start < boundary < start + width
               for start in range(0, sum(LENGTHS) - width + 1, width)
               for boundary in boundaries)


def main() -> None:
    orders = tuple(itertools.permutations(range(len(BODIES))))
    rows = []
    for width in MENU["widths"]:
        factors = cached_factors(width)
        exhaustive_order_min = min(solo_for_order(o, width, factors) for o in orders)
        subset_dp_min = dp_min_order(width, factors)
        assert subset_dp_min == exhaustive_order_min
        checked_axis_order_pairs = 0
        minimum_exact_global = 10**9
        maximum_solo = 0
        crossing_order_count = 0
        for order in orders:
            if verify_crossing_exists(order, width):
                crossing_order_count += 1
            solo = solo_for_order(order, width, factors)
            maximum_solo = max(maximum_solo, solo)
            exact = exact_global_min_support(order, width)
            assert solo <= exact, (width, order, solo, exact)
            minimum_exact_global = min(minimum_exact_global, exact)
            checked_axis_order_pairs += 6 ** len(BODIES)
        assert crossing_order_count > 0
        rows.append({
            "B": width,
            "orders_exhausted": len(orders),
            "axis_assignments_per_order_exhausted": 6 ** len(BODIES),
            "order_axis_pairs": checked_axis_order_pairs,
            "orders_with_cross_body_windows": crossing_order_count,
            "singleton_DP_min_over_orders": subset_dp_min,
            "exhaustive_min_singleton_bound": exhaustive_order_min,
            "max_singleton_bound_over_orders": maximum_solo,
            "minimum_exact_global_support_over_orders_and_axes": minimum_exact_global,
            "singleton_bound_never_exceeds_exact_global_support": True
        })
    result = {
        "status": "PASS",
        "data_scope": "generated synthetic fixture only",
        "menu": MENU,
        "body_lengths": LENGTHS,
        "permutations": PERMS,
        "width_results": rows,
        "conclusion": "The cached phase-residue factors and subset bottleneck DP exactly reproduce the exhaustive minimum singleton-group bound over all body orders. This bound is no greater than the exact minimum global support for every tested order."
    }
    (ROOT / "SYNTHETIC_CONTROL_RESULT.json").write_text(
        json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": result["status"], "widths": rows}, indent=2))


if __name__ == "__main__":
    main()
