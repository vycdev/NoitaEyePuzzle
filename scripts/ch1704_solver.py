"""Use contradictions between fixed move rows to diagnose a practice key."""

from collections import Counter
from contextlib import ExitStack
import json
from pathlib import Path
import os
import signal
import sys
from time import process_time

from pysat.examples.rc2 import RC2
from pysat.formula import WCNF

from ch1704_native import NATIVE_SECONDS, NativeRoot
from ds1484_packets import legal_row
from ft1578_runtime import awake, read, write
from rr1702_solver import (
    BranchTimeout, check_certificate, pull_rows, reset_witness, restrict_root,
    solve_branch, timed_out, variant,
)
from sc1409_replay_sat import FALSE
from wt1694_solver import key_phases, limit_search_reads, solver_for, stock

SIZE_LIMIT = 6
CORE_CHECKS = 32
CORE_SECONDS = 4
CORE_NATIVE_SECONDS = .15
NARROW_SECONDS = (75, 240)
SHARED_BUILD_SECONDS = 120
SHARED_SECONDS = (20, 45)


def minimum_hit(rows, cores, margins, excluded=(), covered=()):
    """Optimize cardinality, then summed margin, then the ascending row tuple."""
    if frozenset() in cores:
        return None
    literal = {x: i + 1 for i, x in enumerate(rows)}
    scale = 1 << len(rows)
    cardinality = (1 + sum(margins[x] for x in rows)) * scale
    problem = WCNF()
    for core in sorted(cores, key=lambda c: (len(c), sorted(c))):
        problem.append([literal[x] for x in sorted(core)])
    for rejected in excluded:
        problem.append([-literal[x] if x in rejected else literal[x] for x in rows])
    for diagnosis in covered:
        problem.append([-literal[x] for x in sorted(diagnosis)])
    for x, lit in literal.items():
        problem.append([-lit], weight=cardinality + scale * margins[x] - (scale >> lit))
    with RC2(problem, solver="g4") as solver:
        model = solver.compute()
    if model is None:
        return None
    return frozenset(x for x, lit in literal.items() if lit in model)


def make_gates(pool, rows, first):
    gates = {}
    with pool.formula.section("ch1704_fixed_rows"):
        for x in rows:
            gate = gates[x] = pool.formula.fresh()
            for new, old in enumerate(first[x]):
                pool.formula.add(-gate, pool.moves[x].inverse[new].get((old + 1) % pool.n, FALSE))
    return gates


def with_deadline(deadline, action):
    if awake() >= deadline:
        raise BranchTimeout
    signal.setitimer(signal.ITIMER_REAL, deadline - awake())
    try:
        return action()
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)


