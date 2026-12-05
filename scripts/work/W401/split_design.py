"""Count possible future transfer forecasts using only atlas geometry."""

import argparse
import json
from collections import Counter
from hashlib import sha256
from time import perf_counter

from geometry import Column, Geometry, OUTPUT, Site, write_json
from linear import add_scaled, system
from screen import CLOCKS, PERIODS, equation_rows


FULL = (1 << 18) - 1


def shape():
    cached = json.loads((OUTPUT / "geometry.json").read_text())
    sites = tuple(Site(*entry[:4], rank=None) for entry in cached["sites"])
    columns = tuple(Column(*entry) for entry in cached["columns"])
    return Geometry(sites, columns, {}, {}, cached["physical_rows"])


def blocking_masks(columns):
    site_masks = Counter()
    first_pairs = {}
    for i, col in enumerate(columns):
        flag = 1 << (col.passage - 1)
        site_masks[col.left] |= flag
        site_masks[col.right] |= flag
        first_pairs.setdefault((col.left, col.right), i)
    return {i: site_masks[a] | site_masks[b] for (a, b), i in first_pairs.items()}


def union_closure(blockers):
    masks = {0}
    for bits in sorted(set(blockers.values())):
        masks |= {old | bits for old in masks}
    return masks


def bound_candidates(indices, columns):
    left = {columns[i].left for i in indices}
    right = {columns[i].right for i in indices}
    return min(len(left), len(right), len(left | right) // 2)


def prepare(columns, blockers, masks):
    entries = []
    for excluded in masks:
        held = [i for i, blocked_by in blockers.items() if not (blocked_by & ~excluded)]
        entries.append((bound_candidates(held, columns), excluded, held))
    return sorted(entries, key=lambda item: (-item[0], item[1]))


class ShapeSpan:
    def __init__(self):
        self.pivots = {}

    def independent(self, terms, add=False):
        row = dict(terms)
        while row:
            pivot = min(row)
            if pivot not in self.pivots:
                if add:
                    inverse = pow(row[pivot], -1, 83)
                    self.pivots[pivot] = {j: v * inverse % 83 for j, v in row.items()}
                return True
            add_scaled(row, self.pivots[pivot], -row[pivot], 83)
        return False


def greedy_selection(forced, rows, columns):
    selected, used, basis = [], set(), ShapeSpan()
    for i in forced:
        col = columns[i]
        if col.left in used or col.right in used:
            continue
        if basis.independent(rows[i], add=True):
            selected.append(i)
            used.update((col.left, col.right))
    return selected


def row_signature(rows):
    indices = sorted({col for row in rows for col in row})
    relabel = {col: i for i, col in enumerate(indices)}
    return tuple(tuple(sorted((relabel[col], v) for col, v in row.items())) for row in rows)


def assess(rows, geometry, blockers, entries):
    zeros = [0] * len(rows)
    flags = [1 << (c.passage - 1) for c in geometry.columns]
    row_flags = {}
    for row, flag in zip(rows, flags):
        shape = tuple(sorted(row.items()))
        row_flags[shape] = row_flags.get(shape, 0) | flag
    training_cache = {}

    def coefficient_span(excluded):
        if excluded not in training_cache:
            span = ShapeSpan()
            for shape, flag in row_flags.items():
                if flag & ~excluded:
                    span.independent(shape, add=True)
            training_cache[excluded] = span
        return training_cache[excluded]

    # A pair that fails with its maximal permitted training set cannot be
    # forced by a smaller set. This bound avoids reducing uninformative splits.
    possible = {i for i, blocked_by in blockers.items()
                if not coefficient_span(blocked_by).independent(rows[i])}
    greedy_max, upper_max, tested = -1, -1, 0
    best = None
    for endpoint_bound, excluded, held in entries:
        if endpoint_bound <= min(greedy_max, upper_max):
            break
        candidates = [i for i in held if i in possible]
        if bound_candidates(candidates, geometry.columns) <= min(greedy_max, upper_max):
            continue
        fit = coefficient_span(excluded)
        forced = [i for i in candidates if not fit.independent(rows[i])]
        chosen = greedy_selection(forced, rows, geometry.columns)
        forced_span = ShapeSpan()
        for i in forced:
            forced_span.independent(rows[i], add=True)
        forced_rank = len(forced_span.pivots)
        upper = min(forced_rank, bound_candidates(forced, geometry.columns))
        tested += 1
        if len(chosen) > greedy_max:
            greedy_max = len(chosen)
            best = (excluded, len(held), len(forced), forced_rank, chosen)
        upper_max = max(upper_max, upper)
    excluded, eligible, forced, forced_rank, chosen = best
    train = [i for i, flag in enumerate(flags) if not flag & excluded]
    fit = system(rows, zeros, train)
    forecasts = []
    for i in chosen:
        left, proof, _ = fit.reduce(rows[i])
        assert not left
        forecasts.append({"column": i, "training_weights": sorted(proof.items())})
    best_split = {"excluded": excluded, "eligible": eligible, "forced": forced,
                  "forced_rank": forced_rank, "chosen": forecasts}
    return {"greedy_max": greedy_max, "upper_bound": upper_max, "tested": tested, "best_split": best_split}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("mask-count", "all"))
    args = parser.parse_args()
    start = perf_counter()
    geometry = shape()
    blockers = blocking_masks(geometry.columns)
    masks = union_closure(blockers)
    entries = prepare(geometry.columns, blockers, masks)
    result = {"distinct_pairs": len(blockers), "distinct_blockers": len(set(blockers.values())),
              "closed_masks": len(masks), "max_endpoint_bound": entries[0][0],
              "mask_sha256": sha256(json.dumps(sorted(masks), separators=(",", ":")).encode()).hexdigest()}
    print(result, flush=True)
    if args.stage == "mask-count":
        return
    cache, receipts = {}, []
    for clock in CLOCKS:
        for period in PERIODS:
            rows = equation_rows(geometry, clock, period)
            signature = row_signature(rows)
            if signature not in cache:
                cache[signature] = assess(rows, geometry, blockers, entries)
            detail = cache[signature]
            receipts.append({"clock": clock, "period": period, **detail})
            print(clock, period, detail["greedy_max"], detail["upper_bound"], detail["tested"], flush=True)
            # Keep completed settings available if the scan hits its budget.
            output = {**result, "settings": receipts, "distinct_matrices_so_far": len(cache),
                      "seconds": round(perf_counter() - start, 6)}
            write_json("split_design.json", output)
            if perf_counter() - start >= 1200:
                return


if __name__ == "__main__":
    main()
