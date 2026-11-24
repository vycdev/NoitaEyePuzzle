"""Compare whether a recovered outside-menu row is forced in a fixed key slice."""

from dataclasses import replace
from time import process_time

from jp1746_checks import REPORT, geometry, record
from jp1746_model import build, infer
from jp1746_solver import BASE, RUN, awake, native_deadline, read, row_literals
from cl1466_checks import toy_root
from cl1466_engine import load_case
from pysat.solvers import Cadical300
from sc1409_sat import FixedValues, SEED


def alternative(case, root, branches, index, target, tied, cpu, wall):
    before = process_time()
    with Cadical300() as solver:
        solver.configure({"seed": SEED})
        model = build(solver, case, root, branches, windows=tied)
        row = row_literals(model, index, target)
        assert -1 not in row
        model.formula.add(*(-lit for lit in row))
        remaining = cpu - (process_time() - before)
        if remaining <= 0 or awake() >= wall:
            result = None
        else:
            with native_deadline(FixedValues(solver)) as clock:
                clock(remaining, wall)
                result = solver.solve_limited()
        status = "SAT_ALTERNATIVE" if result is True else "UNSAT_ALTERNATIVE" if result is False else "CAP"
        return dict(status=status, cpu_seconds=round(process_time() - before, 3),
                    decisions=solver.accum_stats()["decisions"])


def run():
    plan = read(RUN / "pilot.json")
    limits = read(REPORT / "STAGE2_START.json")
    end = limits["deadline_awake"]
    historical = read(REPORT / "PILOT_GRADES.json")["cases"]
    g = geometry()
    cases = {}
    for spec in plan["cases"]:
        label = spec["label"]
        grade = historical.get(label) or {}
        outside = grade.get("recovered_rows_outside_v6") or []
        witness = BASE / label / "witness_0.json"
        if not outside or not witness.exists():
            continue
        state = read(BASE / label / "PROGRESS.json")
        available = 1800 - state["cpu_seconds"] - state.get("root_control_cpu_seconds", 0) - 3
        if available <= 0 or awake() >= end:
            continue
        per = min(22, available / (2 * len(outside)))
        original = load_case(spec["packet"])
        branches, _ = infer(original, g["windows"], g["edits"])
        key = read(witness)["key"]
        rows = {}
        for x in outside:
            partial = replace(original, names=dict(enumerate(key["q"])),
                              moves={i: row for i, row in enumerate(key["T"]) if i != x})
            root = toy_root(partial)
            tied, untied = [alternative(partial, root, branches, x, key["T"][x], mode, per, end)
                            for mode in (True, False)]
            rows[x] = dict(tied=tied, untied=untied,
                           conditional_window_forcing=(tied["status"], untied["status"]) ==
                           ("UNSAT_ALTERNATIVE", "SAT_ALTERNATIVE"))
        cases[label] = rows
    record("CONDITIONAL_FORCING", cases=cases, condition="Fix the recovered reset and every other move row")


if __name__ == "__main__":
    run()