class Puzzle:
    """Use the 1702 segment proof and narrowed solve, with a gated SAT fallback."""

    def __init__(self, stack, case, root, guess, deadline, native=None):
        self.stack, self.case, self.root = stack, case, root
        self.guess, self.deadline = guess, deadline
        self.rows = tuple(x for x in range(case.a) if x not in case.moves)
        self.all_rows = frozenset(self.rows)
        self.pulled = pull_rows(case, guess["T"])
        self.shared = None
        self.shared_build_attempted = False
        self.counts = Counter()
        self.native = native
        assert all(guess["T"][x] == row for x, row in case.moves.items())

    def narrow(self, active):
        self.counts["segment_checks"] += 1
        return restrict_root(self.case, self.root, self.pulled, self.all_rows - active)

    def propagate(self, active, deadline):
        cap = min(NATIVE_SECONDS, int(deadline - awake()))
        if cap < 1:
            return None
        self.counts["native_root_checks"] += 1
        return self.native.propagate(self.case, self.guess["T"], active, cap)

    def prefix_witness(self, masks):
        n = self.case.n
        rows = self.guess["T"].copy()
        for x in self.rows:
            row = masks[x * n:(x + 1) * n]
            if all(mask.bit_count() == 1 for mask in row):
                rows[x] = [(mask.bit_length() - 2) % n for mask in row]
                if not legal_row(rows[x], x, self.case.readers, n):
                    return None
        return reset_witness(self.case, rows, pull_rows(self.case, rows))

    def build_shared(self):
        self.shared_build_attempted = True
        self.counts["shared_builds"] += 1
        with ExitStack() as building:
            solver = building.enter_context(solver_for(variant(self.case)))
            pool = stock.build(solver, self.case, self.root, variant(self.case))
            gates = make_gates(pool, self.rows, self.guess["T"])
            if pool.names is not None:
                solver.set_phases(key_phases(pool, self.guess))
            self.stack.enter_context(building.pop_all())
        self.shared = solver, pool, gates

    def gated(self, active, end, *, extract):
        solver, pool, gates = self.shared
        if pool.names is None:
            return "UNSAT", None, frozenset()
        assumptions = [gates[x] for x in sorted(active)]
        rows_by_lit = {gates[x]: x for x in active}
        while awake() < end:
            solver.conf_budget(240)
            solver.dec_budget(max(12_000, 2 * pool.formula.variables))
            result = solver.solve_limited(assumptions=assumptions)
            self.counts["gated_sat_calls"] += 1
            if result is False:
                core = frozenset(rows_by_lit[lit] for lit in (solver.get_core() or []))
                return "UNSAT", None, core
            if result is True:
                return "SAT", stock.extract(pool, solver, "eager")[0] if extract else None, None
        return "TIME_CAP", None, None

    def exact_rebuild(self, narrowed, end):
        with solver_for(variant(self.case)) as solver:
            pool = with_deadline(end, lambda: stock.build(solver, self.case, narrowed, variant(self.case)))
            if pool.names is None:
                return "UNSAT", None
            solver.set_phases(key_phases(pool, self.guess))
            verdict, key, _ = solve_branch(self.case, narrowed, self.guess, end, (solver, pool))
        return verdict, key

    def query(self, active, attempt):
        narrowed, reason = self.narrow(active)
        if narrowed is None:
            return "UNSAT", None, active, reason
        if active == self.all_rows:
            key = reset_witness(self.case, self.guess["T"], self.pulled)
            if key is not None:
                return "SAT", key, None, "inferred reset"
        if self.native is not None:
            tightened = self.propagate(active, self.deadline)
            if tightened is not None:
                if not tightened["root_consistent"]:
                    return "UNSAT", None, active, "native prefix"
                masks = [a & b for a, b in zip(
                    tightened["root_domains"], narrowed["root_domains"], strict=True
                )]
                if not all(masks):
                    return "UNSAT", None, active, "native prefix"
                narrowed = dict(narrowed, root_domains=masks)
                key = self.prefix_witness(masks)
                if key is not None:
                    return "SAT", key, None, "propagated rows and reset"
        tier = min(attempt, 1)

        # The full-text rebuild collapses fixed routes to constants. Restrictions
        # depend on active, so its contradiction is attributed to the entire set.
        # Keep the same rebuild order and budget on the paired shuffle.
        if self.shared is None:
            begin = awake()
            self.counts["narrowed_solves"] += 1
            try:
                verdict, key = self.exact_rebuild(narrowed, min(self.deadline, begin + NARROW_SECONDS[tier]))
            except BranchTimeout:
                verdict, key = "TIME_CAP", None
            if verdict != "TIME_CAP":
                return verdict, key, active, "narrowed 1702 formula"

        # The shared formula can retain native learned clauses across candidates.
        # Above 64 cards use the narrower rebuild only.
        if self.case.n <= 64 and not self.shared_build_attempted:
            try:
                with_deadline(min(self.deadline, awake() + SHARED_BUILD_SECONDS), self.build_shared)
            except BranchTimeout:
                pass
        if self.shared is not None:
            verdict, key, core = self.gated(
                active, min(self.deadline, awake() + SHARED_SECONDS[tier]), extract=True
            )
            return verdict, key, core, "gated 1702 formula"
        return "TIME_CAP", None, None, "narrowed 1702 formula"

    def minimize(self, core, margins, method):
        """Only drop assumptions after a sound contradiction on the remainder."""
        deadline = min(self.deadline, awake() + CORE_SECONDS)
        tests = 0
        for x in sorted(core, key=lambda x: (-margins[x], x)):
            if tests >= CORE_CHECKS or awake() >= deadline:
                break
            if x not in core:
                continue
            trial = core - {x}
            tests += 1
            limited, _ = self.narrow(trial)
            if limited is None:
                core = trial
            elif self.native is not None and method == "native prefix":
                result = self.propagate(trial, deadline)
                if result is not None and (not result["root_consistent"] or not all(
                    a & b for a, b in zip(result["root_domains"], limited["root_domains"], strict=True)
                )):
                    core = trial
            elif self.shared is not None and method == "gated 1702 formula":
                verdict, _, native = self.gated(
                    trial, min(deadline, awake() + CORE_NATIVE_SECONDS), extract=False
                )
                if verdict == "UNSAT":
                    core = native
        return core, tests


