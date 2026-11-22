"""Run the step 1588 route solver with read-only counter snapshots."""

import csv
import ctypes
from hashlib import sha256
import os
from pathlib import Path
from resource import getrusage, RUSAGE_SELF
import sys

from cg1426_pool import NativeCounts
from cl1466_engine import load_case
from fm1577_common import awake, read, write
from fm1577_worker import limit_reads
from kp1592_arms import physical
from pysat.solvers import Cadical300
from sc1409_sat import FixedValues, SEED
from sl1588_encoding import SlotEncoding
from wt1586_runtime import resident

NATIVE_SHA256 = "fc2aa4067deb4acae5143c8d0bf255825fc8bf27242d36a664124441da95f3c5"
SAMPLE_INTERVAL = 900
COLUMNS = ("sample", "target_awake_s", "awake_s", "cpu_s", "status",
           "conflicts", "decisions", "propagations", "restarts",
           "learned_redundant_added", "kept_redundant", "kept_irredundant",
           "trail_literals", "trail_fraction", "root_fixed", "rss_bytes", "peak_rss_bytes")


class RouteCounters:
    """Read this pinned arm64 build's statistics between solve slices."""

    def __init__(self, solver):
        self.fixed = FixedValues(solver)
        self.clauses = NativeCounts(self.fixed)
        self.stat = getattr(self.fixed.library, "_ZNK10CaDiCaL3006Solver19get_statistic_valueEPKc")
        self.stat.argtypes = [ctypes.c_void_p, ctypes.c_char_p]
        self.stat.restype = ctypes.c_int64
        self.internal = None
        if sha256(Path(self.fixed.library._name).read_bytes()).hexdigest() == NATIVE_SHA256:
            self.internal = ctypes.c_void_p.from_address(self.fixed.pointer + 8).value

    def stats(self, variables):
        clauses = self.clauses.counts()
        fixed = self.stat(self.fixed.pointer, b"fixed")
        learned, trail = None, None
        if self.internal:
            # Internal::new_clause increments the cumulative redundant count
            # at 0x13c0. The live count at 0x13a8 has a public accessor.
            learned = ctypes.c_uint64.from_address(self.internal + 0x13c0).value
            # Internal::backtrack computes the int-vector size at 0x440/0x448.
            begin, end = (ctypes.c_uint64.from_address(self.internal + off).value
                          for off in (0x440, 0x448))
            trail = (end - begin) // ctypes.sizeof(ctypes.c_int)
            assert learned >= clauses["redundant"] and 0 <= trail <= variables
        return dict(learned_redundant_added=learned, kept_redundant=clauses["redundant"],
                    kept_irredundant=clauses["irredundant"], root_fixed=fixed,
                    trail_literals=trail, trail_fraction=trail / variables if trail is not None else None)


def solve(packet, key_path, output, csv_path, start, cap):
    ctypes.CDLL(None).pthread_set_qos_class_self_np(9, 0)
    limit_reads([packet, key_path, output, output.with_suffix(".json.tmp"), csv_path])
    case, supplied = load_case(packet), read(packet)
    with Cadical300() as solver:
        build_start = awake()
        solver.configure({"seed": SEED})
        pool = SlotEncoding(solver, case, "route")
        solver.set_phases(pool.formula.phases)
        initial = pool.formula.counts()
        variables = initial["variables"]
        snapshot = dict(initial_cnf=initial, family_counts=pool.formula.family_counts(),
                        topology=dict(pool.topology), build_seconds=awake()-build_start,
                        load_rss_bytes=resident(os.getpid()))
        counters = RouteCounters(solver)
        table = csv_path.open("x", newline="") if csv_path else None
        writer = csv.DictWriter(table, fieldnames=COLUMNS) if table else None
        if writer:
            writer.writeheader()
        last = start
        next_tick = SAMPLE_INTERVAL

        def save(status, sample=None, target=None, **updates):
            nonlocal last
            last = awake()
            usage = getrusage(RUSAGE_SELF)
            stats = dict(awake_s=round(last-start, 6), cpu_s=round(usage.ru_utime+usage.ru_stime, 6),
                         status=status, **solver.accum_stats(), **counters.stats(variables),
                         rss_bytes=resident(os.getpid()), peak_rss_bytes=usage.ru_maxrss)
            write(output, dict(snapshot, status=status, elapsed=last-start, stats=stats, **updates))
            if writer and sample:
                writer.writerow(dict(stats, sample=sample, target_awake_s=target))
                table.flush()

        def certificate():
            witness = pool.witness(set(solver.get_model()))
            return witness, physical(supplied, witness)

        try:
            save("LOADED", "loaded")
            if key_path:
                planted = read(key_path)
                physical(supplied, planted)
                assumptions = pool.assumptions(planted["q"], planted["T"])
                ok = solver.solve(assumptions=assumptions)
                if ok:
                    witness, replay = certificate()
                    assert all(witness[k] == planted[k] for k in witness)
                    save("SAT", assumptions=len(assumptions), replay=replay)
                else:
                    save("UNSAT", assumptions=len(assumptions))
                return
            if pool.names is None:
                save("UNSAT_ROOT", "terminal")
                return
            save("SEARCHING")
            while awake() < start + cap - .35:
                solver.conf_budget(240)
                solver.dec_budget(max(12000, 2 * variables))
                found = solver.solve_limited()
                if found is True:
                    model_time = awake()-start
                    try:
                        witness, replay = certificate()
                    except (AssertionError, KeyError, TypeError, ValueError) as error:
                        save("SOUNDNESS_ALARM", "terminal", diagnostic=repr(error))
                    else:
                        save("SAT", "terminal", certificate=witness, replay=replay,
                             first_model_seconds=model_time)
                    return
                if found is False:
                    save("UNSAT", "terminal")
                    return
                if awake()-start >= next_tick:
                    save("SEARCHING", "scheduled", next_tick)
                    next_tick += SAMPLE_INTERVAL
                elif awake()-last >= 4:
                    save("SEARCHING")
            save("TIME_CAP", "terminal")
        finally:
            if table:
                table.close()


if __name__ == "__main__":
    inp, key, out, stats, started, limit = sys.argv[1:]
    solve(Path(inp), None if key == "-" else Path(key), Path(out),
          None if stats == "-" else Path(stats), float(started), float(limit))
