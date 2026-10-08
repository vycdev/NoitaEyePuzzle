"""Exact cap-feasibility search for the union of singleton-body output groups."""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path
from typing import Any

PERMS: tuple[tuple[int, int, int], ...] = (
    (0, 1, 2), (0, 2, 1), (1, 0, 2),
    (1, 2, 0), (2, 0, 1), (2, 1, 0),
)
DEFAULT_LIVE_NODE_CAP = 100_000
DEFAULT_FRONTIER_NODE_CAP = 20_000
DEFAULT_TRANSITION_CAP = 5_000_000
DEFAULT_MEMORY_CAP_BYTES = 134_217_728
ESTIMATED_BYTES_PER_NODE = 512
ESTIMATED_BYTES_PER_FACTOR_ENTRY = 1_024


def _digits(value: int) -> tuple[int, int, int]:
    return value // 25, (value // 5) % 5, value % 5


def _symbols(mask: int) -> list[int]:
    values = []
    while mask:
        low = mask & -mask
        values.append(low.bit_length() - 1)
        mask ^= low
    return values


def _validate(bodies: list[list[int]], width: int, cap: int) -> None:
    if not isinstance(bodies, list) or not 1 <= len(bodies) <= 8:
        raise ValueError("bodies must be a list containing 1..8 bodies")
    if not isinstance(width, int) or isinstance(width, bool) or width < 1:
        raise ValueError("width must be a positive integer")
    if not isinstance(cap, int) or isinstance(cap, bool) or not 0 <= cap <= 125:
        raise ValueError("cap must be an integer in 0..125")
    for bi, body in enumerate(bodies):
        if not isinstance(body, list) or not body:
            raise ValueError(f"body {bi} must be a nonempty list")
        for ti, value in enumerate(body):
            if not isinstance(value, int) or isinstance(value, bool) or not 0 <= value <= 124:
                raise ValueError(f"body {bi}, token {ti}: label must be an integer in 0..124")


def _reachable_prefixes(lengths: list[int], body_index: int) -> list[int]:
    values = set()
    for mask in range(1 << len(lengths)):
        if mask & (1 << body_index):
            continue
        values.add(sum(lengths[b] for b in range(len(lengths)) if mask & (1 << b)))
    return sorted(values)


def factor_cache(bodies: list[list[int]], width: int) -> list[dict[int, tuple[int, ...]]]:
    """Return body -> absolute prefix -> six 125-bit singleton support sets."""
    lengths = [len(body) for body in bodies]
    total_tokens = sum(lengths)
    complete_blocks = total_tokens // width
    factors: list[dict[int, tuple[int, ...]]] = []
    for body_index, body in enumerate(bodies):
        body_factors: dict[int, tuple[int, ...]] = {}
        local_digits = [_digits(value) for value in body]
        for prefix_tokens in _reachable_prefixes(lengths, body_index):
            start_digit = 3 * prefix_tokens
            end_digit = start_digit + 3 * len(body)
            axis_masks = []
            for perm in PERMS:
                stream: list[int] = []
                for triple in local_digits:
                    stream.extend((triple[perm[0]], triple[perm[1]], triple[perm[2]]))
                support = 0
                for block_index in range(complete_blocks):
                    block_start = 3 * width * block_index
                    first_column = max(0, start_digit - block_start)
                    stop_column = min(width, end_digit - block_start - 2 * width)
                    for column in range(first_column, stop_column):
                        i0 = block_start + column - start_digit
                        i1 = block_start + width + column - start_digit
                        i2 = block_start + 2 * width + column - start_digit
                        if not (0 <= i0 < i1 < i2 < len(stream)):
                            raise AssertionError("factor column lies outside body digit interval")
                        value = 25 * stream[i0] + 5 * stream[i1] + stream[i2]
                        support |= 1 << value
                axis_masks.append(support)
            body_factors[prefix_tokens] = tuple(axis_masks)
        factors.append(body_factors)
    return factors


