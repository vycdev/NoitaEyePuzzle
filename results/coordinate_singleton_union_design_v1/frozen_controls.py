"""Frozen tiny exhaustive and full-size synthetic controls for union feasibility."""
from __future__ import annotations

import itertools
import json
import random
from pathlib import Path

import singleton_union_gate as gate

ROOT = Path(__file__).resolve().parent
MENU = json.loads((ROOT / "frozen_menu.json").read_text(encoding="utf-8"))
LENGTHS = tuple(MENU["full_size_body_lengths"])
PERMS = (
    (0, 1, 2), (0, 2, 1), (1, 0, 2),
    (1, 2, 0), (2, 0, 1), (2, 1, 0),
)
RESOURCE = MENU["resource_caps"]


def digits(value: int) -> tuple[int, int, int]:
    return value // 25, (value // 5) % 5, value % 5


def encode(triple: tuple[int, int, int] | list[int]) -> int:
    return 25 * triple[0] + 5 * triple[1] + triple[2]


def bitset(values) -> int:
    result = 0
    for value in values:
        result |= 1 << value
    return result


def literal_global_groups(bodies: list[list[int]], order: tuple[int, ...] | list[int],
                          axes: tuple[int, ...] | list[int], width: int) -> dict:
    """Independent digit-owner replay, returning the literal singleton groups."""
    flat_digits = []
    owners = []
    prefix = {}
    prefix_tokens = 0
    for body in order:
        prefix[body] = prefix_tokens
        perm = PERMS[axes[body]]
        for value in bodies[body]:
            d = digits(value)
            flat_digits.extend((d[perm[0]], d[perm[1]], d[perm[2]]))
            owners.extend((body, body, body))
        prefix_tokens += len(bodies[body])
    complete_blocks = len(flat_digits) // (3 * width)
    output_values = []
    singleton_groups = {body: set() for body in range(len(bodies))}
    for k in range(complete_blocks):
        g = 3 * width * k
        for j in range(width):
            q0, q1, q2 = g + j, g + width + j, g + 2 * width + j
            value = 25 * flat_digits[q0] + 5 * flat_digits[q1] + flat_digits[q2]
            output_values.append(value)
            if owners[q0] == owners[q1] == owners[q2]:
                singleton_groups[owners[q0]].add(value)
    union = set().union(*singleton_groups.values())
    return {
        "output_values": output_values,
        "singleton_groups": singleton_groups,
        "singleton_union": union,
        "prefix_tokens": prefix,
        "complete_blocks": complete_blocks,
    }


def factor_table(result: dict) -> list[dict[int, tuple[int, ...]]]:
    table = []
    for body_row in result["factor_cache"]:
        prefix_map = {}
        for row in body_row["prefix_factors"]:
            prefix_map[row["prefix_tokens"]] = tuple(
                int(mask_hex, 16) for mask_hex in row["axis_support_masks_hex"])
        table.append(prefix_map)
    return table


def tiny_bodies() -> list[list[int]]:
    return [[(17 * b + 29 * i + 7 * b * i + i * i) % 125
             for i in range(length)]
            for b, length in enumerate(MENU["tiny"]["body_lengths"])]


