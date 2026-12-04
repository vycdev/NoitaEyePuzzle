"""Certify exact disjoint motif density and residue-edit distance."""

import random
from itertools import combinations
from time import perf_counter

from geometry import MENU, RESIDUES, Panel, csv_labels, load_geometry, popcount, write_receipt
from independent import decode, direct_windows, physical_panels, shift, slots_from_rows
from screen import plants

CAP = 250_000


class Capped(Exception):
    pass


def centroid_candidates(panel, labels, chart, interior_only):
    pupil, order = MENU[chart]
    residues = RESIDUES[pupil]
    candidates = {}
    for horizontal, vertical, _ in panel.motifs():
        if interior_only and not horizontal.interior:
            continue
        assignment = dict(zip(horizontal.cells, order))
        for cell, role in zip(vertical.cells, order):
            assert cell not in assignment or assignment[cell] == role
            assignment[cell] = role
        points = tuple(sorted(assignment.items()))
        assert len(points) == 5
        mask = horizontal.mask | vertical.mask
        weight = sum(residues[labels[cell]] != role for cell, role in points)
        assert mask not in candidates or candidates[mask] == (weight, points)
        candidates[mask] = weight, points
    return candidates


class WeightedPacking:
    def __init__(self, candidates):
        self.candidates = sorted((weight, points, mask) for mask, (weight, points) in candidates.items())
        self.costs = [weight for weight, _, _ in self.candidates]
        self.compatible = [
            sum(1 << j for j in range(i + 1, len(self.candidates)) if not (mask & self.candidates[j][2]))
            for i, (_, _, mask) in enumerate(self.candidates)
        ]

    def optimum(self, size, cap=CAP):
        best_cost = 5 * size + 1
        best = None
        nodes = 0

        def cheap(mask, k):
            lower = 0
            for _ in range(k):
                if not mask:
                    return best_cost
                first = mask & -mask
                lower += self.costs[first.bit_length() - 1]
                mask ^= first
            return lower

        def visit(remaining, need, cost, witness):
            nonlocal best_cost, best, nodes
            nodes += 1
            if nodes > cap:
                raise Capped
            if not need:
                if cost < best_cost:
                    best_cost, best = cost, witness
                return
            while remaining and cost + cheap(remaining, need) < best_cost:
                first = remaining & -remaining
                remaining ^= first
                choice = first.bit_length() - 1
                visit(remaining & self.compatible[choice], need - 1,
                      cost + self.costs[choice], witness + (choice,))

        try:
            all_options = (1 << len(self.candidates)) - 1
            visit(all_options, size, 0, ())
        except Capped:
            return {"status": "UNKNOWN", "nodes": nodes}
        if best is None:
            return {"status": "infeasible_geometry", "nodes": nodes}
        return {"status": "exact", "cost": best_cost, "nodes": nodes,
                "motifs": [self.candidates[choice][1] for choice in best]}


def raw_candidates(raw_windows, labels, chart, interior_only):
    pupil, order = MENU[chart]
    roles = [decode(value)[pupil] for value in labels]
    candidates = {}
    for start, run in raw_windows[0].items():
        if interior_only and shift(start, 0, -1) not in raw_windows[0]:
            continue
        for slot, intersection in enumerate(run):
            vertical_start = shift(shift(start, 0, slot), 1, -slot)
            vertical = raw_windows[1].get(vertical_start)
            if vertical is None:
                continue
            assert vertical[slot] == intersection
            paths = tuple(sorted(set(zip(run, order)) | set(zip(vertical, order))))
            assert len(paths) == len({cell for cell, _ in paths}) == 5
            candidates[paths] = sum(roles[cell] != expected for cell, expected in paths)
    return candidates


def verify_witness(raw, witnesses, size, cost):
    assert len(witnesses) == size
    flat = [cell for motif in witnesses for cell, _ in motif]
    assert len(set(flat)) == len(flat) == 5 * size
    assert sum(raw[tuple(motif)] for motif in witnesses) == cost


def raw_decision(raw, size, budget, cap=CAP):
    candidates = sorted((cost, frozenset(cell for cell, _ in points)) for points, cost in raw.items()
                        if budget is None or cost <= budget)
    if budget is None:
        budget = 5 * size
    nodes = 0
    queue = [(candidates, size, budget)]
    while queue:
        available, need, coins = queue.pop()
        nodes += 1
        if nodes > cap:
            return None, nodes
        if not need:
            return True, nodes
        branches = []
        for i in range(len(available) - need + 1):
            if sum(cost for cost, _ in available[i:i + need]) > coins:
                break
            cost, chosen = available[i]
            remaining = [(price, cells) for price, cells in available[i + 1:]
                         if price <= coins - cost and cells.isdisjoint(chosen)]
            branches.append((remaining, need - 1, coins - cost))
        queue.extend(reversed(branches))
    return False, nodes


def verify_optimum(found, raw, size):
    if found["status"] == "UNKNOWN":
        return {"status": "UNKNOWN", "nodes": 0}
    if found["status"] == "infeasible_geometry":
        decision, nodes = raw_decision(raw, size, None)
        assert decision in (False, None)
        return {"status": "UNKNOWN" if decision is None else "verified", "nodes": nodes}
    cost = found["cost"]
    verify_witness(raw, found["motifs"], size, cost)
    passes, positive_nodes = raw_decision(raw, size, cost)
    assert passes in (True, None)
    fails, negative_nodes = raw_decision(raw, size, cost - 1)
    assert fails in (False, None)
    return {"status": "UNKNOWN" if None in (passes, fails) else "verified",
            "nodes": positive_nodes + negative_nodes}


