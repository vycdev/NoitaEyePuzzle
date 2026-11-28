"""Bounded checks of one puzzle sheet with an increasing window ladder."""
from math import log2
from time import process_time

from wl2011_model import Encoding, check_closure_proof, closure_conflict
from wl2011_replay import ladder, verify, windows_at
from wl2011_runtime import check_clock

BOUNDS = {"A": (16, 16), "B": (2, 35)}
RUNGS = (1, 2, 4, 8, 12, 18)
PREFIX_BUDGETS = (0.02, 0.025, 0.035, 0.045, 0.065)

def selected(packet, indices):
    return list(zip(indices, windows_at(packet, indices), strict=True))

def structural_core(packet, indices):
    indices = indices.copy()
    for index in indices.copy():
        trial = [x for x in indices if x != index]
        if closure_conflict(packet, selected(packet, trial)):
            indices = trial
    items = selected(packet, indices)
    proof = closure_conflict(packet, items)
    assert proof and check_closure_proof(packet, items, proof)
    return indices, proof

def branch(packet, bounds, limit, budget):
    start = process_time()
    deadline = start + budget
    order = ladder(packet)
    rows = []
    # Cheap exact proof first, before allocating the board variables.
    for size in RUNGS:
        indices = order[:size]
        items = selected(packet, indices)
        path = closure_conflict(packet, items)
        if path:
            assert check_closure_proof(packet, items, path)
            core, proof = structural_core(packet, indices)
            return dict(status="UNSAT", deepest_rung=size, first_fail_rung=size,
                        cpu_seconds=process_time() - start,
                        method="checked chart equality path", core=core, proof=proof,
                        inclusion_minimal_for_chart_closure=True, rungs=rows), None
        rows.append(dict(rung=size, chart_closure="NO_CONTRADICTION"))
    enc = Encoding(packet, bounds, limit)
    try:
        for j, size in enumerate(RUNGS):
            check_clock(30)
            if process_time() >= deadline:
                break
            indices = order[:size]
            enc.extend(indices)
            until = min(deadline, process_time() + budget * PREFIX_BUDGETS[j]) if j < len(PREFIX_BUDGETS) else deadline
            before = process_time()
            status, witness, refinements = enc.solve(until)
            rows[j].update(status=status, solve_cpu_seconds=process_time() - before,
                           refinements=refinements, **enc.shape())
            if status == "UNSAT":
                return dict(status=status, first_fail_rung=size, deepest_rung=size,
                            cpu_seconds=process_time() - start, method="CaDiCaL", rungs=rows), None
            if size == len(order) and status == "SAT":
                return dict(status=status, deepest_rung=size, cpu_seconds=process_time() - start,
                            method="CaDiCaL and physical replay", rungs=rows), witness
        depth = max((row["rung"] for row in rows if "status" in row), default=0)
        return dict(status="CAPPED", deepest_rung=depth, cpu_seconds=process_time() - start,
                    method="CaDiCaL", rungs=rows), None
    finally:
        enc.close()

def membership(packet, witness, bounds, limit):
    start = process_time()
    order = ladder(packet)
    checked = []
    for size in RUNGS:
        indices = order[:size]
        windows = windows_at(packet, indices)
        assert verify(packet, windows, witness, *bounds, limit)
        assert not closure_conflict(packet, selected(packet, indices))
        checked.append(size)
    enc = Encoding(packet, bounds, limit)
    try:
        enc.extend(order)
        for p, q in enumerate(witness["move"]):
            if p != q:
                enc.ground_arc(p, q)
        status, found, refinements = enc.solve(start + 12, enc.pin(witness))
        assert status == "SAT" and refinements == 0 and found == witness, status
    finally:
        enc.close()
    return dict(physically_checked_rungs=checked, pinned_full_cnf="SAT",
                cpu_seconds=process_time() - start)


