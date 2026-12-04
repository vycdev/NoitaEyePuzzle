"""Known row errors and complete deletion-menu replay on matched carriers."""

from collections import Counter, defaultdict
from itertools import combinations
import time

import replay as audit
import periodic as primary

FIELD = 83


def mask_plan(raw, count):
    for size in range(3):
        for deleted in combinations(range(1, count+1), size):
            retained = {row: raw[row] for row in range(1, count+1) if row not in deleted}
            yield deleted, audit.registration(retained)


def audit_deletions(bodies, period, pairs, count, plan):
    observed = primary.observe(bodies, pairs)
    report = primary.deletion_menu(observed, count, period)
    known_order = {(pair.left, pair.right): i for i, pair in enumerate(pairs)}
    retained_counts = Counter()
    compatible = []
    assert len(report) == len(plan)
    for result, (deleted, independent_registration) in zip(report, plan):
        ordered = sorted(independent_registration, key=lambda pair: known_order[pair[:2]])
        observations = audit.observations(bodies, ordered)
        _, _, basis, failures = audit.check_system(observations, period, audit.ZERO)
        assert result == [deleted, len(observations), len(basis), len(failures)]
        retained_counts[len(deleted)] += 1
        if not failures:
            compatible.append(deleted)
    return dict(retained_counts), compatible


def clean_paths(plan, edges, period, independent):
    widths = {tuple(edge[1][:2]): edge[1].rows[0] for edge in edges}
    for deleted, registration in plan:
        retained = {a for a in widths if widths[a] not in deleted}
        if not retained:
            continue
        equations = [(a[1] % period, b[1] % period, 0) for a, b, _ in registration
                     if (a, b) not in widths]
        if independent:
            reducer = audit.Elimination()
            for a, b, rhs in equations:
                _, bad = reducer.add(audit.coefficients(a, b), rhs)
                assert not bad
            for a, b in retained:
                free, _ = reducer.reduce(audit.coefficients(a[1] % period, b[1] % period), 0)
                if free:
                    return False
        else:
            forest = primary.forest(period, equations)
            for a, b in retained:
                if forest.component[a[1] % period] != forest.component[b[1] % period]:
                    return False
    return True


def fault_sites(pooled, plans, period):
    uses = defaultdict(list)
    for pair in pooled:
        for cell in pair[:2]:
            uses[cell].append(pair)
    sites = [(cell, pairs[0]) for cell, pairs in sorted(uses.items())
             if len(pairs) == 1 and len(pairs[0].rows) == 1 and pairs[0].rows[0] <= 9]
    tested_pairs = set()
    for first, second in combinations(sites, 2):
        if first[1].rows == second[1].rows:
            continue
        signature = tuple(pair for _, pair in (first, second))
        if signature in tested_pairs:
            continue
        tested_pairs.add(signature)
        supported = [clean_paths(plan, (first, second), period, False) for plan in plans]
        independently = [clean_paths(plan, (first, second), period, True) for plan in plans]
        assert supported == independently
        if all(supported):
            return first, second
    return None


def mutate(bodies, sites):
    changed = [list(body) for body in bodies]
    for (panel, at), _ in sites:
        neighbors = changed[panel][max(0, at-1):at+2]
        changed[panel][at] = next(rank for rank in range(FIELD) if rank not in neighbors)
    assert all(all(a != b for a, b in zip(body, body[1:])) for body in changed)
    assert {(p, i) for p, body in enumerate(bodies) for i, rank in enumerate(body)
            if changed[p][i] != rank} == {cell for cell, _ in sites}
    return changed


def run():
    began = time.monotonic()
    (train, _, pool), _ = primary.geometry()
    raw, _, _, independent_pool = audit.layouts()
    calibration = primary.load("calibration")
    scopes = {
        label: (pairs, count, list(mask_plan(raw, count)))
        for label, pairs, count in (("training", train, 9), ("all_atlas", pool, 18))
    }
    plans = [plan for _, _, plan in scopes.values()]
    fault_layouts = {p: fault_sites(pool, plans, p) for p in primary.PERIODS}
    ordinary, faults = [], []
    negative_restorations = Counter()
    test_count = fault_count = 0

    for case, saved in enumerate(calibration["cases"]):
        frames = audit.regenerate(independent_pool, case, saved)
        ordinary_case, fault_case = {}, {}
        true = saved["period"]
        for arm, bodies in frames.items():
            ordinary_case[arm] = {}
            for period in primary.PERIODS:
                for scope, (pairs, count, plan) in scopes.items():
                    counts, compatible = audit_deletions(bodies, period, pairs, count, plan)
                    test_count += len(plan)
                    if arm == "plant" and period == true:
                        assert len(compatible) == len(plan)
                    if arm != "plant":
                        for mask in compatible:
                            negative_restorations[(arm, len(mask))] += 1
                    status = dict(Counter(map(len, compatible)))
                    ordinary_case[arm][f"{period}/{scope}"] = {"cases": counts, "consistent": status}
                    if arm != "plant" and compatible:
                        ordinary_case[arm][f"{period}/{scope}"]["consistent_masks"] = compatible
        sites = fault_layouts[true]
        if sites is not None:
            for number in (1, 2):
                use = sites[:number]
                faulty = mutate(frames["plant"], use)
                rows = {pair.rows[0] for _, pair in use}
                fault_case[number] = {}
                for scope, (pairs, count, plan) in scopes.items():
                    _, compatible = audit_deletions(faulty, true, pairs, count, plan)
                    fault_count += len(plan)
                    expected = [deleted for deleted, _ in plan if rows.issubset(deleted)]
                    assert compatible == expected
                    fault_case[number][scope] = compatible
        ordinary.append(ordinary_case)
        faults.append(fault_case)

    primary.save("withdrawal_controls", {
        "ordinary": ordinary, "faults": faults,
        "ordinary_cases": test_count, "fault_cases": fault_count,
        "fault_sites": fault_layouts,
        "negative_restorations": [[key, value] for key, value in sorted(negative_restorations.items())],
        "elapsed_seconds": time.monotonic() - began, "finished": primary.utc(),
    })
    print("Ordinary deletion decisions", test_count)
    print("Known-fault deletion decisions", fault_count, "with sites", fault_layouts)
    print("Negative restorations", dict(negative_restorations))


if __name__ == "__main__":
    run()