def tiny_exhaustive() -> dict:
    bodies = tiny_bodies()
    orders = tuple(itertools.permutations(range(len(bodies))))
    axes_all = tuple(itertools.product(range(6), repeat=len(bodies)))
    width_rows = []
    for width in MENU["tiny"]["widths"]:
        factors = gate.factor_cache(bodies, width)
        factor_masks = [{p: masks for p, masks in row.items()} for row in factors]
        all_unions = []
        factor_group_comparisons = 0
        assignment_count = 0
        for order in orders:
            prefix = 0
            body_prefix = {}
            for body in order:
                body_prefix[body] = prefix
                prefix += len(bodies[body])
            for axes in axes_all:
                literal = literal_global_groups(bodies, order, axes, width)
                literal_union = bitset(literal["singleton_union"])
                factor_union = 0
                for body in order:
                    expected = factor_masks[body][body_prefix[body]][axes[body]]
                    observed = bitset(literal["singleton_groups"][body])
                    assert expected == observed, (
                        width, order, axes, body, expected, observed)
                    factor_union |= expected
                    factor_group_comparisons += 1
                assert factor_union == literal_union
                all_unions.append(literal_union.bit_count())
                assignment_count += 1
        exact_min = min(all_unions)
        unconstrained = gate.search(
            bodies, width, MENU["tiny"]["union_exact_cap_for_dp"],
            RESOURCE["live_antichain_nodes"], RESOURCE["nodes_per_subset"],
            RESOURCE["candidate_transitions"], RESOURCE["estimated_memory_cap_bytes"])
        assert unconstrained["status"] == "PARTIAL_SINGLETON_WITNESS"
        assert unconstrained["singleton_group_union_size"] == exact_min
        # The chosen backpointer path must reproduce its exact union literally.
        order_witness = unconstrained["minimizing_or_feasible_order_zero_based"]
        axes_by_body = [0] * len(bodies)
        for step in unconstrained["axis_and_prefix_witness"]:
            axes_by_body[step["body_index"]] = step["axis"]
        replay = literal_global_groups(bodies, order_witness, axes_by_body, width)
        assert bitset(replay["singleton_union"]) == bitset(
            unconstrained["singleton_group_union_symbols"])

        cap_run = gate.search(
            bodies, width, MENU["tiny"]["feasibility_cap"],
            RESOURCE["live_antichain_nodes"], RESOURCE["nodes_per_subset"],
            RESOURCE["candidate_transitions"], RESOURCE["estimated_memory_cap_bytes"])
        assert cap_run["status"] == "PARTIAL_SINGLETON_WITNESS" if exact_min <= MENU["tiny"]["feasibility_cap"] else cap_run["status"] == "EXCLUDED_SINGLETON_UNION_OVER_CAP"
        width_rows.append({
            "B": width,
            "orders_exhausted": len(orders),
            "axes_per_order_exhausted": len(axes_all),
            "order_axis_assignments": assignment_count,
            "literal_factor_group_comparisons": factor_group_comparisons,
            "complete_blocks": sum(map(len, bodies)) // width,
            "ignored_tail_tokens": sum(map(len, bodies)) % width,
            "brute_force_min_union_size": exact_min,
            "antichain_min_union_size": unconstrained["singleton_group_union_size"],
            "cap_30_status": cap_run["status"],
            "resource_status": unconstrained["resource_status"],
            "runtime_seconds": unconstrained["runtime_seconds"],
        })
    return {"status": "PASS", "width_results": width_rows}


def shuffled_codebook(rng: random.Random, count: int) -> tuple[list[int], list[int]]:
    codebook = rng.sample(range(125), 30)
    plaintext = list(codebook)
    plaintext.extend(rng.choice(codebook) for _ in range(count - 30))
    rng.shuffle(plaintext)
    return codebook, plaintext


def inverse_global_blocks(plaintext: list[int], width: int,
                          tail_digits: list[int]) -> list[tuple[int, int, int]]:
    assert len(plaintext) % width == 0
    stream = []
    for start in range(0, len(plaintext), width):
        rows = [digits(value) for value in plaintext[start : start + width]]
        for slot in range(3):
            stream.extend(rows[column][slot] for column in range(width))
    stream.extend(tail_digits)
    assert len(stream) % 3 == 0
    return [tuple(stream[i : i + 3]) for i in range(0, len(stream), 3)]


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
    for body in order:
        segment = transformed_tokens[cursor : cursor + LENGTHS[body]]
        cursor += LENGTHS[body]
        perm = PERMS[axes[body]]
        original = []
        for transformed in segment:
            d = [0, 0, 0]
            for slot in range(3):
                d[perm[slot]] = transformed[slot]
            original.append(encode(d))
        bodies[body] = original
    assert cursor == total and all(body is not None for body in bodies)
    return [body for body in bodies if body is not None], order, axes, codebook, plaintext


