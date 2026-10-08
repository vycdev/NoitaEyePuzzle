"""Exhaustive tiny and full-size synthetic controls; no project data access."""
from __future__ import annotations

import itertools
import json
import random
from pathlib import Path

import global_singleton_gate as gate

ROOT = Path(__file__).resolve().parent
MENU = json.loads((ROOT / "frozen_menu.json").read_text(encoding="utf-8"))
LENGTHS = tuple(MENU["full_size_lengths"])
PERMS = (
    (0, 1, 2), (0, 2, 1), (1, 0, 2),
    (1, 2, 0), (2, 0, 1), (2, 1, 0),
)


def digits(value: int) -> tuple[int, int, int]:
    return value // 25, (value // 5) % 5, value % 5


def encode(triple: tuple[int, int, int] | list[int]) -> int:
    return 25 * triple[0] + 5 * triple[1] + triple[2]


def tiny_bodies() -> list[list[int]]:
    return [[(17 * b + 29 * i + 7 * b * i + i * i) % 125
             for i in range(length)]
            for b, length in enumerate(MENU["tiny"]["lengths"])]


def literal_global(bodies: list[list[int]], order: tuple[int, ...] | list[int],
                   axes: tuple[int, ...] | list[int], width: int) -> dict:
    """Independent digit-coordinate replay and singleton dependency grouping."""
    flat_digits: list[int] = []
    digit_owners: list[int] = []
    prefix_tokens = {}
    token_prefix = 0
    for body_index in order:
        prefix_tokens[body_index] = token_prefix
        perm = PERMS[axes[body_index]]
        for value in bodies[body_index]:
            d = digits(value)
            flat_digits.extend((d[perm[0]], d[perm[1]], d[perm[2]]))
            digit_owners.extend((body_index, body_index, body_index))
        token_prefix += len(bodies[body_index])

    complete_count = len(flat_digits) // (3 * width)
    output_values: list[int] = []
    singleton_symbols = {body: set() for body in range(len(bodies))}
    singleton_output_count = {body: 0 for body in range(len(bodies))}
    crossing_block_singleton_count = {body: 0 for body in range(len(bodies))}
    for block_index in range(complete_count):
        block_start = 3 * width * block_index
        for column in range(width):
            q0 = block_start + column
            q1 = block_start + width + column
            q2 = block_start + 2 * width + column
            value = 25 * flat_digits[q0] + 5 * flat_digits[q1] + flat_digits[q2]
            output_values.append(value)
            owner0, owner1, owner2 = digit_owners[q0], digit_owners[q1], digit_owners[q2]
            if owner0 == owner1 == owner2:
                body = owner0
                singleton_symbols[body].add(value)
                singleton_output_count[body] += 1
                start_digit = 3 * prefix_tokens[body]
                end_digit = start_digit + 3 * len(bodies[body])
                if block_start < start_digit or block_start + 3 * width > end_digit:
                    crossing_block_singleton_count[body] += 1
    return {
        "outputs": output_values,
        "singleton_symbols": singleton_symbols,
        "singleton_output_count": singleton_output_count,
        "crossing_block_singleton_count": crossing_block_singleton_count,
        "prefix_tokens": prefix_tokens,
        "complete_blocks": complete_count,
    }


def order_singleton_bound(bodies: list[list[int]], order: tuple[int, ...], width: int,
                          factors: list[dict[int, dict]]) -> int:
    prefix = 0
    bound = 0
    for body in order:
        bound = max(bound, factors[body][prefix]["min_support"])
        prefix += len(bodies[body])
    return bound


