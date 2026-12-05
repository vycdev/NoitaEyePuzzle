"""Verify the frozen census and locate its first prefix obstruction."""

from itertools import combinations, product
from math import prod

from common import model, replay
from work.W391.prefix_certificate import count, forward_rows, prefix_masks


def intersection(masks):
    shared = -1
    for mask in masks:
        shared &= mask
    return shared


def minimum_empty(masks):
    if not masks or intersection(masks):
        return []
    for size in range(1, len(masks) + 1):
        witnesses = [
            subset for subset in combinations(range(len(masks)), size)
            if not intersection(masks[i] for i in subset)
        ]
        if witnesses:
            return witnesses
    raise AssertionError("An empty intersection needs a witness")


def first_empty(masks):
    return next((depth for depth, mask in enumerate(masks) if mask == 0), None)


def affine_masks(tape, bases, radix, size, charts, indices):
    """Eliminate k with p[0], p[1] and test later ranks independently."""
    all_keys = (1 << len(indices)) - 1
    if len(tape) == 1:
        return [all_keys, all_keys], []
    deletion = [
        (charts[previous].index(now) - previous ** 2) % radix
        for previous, now in zip(tape, tape[1:])
    ]
    first_term = deletion[0]
    starts = 0
    later = [0] * (len(tape) - 2)
    for a, b in dict.fromkeys((a, b) for _, a, b in bases):
        terms = [
            term - first_term - b * lag for term, lag in zip(deletion[1:], tape)
        ]
        for first, second in product(range(size), repeat=2):
            k = (first_term - second - a * first) % radix
            flag = 1 << indices[k, a, b, first]
            starts |= flag
            previous = second
            for i, term in enumerate(terms):
                previous = (term + a * (first - previous) + second) % radix
                if previous < size:
                    later[i] |= flag
    prefix = [all_keys, all_keys, starts]
    for mask in later:
        prefix.append(prefix[-1] & mask)
    return prefix, later


def base_pools(head_mask, menu_size, source_size):
    pools = {}
    low = (1 << source_size) - 1
    for i in range(menu_size):
        if not head_mask:
            break
        if heads := head_mask & low:
            pools[i] = heads
        head_mask >>= source_size
    return pools


def base_mask(head_mask, menu_size, source_size):
    return sum(1 << base for base in base_pools(head_mask, menu_size, source_size))


def recorded_full_masks(rectangles, size):
    menu_ids = {base: i for i, base in enumerate(model.BASE_KEYS)}
    for base, panels in rectangles:
        heads = [sum(1 << text[0] for text in panel if max(text) < size) for panel in panels]
        if all(heads):
            yield menu_ids[base], heads


