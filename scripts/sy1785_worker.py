"""One footprint-bounded worker for the symbolic practice reader."""

import os
from pathlib import Path
import sys
from time import process_time

from ft1578_runtime import GIB, ROOT, awake, read, write

WORK = ROOT / "generated/symrow_1785"
ASSETS = WORK / "assets"


def guarded_inputs(paths):
    permitted = {path.resolve() for path in paths}
    assets = ASSETS.resolve()

    def audit(event, args):
        if event != "open" or not isinstance(args[0], (str, bytes, Path)):
            return
        target = Path(os.fsdecode(args[0])).resolve()
        if "generated" in target.parts and target not in permitted and not target.is_relative_to(assets):
            if target.is_relative_to(WORK / "tmp"):
                return
            raise PermissionError(f"Unexported practice input: {target}")

    sys.addaudithook(audit)


def solve_arm(case, root, guess, menus, free, incumbents, stop, end, report):
    from cg1426_pool import MeteredFormula, ProjectedModel
    from cw1656_worker import timed_solver
    from rr1702_solver import pull_rows, restrict_root
    from sc1409_sat import FixedValues
    from sy1785_symbolic import EmptyEmission, SymbolicPool, add_menus, constrain_menus
    from wt1694_solver import key_phases, solver_for

    if incumbents:
        root, reason = restrict_root(case, root, pull_rows(case, guess["T"]), free)
        if root is None:
            return None, reason
    root, admitted = constrain_menus(case, root, menus, free, incumbents)
    if root is None:
        return None, "MENU_ARC_CONFLICT"

    with solver_for("stock") as solver:
        formula = MeteredFormula(solver)
        try:
            pool = SymbolicPool(formula, case, root, free)
            add_menus(pool, admitted)
            pool.prepare("B")
        except EmptyEmission:
            return None, "UNSAT"
        solver.set_phases(key_phases(pool, guess))
        model = ProjectedModel(FixedValues(solver))
        counts = dict(calls=0, models=0, replay_failures=0)
        last = 0.

        def tick():
            nonlocal last
            last = process_time()
            report(counts | dict(cnf=formula.counts(), sat=solver.accum_stats(),
                                 topology=dict(pool.topology)))

        tick()
        with timed_solver(solver, ASSETS / "deadline.dylib") as (deadline, _timed_out):
            while process_time() < stop and awake() < end:
                deadline(min(end, awake() + max(.1, (stop - process_time()) * 1.4)))
                solver.conf_budget(240)
                solver.dec_budget(max(12000, 2 * formula.variables))
                solved = solver.solve_limited()
                counts["calls"] += 1
                if solved is False:
                    tick()
                    return None, "UNSAT"
                if solved:
                    counts["models"] += 1
                    key, pushes = pool.candidate(model)
                    text, failures = pool.trace(key, pushes, model)
                    if not failures:
                        key["plaintext"] = text
                        tick()
                        return key, "LEGAL_KEY"
                    counts["replay_failures"] += len(failures)
                    try:
                        for path, index, partial, glyph in failures:
                            pool.extend(path, index + 1)
                            pool.explain(key, pushes, path, index, partial, glyph)
                    except EmptyEmission:
                        tick()
                        return None, "UNSAT"
                if process_time() - last >= 4:
                    tick()
        tick()
    return None, "ARM_CPU_CAP" if awake() < end else "AWAKE_CAP"


def search(packet, root, proposal, soft, selection, output, s, cap, end):
    from cl1466_engine import load_case
    from nj1606_common import replay

    guarded_inputs([packet, root, proposal, soft, selection, output, output.with_suffix(".json.tmp")])
    stop = process_time() + cap
    free = read(selection)["order"][:s]
    assert len(free) == s and 1 <= s <= 3 and len(set(free)) == s
    data, root_data, guess = map(read, (packet, root, proposal))
    case = load_case(packet)
    menus = guess["rankings"]
    attempts = []
    for label, incumbents, end_cpu in (("incumbents", True, stop - cap * .74),
                                      ("saved-menus", False, stop)):
        started = process_time()
        stat = {}

        def report(row):
            stat.update(row)
            write(output, dict(status="SEARCHING", free=free,
                               attempts=[*attempts, stat | {"arm": label}]))

        key, state = solve_arm(case, root_data, guess, menus, set(free), incumbents, end_cpu, end, report)
        attempts.append(stat | dict(arm=label, status=state, cpu_seconds=process_time() - started))
        if key is not None:
            assert all(x in free or row in menus[x] for x, row in enumerate(key["T"]))
            write(output, dict(status=state, free=free, key=key, attempts=attempts,
                               replay=replay(data, key, "L1249")))
            return
        if not incumbents:
            final = "RESTRICTED_UNSAT" if state in {"UNSAT", "MENU_ARC_CONFLICT"} else state
            write(output, dict(status=final, free=free, attempts=attempts))


def dispatch(limit, phase, *args):
    import sh1723_guarded_worker as guarded

    guarded.worker.ASSETS = ASSETS
    if phase == "native-work":
        import cs1767_worker

        cs1767_worker.WORK, cs1767_worker.ASSETS = WORK, ASSETS
        return cs1767_worker.main(str(limit), phase, *args)
    guarded.check_limit(limit)
    if phase == "repair":
        import cs1767_worker

        cs1767_worker.WORK, cs1767_worker.ASSETS = WORK, ASSETS
        return cs1767_worker.main(str(limit), phase, *args)
    if phase == "symbolic":
        return search(*map(Path, args[:6]), int(args[6]), float(args[7]), float(args[8]))
    if phase == "select":
        from sy1785_symbolic import rank_rows

        packet, proposal, soft, out = map(Path, args)
        guarded_inputs([packet, proposal, soft, out, out.with_suffix(".json.tmp")])
        return write(out, rank_rows(read(packet), read(proposal), soft))
    if phase == "root":
        import ws1709_worker

        ws1709_worker.NATIVE = ASSETS / "ws1709_root.dylib"
        return ws1709_worker.export_root(*map(Path, args))
    if phase == "checks":
        from sy1785_checks import run

        return run(Path(args[0]))
    if phase == "layouts":
        from sy1785_checks import layout_audit

        return layout_audit(Path(args[0]))
    raise ValueError(phase)


if __name__ == "__main__":
    limit, action, *params = sys.argv[1:]
    assert int(limit) == 5 * GIB
    dispatch(int(limit), action, *params)
