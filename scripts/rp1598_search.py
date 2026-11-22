"""Step 1595's frozen support loop with precomputed glyph-return clauses."""
from contextlib import ExitStack
import ctypes
from dataclasses import replace
from pathlib import Path
from statistics import median
import sys
from time import process_time

from ck1571_transport import CheckedCadical
from cl1466_engine import load_case
from fm1577_encoding import build, opening_root
from sc1409_replay_sat import FALSE
from fm1577_common import awake, read, write
from pysat.solvers import Cadical300
from sp1595_encoding import SlotEncoding
from rp1598_runtime import ROOT, SOURCE, physical

SEED = 1595
CHECKER_SLICE_CONFLICTS = 240
MASTER_SLICE_CONFLICTS = 4096
PILOT_DELIVERIES = 60


def restrict_files(packet, clause_file, output):
    allowed = {path.resolve() for path in
               (packet, clause_file, output, output.with_suffix(output.suffix + ".tmp"))}

    def guard(event, args):
        if event != "open" or not isinstance(args[0], (str, bytes, Path)):
            return
        filename = Path(args[0].decode() if isinstance(args[0], bytes) else args[0]).resolve()
        for clone in (ROOT, SOURCE):
            if filename.is_relative_to(clone):
                parts = filename.relative_to(clone).parts
                if parts and parts[0] in {"generated", "results", "data", "raw", "truth", "scratch"}:
                    if filename not in allowed:
                        raise PermissionError(f"Outside puzzle packet allowlist: {filename}")

    sys.addaudithook(guard)


class MatrixProjection:
    """Project a shortened dense prefix, retaining all observed adjacent-arc restrictions."""

    def __init__(self, solver, case, width, prefix):
        law = f"W{width}"
        cuts = [max(0, min(prefix, len(line)-1)) for line in case.crib]
        short = replace(case, crib=[line[:cut] for line, cut in zip(case.crib, cuts, strict=True)],
                        ciphertext=[line[:cut] for line, cut in zip(case.ciphertext, cuts, strict=True)])
        full = opening_root(case, law)
        root = opening_root(short, law)
        if full["status"] == "UNSAT":
            root = full
        elif root["status"] != "UNSAT":
            domains = root["root_domains"]
            for j in range(case.a * case.n):
                domains[j] &= full["root_domains"][j]
        pool = build(solver, short, law, root)
        self.formula = pool.formula
        self.variables = tuple(-move.inverse[dest].get((dest + 1) % case.n, FALSE)
                               for move in pool.moves for dest in range(case.n))

    def support_variables(self):
        return self.variables

    def support_signature(self, selected):
        return tuple(lit in selected for lit in self.variables)

    def support_assumptions(self, signature):
        return [lit if chosen else -lit for lit, chosen in zip(self.variables, signature, strict=True)]


class SupportSearch:
    def __init__(self, stack, case, width, prefix, clauses):
        self.calls = self.blocking = self.witness_blocks = 0
        self.refutations = []
        self.core_sizes = []
        self.master_time = self.checker_time = 0.0
        self.active_solver = None
        self.active_start = 0.0
        self.refutation_cpu = []
        self.stack, self.case, self.width = stack, case, width
        self.variant = "route" if width == 4 else "split"
        self.master = None
        self.cores = []
        self.return_cores = [tuple((abs(lit) - 1, 1 if lit > 0 else -1) for lit in clause)
                             for clause in clauses]
        self.history = set()
        self.retired_master_stats = {}
        self.select_projection(prefix)
        self.checker = stack.enter_context(Cadical300())
        self.checker.configure({"seed": SEED})
        self.exact = SlotEncoding(self.checker, case, width, self.variant)
        self.checker.set_phases(self.exact.formula.phases)
        self.checker_index = {lit: i for i, lit in enumerate(self.exact.support_variables())}

    def select_projection(self, prefix):
        if self.master is not None:
            for key, count in self.master.accum_stats().items():
                self.retired_master_stats[key] = self.retired_master_stats.get(key, 0) + count
            self.master.delete()
        self.master = self.stack.enter_context(CheckedCadical() if prefix < 0 else Cadical300())
        self.master.configure({"seed": 1409 if prefix < 0 else SEED})
        self.projection = (MatrixProjection(self.master, self.case, self.width, -prefix) if prefix < 0 else
                           SlotEncoding(self.master, self.case, self.width, self.variant, prefix))
        for core in self.return_cores + self.cores:
            self.block_core(core)
        self.master.set_phases(self.projection.formula.phases)
        self.master.propagate()

    def block_core(self, core):
        variables = self.projection.support_variables()
        if variables:
            self.projection.formula.add(*(variables[index] * sign for index, sign in core))

    def summary(self):
        active_time = awake() - self.active_start
        master_stats = {key: value + self.retired_master_stats.get(key, 0)
                        for key, value in self.master.accum_stats().items()}
        return dict(checker_calls=self.calls, blocking_clauses=self.blocking,
                    witness_blocks=self.witness_blocks,
                    master_seconds=self.master_time + (active_time if self.active_solver == "master" else 0),
                    checker_seconds=self.checker_time + (active_time if self.active_solver == "checker" else 0),
                    wrong_support_refutations=len(self.refutations),
                    median_wrong_support_seconds=median(self.refutations) if self.refutations else None,
                    median_wrong_support_cpu_seconds=(median(self.refutation_cpu)
                                                      if self.refutation_cpu else None),
                    median_core_size=median(self.core_sizes) if self.core_sizes else None,
                    master_sat=master_stats, checker_sat=self.checker.accum_stats())

    @staticmethod
    def solve_sliced(solver, assumptions, deadline, heartbeat, conflicts=CHECKER_SLICE_CONFLICTS):
        while awake() < deadline:
            solver.conf_budget(conflicts)
            solver.dec_budget(max(12_000, 2 * solver.nof_vars()))
            result = solver.solve_limited(assumptions=assumptions)
            if result is not None:
                return result
            heartbeat()
        return None

    def step(self, deadline, heartbeat):
        self.active_solver, self.active_start = "master", awake()
        possible = self.solve_sliced(self.master, [], deadline, heartbeat, MASTER_SLICE_CONFLICTS)
        self.master_time += awake() - self.active_start
        self.active_solver = None
        if possible is None:
            return "TIME_CAP", None
        if not possible or self.exact.names is None:
            return "UNSAT", None
        signature = self.projection.support_signature(set(self.master.get_model()))
        assert signature not in self.history
        assumptions = self.exact.support_assumptions(signature)
        self.calls += 1
        self.active_solver, self.active_start = "checker", awake()
        if self.calls == PILOT_DELIVERIES:
            heartbeat()
        cpu = process_time()
        result = self.solve_sliced(self.checker, assumptions, deadline, heartbeat)
        elapsed = awake() - self.active_start
        cpu_elapsed = process_time() - cpu
        self.checker_time += elapsed
        self.active_solver = None
        if result is None:
            return "TIME_CAP", None
        self.history.add(signature)
        if result:
            return "SAT", self.exact.witness(set(self.checker.get_model()))
        failed = self.checker.get_core() or []
        assert set(failed) <= set(assumptions)
        core = [(self.checker_index[abs(lit)], -1 if lit > 0 else 1) for lit in failed]
        self.block_core(core)
        self.cores.append(core)
        self.blocking += 1
        self.refutations.append(elapsed)
        self.refutation_cpu.append(cpu_elapsed)
        self.core_sizes.append(len(core))
        return "REFUTED", None

    def exclude_last_witness(self, certificate):
        signature = tuple(p != old for row in certificate["T"] for p, old in enumerate(row))
        assert signature in self.history
        self.projection.formula.add(*(-lit for lit in self.projection.support_assumptions(signature)))
        self.witness_blocks += 1