def prefix_report(wire, rectangles, sparse=False):
    report = {}
    charts = replay.charts_for(model.RADIX)
    names = model.BODY_NAMES
    bases = model.BASE_KEYS
    for language, size in model.PALETTES.items():
        keys = [(*base, h) for base in bases for h in range(size)]
        key_indices = {key: i for i, key in enumerate(keys)}
        rows = forward_rows(model.RADIX, size)
        heads = [prefix_masks(body, keys, model.RADIX, size, model.HEAD, rows) for body in wire]
        masks = [[base_mask(mask, len(bases), size) for mask in panel] for panel in heads]
        deepest = max(map(len, masks))
        shared = [intersection(panel[min(i, len(panel) - 1)] for panel in masks)
                  for i in range(deepest)]
        full = {i: pools for i, pools in recorded_full_masks(rectangles, size)}
        assert shared[-1] == sum(1 << i for i in full)
        final_heads = [base_pools(panel[-1], len(bases), size) for panel in heads]
        assert all([panel[i] for panel in final_heads] == pools for i, pools in full.items())
        first_joint = first_empty(shared)
        witnesses = [] if first_joint is None else minimum_empty([m[first_joint] for m in masks])
        first_body = list(map(first_empty, heads))
        compared_depths, sparse_records = [], {}
        for name, body, panel, end in zip(names, wire, heads, first_body):
            depth = min(24, len(body), end if end is not None else len(body))
            seen, _ = affine_masks(body[:depth], bases, model.RADIX, size, charts, key_indices)
            assert seen == panel[:depth + 1], name
            compared_depths.append(depth)
            if sparse and first_joint is not None and end is not None and end <= first_joint:
                complete, individual = affine_masks(
                    body[:first_joint], bases, model.RADIX, size, charts, key_indices)
                assert complete == panel[:first_joint + 1]
                smallest = minimum_empty(individual)
                assert smallest
                witness = smallest[0]
                sparse_records[name] = {
                    "cipher_prefix": body[:first_joint],
                    "minimum_later_palette_subsets": [[i + 3 for i in subset] for subset in smallest],
                    "first_witness_survivors_if_one_check_dropped": [
                        count(intersection(individual[i] for i in witness if i != dropped))
                        if len(witness) > 1 else count(complete[2])
                        for dropped in witness
                    ],
                    "initial_pairs_and_taps_after_first_two_cells": count(complete[2]),
                }
        report[language] = {
            "complete_legal_bases": len(full),
            "complete_legal_keys": sum(prod(count(head) for head in pools) for pools in full.values()),
            "joint_prefix_base_counts": [count(mask) for mask in shared[:first_joint + 1]]
            if first_joint is not None else list(map(count, shared)),
            "joint_first_empty": first_joint,
            "smallest_body_subsets_at_first_empty": [[names[i] for i in ids] for ids in witnesses],
            "body_first_empty": dict(zip(names, first_body)),
            "body_prefix_key_counts": {
                name: list(map(count, panel[:end + 1] if end is not None else panel))
                for name, panel, end in zip(names, heads, first_body)
            },
            "affine_prefix_masks_compared_through": dict(zip(names, compared_depths)),
            "sparse_certificates": sparse_records,
        }
    return report


def tiny_controls():
    cases = []
    for radix, size in product((4, 6), (2, 3)):
        bases = tuple(product(range(radix), (1, -1), (1, -1, 2)))
        keys = [(*base, head) for base in bases for head in range(size)]
        indices = {key: i for i, key in enumerate(keys)}
        charts = replay.charts_for(radix)
        rows = forward_rows(radix, size)
        reference = [{} for _ in range(5)]
        all_keys = (1 << len(keys)) - 1
        generations, tapes, comparisons = 0, 0, 0
        for length in range(1, 5):
            ref = reference[length]
            for i, key in enumerate(keys):
                choices = [range(size)] * min(1, length - 1) + [range(radix)] * max(0, length - 2)
                for tail in product(*choices):
                    source = (key[3], *tail)
                    tape = tuple(replay.emit(source, key, radix, radix, charts))
                    masks = ref.setdefault(tape, [0] * max(1, length - 1))
                    masks[0] |= 1 << i
                    for j, letter in enumerate(tail[1:], 1):
                        if letter < size:
                            masks[j] |= 1 << i
                    generations += 1
        for length in range(1, 5):
            for tail in product(range(radix + 1), repeat=length - 1):
                tape = (radix, *tail)
                if any(a == b for a, b in zip(tape, tape[1:])):
                    continue
                direct = [reference[n].get(tape[:n], [0]) for n in range(1, length + 1)]
                dense = [all_keys, *(intersection(row) for row in direct)]
                expected_branch = reference[length].get(tape, [0] * max(1, length - 1))[1:]
                anchored, individual = affine_masks(tape, bases, radix, size, charts, indices)
                assert prefix_masks(tape, keys, radix, size, radix, rows) == anchored == dense
                assert individual == expected_branch
                tapes += 1
                comparisons += len(dense) + len(individual)
        cases.append({"radix": radix, "size": size, "literal_emissions": generations,
                      "framed_tapes": tapes, "mask_comparisons": comparisons})
    return cases
