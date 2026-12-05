"""Enumerate one binary class per mask and ask for an exact complementary lift."""

from itertools import product
from time import process_time

from common import (
    ANCHOR, GEN, LABELS, RESULTS, check_witness, clause_set, cpu, load, reference, save, sha,
)
from decision import binary_witness, complement, exact_witness, independent_cnf, projection
from guarded import Guarded, compare, independent, model_holds, timed_solve
from pysat.solvers import Glucose42, Minisat22
from qualify392 import control_pair
from search import PHASES, archived, bounds, geometry
from frontier import direct

TOTAL = 420
MAX_MASKS = 4096


def prefix_membership(rows, selected):
    for row in rows.values():
        level = low = high = 0
        for _, triple in row:
            level += 1 - sum(g in selected for g in triple)
            low = min(low, level)
            high = max(high, level)
            if high - low > 1:
                return False
    return True


def oracle(rows, labels, anchor):
    other = tuple(g for g in labels if g != anchor)
    return {
        frozenset((anchor, *(g for g, active in zip(other, bits, strict=True) if active)))
        for bits in product((False, True), repeat=len(other))
        if prefix_membership(rows, {anchor, *(g for g, active in zip(other, bits, strict=True) if active)})
    }


def projected_masks(rows, labels, anchor, deadline, max_masks=MAX_MASKS):
    cnf, top, membership, states = projection(rows, labels, anchor)
    other, n = independent_cnf(rows, labels, anchor)
    assert n == top and clause_set(cnf) == clause_set(other)
    with Glucose42(bootstrap_with=cnf) as kernel:
        for _ in range(max_masks):
            left = deadline - process_time()
            if left < 0.05:
                yield "CPU cap", None
                return
            solved = timed_solve(kernel, [], left)
            if solved is None:
                yield "CPU cap", None
                return
            if not solved:
                yield "exhausted", None
                return
            model = kernel.get_model()
            positive = set(model)
            selected = frozenset(g for g, v in membership.items() if v in positive)
            if anchor == ANCHOR:
                assert set(binary_witness(rows, model, membership, states)["members"]) == selected
            assert prefix_membership(rows, selected)
            kernel.add_clause([-v if g in selected else v for g, v in membership.items()])
            yield "mask", selected
    yield "mask cap", None


def qualification():
    start = process_time()
    settings = [(direct(((w,),), 0, 0), tuple(range(4)), 0)
                for w in product(range(4), repeat=3)]
    for i in range(12):
        labels, phase, plant, shuffled, _ = control_pair(i)
        settings.extend((direct(packet, phase, cutoff), labels, ANCHOR)
                        for packet in (plant, shuffled) for cutoff in (0, 4))
    total = 0
    for rows, labels, anchor in settings:
        expected = oracle(rows, labels, anchor)
        actual = set()
        for status, mask in projected_masks(rows, labels, anchor, start + 35):
            if status == "mask":
                assert mask not in actual
                actual.add(mask)
            else:
                assert status == "exhausted", status
        assert actual == expected
        total += len(actual)
    return {"settings": len(settings), "projected_masks": total, "cpu_seconds": process_time() - start}


def lift(rows, selected, deadline):
    clauses, _, split, states = complement(rows, selected, LABELS)
    left = deadline - process_time()
    if left < 0.05:
        return None, None
    with Glucose42(bootstrap_with=clauses) as kernel:
        answer = timed_solve(kernel, [], left)
        if answer:
            return answer, exact_witness(rows, kernel.get_model(), selected, split, states)
        return answer, None


def try_tape(primary, physical, grid, cutoff, phase, seconds):
    rows = grid[cutoff, phase]
    active = tuple(sorted({ANCHOR, *(g for row in rows.values() for _, triple in row for g in triple)}))
    deadline = process_time() + seconds
    start = cpu()
    record = {"phase": phase, "cutoff": cutoff, "status": "UNKNOWN",
              "masks_tested": 0, "active_palette_with_anchor": len(active)}
    masks = []
    for status, selected in projected_masks(rows, active, ANCHOR, deadline):
        if status != "mask":
            record["reason"] = status
            break
        answer, witness = lift(rows, selected, deadline)
        if answer is None:
            record["reason"] = "complement CPU cap"
            break
        record["masks_tested"] += 1
        masks.append(sum(1 << g for g in selected))
        if answer:
            cnf = Guarded(grid[58, phase], 58, 64)
            other, top = independent(grid[58, phase], 58, 64)
            compare(cnf, other, top)
            units = cnf.units(cutoff)
            fixed = [cnf.flags[g][c] for g, c in witness["chart"].items()]
            with Minisat22(bootstrap_with=other) as kernel:
                assert kernel.solve(assumptions=units + fixed)
                model_holds(other, units + fixed, kernel.get_model())
            record["replay"] = check_witness(primary, physical, phase, cutoff, witness)
            target = RESULTS / f"project_raw{cutoff}_phase{phase}_witness.json"
            save(target, {"phase": phase, "cutoff": cutoff, **witness})
            record.update(status="SAT", witness=target.name, witness_sha256=sha(target))
            break
    mask_path = GEN / f"project_raw{cutoff}_phase{phase}_memberships.json"
    save(mask_path, {"active_palette": active, "selected_masks": masks})
    record["membership_sha256"] = sha(mask_path)
    record["membership_file"] = mask_path.name
    record["cpu_seconds"] = cpu() - start
    return record


def main():
    start = cpu()
    result = {"qualification": qualification(), "records": []}
    target = RESULTS / "projection.json"
    save(target, result)
    print("projection qualification", result["qualification"], flush=True)
    primary, physical, _ = reference()
    grid = geometry(primary, physical)
    attempts = []
    order = [(63, 2), (59, 0), *((c, p) for c in reversed(range(59, 64)) for p in PHASES)]
    for cutoff, phase in order:
        native = RESULTS / "native_replay.json"
        native_records = load(native)["records"] if native.exists() else []
        records = archived() + load(RESULTS / "primary.json")["records"] + native_records + result["records"]
        (lo, hi), matrix = bounds(grid, records)
        if hi - lo <= 1:
            break
        if not lo < cutoff < hi or matrix[cutoff][phase]:
            continue
        if any(phase == p and grid[c, p] == grid[cutoff, phase] for c, p in attempts):
            continue
        budget = min(75, TOTAL - (cpu() - start) - 3)
        if budget < 1:
            break
        attempts.append((cutoff, phase))
        r = try_tape(primary, physical, grid, cutoff, phase, budget)
        result["records"].append(r)
        result["cpu_seconds"] = cpu() - start
        save(target, result)
        print("projection", cutoff, phase, r, flush=True)
    result["cpu_seconds"] = cpu() - start
    save(target, result)


if __name__ == "__main__":
    main()
