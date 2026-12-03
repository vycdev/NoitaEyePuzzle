"""Exact graph reduction for the unbalanced bipartitions of ten charts."""

from collections import Counter
from itertools import combinations, permutations, product
import random

from boundary import choose_slab
from capacity import anchor_rows, explicit_motif, mask_motif, neighborhoods
from lower15_wide import explicit_edges, new_motif
from run import DOMAIN_SIZES, complete_edges, load_maps, planted, save, solve, utc


def filtered(shore):
    reason = mask_motif(shore)
    if reason != "candidate":
        return reason
    extra_row = outside_column = False
    for side in shore:
        r, c = new_motif(side)
        extra_row |= r
        outside_column |= c
    if extra_row:
        return "K2,4 with degrees three and two meeting the missed column"
    if outside_column:
        return "K2,4 with degree three and another two-edge column"
    return "candidate"


def from_normal_form():
    universe = set(complete_edges(4, 6))
    result = set()
    for a, b in combinations(range(4), 2):
        c, d = [row for row in range(4) if row not in (a, b)]
        for common in combinations(range(4, 10), 4):
            outside = [col for col in range(4, 10) if col not in common]
            mandatory = {(row, col) for row in (a, b) for col in common}
            mandatory |= {(row, col) for row in (c, d) for col in outside}
            for owners in product((a, b), repeat=2):
                start = mandatory | set(zip(owners, outside))
                for sites_c in combinations(common, 2):
                    for sites_d in combinations(common, 2):
                        shape = start | {(c, col) for col in sites_c} | {(d, col) for col in sites_d}
                        result.add(tuple(sorted(universe - shape)))
    return result


def topology_classes():
    counts = {}
    templates = []
    for left, right in ((3, 7), (4, 6)):
        full = tuple(complete_edges(left, right))
        universe = set(full)
        reasons = Counter()
        candidates = set()
        for missing in combinations(full, len(full) - 18):
            shore = neighborhoods(left, right, universe - set(missing))
            result = filtered(shore)
            if result == "candidate":
                candidates.add(missing)
            reasons[result] += 1
        counts[f"{left},{right}"] = reasons
        if left == 3:
            assert not candidates
            continue
        normal = from_normal_form()
        independently_admitted = set()
        for missing in normal:
            shore = neighborhoods(left, right, universe - set(missing))
            if explicit_motif(shore) == "candidate" and not any(explicit_edges(shore)):
                independently_admitted.add(missing)
        assert independently_admitted == candidates
        while candidates:
            missing = min(candidates)
            orbit = {
                tuple(sorted((p[a], q[b - left]) for a, b in missing))
                for p in permutations(range(left)) for q in permutations(range(left, left + right))
            }
            assert orbit <= candidates
            candidates -= orbit
            edges, shared = anchor_rows(left, right, missing)
            assert shared == 4
            templates.append({"edges": edges, "orbit_size": len(orbit), "common_columns": shared})
    return {"counts": counts, "templates": templates}


def controls(templates):
    receipts = []
    for i, t in enumerate(templates, 1):
        seed = 106900 + i
        maps, supplied = planted(83, 4, 6, t["edges"], DOMAIN_SIZES, seed)
        forced = choose_slab(4, 6, t["edges"], supplied["pairs"])
        result = solve(83, 4, 6, t["edges"], maps, 10, forced)
        assert result["status"] == "SAT"
        receipts.append({"seed": seed, "result": result})
    return receipts


def main():
    report = topology_classes()
    templates = report["templates"]
    save("ten_topology_classes", report)
    save("ten_class_controls", {"cases": controls(templates), "finished": utc()})
    maps, hashes = load_maps()
    report = {"inputs": hashes, "cases": []}
    available = 180.0
    for t in templates:
        cap = min(90, available)
        if cap <= 0:
            break
        result = solve(83, 4, 6, t["edges"], maps, cap)
        available -= result["cpu_s"]
        report["cases"].append({"template": t, "result": result})
        report["finished"] = utc()
        save("ten_class_eye", report)
        if result["status"] == "SAT":
            return


if __name__ == "__main__":
    main()
