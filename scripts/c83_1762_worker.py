"""The step 1757 compact reader with conditional move menus and exact cores."""
from pathlib import Path
import sys
from time import process_time

from c83_1762_common import ASSETS, awake, read, write


def admit(move, row, n):
    from sc1409_replay_sat import FALSE

    return [move.inverse[site].get((old + 1) % n, FALSE)
            for site, old in enumerate(row)]


def assert_selectors(pool, menus):
    """Only these clauses depend on a retained menu."""
    from sc1409_replay_sat import FALSE, TRUE

    formula = pool.formula
    selectors = {}
    with formula.section("conditional_menus"):
        for x, menu in enumerate(menus):
            if x in pool.case.moves:
                continue
            selector = selectors[x] = formula.fresh()
            rows = [arcs for row in menu if FALSE not in (arcs := admit(pool.moves[x], row, pool.n))]
            choices = []
            for row in rows:
                choice = formula.fresh()
                choices.append(choice)
                formula.add(-choice, selector)
                for arc in row:
                    formula.add(-choice, arc)
            formula.add(-selector, *choices)
            # These redundant clauses rule out all non-menu arcs early.
            for column in zip(*rows, strict=True):
                allowed = sorted(set(column))
                if TRUE not in allowed:
                    formula.add(-selector, *allowed)
            formula.phases.append(-selector)
            if choices:
                formula.phases.append(choices[0])
    return selectors


class Reader:
    """Build the compact formula and run bounded exact lazy replay."""
    def __init__(self, solver, case, root, guess, menus, free, guarded):
        from b83_1757_worker import assert_menus, narrowed_domains
        from cg1426_pool import MeteredFormula, ProjectedModel
        from dc1483_lean import CompactPool
        from sc1409_sat import FixedValues
        from wt1694_solver import key_phases

        self.solver = solver
        self.guarded = guarded
        self.selectors = {}
        self.report = dict(mode="guarded" if guarded else "narrowed", solve_calls=0,
                           candidate_keys=0, failed_replays=0)
        start = process_time()
        self.formula = formula = MeteredFormula(solver)
        if not guarded:
            root, admissions = narrowed_domains(case, root, menus, free)
            if root is None:
                self.pool = None
                self.report["build_cpu_seconds"] = round(process_time() - start, 3)
                return
        self.pool = pool = CompactPool(formula, case, root, 0)
        if pool.names is not None:
            if guarded:
                self.selectors = assert_selectors(pool, menus)
            else:
                with formula.section("hard_menus"):
                    assert_menus(pool, admissions)
            for x, move in enumerate(pool.moves):
                if x not in case.moves:
                    pool.factor(move)
            pool.prepare("B")
            solver.set_phases(key_phases(pool, guess))
            self.values = ProjectedModel(FixedValues(solver))
        self.report.update(build_cpu_seconds=round(process_time() - start, 3),
                           cnf=formula.counts(), selector_count=len(self.selectors))

    def measure(self):
        self.report.update(cnf=self.formula.counts(), sat=self.solver.accum_stats())
        return self.report

    def solve(self, active, cpu_stop, awake_stop, deadline, progress, *, prefix_only=False):
        if self.pool is None or self.pool.names is None:
            return "UNSAT", [], None
        pool, solver = self.pool, self.solver
        assumptions = [self.selectors[x] for x in active] if self.guarded else []
        reverse = dict(zip(assumptions, active, strict=True)) if self.guarded else {}
        last = process_time()
        while process_time() < cpu_stop and awake() < awake_stop:
            deadline(min(awake_stop, awake() + max(1., (cpu_stop - process_time()) * 1.25)))
            solver.conf_budget(240)
            solver.dec_budget(max(12000, 2 * self.formula.variables))
            answer = solver.solve_limited(assumptions=assumptions)
            self.report["solve_calls"] += 1
            if answer is False:
                return "UNSAT", sorted(reverse[lit] for lit in (solver.get_core() or [])), None
            if answer is True:
                if prefix_only:
                    return "SAT_RELAXATION", [], None
                self.report["candidate_keys"] += 1
                key, pushes = pool.candidate(self.values)
                lines, failures = pool.trace(key, pushes, self.values)
                if not failures:
                    return "LEGAL_KEY", [], dict(key, plaintext=lines)
                self.report["failed_replays"] += len(failures)
                for trace, index, partial, glyph in failures:
                    pool.extend(trace, index + 1)
                    pool.explain(key, pushes, trace, index, partial, glyph)
            if process_time() - last >= 8:
                progress()
                last = process_time()
        return ("AWAKE_LIMIT" if awake() >= awake_stop else "CPU_CAP"), [], None