def tiny_exhaustive() -> dict:
    bodies = tiny_bodies()
    widths = tuple(MENU["tiny"]["widths"])
    orders = tuple(itertools.permutations(range(len(bodies))))
    axis_assignments = tuple(itertools.product(range(6), repeat=len(bodies)))
    results = []
    for width in widths:
        factors = gate.factor_cache(bodies, width)
        dp_bound, dp_order, dp_witness = gate.minimize_over_orders(
            [len(body) for body in bodies], width, factors)
        all_order_bounds = []
        exact_min_global_by_order = []
        cross_hits = 0
        singleton_groups_compared = 0
        axis_order_pairs = 0
        for order in orders:
            factor_bound = order_singleton_bound(bodies, order, width, factors)
            literal_global_min = 10**9
            for axes in axis_assignments:
                replay = literal_global(bodies, order, axes, width)
                literal_global_min = min(literal_global_min, len(set(replay["outputs"])))
                prefix = 0
                for body in order:
                    factor_symbols = factors[body][prefix]["support_symbols_by_axis"][axes[body]]
                    literal_symbols = sorted(replay["singleton_symbols"][body])
                    assert factor_symbols == literal_symbols, (
                        width, order, axes, body, factor_symbols, literal_symbols)
                    singleton_groups_compared += 1
                    cross_hits += replay["crossing_block_singleton_count"][body]
                    prefix += len(bodies[body])
                assert factor_bound <= len(set(replay["outputs"]))
                axis_order_pairs += 1
            all_order_bounds.append(factor_bound)
            exact_min_global_by_order.append(literal_global_min)
        exhaustive_min_singleton = min(all_order_bounds)
        assert dp_bound == exhaustive_min_singleton
        assert order_singleton_bound(bodies, tuple(dp_order), width, factors) == dp_bound
        assert dp_bound <= min(exact_min_global_by_order)
        crossing_check = width in (5, 7)
        if crossing_check:
            assert cross_hits > 0
        results.append({
            "B": width,
            "orders_exhausted": len(orders),
            "axes_exhausted_per_order": len(axis_assignments),
            "order_axis_pairs": axis_order_pairs,
            "literal_singleton_group_comparisons": singleton_groups_compared,
            "literal_crossing_block_singleton_events_seen": cross_hits,
            "crossing_block_case_expected": crossing_check,
            "complete_blocks_per_order": sum(len(body) for body in bodies) // width,
            "ignored_tail_tokens": sum(len(body) for body in bodies) % width,
            "dp_bound": dp_bound,
            "exhaustive_minimum_over_orders": exhaustive_min_singleton,
            "minimizing_order_zero_based": dp_order,
            "minimum_exact_global_support_over_orders_and_axes": min(exact_min_global_by_order),
            "bound_le_exact_global_support": True,
        })
    return {"status": "PASS", "width_results": results}


def shuffled_codebook(rng: random.Random, count: int) -> tuple[list[int], list[int]]:
    codebook = rng.sample(range(125), 30)
    plaintext = list(codebook)
    plaintext.extend(rng.choice(codebook) for _ in range(count - len(codebook)))
    rng.shuffle(plaintext)
    return codebook, plaintext


def inverse_global_blocks(plaintext: list[int], width: int,
                          tail_digits: list[int]) -> list[tuple[int, int, int]]:
    assert len(plaintext) % width == 0
    flat: list[int] = []
    for start in range(0, len(plaintext), width):
        block_digits = [digits(value) for value in plaintext[start : start + width]]
        for slot in range(3):
            flat.extend(block_digits[column][slot] for column in range(width))
    flat.extend(tail_digits)
    assert len(flat) % 3 == 0
    return [tuple(flat[i : i + 3]) for i in range(0, len(flat), 3)]


