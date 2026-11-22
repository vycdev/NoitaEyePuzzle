"""Exact restarts of the published W4 whole-text practice search."""
from array import array
import ctypes
from pathlib import Path
from random import Random
import sys

from cg1426_pool import NativeCounts, ProjectedModel, peak_rss
from ck1571_transport import CheckedCadical
from cl1466_engine import load_case
from fm1577_common import awake, read, replay, write
from fm1577_encoding import assumptions, build, witness
from fm1577_worker import limit_reads
from pysat.solvers import Cadical300
from sc1409_replay_sat import FALSE, TRUE
from sc1409_sat import FixedValues, SEED
from wd1579_lazy import LazyMovePool, ROUND_LIMIT

# (CaDiCaL seed, variable permutation seed, clause permutation seed, phases)
VARIANTS = {
    "seed-a": (158601, None, None, "stock"),
    "renumber": (158602, 1586102, None, "stock"),
    "shuffle": (158603, None, 1586203, "stock"),
    "phase-flip": (158604, None, None, "flip"),
    "mixed": (158605, 1586105, 1586205, "random"),
    "lazy": (SEED, None, None, "stock"),
    "seed-b": (158606, None, None, "stock"),
    "phase-default": (158607, None, None, "positive"),
}


class ReorderedCadical(CheckedCadical):
    """Translate signed literals at the native interface and buffer initial clauses."""

    def __init__(self, variable_seed, clause_seed):
        super().__init__()
        self.variable_seed = variable_seed
        self.clause_seed = clause_seed
        self.identifiers = None
        self.literals = array("i")
        self.ends = array("I", [0])

    def native_literal(self, literal):
        if self.identifiers is None:
            return literal
        value = self.identifiers[abs(literal)]
        return value if literal > 0 else -value

    def add_clause(self, clause, no_return=True):
        if self.ends is not None:
            assert no_return
            self.literals.extend(clause)
            self.ends.append(len(self.literals))
            return None
        if self.identifiers is not None:
            clause = [self.native_literal(literal) for literal in clause]
        return super().add_clause(clause, no_return=no_return)

    def load_initial(self, counts):
        end, data = self.ends, self.literals
        assert len(end) == counts["clauses"] + 1 and len(data) == counts["literals"]
        self.ends = self.literals = None
        if self.variable_seed is not None:
            # Keep the Formula sentinel at one. Rename all other variables
            # bijectively and leave clause signs intact.
            names = list(range(2, counts["variables"] + 1))
            Random(self.variable_seed).shuffle(names)
            self.identifiers = [0, 1, *names]
        order = range(len(end) - 1)
        if self.clause_seed is not None:
            from numpy import arange
            from numpy.random import Generator, PCG64

            order = arange(len(end) - 1, dtype="uint32")
            Generator(PCG64(self.clause_seed)).shuffle(order)
        for index in order:
            j = int(index)
            self.add_clause(data[end[j]:end[j + 1]].tolist())

    def solve(self, assumptions=()):
        return super().solve(assumptions=[self.native_literal(lit) for lit in assumptions])

    def check(self):
        if self.projected is None:
            self.projected = LiteralView(self, ProjectedModel(FixedValues(self)))
        return super().check()


class LiteralView:
    def __init__(self, solver, native):
        self.solver = solver
        self.native = native

    def __contains__(self, literal):
        return self.solver.native_literal(literal) in self.native


def engine(variant):
    _, variable_seed, clause_seed, _ = VARIANTS[variant]
    if variant == "lazy":
        return Cadical300()
    if variable_seed is not None or clause_seed is not None:
        return ReorderedCadical(variable_seed, clause_seed)
    return CheckedCadical()


def prepare(solver, case, variant):
    seed, _, _, phase = VARIANTS[variant]
    options = {"seed": seed}
    if phase in {"flip", "random", "positive"}:
        options["phase"] = int(phase == "positive")
    solver.configure(options)
    pool = LazyMovePool(solver, case, "W4") if variant == "lazy" else build(solver, case, "W4")
    formula = pool.formula
    if isinstance(solver, ReorderedCadical):
        solver.load_initial(formula.counts())
    if phase == "stock":
        hints = formula.phases
    elif phase == "flip":
        hints = [-lit for lit in formula.phases]
    elif phase == "random":
        rng = Random(seed + 1586300)
        hints = [lit if rng.getrandbits(1) else -lit for lit in formula.phases]
    else:
        hints = []
    fixed = FixedValues(solver)
    values = ProjectedModel(fixed)
    if isinstance(solver, ReorderedCadical):
        hints = [solver.native_literal(lit) for lit in hints]
        values = LiteralView(solver, values)
    if hints:
        solver.set_phases(hints)
    return pool, values, NativeCounts(fixed)


def inspect(pool, values, lazy):
    if lazy:
        return pool.check(values)
    return witness(pool, values)[0]


def run(variant, packet, output, started, cap, key_path=None):
    ctypes.CDLL(None).pthread_set_qos_class_self_np(9, 0)
    limit_reads([packet, output, output.with_suffix(output.suffix + ".tmp"), key_path])
    case, supplied = load_case(packet), read(packet)
    lazy = variant == "lazy"
    with engine(variant) as solver:
        pool, values, native = prepare(solver, case, variant)
        formula = pool.formula
        initial = formula.counts()
        consistent, implied = solver.propagate()
        assert not implied
        built = awake() - started
        status = "SEARCHING" if consistent else "UNSAT"
        if pool.names is None:
            status = "UNSAT_ROOT"
        certificate = None
        assumption_count, certificate_seconds, last = None, None, 0

        def snapshot():
            nonlocal last
            last = awake()
            write(output, dict(status=status, variant=variant, elapsed=last - started,
                               build_and_root_seconds=built, initial_cnf=initial,
                               current_cnf=formula.counts(), native_clauses=native.counts(),
                               sat=solver.accum_stats(), first_model_seconds=certificate_seconds,
                               peak_rss_bytes=peak_rss(), certificate=certificate,
                               assumptions=assumption_count, refinement_rounds=len(pool.rounds) if lazy else None))

        snapshot()
        if key_path:
            assert status == "SEARCHING"
            answer = read(key_path)["certificate"]
            assert replay(supplied, answer, "W4") == len(case.ciphertext)
            units = assumptions(pool, answer["q"], answer["T"])
            assert FALSE not in units
            units = sorted(set(units) - {TRUE})
            assumption_count = len(units)
            while awake() < started + cap - .35:
                assert solver.solve(assumptions=units)
                certificate = inspect(pool, values, lazy)
                if certificate is not None:
                    assert certificate == answer
                    certificate_seconds = awake() - started
                    status = "SAT"
                    break
                snapshot()
        else:
            while status == "SEARCHING" and awake() < started + cap - .35:
                solver.conf_budget(240)
                solver.dec_budget(max(12_000, 2 * formula.variables))
                result = solver.solve_limited()
                if result is False:
                    status = "UNSAT"
                elif result is True:
                    certificate = inspect(pool, values, lazy)
                    if certificate is not None:
                        assert replay(supplied, certificate, "W4") == len(case.ciphertext)
                        certificate_seconds = awake() - started
                        status = "SAT"
                    elif lazy and len(pool.rounds) == ROUND_LIMIT:
                        status = "ROUND_CAP"
                if awake() - last >= 4:
                    snapshot()
        if status == "SEARCHING":
            status = "TIME_CAP"
        snapshot()


if __name__ == "__main__":
    variant, packet, output, started, cap, key_path = sys.argv[1:]
    run(variant, Path(packet), Path(output), float(started), float(cap),
        None if key_path == "-" else Path(key_path))