def run(packet_file, root_file, proposal_file, plan_file, output, awake_stop):
    from b83_1757_worker import rank_by_replay
    from cl1466_engine import load_case
    from cw1656_worker import timed_solver
    from nj1606_common import replay
    from wt1694_solver import solver_for

    packet, root, guess, plan = map(read, (packet_file, root_file, proposal_file, plan_file))
    case = load_case(packet_file)
    eligible = sorted(set(range(case.a)) - case.moves.keys())
    free = set(plan["initial_free"])
    assert free <= set(eligible)
    menus = guess["rankings"]
    ordering = rank_by_replay(packet, guess)
    menus = [[menu[i] for i in indices] for menu, indices in zip(menus, ordering, strict=True)]
    hint = dict(guess, T=[menu[0] for menu in menus])
    state = dict(status="SEARCHING", rounds=[], free=sorted(free))
    began = process_time()
    case_stop = began + plan["case_cpu_seconds"]

    def publish(status="SEARCHING", **payload):
        state.update(status=status, free=sorted(free), cpu_seconds=round(process_time() - began, 3), **payload)
        write(output, state)

    def accept(key):
        assert all(x in free or key["T"][x] in menus[x] for x in eligible)
        publish("LEGAL_KEY", key=key, replay=replay(packet, key, "L1249"))

    for number in range(1, plan["max_rounds"] + 1):
        active = [x for x in eligible if x not in free]
        row = dict(number=number, free_before=sorted(free), active=active, reports=[])
        state["rounds"].append(row)
        start = process_time()
        stop = min(case_stop, start + plan["round_cpu_seconds"])
        publish()
        # A restricted certificate is useful immediately. Its UNSAT status,
        # however, has no selector provenance and never chooses a free letter.
        with solver_for("stock") as solver:
            report = dict(mode="narrowed", phase="BUILDING")
            row["reports"].append(report)
            publish()
            reader = Reader(solver, case, root, hint, menus, free, guarded=False)
            report.update(reader.measure())
            def update_narrowed():
                report.update(reader.measure())
                publish()
            fast_stop = min(stop, start + plan["narrowed_cpu_seconds"])
            with timed_solver(solver, ASSETS / "deadline.dylib") as (deadline, _):
                status, _, key = reader.solve(active, fast_stop, awake_stop, deadline, update_narrowed)
            report.update(reader.measure(), status=status, cpu_seconds=round(process_time() - start, 3))
            if key is not None:
                row.update(status=status, cpu_seconds=round(process_time() - start, 3))
                return accept(key)
        del reader
        if process_time() >= stop or awake() >= awake_stop:
            row.update(status="CPU_OR_AWAKE_CAP", cpu_seconds=round(process_time() - start, 3))
            return publish("AWAKE_LIMIT" if awake() >= awake_stop else "ROUND_CPU_CAP")
        with solver_for("stock") as solver:
            core_start = process_time()
            report = dict(mode="guarded", phase="BUILDING")
            row["reports"].append(report)
            publish()
            reader = Reader(solver, case, root, hint, menus, free, guarded=True)
            report.update(reader.measure())

            def update_guarded():
                report.update(reader.measure())
                publish()

            with timed_solver(solver, ASSETS / "deadline.dylib") as (deadline, _):
                status, core, key = reader.solve(active, stop, awake_stop, deadline, update_guarded)
                row.update(status=status, raw_core=core)
                if status == "UNSAT":
                    row["deletions"] = []
                    if len(core) > plan["shrink_above"]:
                        shrink_stop = min(stop, process_time() + plan["deletion_total_cpu_seconds"])
                        for x in core.copy():
                            if len(core) <= plan["shrink_above"] or process_time() >= shrink_stop:
                                break
                            if x not in core:
                                continue
                            tried = [y for y in core if y != x]
                            deletion_start = process_time()
                            result, reduced, _ = reader.solve(
                                tried, min(shrink_stop, deletion_start + plan["deletion_cpu_seconds"]),
                                awake_stop, deadline, update_guarded, prefix_only=True)
                            row["deletions"].append(dict(letter=x, status=result, core=reduced,
                                                         cpu_seconds=round(process_time() - deletion_start, 3)))
                            if result == "UNSAT":
                                core = reduced
                    row["core"] = core
            report.update(reader.measure(), status=status, cpu_seconds=round(process_time() - core_start, 3))
        del reader
        row["cpu_seconds"] = round(process_time() - start, 3)
        if key is not None:
            return accept(key)
        if status != "UNSAT":
            return publish("AWAKE_LIMIT" if status == "AWAKE_LIMIT" else "ROUND_CPU_CAP")
        if not core:
            return publish("UNRESTRICTED_UNSAT")
        if len(free) + len(core) > plan["max_freed"]:
            return publish("RESTRICTED_UNSAT_FREE_LIMIT")
        if number == plan["max_rounds"]:
            return publish("RESTRICTED_UNSAT_ROUND_LIMIT")
        free.update(core)
        row["freed"] = core
        publish()
    raise AssertionError("unreachable round loop")


