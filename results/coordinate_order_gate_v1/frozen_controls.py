"""Frozen synthetic controls for the order-independent singleton factor gate."""
from __future__ import annotations

import importlib.util
import itertools
import json
import random
from pathlib import Path

import global_order_gate as gate

ROOT = Path(__file__).resolve().parent
MENU = json.loads((ROOT / "frozen_menu.json").read_text(encoding="utf-8"))
LENGTHS = tuple(MENU["full_size_body_lengths"])
PERMS = (
    (0, 1, 2), (0, 2, 1), (1, 0, 2),
    (1, 2, 0), (2, 0, 1), (2, 1, 0),
)
PREVIOUS_PATH = ROOT.parent / "coordinate_order_design_v1" / "frozen_synthetic_controls.py"
SPEC = importlib.util.spec_from_file_location("frozen_tiny_independent", PREVIOUS_PATH)
if SPEC is None or SPEC.loader is None:
    raise RuntimeError("could not load the previously frozen tiny independent control")
PREVIOUS = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(PREVIOUS)


def digits(value: int) -> tuple[int, int, int]:
    return value // 25, (value // 5) % 5, value % 5


def encode(d: tuple[int, int, int] | list[int]) -> int:
    return 25 * d[0] + 5 * d[1] + d[2]


def load_tiny_bodies() -> list[list[int]]:
    return [[(17 * b + 29 * i + 7 * b * i + i * i) % 125
             for i in range(length)]
            for b, length in enumerate((5, 6, 7, 4))]


def validate_tiny_against_independent() -> dict:
    bodies = load_tiny_bodies()
    widths = (2, 3, 4, 5)
    orders = tuple(itertools.permutations(range(4)))
    rows = []
    for width in widths:
        independent_factors = PREVIOUS.cached_factors(width)
        generic_factors = gate.factor_cache(bodies, width)
        generic_values = [[item["min_support"] for item in row]
                          for row in generic_factors]
        assert generic_values == independent_factors, (width, generic_values,
                                                       independent_factors)
        independent_dp = PREVIOUS.dp_min_order(width, independent_factors)
        exhaustive = min(PREVIOUS.solo_for_order(order, width, independent_factors)
                         for order in orders)
        generic_dp, order_witness, witness_rows = gate.minimize_over_orders(
            [len(body) for body in bodies], width, generic_factors)
        assert generic_dp == independent_dp == exhaustive
        assert PREVIOUS.solo_for_order(tuple(order_witness), width,
                                       independent_factors) == generic_dp
        assert max(row["min_support"] for row in witness_rows) == generic_dp
        rows.append({
            "B": width,
            "independent_factor_matrix_match": True,
            "generic_dp_bound": generic_dp,
            "frozen_independent_dp_bound": independent_dp,
            "exhaustive_minimum_over_24_orders": exhaustive,
            "minimizing_order_zero_based": order_witness,
            "orders_compared": len(orders),
        })
    return {"status": "PASS", "width_results": rows}


def shuffled_codebook(rng: random.Random, count: int) -> tuple[list[int], list[int]]:
    codebook = rng.sample(range(125), 30)
    plaintext = list(codebook)
    plaintext.extend(rng.choice(codebook) for _ in range(count - len(codebook)))
    rng.shuffle(plaintext)
    return codebook, plaintext


def inverse_global_blocks(plaintext: list[int], width: int,
                          tail_digits: list[int]) -> list[tuple[int, int, int]]:
    if len(plaintext) % width:
        raise ValueError("plaintext control must contain complete width-B blocks")
    flat: list[int] = []
    for start in range(0, len(plaintext), width):
        block = plaintext[start : start + width]
        block_digits = [digits(value) for value in block]
        for slot in range(3):
            flat.extend(block_digits[j][slot] for j in range(width))
    flat.extend(tail_digits)
    if len(flat) % 3:
        raise AssertionError("synthetic global digit stream is not token aligned")
    return [tuple(flat[pos : pos + 3]) for pos in range(0, len(flat), 3)]


