"""One one-thread CaDiCaL child for a W4 compact formula trial."""
import ctypes
import os
from pathlib import Path
import sys

from cl1466_engine import load_case
from fm1577_common import awake, read, replay, write
from fm1577_worker import limit_reads
from pysat.solvers import Cadical300
from sc1409_sat import CountOnly, SEED
from sl1588_encoding import SlotEncoding
from wt1586_runtime import resident


def worker(mode, variant, packet, output, start, cap, key_path):
    ctypes.CDLL(None).pthread_set_qos_class_self_np(9, 0)
    limit_reads([packet, key_path, output, output.with_suffix(output.suffix + ".tmp")])
    if mode == "toys":
        from sl1588_toys import run

        tests = run()
        write(output, dict(status="PASS", tests=tests, elapsed=awake() - start))
        return
    case = load_case(packet)
    supplied = read(packet)
    build_start = awake()
    if mode == "count":
        pool = SlotEncoding(CountOnly(), case, variant)
        write(output, dict(status="COUNTED", initial_cnf=pool.formula.counts(),
                           family_counts=pool.formula.family_counts(), topology=dict(pool.topology),
                           build_seconds=awake() - build_start))
        return

    with Cadical300() as solver:
        solver.configure({"seed": SEED})
        pool = SlotEncoding(solver, case, variant)
        solver.set_phases(pool.formula.phases)
        built = awake() - build_start
        initial = pool.formula.counts()
        snapshot = dict(status="LOADED", variant=variant, initial_cnf=initial,
                        family_counts=pool.formula.family_counts(), topology=dict(pool.topology),
                        build_seconds=built, load_rss_bytes=resident(os.getpid()))

        def save(**updates):
            snapshot.update(updates, elapsed=awake() - start, sat=solver.accum_stats())
            write(output, snapshot)

        save()
        if mode == "keyed":
            answer = read(key_path)
            assert replay(supplied, answer, "W4") == len(case.crib)
            units = pool.assumptions(answer["q"], answer["T"])
            before = awake()
            ok = solver.solve(assumptions=units)
            certificate = pool.witness(set(solver.get_model())) if ok else None
            if ok:
                assert all(answer[name] == value for name, value in certificate.items())
                assert replay(supplied, certificate, "W4") == len(case.crib)
            save(status="SAT" if ok else "UNSAT", assumptions=len(units),
                 assumption_sat_seconds=awake() - before, replay_messages=len(case.crib) if ok else 0)
            return

        if mode != "search" or key_path is not None:
            raise ValueError(mode)
        if pool.names is None:
            save(status="UNSAT_ROOT")
            return
        last = awake()
        save(status="SEARCHING")
        while awake() < start + cap - .35:
            solver.conf_budget(240)
            solver.dec_budget(max(12_000, 2 * initial["variables"]))
            status = solver.solve_limited()
            if status is True:
                certificate = pool.witness(set(solver.get_model()))
                assert replay(supplied, certificate, "W4") == len(case.crib)
                save(status="SAT", certificate=certificate, first_model_seconds=awake() - start)
                return
            if status is False:
                save(status="UNSAT")
                return
            if awake() - last >= 4:
                save()
                last = awake()
        save(status="TIME_CAP")


if __name__ == "__main__":
    mode, variant, packet, output, started, cap, key = sys.argv[1:]
    worker(mode, variant, None if packet == "-" else Path(packet), Path(output),
           float(started), float(cap), None if key == "-" else Path(key))