def main(limit, action, *args):
    import sh1723_guarded_worker as guarded

    guarded.worker.ASSETS = ASSETS
    guarded.check_limit(int(limit))
    if action == "probe":
        guarded.probe()
    elif action == "solve":
        run(*map(Path, args[:-1]), float(args[-1]))
    elif action == "tiny":
        tiny_control(Path(args[0]))
    else:
        raise ValueError(action)


def tiny_control(output):
    """Check that selector gates restrict exactly the chosen legal rows."""
    from collections import defaultdict
    from contextlib import nullcontext
    from types import SimpleNamespace

    from cs1464_engine import legal_rows
    from dc1483_lean import CompactTransport
    from ds1484_packets import legal_row
    from pysat.solvers import Cadical300
    from sc1409_replay_sat import Formula, Permutation, TRUE

    n, readers = 6, [0, 2, 4]
    reference = {x: [tuple(r) for r in legal_rows(n) if legal_row(r, x, readers, n)] for x in (1, 2)}
    checked = defaultdict(int)
    for x, rows in reference.items():
        with Cadical300() as solver:
            formula = Formula(solver)
            formula.section = lambda name: nullcontext()
            domains = [sum(1 << dest for dest in range(n)
                           if old != readers[x] or dest not in readers) for old in range(n)]
            move = Permutation(formula, domains)
            pool = object.__new__(CompactTransport)
            pool.formula, pool.n, pool.factors = formula, n, {}
            pool.factor(move)
            pool.case = SimpleNamespace(moves={i: None for i in range(3) if i != x})
            pool.moves = {x: move}
            selector = assert_selectors(pool, [rows[::3] if i == x else [] for i in range(3)])[x]
            for row in rows:
                arcs = [arc for arc in admit(move, row, n) if arc != TRUE]
                assert solver.solve(assumptions=arcs)
                kept = row in rows[::3]
                assert solver.solve(assumptions=[selector, *arcs]) == kept
                if not kept:
                    assert selector in solver.get_core()
                checked["rows"] += 1
                checked["core_checks"] += not kept
    write(output, dict(checked))


if __name__ == "__main__":
    main(*sys.argv[1:])