def second_check(packet, bounds, limit, initial, budget):
    deadline = process_time() + budget
    indices = ladder(packet)[:initial["first_fail_rung"]]

    def solve_subset(subset, until):
        enc = Encoding(packet, bounds, limit, backend="glucose42")
        try:
            enc.extend(subset)
            return enc.solve(until)[0]
        finally:
            enc.close()

    structural = initial["method"] == "checked chart equality path"
    if structural:
        indices = initial["core"].copy()
        assert check_closure_proof(packet, selected(packet, indices), initial["proof"])
        for index in indices:
            subset = [x for x in indices if x != index]
            assert not closure_conflict(packet, selected(packet, subset))
        proof = "UNSAT"
    else:
        proof = solve_subset(indices, min(deadline, process_time() + budget * 0.5))
    deleted = []
    if proof == "UNSAT":
        for index in indices.copy():
            if process_time() >= deadline:
                break
            trial = [x for x in indices if x != index]
            per_deletion = budget / (len(initial["core"]) if structural else 36)
            status = solve_subset(trial, min(deadline, process_time() + per_deletion))
            deleted.append(dict(window=index, status=status))
            if status == "UNSAT":
                indices = trial
    minimal = set(indices) <= {item["window"] for item in deleted if item["status"] == "SAT"}
    method = "independent equality-path replay and Glucose 4.2 deletions" if structural else "Glucose 4.2"
    return dict(confirmed=proof == "UNSAT", method=method, result=proof, core=indices,
                minimal_for_tested_model=proof == "UNSAT" and minimal,
                minimal_for_chart_closure=structural, deletion=deleted)


def stretches(packet):
    forks = {(i, j): f for i, j, f in packet["opening_pairs"]}
    groups = {}
    for index, (i, s, j, t, _) in enumerate(packet["windows"], 1):
        f = forks[i, j]
        groups[f"w{index}-left"] = [(i, p) for p in range(f, s)]
        groups[f"w{index}-right"] = [(j, p) for p in range(f, t)]
    return groups

def probes(packet, bounds, limit, budget, witness, truth=None):
    start = process_time()
    deadline = start + budget
    groups = stretches(packet)
    enc = Encoding(packet, bounds, limit)
    try:
        enc.extend(ladder(packet))
        # Test possible support values, then both sides of each space-count range,
        # then individual moved positions and canonical move arcs.
        support = {}
        sizes = list(range(bounds[0], bounds[1] + 1))
        known_size = sum(i != q for i, q in enumerate(witness["move"]))
        slice_cpu = budget / (max(1, len(sizes) + 2 * len(groups) + 2 * packet["n"]))

        def query(guard):
            if process_time() >= deadline:
                return "CAPPED", None
            status, recovered, _ = enc.solve(min(deadline, process_time() + slice_cpu), [guard])
            return status, recovered

        def ask(guard):
            return query(guard)[0]

        for k in sizes:
            support[k] = "SAT" if k == known_size else ask(enc.guard_count(enc.moved, k, k))
        result = {}
        for name, cells in groups.items():
            lits = [enc.flags[cell] for cell in cells]
            minimum = len(cells) // (limit + 1)
            maximum = (len(cells) + 1) // 2

            def count(flags):
                return sum(flags[i][t] for i, t in cells)

            lower, upper = minimum, maximum
            low_witness = high_witness = count(witness["schedule"])
            assert minimum <= low_witness <= maximum
            unresolved = []
            while lower < low_witness:
                test = (lower + low_witness - 1) // 2
                status, found = query(enc.guard_count(lits, lower, test))
                if status == "UNSAT":
                    lower = test + 1
                elif status == "SAT":
                    low_witness = count(found["schedule"])
                else:
                    unresolved.append(["lower", test, status])
                    break
            while upper > high_witness:
                test = (upper + high_witness + 2) // 2
                status, found = query(enc.guard_count(lits, test, upper))
                if status == "UNSAT":
                    upper = test - 1
                elif status == "SAT":
                    high_witness = count(found["schedule"])
                else:
                    unresolved.append(["upper", test, status])
                    break
            if truth is not None:
                assert lower <= count(truth["schedule"]) <= upper
            result[name] = dict(outer_range=[lower, upper], witnessed_extrema=[low_witness, high_witness],
                exact_extrema=[lower == low_witness, upper == high_witness], unresolved=unresolved,
                marginal_bits=log2((maximum - minimum + 1) / (upper - lower + 1)))
        arcs, positions = [], []
        for p, q in enumerate(witness["move"]):
            if process_time() >= deadline:
                break
            arc = enc.move[p][q]
            if ask(-arc) == "UNSAT":
                assert truth is None or truth["move"][p] == q
                arcs.append([p, q])
            moved = enc.moved[p] if p != q else -enc.moved[p]
            if ask(-moved) == "UNSAT":
                assert truth is None or (truth["move"][p] != p) == (p != q)
                positions.append([p, p != q])
        if truth is not None:
            planted_size = sum(i != q for i, q in enumerate(truth["move"]))
            assert support[planted_size] != "UNSAT"
        return dict(cpu_seconds=process_time() - start, support=support, counts=result,
                    forced_arcs=arcs, forced_support_sites=positions,
                    size_bits=log2(len(sizes) / sum(x != "UNSAT" for x in support.values())))
    finally:
        enc.close()
