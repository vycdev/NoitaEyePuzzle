"""Run a bounded puzzle search or exact return-window projection."""
import ctypes
from pathlib import Path
import sys

from cg1426_pool import NativeCounts, ProjectedModel, peak_rss
from fm1577_common import awake, read, replay, write
from fm1577_worker import limit_reads
from lf1591_paths import return_path_pool
from lf1591_remedies import block_readers, key_literals
from lf1591_worker import make_solver
from rf1594_domains import canonical, pair_projection, project, r0, r1, survives, windows_by_pair
from rf1594_toys import toys
from sc1409_sat import FixedValues


def search(arm, mode, packet_path, output, start, cap, extra, domain_path):
    ctypes.CDLL(None).pthread_set_qos_class_self_np(9, 0)
    limit_reads([packet_path, output, output.with_suffix(".json.tmp"), extra, domain_path])
    if mode == "toys":
        write(output, toys(lambda: make_solver("space-efficient")))
        return
    packet = read(packet_path)
    if mode == "pair":
        pair = tuple(read(extra)["pair"])

        def progress(allowed, stats):
            write(output, dict(status="RUNNING", allowed=allowed, sat=stats))

        allowed, cnf, stats = pair_projection(packet["n"], pair, windows_by_pair(packet)[pair],
                                              enumerate_models=True, progress=progress)
        write(output, dict(status="PASS", allowed=allowed, cnf=cnf, sat=stats))
        return
    if mode == "domains":
        last = start

        def progress(pairs, windows, stats):
            nonlocal last
            if awake()-last >= 4:
                last = awake()
                write(output, dict(status="RUNNING", pairs_completed=pairs,
                                   latest_group_windows=windows, sat=dict(stats)))

        write(output, project(packet, progress, endpoints_only=arm == "R1-endpoints"))
        return

    with make_solver("space-efficient") as solver:
        pool = return_path_pool(solver, packet)
        formula = pool.formula
        initial = formula.counts()
        loaded_rss = peak_rss()
        if mode == "counts":
            write(output, dict(status="PASS", initial_cnf=initial, topology=dict(pool.topology)))
            return
        if arm in {"R0", "R1"}:
            r0(pool, packet)
        r1_base = formula.counts()
        consistent, implied = solver.propagate()
        assert not implied and solver.accum_stats()["decisions"] == 0
        if consistent and arm == "R1":
            table = read(domain_path)
            assert table["status"] == "PASS"
            r1(pool, packet, table)
            if formula.clauses != r1_base["clauses"]:
                consistent, implied = solver.propagate()
                assert not implied
        domain_clauses = formula.clauses - r1_base["clauses"]
        solver.set_phases(formula.phases)
        fixed = FixedValues(solver)
        native, values = NativeCounts(fixed), ProjectedModel(fixed)
        built = awake()-start
        assumptions = []
        previous = None
        if mode == "supplied" and consistent:
            key = canonical(packet, read(extra))
            assert replay(packet | {"sites": key["readers"]}, key, "W4") == 9
            survives(table, key["readers"])
            assumptions = key_literals(pool, key)
        if mode == "block":
            previous = read(extra)
            assert previous == canonical(packet, previous)
            assert replay(packet | {"sites": previous["readers"]}, previous, "W4") == 9
            block_readers(pool, previous["readers"])
        first_model, last, certificate = None, 0, None
        status = "CAPPED" if consistent else "UNSAT_ROOT"

        def snapshot():
            nonlocal last
            last = awake()
            write(output, dict(status=status, elapsed=last-start, build_and_root_seconds=built,
                               initial_cnf=initial, load_peak_rss_bytes=loaded_rss,
                               native_clauses=native.counts(), sat=solver.accum_stats(),
                               topology=dict(pool.topology), first_model_seconds=first_model,
                               certificate=certificate, search_cnf=formula.counts(),
                               r1_clauses=domain_clauses))

        snapshot()
        while status == "CAPPED" and awake() < start+cap-.3:
            solver.conf_budget(240)
            solver.dec_budget(max(12_000, 2*formula.variables))
            found = solver.solve_limited(assumptions=assumptions)
            if found is False:
                status = "UNSAT"
            elif found is True:
                first_model = awake()-start
                certificate = pool.extract(values)
                assert certificate == canonical(packet, certificate)
                assert replay(packet | {"sites": certificate["readers"]}, certificate, "W4") == 9
                if previous:
                    assert certificate["readers"] != previous["readers"]
                if mode == "supplied":
                    assert all(certificate[field] == key[field] for field in ("q", "T", "readers"))
                status = "SAT"
            if awake()-last >= 4:
                snapshot()
        snapshot()


if __name__ == "__main__":
    arm, mode, packet, output, start, cap, extra, domains = sys.argv[1:]
    search(arm, mode, Path(packet), Path(output), float(start), float(cap),
           None if extra == "-" else Path(extra), None if domains == "-" else Path(domains))