def make_positive(seed: int, width: int) -> tuple[list[list[int]], list[int], list[int], list[int], list[int]]:
    rng = random.Random(seed)
    total = sum(LENGTHS)
    complete_tokens = (total // width) * width
    codebook, plaintext = shuffled_codebook(rng, complete_tokens)
    tail = [rng.randrange(5) for _ in range(3 * (total - complete_tokens))]
    transformed_tokens = inverse_global_blocks(plaintext, width, tail)
    order = list(range(len(LENGTHS)))
    rng.shuffle(order)
    axes = [rng.randrange(6) for _ in LENGTHS]
    bodies: list[list[int] | None] = [None] * len(LENGTHS)
    cursor = 0
    for body_index in order:
        segment = transformed_tokens[cursor : cursor + LENGTHS[body_index]]
        cursor += LENGTHS[body_index]
        perm = PERMS[axes[body_index]]
        original_symbols = []
        for transformed in segment:
            original_digits = [0, 0, 0]
            for slot in range(3):
                original_digits[perm[slot]] = transformed[slot]
            original_symbols.append(encode(original_digits))
        bodies[body_index] = original_symbols
    assert cursor == total and all(body is not None for body in bodies)
    return [body for body in bodies if body is not None], order, axes, codebook, plaintext


def literal_decoder(bodies: list[list[int]], order: list[int], axes: list[int],
                    width: int) -> list[int]:
    flat = []
    for body in order:
        perm = PERMS[axes[body]]
        for value in bodies[body]:
            d = (value // 25, (value // 5) % 5, value % 5)
            flat.extend((d[perm[0]], d[perm[1]], d[perm[2]]))
    full = (len(flat) // (3 * width)) * (3 * width)
    outputs = []
    for start in range(0, full, 3 * width):
        row0 = flat[start : start + width]
        row1 = flat[start + width : start + 2 * width]
        row2 = flat[start + 2 * width : start + 3 * width]
        for column in range(width):
            outputs.append(25 * row0[column] + 5 * row1[column] + row2[column])
    return outputs


def full_size_positives() -> list[dict]:
    rows = []
    for item in MENU["positive_controls"]:
        bodies, order, axes, codebook, expected_plaintext = make_positive(
            item["seed"], item["width"])
        literal = literal_decoder(bodies, order, axes, item["width"])
        assert literal == expected_plaintext
        assert len(codebook) == item["output_codebook_size"]
        result = gate.screen(bodies, item["width"])
        assert result["order_min_bound"] <= len(codebook)
        rows.append({
            "name": item["name"],
            "seed": item["seed"],
            "B": item["width"],
            "body_lengths": [len(body) for body in bodies],
            "planted_order_zero_based": order,
            "planted_axes_by_body": axes,
            "output_codebook_size": len(codebook),
            "complete_outputs": len(expected_plaintext),
            "ignored_incomplete_tail_tokens": sum(LENGTHS) - len(expected_plaintext),
            "literal_global_roundtrip": "PASS",
            "order_min_bound": result["order_min_bound"],
            "bound_le_codebook_size": True,
            "minimizing_order_zero_based": result["minimizing_order_zero_based"],
            "minimizing_order_witness": result["minimizing_order_witness"],
            "factor_prefix_counts_by_body": result["factor_prefix_counts_by_body"],
        })
    return rows


def iid_nulls() -> list[dict]:
    rows = []
    for item in MENU["null_controls"]:
        rng = random.Random(item["seed"])
        values = [rng.randrange(125) for _ in range(sum(LENGTHS))]
        bodies = []
        cursor = 0
        for length in LENGTHS:
            bodies.append(values[cursor : cursor + length])
            cursor += length
        width_results = []
        for width in (control["width"] for control in MENU["positive_controls"]):
            result = gate.screen(bodies, width)
            width_results.append({
                "B": width,
                "order_min_bound": result["order_min_bound"],
                "exceeds_cap_30": result["order_min_bound"] > MENU["cap"],
                "minimizing_order_zero_based": result["minimizing_order_zero_based"],
                "minimizing_order_witness": result["minimizing_order_witness"],
            })
        rows.append({
            "name": item["name"],
            "seed": item["seed"],
            "width_results": width_results,
        })
    return rows


def main() -> None:
    tiny = tiny_exhaustive()
    positives = full_size_positives()
    nulls = iid_nulls()
    result = {
        "status": "PASS",
        "data_scope": "synthetic only; no project data read",
        "menu": MENU,
        "tiny_exhaustive_literal_controls": tiny,
        "full_size_positives": positives,
        "matched_iid_nulls": nulls,
        "interpretation": "Positive bounds must be <=30; null bound>30 rejects only that frozen iid synthetic case. A bound<=30 is inconclusive. No actual-data claim is made.",
    }
    (ROOT / "CONTROL_RESULTS.json").write_text(
        json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "status": result["status"],
        "tiny": tiny["width_results"],
        "positive_bounds": [{"name": row["name"], "B": row["B"],
                             "bound": row["order_min_bound"]} for row in positives],
        "null_bounds": [{"name": row["name"], "bounds": [
            item["order_min_bound"] for item in row["width_results"]]} for row in nulls],
    }, indent=2))


if __name__ == "__main__":
    main()