def brute_cost(candidates, size):
    best = None
    for options in combinations(candidates.items(), size):
        combined = 0
        cost = 0
        for mask, (weight, _) in options:
            if combined & mask:
                break
            combined |= mask
            cost += weight
        else:
            if best is None or cost < best:
                best = cost
    return best


def tiny_controls():
    rng = random.Random(2082010)
    checked = 0
    for _ in range(128):
        height, width = rng.randrange(3, 6), rng.randrange(3, 7)
        frame = [(row, col, 0) for row in range(height) for col in range(width)
                 if rng.random() >= .09]
        slots = {key: i for i, key in enumerate(frame)}
        points = {(18 * col, 6 * row): cell for (row, col, _), cell in slots.items()}
        panel = Panel("toy", len(slots), (points, {}))
        labels = [rng.randrange(125) for _ in frame]
        chart = rng.randrange(len(MENU))
        raw_windows = direct_windows(slots)
        for interior in (False, True):
            candidates = centroid_candidates(panel, labels, chart, interior)
            raw = raw_candidates(raw_windows, labels, chart, interior)
            assert {points: cost for cost, points in candidates.values()} == raw
            problem = WeightedPacking(candidates)
            for size in (1, 2, 3):
                found = problem.optimum(size)
                assert found["status"] != "UNKNOWN"
                assert found.get("cost") == brute_cost(candidates, size)
                assert verify_optimum(found, raw, size)["status"] == "verified"
                checked += 1
    return checked


def check_known_plants(panels, raw_windows):
    verified = 0
    for _, chart, _, locations, (packet, _, _) in plants(panels):
        pupil, order = MENU[chart]
        for panel, raw, labels, motifs in zip(panels[6:], raw_windows, packet[6:], locations[6:]):
            assert len(motifs) == 5
            candidates = centroid_candidates(panel, labels, chart, False)
            raw = raw_candidates(raw, labels, chart, False)
            witnesses = [tuple(sorted(set(zip(h.cells, order)) | set(zip(v.cells, order))))
                         for h, v, _ in motifs]
            verify_witness(raw, witnesses, 5, 0)
            assert all(all(decode(labels[cell])[pupil] == role for cell, role in motif) for motif in witnesses)
            found = WeightedPacking(candidates).optimum(5)
            assert found["cost"] == 0
            assert verify_optimum(found, raw, 5)["status"] == "verified"
            verified += 1
    return verified


def simultaneous(per_panel):
    rows = []
    for size in range(1, 6):
        entry = {"motifs_per_panel": size}
        for panel_count in (2, 3):
            all_tests = []
            has_unknown = False
            for chart in range(len(MENU)):
                for names in combinations(per_panel, panel_count):
                    options = [per_panel[name][chart][size - 1] for name in names]
                    if any(row["status"] == "infeasible_geometry" and row["replay"]["status"] == "verified"
                           for row in options):
                        continue
                    if any(row["status"] == "UNKNOWN" or row["replay"]["status"] == "UNKNOWN" for row in options):
                        has_unknown = True
                    else:
                        all_tests.append((sum(row["cost"] for row in options), chart, names))
            minimum = min((value for value, _, _ in all_tests), default=None)
            summary = {"minimum": minimum, "unknown": has_unknown and minimum != 0,
                       "minimizers": [[chart, list(names)] for value, chart, names in all_tests
                                      if value == minimum]}
            entry[str(panel_count)] = summary
        rows.append(entry)
    return rows


def main():
    start = perf_counter()
    panels = load_geometry()
    raw = physical_panels()
    labels = csv_labels(panels)[6:]
    native = [direct_windows(slots_from_rows(raw[panel.name])) for panel in panels[6:]]
    tiny = tiny_controls()
    plant_checks = check_known_plants(panels, native)
    receipt = {"tiny_finite_checks": tiny, "positive_heldout_checks": plant_checks, "branches_cap": CAP}
    for interior in (False, True):
        per_panel = {}
        for panel, values, raw_windows in zip(panels[6:], labels, native):
            settings = []
            for chart in range(len(MENU)):
                candidates = centroid_candidates(panel, values, chart, interior)
                raw_options = raw_candidates(raw_windows, values, chart, interior)
                assert {points: cost for cost, points in candidates.values()} == raw_options
                problem = WeightedPacking(candidates)
                costs = []
                for size in range(1, 6):
                    found = problem.optimum(size)
                    found["replay"] = verify_optimum(found, raw_options, size)
                    costs.append(found)
                settings.append(costs)
            per_panel[panel.name] = settings
        name = "interior" if interior else "all"
        receipt[name] = {"per_panel": per_panel, "joint": simultaneous(per_panel)}
    receipt["elapsed_seconds"] = perf_counter() - start
    write_receipt("packing.json", receipt)
    for name in ("all", "interior"):
        print(name, [(row["motifs_per_panel"], row["2"]["minimum"], row["3"]["minimum"])
                     for row in receipt[name]["joint"]])
    print({"tiny": tiny, "planted_panels": plant_checks, "elapsed_seconds": receipt["elapsed_seconds"]})


if __name__ == "__main__":
    main()
