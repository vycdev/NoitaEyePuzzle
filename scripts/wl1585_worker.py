"""One exact synthetic-puzzle search with a single registered remedy."""
from pathlib import Path
import sys

from cg1426_pool import NativeCounts, ProjectedModel, peak_rss
from ck1571_transport import CheckedCadical
from cl1466_engine import load_case
from fm1577_common import awake, read, replay, write
from fm1577_encoding import build, opening_root, witness
from fm1577_worker import limit_reads
from sc1409_sat import FixedValues, SEED
import wl1585_coordinates as coordinates
from wl1585_facts import add_facts
from wl1585_runtime import setup


def solve(arm, packet, output, started, cap):
    limit_reads([packet, output, output.with_suffix(".json.tmp")])
    case = load_case(packet)
    with CheckedCadical() as solver:
        solver.configure({"seed": SEED})
        if arm == "R1":
            pool, p = coordinates.build(solver, case)
        else:
            assert arm in {"R2", "R2-check"}
            root = opening_root(case, "W4")
            pool, p = build(solver, case, "W4", root), None
        formula = pool.formula
        solver.set_phases(formula.phases)
        initial, families, facts = formula.counts(), formula.family_counts(), None
        fixed = FixedValues(solver)
        native, values = NativeCounts(fixed), ProjectedModel(fixed)
        consistent, implied = solver.propagate()
        assert not implied and solver.accum_stats()["decisions"] == 0
        built = awake()-started
        initial_up = consistent
        added = []
        if arm.startswith("R2") and consistent and pool.names is not None:
            fact_start = awake()
            facts, added = add_facts(solver, pool, root, min(fact_start + 600, started + cap - 1))
            facts["seconds"] = awake()-fact_start
            consistent, implied = solver.propagate()
            assert not implied
        first_model, last, certificate = None, 0, None
        status = "CAPPED" if consistent else "UNSAT"
        if pool.names is None:
            status = "UNSAT_ROOT"
        if arm == "R2-check" and consistent and facts and not added:
            status = "VOID" if facts["refuter_status"] == "ROOT_COMPLETE" else "CAPPED"

        def snapshot():
            nonlocal last
            last = awake()
            write(output, dict(status=status, law="W4", elapsed=last-started, arm=arm,
                               build_and_root_seconds=built, initial_root_consistent=initial_up,
                               initial_cnf=initial, current_cnf=formula.counts(),
                               initial_families=families, topology=dict(pool.topology),
                               native_clauses=native.counts(), sat=solver.accum_stats(),
                               first_model_seconds=first_model, peak_rss_bytes=peak_rss(),
                               facts=facts, added_facts=added, certificate=certificate))

        snapshot()
        while status == "CAPPED" and awake() < started+cap-.3:
            solver.conf_budget(240)
            solver.dec_budget(max(12_000, 2*formula.variables))
            found = solver.solve_limited()
            if found is False:
                status = "UNSAT"
            elif found is True:
                first_model = awake()-started
                certificate, _ = witness(pool, values)
                if p is not None:
                    certificate = coordinates.in_original(certificate, p)
                assert replay(read(packet), certificate, "W4") == len(case.ciphertext)
                status = "SAT"
            if awake()-last >= 4:
                snapshot()
        snapshot()


if __name__ == "__main__":
    setup()
    arm, packet, output, start, cap = sys.argv[1:]
    solve(arm, Path(packet), Path(output), float(start), float(cap))
