"""Prove and replay the geometry-only split census by a separate route."""

import argparse
import json
from collections import defaultdict
from hashlib import sha256
from time import perf_counter

from replay import FIELD, OUTPUT, dense_rows, load_csv_geometry


FULL = (1 << 18) - 1


class ReverseSpan:
    """Coefficient-only reduction using the largest occupied column first."""

    def __init__(self):
        self.pivots = {}

    def insert(self, raw, extend=False):
        row = dict(raw)
        pivots = self.pivots
        while row:
            j = max(row)
            if j not in pivots:
                if extend:
                    scale = pow(row.pop(j), -1, FIELD)
                    pivots[j] = tuple((k, scale * v % FIELD) for k, v in row.items())
                return False
            scale = row.pop(j)
            for k, value in pivots[j]:
                residue = (row.get(k, 0) - scale * value) % FIELD
                if residue:
                    row[k] = residue
                else:
                    row.pop(k, None)
        return True


def mask_table(columns):
    incident = defaultdict(set)
    for core, _, left, right in columns:
        incident[left].add(core)
        incident[right].add(core)
    blockers, seen = {}, set()
    for i, (_, _, a, b) in enumerate(columns):
        if (a, b) not in seen:
            seen.add((a, b))
            blockers[i] = sum(1 << (n - 1) for n in incident[a] | incident[b])
    zeta = [0] * (FULL + 1)
    for block in blockers.values():
        zeta[block] = block
    for bit in range(18):
        stride = 1 << bit
        for base in range(0, FULL + 1, 2 * stride):
            for lower in range(base, base + stride):
                zeta[lower + stride] |= zeta[lower]
    closed = [mask for mask, computed in enumerate(zeta) if computed == mask]
    return blockers, closed


def endpoint_bound(part, columns):
    left, right = zip(*(columns[i][2:] for i in part)) if part else ((), ())
    return min(len(set(left)), len(set(right)), len(set(left + right)) // 2)


def best_split(terms, columns, blockers, ordered_masks):
    raw_ids, distinct = {}, []
    for row in terms:
        if row not in raw_ids:
            raw_ids[row] = len(distinct)
            distinct.append(row)
    occurs = [0] * len(distinct)
    shape_of = [raw_ids[row] for row in terms]
    for shape, (core, _, _, _) in zip(shape_of, columns):
        occurs[shape] |= 1 << (core - 1)
    spans = {}

    def training(mask):
        included = FULL ^ mask
        ids = tuple(j for j, flags in enumerate(occurs) if flags & included)
        if ids not in spans:
            fit = ReverseSpan()
            for j in reversed(ids):
                fit.insert(distinct[j], extend=True)
            spans[ids] = fit
        return spans[ids]

    individually_possible = set()
    for i, mask in blockers.items():
        if training(mask).insert(terms[i]):
            individually_possible.add(i)
    max_greedy, max_upper = -1, -1
    best = None
    for bound, mask, held in ordered_masks:
        if bound <= min(max_greedy, max_upper):
            break
        candidates = [i for i in held if i in individually_possible]
        if endpoint_bound(candidates, columns) <= min(max_greedy, max_upper):
            continue
        fit = training(mask)
        forced = [i for i in candidates if fit.insert(terms[i])]
        forced_span, chosen_span = ReverseSpan(), ReverseSpan()
        chosen, used = [], set()
        for i in forced:
            forced_span.insert(terms[i], extend=True)
            endpoints = set(columns[i][2:])
            if endpoints.isdisjoint(used) and not chosen_span.insert(terms[i], extend=True):
                chosen.append(i)
                used.update(endpoints)
        capacity = min(len(forced_span.pivots), endpoint_bound(forced, columns))
        if len(chosen) > max_greedy:
            max_greedy = len(chosen)
            best = (mask, len(held), len(forced), len(forced_span.pivots), chosen)
        max_upper = max(max_upper, capacity)
    return max_greedy, max_upper, best


def verify_choices(item, columns, terms, best):
    witness = item["best_split"]
    claimed = (witness["excluded"], witness["eligible"], witness["forced"], witness["forced_rank"],
               [proof["column"] for proof in witness["chosen"]])
    assert claimed == best
    for proof in witness["chosen"]:
        total = defaultdict(int)
        for i, multiplier in proof["training_weights"]:
            assert not (1 << (columns[i][0] - 1)) & witness["excluded"]
            assert 0 < multiplier < FIELD
            for j, v in terms[i]:
                total[j] += multiplier * v
        reduced = {j: v % FIELD for j, v in total.items() if v % FIELD}
        assert reduced == dict(terms[proof["column"]])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("compute", "compare"))
    args = parser.parse_args()
    if args.stage == "compare":
        compare()
        return
    start = perf_counter()
    sites, columns, _, _, nrows = load_csv_geometry()
    blockers, masks = mask_table(columns)
    digest = sha256(json.dumps(masks, separators=(",", ":")).encode()).hexdigest()
    ordered_masks = []
    for mask in masks:
        held = [i for i, block in blockers.items() if block | mask == mask]
        ordered_masks.append((endpoint_bound(held, columns), mask, held))
    ordered_masks.sort(key=lambda triple: (-triple[0], triple[1]))
    cache, results = {}, []
    for clock in ("body", "row"):
        for period in range(1, 37):
            rows = dense_rows(sites, columns, clock, period, nrows, [0] * len(sites))
            terms = [tuple((j, v) for j, v in enumerate(row[:-1]) if v) for row in rows]
            compact = {key: i for i, key in enumerate(sorted(set(j for row in terms for j, _ in row)))}
            signature = tuple(tuple((compact[j], v) for j, v in row) for row in terms)
            if signature not in cache:
                cache[signature] = best_split(signature, columns, blockers, ordered_masks)
            greedy, upper, best = cache[signature]
            results.append({"clock": clock, "period": period, "greedy_max": greedy,
                            "upper_bound": upper, "best": best})
            summary = {"settings": results, "closed_masks": len(masks), "mask_sha256": digest,
                       "distinct_matrices_so_far": len(cache), "seconds": round(perf_counter() - start, 6)}
            (OUTPUT / "replay_split.json").write_text(json.dumps(summary, separators=(",", ":")) + "\n")
            print("verified shape", clock, period, greedy, upper, flush=True)
            if perf_counter() - start >= 1200:
                return


def compare():
    sites, columns, _, _, nrows = load_csv_geometry()
    primary = json.loads((OUTPUT / "split_design.json").read_text())
    independent = json.loads((OUTPUT / "replay_split.json").read_text())
    for dimension in ("closed_masks", "mask_sha256"):
        assert primary[dimension] == independent[dimension]
    for lhs, rhs in zip(primary["settings"], independent["settings"]):
        for key in ("clock", "period", "greedy_max", "upper_bound"):
            assert lhs[key] == rhs[key]
        vectors = dense_rows(sites, columns, rhs["clock"], rhs["period"], nrows, [0] * len(sites))
        terms = [tuple((i, v) for i, v in enumerate(row[:-1]) if v) for row in vectors]
        verify_choices(lhs, columns, terms, tuple(rhs["best"][:-1]) + (rhs["best"][-1],))
    print("common completed settings:", min(len(primary["settings"]), len(independent["settings"])))


if __name__ == "__main__":
    main()