def make_positive(seed: int, width: int) -> tuple[list[list[int]], list[int], list[int], list[int], int]:
    rng = random.Random(seed)
    total = sum(LENGTHS)
    complete_tokens = (total // width) * width
    codebook, plaintext = shuffled_codebook(rng, complete_tokens)
    tail_token_count = total - complete_tokens
    tail_digits = [rng.randrange(5) for _ in range(3 * tail_token_count)]
    transformed_tokens = inverse_global_blocks(plaintext, width, tail_digits)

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
            for transformed_slot in range(3):
                original_digits[perm[transformed_slot]] = transformed[transformed_slot]
            original_symbols.append(encode(original_digits))
        bodies[body_index] = original_symbols
    if cursor != total or any(body is None for body in bodies):
        raise AssertionError("positive body split failed")
    return [body for body in bodies if body is not None], order, axes, codebook, len(plaintext)


def literal_decode(bodies: list[list[int]], order: list[int], axes: list[int],
                   width: int) -> list[int]:
    """Independent literal row-split/column-zip replay for synthetic positives."""
    digit_stream: list[int] = []
    for body_index in order:
        for value in bodies[body_index]:
            original = [value // 25, (value // 5) % 5, value % 5]
            axis = PERMS[axes[body_index]]
            digit_stream.append(original[axis[0]])
            digit_stream.append(original[axis[1]])
            digit_stream.append(original[axis[2]])
    complete_digits = (len(digit_stream) // (3 * width)) * (3 * width)
    decoded = []
    for start in range(0, complete_digits, 3 * width):
        first_row = digit_stream[start : start + width]
        second_row = digit_stream[start + width : start + 2 * width]
        third_row = digit_stream[start + 2 * width : start + 3 * width]
        for column in range(width):
            decoded.append(25 * first_row[column]
                           + 5 * second_row[column]
                           + third_row[column])
    return decoded


def run_positives() -> list[dict]:
    rows = []
    for item in MENU["positive_controls"]:
        bodies, order, axes, codebook, expected_count = make_positive(
            item["seed"], item["width"])
        # Recover the expected serialized plaintext sequence directly from the
        # frozen seed recipe, independently of the inverse body split.
        rng = random.Random(item["seed"])
        expected_codebook, expected_plaintext = shuffled_codebook(
            rng, expected_count)
        assert expected_codebook == codebook
        literal = literal_decode(bodies, order, axes, item["width"])
        assert literal == expected_plaintext
        result = gate.screen(bodies, item["width"])
        assert result["order_min_bound"] <= item["output_codebook_size"]
        rows.append({
            "name": item["name"],
            "seed": item["seed"],
            "B": item["width"],
            "body_lengths": [len(body) for body in bodies],
            "planted_order_zero_based": order,
            "planted_axes_by_body": axes,
            "output_codebook_size": len(codebook),
            "complete_outputs": expected_count,
            "incomplete_tail_tokens_ignored": sum(LENGTHS) - expected_count,
            "literal_full_global_roundtrip": "PASS",
            "checker_order_min_bound": result["order_min_bound"],
            "bound_le_codebook_size": True,
            "minimizing_order_zero_based": result["minimizing_order_zero_based"],
        })
    return rows


def run_nulls() -> list[dict]:
    rows = []
    for item in MENU["null_controls"]:
        rng = random.Random(item["seed"])
        flat = [rng.randrange(125) for _ in range(sum(LENGTHS))]
        bodies = []
        cursor = 0
        for length in LENGTHS:
            bodies.append(flat[cursor : cursor + length])
            cursor += length
        width_rows = []
        for width in MENU["widths"]:
            result = gate.screen(bodies, width)
            width_rows.append({
                "B": width,
                "order_min_bound": result["order_min_bound"],
                "exceeds_cap_30": result["order_min_bound"] > MENU["cap"],
                "minimizing_order_zero_based": result["minimizing_order_zero_based"],
            })
        rows.append({
            "name": item["name"],
            "seed": item["seed"],
            "sampling": "914 independent uniform draws from 0..124",
            "width_results": width_rows,
        })
    return rows


def main() -> None:
    result = {
        "status": "PASS",
        "data_scope": "synthetic only; no actual data read",
        "menu": MENU,
        "tiny_independent_comparison": validate_tiny_against_independent(),
        "full_size_positives": run_positives(),
        "iid_nulls": run_nulls(),
        "interpretation": "Positive round trips and bound<=30 validate the necessary bound on planted encoders. Null results describe only this frozen synthetic menu; bound<=30 is inconclusive, and bound>30 is a scoped synthetic exclusion.",
    }
    (ROOT / "CONTROL_RESULTS.json").write_text(
        json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "status": result["status"],
        "tiny": result["tiny_independent_comparison"]["width_results"],
        "positives": result["full_size_positives"],
        "null_bounds": [{"name": row["name"], "width_results": row["width_results"]}
                        for row in result["iid_nulls"]],
    }, indent=2))


if __name__ == "__main__":
    main()