def _witness(mask: int, parent_map: list[dict[int, tuple[int, int, int, int] | None]],
             final_union: int, body_lengths: list[int], factors: list[dict[int, tuple[int, ...]]]
             ) -> tuple[list[int], list[dict[str, Any]]]:
    reverse_steps = []
    state_mask = mask
    union_mask = final_union
    while state_mask:
        back = parent_map[state_mask][union_mask]
        if back is None:
            raise AssertionError("noninitial antichain node lacks a backpointer")
        previous_mask, previous_union, body, axis = back
        prefix = sum(body_lengths[b] for b in range(len(body_lengths))
                     if previous_mask & (1 << b))
        added_group = factors[body][prefix][axis]
        reverse_steps.append({
            "body_index": body,
            "prefix_tokens": prefix,
            "axis": axis,
            "singleton_group_symbols": _symbols(added_group),
            "union_size_after": union_mask.bit_count(),
        })
        state_mask, union_mask = previous_mask, previous_union
    steps = list(reversed(reverse_steps))
    return [step["body_index"] for step in steps], steps


def search(bodies: list[list[int]], width: int, cap: int = 30,
           live_node_cap: int = DEFAULT_LIVE_NODE_CAP,
           frontier_node_cap: int = DEFAULT_FRONTIER_NODE_CAP,
           transition_cap: int = DEFAULT_TRANSITION_CAP,
           memory_cap_bytes: int = DEFAULT_MEMORY_CAP_BYTES) -> dict[str, Any]:
    """Search all orders and axes, retaining a subset-dominance antichain.

    Empty final frontier under the cap proves no singleton union fits. A
    nonempty frontier gives only a partial singleton witness because outputs
    depending on multiple bodies may enlarge the full codebook.
    """
    _validate(bodies, width, cap)
    if min(live_node_cap, frontier_node_cap, transition_cap, memory_cap_bytes) < 1:
        raise ValueError("all resource caps must be positive")
    started = time.perf_counter()
    lengths = [len(body) for body in bodies]
    count = len(bodies)
    factors = factor_cache(bodies, width)
    factor_entry_count = sum(len(body_factors) for body_factors in factors)
    estimated_factor_bytes = factor_entry_count * ESTIMATED_BYTES_PER_FACTOR_ENTRY
    state_count = 1 << count
    prefix_tokens = [0] * state_count
    for mask in range(1, state_count):
        low = mask & -mask
        b = low.bit_length() - 1
        prefix_tokens[mask] = prefix_tokens[mask ^ low] + lengths[b]

    frontiers: list[dict[int, tuple[int, int, int, int] | None]] = [
        {} for _ in range(state_count)
    ]
    frontiers[0][0] = None
    live_nodes = 1
    peak_live_nodes = 1
    peak_frontier_nodes = 1
    transitions = 0
    processed_subsets = 0
    capped_reason: str | None = None
    if estimated_factor_bytes + live_nodes * ESTIMATED_BYTES_PER_NODE > memory_cap_bytes:
        capped_reason = "estimated_memory_cap"

    for mask in range(state_count):
        if capped_reason:
            break
        processed_subsets += 1
        prefix = prefix_tokens[mask]
        for union_mask in list(frontiers[mask].keys()):
            for body in range(count):
                bit = 1 << body
                if mask & bit:
                    continue
                for axis in range(6):
                    transitions += 1
                    if transitions > transition_cap:
                        capped_reason = "transition_cap"
                        break
                    candidate = union_mask | factors[body][prefix][axis]
                    if candidate.bit_count() > cap:
                        continue
                    next_mask = mask | bit
                    target = frontiers[next_mask]
                    candidate_size = candidate.bit_count()
                    dominated = False
                    remove = []
                    for old in target:
                        old_size = old.bit_count()
                        if old_size <= candidate_size and (old & candidate) == old:
                            dominated = True
                            break
                        if candidate_size <= old_size and (candidate & old) == candidate:
                            remove.append(old)
                    if dominated:
                        continue
                    next_frontier_size = len(target) - len(remove) + 1
                    if next_frontier_size > frontier_node_cap:
                        capped_reason = "frontier_node_cap"
                        break
                    if live_nodes - len(remove) + 1 > live_node_cap:
                        capped_reason = "live_node_cap"
                        break
                    estimated_memory = (estimated_factor_bytes
                                        + (live_nodes - len(remove) + 1)
                                        * ESTIMATED_BYTES_PER_NODE)
                    if estimated_memory > memory_cap_bytes:
                        capped_reason = "estimated_memory_cap"
                        break
                    for old in remove:
                        del target[old]
                    live_nodes = live_nodes - len(remove) + 1
                    target[candidate] = (mask, union_mask, body, axis)
                    peak_live_nodes = max(peak_live_nodes, live_nodes)
                    peak_frontier_nodes = max(peak_frontier_nodes, len(target))
                if capped_reason:
                    break
            if capped_reason:
                break
        if capped_reason:
            break

    final_mask = state_count - 1
    complete = capped_reason is None
    final_frontier = frontiers[final_mask]
    if not complete:
        status = "CAPPED_UNKNOWN"
        chosen_union = None
        order = []
        witness_steps = []
    elif not final_frontier:
        status = "EXCLUDED_SINGLETON_UNION_OVER_CAP"
        chosen_union = None
        order = []
        witness_steps = []
    else:
        chosen_union = min(final_frontier, key=lambda value: (value.bit_count(), value))
        order, witness_steps = _witness(final_mask, frontiers, chosen_union, lengths, factors)
        status = "PARTIAL_SINGLETON_WITNESS"

    factor_summary = []
    for body_index, body_factors in enumerate(factors):
        entries = []
        for prefix in sorted(body_factors):
            axes = body_factors[prefix]
            sizes = [axis_mask.bit_count() for axis_mask in axes]
            best_axis = min(range(6), key=lambda axis: (sizes[axis], axis))
            entries.append({
                "prefix_tokens": prefix,
                "axis_support_sizes": sizes,
                "axis_support_masks_hex": [hex(axis_mask) for axis_mask in axes],
                "min_axis": best_axis,
                "min_support": sizes[best_axis],
                "min_axis_support_symbols": _symbols(axes[best_axis]),
            })
        factor_summary.append({"body_index": body_index, "prefix_factors": entries})

    return {
        "status": status,
        "scope": "exact cap feasibility for union of all singleton-body groups only",
        "body_count": count,
        "body_lengths": lengths,
        "total_tokens": sum(lengths),
        "width": width,
        "cap": cap,
        "singleton_group_union_size": (None if chosen_union is None
                                        else chosen_union.bit_count()),
        "singleton_group_union_symbols": ([] if chosen_union is None
                                           else _symbols(chosen_union)),
        "minimizing_or_feasible_order_zero_based": order,
        "axis_and_prefix_witness": witness_steps,
        "complete_global_blocks": sum(lengths) // width,
        "singleton_possible_width_ceiling": (3 * max(lengths) - 1) // 2,
        "factor_cache": factor_summary,
        "resource_status": {
            "complete": complete,
            "capped_reason": capped_reason,
            "transition_expansions": transitions,
            "subsets_processed": processed_subsets,
            "peak_live_antichain_nodes": peak_live_nodes,
            "peak_nodes_in_one_subset": peak_frontier_nodes,
            "factor_cache_entries": factor_entry_count,
            "estimated_factor_bytes": estimated_factor_bytes,
            "estimated_peak_memory_bytes": (estimated_factor_bytes
                                             + peak_live_nodes * ESTIMATED_BYTES_PER_NODE),
            "live_node_cap": live_node_cap,
            "frontier_node_cap": frontier_node_cap,
            "transition_cap": transition_cap,
            "estimated_memory_cap_bytes": memory_cap_bytes,
            "estimated_bytes_per_live_node": ESTIMATED_BYTES_PER_NODE,
            "estimated_bytes_per_factor_entry": ESTIMATED_BYTES_PER_FACTOR_ENTRY,
        },
        "runtime_seconds": time.perf_counter() - started,
        "interpretation": (
            "Empty complete frontier excludes every order/axis assignment at this singleton-union cap. "
            "A nonempty state is only a partial singleton witness; multi-body outputs remain unchecked."
        ),
    }


def main(argv: list[str]) -> int:
    if len(argv) != 3:
        print("usage: singleton_union_gate.py INPUT.json OUTPUT.json", file=sys.stderr)
        return 2
    input_path, output_path = map(Path, argv[1:])
    payload = json.loads(input_path.read_text(encoding="utf-8"))
    result = search(
        payload["bodies"], payload["width"], payload.get("cap", 30),
        payload.get("live_node_cap", DEFAULT_LIVE_NODE_CAP),
        payload.get("frontier_node_cap", DEFAULT_FRONTIER_NODE_CAP),
        payload.get("transition_cap", DEFAULT_TRANSITION_CAP),
        payload.get("memory_cap_bytes", DEFAULT_MEMORY_CAP_BYTES),
    )
    output_path.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "status": result["status"],
        "width": result["width"],
        "cap": result["cap"],
        "union_size": result["singleton_group_union_size"],
        "resource_status": result["resource_status"],
        "runtime_seconds": result["runtime_seconds"],
    }, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
