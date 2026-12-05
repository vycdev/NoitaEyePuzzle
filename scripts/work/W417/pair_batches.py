"""Batch relative-offset compatibility across the second panel's framings."""

import time
from functools import lru_cache


def set_indices(mask):
    while mask:
        low = mask & -mask
        yield low.bit_length() - 1
        mask ^= low


def batch(left, right, modulus, deadline):
    """Return unique and multiplicity-weighted framed-pair counts."""
    right_rows = tuple(sorted(right))
    right_weights = [right[row] for row in right_rows]
    all_right = (1 << len(right_rows)) - 1
    domain = (1 << modulus) - 1
    site_count = len(right_rows[0])

    site_masks = [{} for _ in range(site_count)]
    for i, row in enumerate(right_rows):
        for site, allowed in enumerate(row):
            masks = site_masks[site]
            masks[allowed] = masks.get(allowed, 0) | (1 << i)

    @lru_cache(maxsize=65536)
    def compatible_right(site, left_mask):
        if left_mask == domain:
            return all_right
        found = 0
        for right_mask, framing_indices in site_masks[site].items():
            if left_mask & right_mask:
                found |= framing_indices
        return found

    @lru_cache(maxsize=65536)
    def rotated(mask, delta):
        return ((mask << delta) | (mask >> (modulus - delta))) & domain

    def choose_frames(left_masks, sites, delta, remaining):
        for site in sites:
            remaining &= compatible_right(site, rotated(left_masks[site], delta))
            if not remaining:
                break
        return remaining

    right_density = [
        sum(cardinality(mask) * cardinality(indices) for mask, indices in support.items())
        for support in site_masks
    ]
    shared_count = relative_count = 0
    for masks, weight in left.items():
        if time.perf_counter() > deadline:
            raise TimeoutError("Batched pair feasibility elapsed cap")
        # Inspect the most restrictive sites first. Their order has no effect on the result.
        used = sorted((i for i in range(site_count) if masks[i] != domain),
                      key=lambda i: cardinality(masks[i]) * right_density[i])
        matching = choose_frames(masks, used, 0, all_right)
        shared_count += weight * sum(right_weights[i] for i in set_indices(matching))
        for delta in range(1, modulus):
            if matching == all_right:
                break
            matching |= choose_frames(masks, used, delta, all_right ^ matching)
        relative_count += weight * sum(right_weights[i] for i in set_indices(matching))
    return {
        "unique_frames_checked": len(left) * len(right),
        "nominal_frames_checked": sum(left.values()) * sum(right.values()),
        "shared_frames": shared_count,
        "relative_frames": relative_count,
    }


try:
    cardinality = int.bit_count
except AttributeError:
    def cardinality(mask):
        return bin(mask).count("1")
