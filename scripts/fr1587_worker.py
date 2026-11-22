"""One allowed synthetic puzzle packet and one exact search."""
from pathlib import Path
import sys

from cg1426_pool import NativeCounts, ProjectedModel, peak_rss
from ck1571_transport import CheckedCadical
from cl1466_engine import load_case
from fm1577_common import awake, read, replay, write
from fm1577_encoding import build, witness
from fm1577_worker import limit_reads
from sc1409_sat import FixedValues, SEED
import wl1585_coordinates as coordinates


def solve(arm, packet_path, out, start, cap):
    limit_reads([packet_path, out, out.with_suffix(".json.tmp")])
    packet = read(packet_path)
    if arm == "TOYS":
        from fr1587_free import toys
        write(out, toys())
        return
    with CheckedCadical() as solver:
        solver.configure({"seed": SEED})
        if arm in {"FREE", "FREE-LOAD"}:
            from fr1587_free import free_pool
            pool = free_pool(solver, packet)
            mapping = None
        else:
            case = load_case(packet_path)
            if arm in {"R1", "R1-COUNT"}:
                pool, mapping = coordinates.build(solver, case)
            else:
                assert arm == "BASE"
                pool, mapping = build(solver, case, "W4"), None
        formula = pool.formula
        initial = formula.counts()
        loaded_rss = peak_rss()
        if arm == "FREE-LOAD":
            write(out, dict(status="LOADED", initial_cnf=initial, load_peak_rss_bytes=loaded_rss,
                            load_seconds=awake()-start, families=formula.family_counts()))
            return
        if arm == "R1-COUNT":
            write(out, dict(status="PASS", initial_cnf=initial, build_seconds=awake()-start,
                            topology=dict(pool.topology)))
            return
        solver.set_phases(formula.phases)
        fixed = FixedValues(solver)
        native, values = NativeCounts(fixed), ProjectedModel(fixed)
        consistent, implied = solver.propagate()
        assert not implied and solver.accum_stats()["decisions"] == 0
        built = awake()-start
        first_model, last, certificate = None, 0, None
        status = "CAPPED" if consistent else ("UNSAT_ROOT" if not pool.names else "UNSAT")

        def snapshot():
            nonlocal last
            last = awake()
            write(out, dict(status=status, elapsed=last-start, build_and_root_seconds=built,
                            initial_cnf=initial, load_peak_rss_bytes=loaded_rss,
                            native_clauses=native.counts(), sat=solver.accum_stats(),
                            topology=dict(pool.topology), first_model_seconds=first_model,
                            certificate=certificate))

        snapshot()
        while status == "CAPPED" and awake() < start+cap-.3:
            solver.conf_budget(240)
            solver.dec_budget(max(12_000, 2*formula.variables))
            found = solver.solve_limited()
            if found is False:
                status = "UNSAT"
            elif found is True:
                first_model = awake()-start
                if arm == "FREE":
                    certificate = pool.extract(values)
                else:
                    certificate, _ = witness(pool, values)
                    if mapping is not None:
                        certificate = coordinates.in_original(certificate, mapping)
                    certificate["readers"] = packet["sites"]
                assert replay(packet | {"sites": certificate["readers"]}, certificate, "W4") == 9
                status = "SAT"
            if awake()-last >= 4:
                snapshot()
        snapshot()


if __name__ == "__main__":
    arm, packet, output, start, cap = sys.argv[1:]
    solve(arm, Path(packet), Path(output), float(start), float(cap))