def literal_decode(bodies: list[list[int]], order: list[int], axes: list[int], width: int) -> list[int]:
    stream = []
    for body in order:
        perm = PERMS[axes[body]]
        for value in bodies[body]:
            d = (value // 25, (value // 5) % 5, value % 5)
            stream.extend((d[perm[0]], d[perm[1]], d[perm[2]]))
    complete = len(stream) // (3 * width) * (3 * width)
    decoded = []
    for start in range(0, complete, 3 * width):
        row0 = stream[start : start + width]
        row1 = stream[start + width : start + 2 * width]
        row2 = stream[start + 2 * width : start + 3 * width]
        for j in range(width):
            decoded.append(25 * row0[j] + 5 * row1[j] + row2[j])
    return decoded


def run_positives() -> list[dict]:
    rows = []
    resource = RESOURCE
    for item in MENU["positive_controls"]:
        bodies, planted_order, planted_axes, codebook, plaintext = make_positive(
            item["seed"], item["width"])
        assert literal_decode(bodies, planted_order, planted_axes, item["width"]) == plaintext
        result = gate.search(
            bodies, item["width"], MENU["cap"], resource["live_antichain_nodes"],
            resource["nodes_per_subset"], resource["candidate_transitions"],
            resource["estimated_memory_cap_bytes"])
        assert result["status"] == "PARTIAL_SINGLETON_WITNESS"
        assert result["singleton_group_union_size"] <= len(codebook)
        witness_axes = [0] * len(bodies)
        for step in result["axis_and_prefix_witness"]:
            witness_axes[step["body_index"]] = step["axis"]
        replay = literal_global_groups(
            bodies, result["minimizing_or_feasible_order_zero_based"], witness_axes,
            item["width"])
        assert bitset(replay["singleton_union"]) == bitset(
            result["singleton_group_union_symbols"])
        rows.append({
            "name": item["name"],
            "seed": item["seed"],
            "B": item["width"],
            "body_lengths": [len(body) for body in bodies],
            "planted_order_zero_based": planted_order,
            "planted_axes_by_body": planted_axes,
            "output_codebook_size": len(codebook),
            "complete_outputs": len(plaintext),
            "ignored_incomplete_tail_tokens": sum(LENGTHS) - len(plaintext),
            "literal_global_roundtrip": "PASS",
            "status": result["status"],
            "singleton_union_size": result["singleton_group_union_size"],
            "singleton_union_symbols": result["singleton_group_union_symbols"],
            "feasible_order_zero_based": result["minimizing_or_feasible_order_zero_based"],
            "axis_and_prefix_witness": result["axis_and_prefix_witness"],
            "resource_status": result["resource_status"],
            "runtime_seconds": result["runtime_seconds"],
        })
    return rows


def run_nulls() -> list[dict]:
    rows = []
    resource = RESOURCE
    widths = [item["width"] for item in MENU["positive_controls"]]
    for item in MENU["iid_null_controls"]:
        rng = random.Random(item["seed"])
        values = [rng.randrange(125) for _ in range(sum(LENGTHS))]
        bodies = []
        cursor = 0
        for length in LENGTHS:
            bodies.append(values[cursor : cursor + length])
            cursor += length
        width_results = []
        for width in widths:
            result = gate.search(
                bodies, width, MENU["cap"], resource["live_antichain_nodes"],
                resource["nodes_per_subset"], resource["candidate_transitions"],
                resource["estimated_memory_cap_bytes"])
            width_results.append({
                "B": width,
                "status": result["status"],
                "singleton_union_size": result["singleton_group_union_size"],
                "feasible_order_zero_based": result["minimizing_or_feasible_order_zero_based"],
                "axis_and_prefix_witness": result["axis_and_prefix_witness"],
                "resource_status": result["resource_status"],
                "runtime_seconds": result["runtime_seconds"],
            })
        rows.append({"name": item["name"], "seed": item["seed"], "width_results": width_results})
    return rows


def main() -> None:
    tiny = tiny_exhaustive()
    positives = run_positives()
    nulls = run_nulls()
    result = {
        "status": "PASS",
        "data_scope": "synthetic only; no project data read",
        "menu": MENU,
        "tiny_exhaustive_comparison": tiny,
        "full_size_positives": positives,
        "matched_iid_nulls": nulls,
        "interpretation": "Empty complete antichain proves singleton-union exclusion at cap 30 only. A nonempty state is a partial singleton witness; multi-body outputs may still enlarge the full codebook. Capped runs are unknown.",
    }
    (ROOT / "CONTROL_RESULTS.json").write_text(
        json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "status": result["status"],
        "tiny": tiny["width_results"],
        "positive": [{"name": row["name"], "B": row["B"],
                      "status": row["status"], "union_size": row["singleton_union_size"],
                      "runtime_seconds": row["runtime_seconds"],
                      "nodes": row["resource_status"]["peak_live_antichain_nodes"]}
                     for row in positives],
        "null": [{"name": row["name"], "results": [
            {"B": item["B"], "status": item["status"],
             "union_size": item["singleton_union_size"],
             "runtime_seconds": item["runtime_seconds"],
             "nodes": item["resource_status"]["peak_live_antichain_nodes"]}
            for item in row["width_results"]]} for row in nulls],
    }, indent=2))


if __name__ == "__main__":
    main()