def diagnose(puzzle, margins, bound, deadline, record, *, enumerate_all=False):
    cores, diagnoses, pending, covered = set(), [], {}, []
    lower_bound = 0
    while awake() < deadline:
        best = minimum_hit(puzzle.rows, cores, margins)
        lower_bound = len(best) if best is not None else None
        if best is None or len(best) > bound:
            return "EXHAUSTED", lower_bound, diagnoses, pending

        # Exclude all supersets of a known diagnosis in audit enumeration only.
        # Direct blocking clauses avoid expanding that upward closure.
        objective = (minimum_hit(puzzle.rows, cores, margins, pending, covered)
                     if pending or covered else best)
        if objective is None or len(objective) > bound:
            if enumerate_all:
                assert not pending, "Audit encountered an unresolved query"
            if not pending:
                return "EXHAUSTED", lower_bound, diagnoses, pending
            retries = [x for x, attempts in pending.items() if attempts == 1]
            if not retries:
                return "UNRESOLVED", lower_bound, diagnoses, pending
            objective = min(retries, key=lambda x: (len(x), sum(margins[i] for i in x), sorted(x)))

        active = puzzle.all_rows - objective
        start = awake()
        attempt = pending.get(objective, 0)
        status, key, raw, method = puzzle.query(active, attempt)
        entry = dict(freed=sorted(objective), lower_bound=lower_bound,
                     status=status, method=method, attempt=attempt + 1)
        if status == "UNSAT":
            core, tests = puzzle.minimize(raw, margins, method)
            assert core <= raw <= active and core not in cores
            cores = {old for old in cores if not core < old}
            cores.add(core)
            pending = {x: count for x, count in pending.items() if x & core}
            entry.update(raw_core=sorted(raw), core=sorted(core), minimization_checks=tests)
        elif status == "SAT":
            entry["independent"] = check_certificate(
                puzzle.case, key, [[row] for row in puzzle.guess["T"]], objective, 1
            )
            if awake() >= deadline:
                entry["status"] = "TIME_CAP"
                record(dict(entry, seconds=awake() - start), None)
                return "TIME_CAP", lower_bound, diagnoses, pending
            diagnoses.append(objective)
            covered.append(objective)
        else:
            pending[objective] = attempt + 1
        entry["seconds"] = awake() - start
        record(entry, key)
        if status == "SAT" and not enumerate_all:
            return "CERTIFIED", lower_bound, diagnoses, pending
    # Include a core added by the last completed branch even if the cap just expired.
    best = minimum_hit(puzzle.rows, cores, margins)
    return "TIME_CAP", len(best) if best is not None else None, diagnoses, pending


def search(packet, root, first, output, journal, deadline, parent, bound=SIZE_LIMIT):
    native = NativeRoot(output.with_suffix(".native"))
    limit_search_reads([packet, root, first, journal, output, output.with_suffix(".json.tmp"), *native.files])
    assert os.getppid() == parent
    signal.signal(signal.SIGALRM, timed_out)
    started, cpu = awake(), process_time()
    case, root, proposal = stock.load_case(packet), read(root), read(first)
    margins = dict(enumerate(proposal["margins"]))
    state = dict(status="RUNNING", rows=list(margins), events=0)

    def publish(status, **more):
        assert os.getppid() == parent
        state.update(status=status, seconds=awake() - started, cpu_seconds=process_time() - cpu,
                     counts=dict(puzzle.counts), **more)
        write(output, state)

    def record(entry, key):
        stream.write(json.dumps(entry, sort_keys=True) + "\n")
        stream.flush()
        state["events"] += 1
        if key is not None or awake() - started >= state["seconds"] + 5:
            publish("RUNNING", certificate=key)

    with ExitStack() as stack, journal.open("x") as stream:
        puzzle = Puzzle(stack, case, root, proposal["guess"], deadline, native)
        publish("RUNNING", rows=list(puzzle.rows))
        status, lower, diagnoses, pending = diagnose(puzzle, margins, bound, deadline, record)
        publish(status, lower_bound=lower, diagnoses=list(map(sorted, diagnoses)),
                unresolved=[dict(freed=sorted(x), tries=n) for x, n in pending.items()])


if __name__ == "__main__":
    packet, root, first, output, journal, deadline, parent = sys.argv[1:]
    search(*map(Path, (packet, root, first, output, journal)), float(deadline), int(parent))
