"""Run one answer-free child against an allowlisted synthetic puzzle packet."""
import ctypes
from pathlib import Path
import sys

from cg1426_pool import NativeCounts, ProjectedModel, peak_rss
from cl1466_engine import load_case
from fm1577_common import awake, read, replay, write
from fm1577_worker import limit_reads
from pysat.solvers import Cadical300
from sc1409_sat import FixedValues, SEED
from wd1579_lazy import LazyMovePool, ROUND_LIMIT


def solve(law, packet, output, started, cap, block_path):
    ctypes.CDLL(None).pthread_set_qos_class_self_np(9, 0)
    limit_reads([packet, output, output.with_suffix(output.suffix + ".tmp"), block_path])
    case = load_case(packet)
    supplied = read(packet)
    with Cadical300() as solver:
        solver.configure({"seed": SEED})
        pool = LazyMovePool(solver, case, law)
        formula = pool.formula
        prior = None
        if block_path and pool.names is not None:
            prior = read(block_path)["certificate"]
            assert replay(supplied, prior, law) == len(case.ciphertext)
            # The crib fixes all the other letters.
            pool.block_text(prior["plaintext"])
            assert not any(pool.blocked.values())
        solver.set_phases(formula.phases)
        fixed = FixedValues(solver)
        values, native = ProjectedModel(fixed), NativeCounts(fixed)
        initial = formula.counts()
        families = formula.family_counts()
        pending = len(pool.pending)
        built = awake() - started
        consistent, implied = solver.propagate()
        assert not implied
        status = "SEARCHING" if consistent else "UNSAT"
        if pool.names is None:
            status = "UNSAT_ROOT"
        first_model, certificate, last = None, None, 0

        def snapshot():
            nonlocal last
            last = awake()
            write(output, dict(status=status, law=law, elapsed=last-started,
                               build_seconds=built, initial_cnf=initial,
                               initial_families=families, current_cnf=formula.counts(),
                               native_clauses=native.counts(), sat=solver.accum_stats(),
                               first_candidate_seconds=first_model, peak_rss_bytes=peak_rss(),
                               eager_copies=pool.eager_counts, initial_pending=pending,
                               remaining_pending=len(pool.pending), rounds=len(pool.rounds),
                               refined_copies=sum(row["copies"] for row in pool.rounds),
                               refined_clauses=sum(row["clauses"] for row in pool.rounds),
                               refinement_history=pool.rounds,
                               certificate=certificate))

        snapshot()
        while status == "SEARCHING" and awake() < started + cap - .35:
            solver.conf_budget(240)
            solver.dec_budget(max(12_000, 2 * formula.variables))
            found = solver.solve_limited()
            if found is False:
                status = "UNSAT"
            elif found is True:
                if first_model is None:
                    first_model = awake() - started
                certificate = pool.check(values)
                if certificate:
                    assert replay(supplied, certificate, law) == len(case.ciphertext)
                    assert not prior or certificate["plaintext"] != prior["plaintext"]
                    status = "SAT"
                elif len(pool.rounds) == ROUND_LIMIT:
                    status = "ROUND_CAP"
                snapshot()
            elif awake() - last >= 4:
                snapshot()
        if status == "SEARCHING":
            status = "TIME_CAP"
        snapshot()


if __name__ == "__main__":
    law, packet, output, start, cap, blocked = sys.argv[1:]
    solve(law, Path(packet), Path(output), float(start), float(cap),
          None if blocked == "-" else Path(blocked))