def worker(mode, width, prefix, packet, clause_file, output, start, cap):
    ctypes.CDLL(None).pthread_set_qos_class_self_np(9, 0)
    restrict_files(packet, clause_file, output)
    case, supplied = load_case(packet), read(packet)
    assert not case.moves and not case.names
    clauses = read(clause_file)
    assert all(1 <= abs(lit) <= case.n * case.a for clause in clauses for lit in clause)
    initial = awake()
    write(output, dict(status="BUILDING", width=width, prefix_limit=prefix,
                       checker_calls=0, blocking_clauses=0, elapsed=initial-start))
    warm = mode == "search" and prefix < -1
    with ExitStack() as stack:
        loop = SupportSearch(stack, case, width, -1 if warm else prefix, clauses)
        snapshot = dict(prefix_limit=prefix, width=width, warm_start=warm, return_clauses=len(clauses),
                        initial_cnf=loop.exact.formula.counts(),
                        master_cnf=loop.projection.formula.counts(),
                        build_and_root_seconds=awake()-initial)
        last = 0

        def save(status="SEARCHING", **fields):
            nonlocal last
            last = awake()
            stats = loop.summary()
            solving = stats["master_seconds"] + stats["checker_seconds"]
            write(output, dict(snapshot, **stats, **fields, status=status, elapsed=last-start,
                               clauses_per_minute=60 * loop.blocking / (last-start),
                               clauses_per_solve_minute=(60 * loop.blocking / solving if solving else 0),
                               first_20_refutation_seconds=loop.refutations[:20]))

        reached_threshold = False

        def beat():
            nonlocal reached_threshold
            if awake() - last >= 3 or loop.calls == PILOT_DELIVERIES and not reached_threshold:
                save()
                reached_threshold |= loop.calls == PILOT_DELIVERIES

        save()
        working_until = start + cap - .45
        warm_until = min(working_until, awake() + 30)
        while True:
            status, certificate = loop.step(warm_until if warm else working_until, beat)
            if warm and (status == "TIME_CAP" or loop.blocking >= 20):
                warm = False
                promote = awake()
                snapshot.update(warm_summary=loop.summary(), warm_elapsed=promote-start)
                loop.select_projection(prefix)
                snapshot.update(refined_master_cnf=loop.projection.formula.counts(),
                                refine_build_seconds=awake()-promote)
                save()
                continue
            if status == "SAT":
                try:
                    verification = physical(supplied, certificate, width)
                except (AssertionError, ValueError, KeyError, TypeError) as error:
                    save("SOUNDNESS_ALARM", error=repr(error))
                    return
                if mode == "search":
                    save(status, certificate=certificate, replay=verification,
                         first_model_seconds=awake()-start)
                    return
                loop.exclude_last_witness(certificate)
            elif status != "REFUTED":
                save(status)
                return
            if mode == "diagnose" and len(loop.refutations) >= 20:
                save("DIAGNOSTIC_PASS", wrong_support_seconds=loop.refutations,
                     wrong_support_cpu_seconds=loop.refutation_cpu, core_sizes=loop.core_sizes)
                return
            beat()


if __name__ == "__main__":
    mode, width, prefix, packet, clause_file, output, start, cap = sys.argv[1:]
    worker(mode, int(width), int(prefix), Path(packet), Path(clause_file), Path(output),
           float(start), float(cap))
