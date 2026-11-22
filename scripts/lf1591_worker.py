"""One bounded exact free-reader search on an allowlisted practice packet."""
import ctypes
from pathlib import Path
import sys
import tracemalloc

from cg1426_pool import NativeCounts, ProjectedModel, peak_rss
from ck1571_transport import CheckedCadical
from fm1577_common import awake, read, replay, write
from fm1577_worker import limit_reads
from fr1587_free import free_pool
from lf1591_paths import path_pool, return_path_pool
from lf1591_remedies import block_readers, key_literals, prune_readers, rotate_key
from lf1591_toys import toys
from sc1409_sat import FixedValues, SEED

OPTIONS = {
    "baseline": {},
    "no-walk": {"walk": 0},
    "no-inprocess": {"inprocessing": 0},
    "no-arena": {"arena": 0},
    "relief": {},
    "space-efficient": {},
}


class FreeSolver(CheckedCadical):
    def check(self):
        if not super().check():
            return False
        if hasattr(self.encoding, "emission_refinements"):
            pending = self.encoding.emission_refinements(self.projected)
            if pending:
                self.encoding.refine_emissions(pending)
                return False
        return True


def make_solver(arm):
    solver = FreeSolver()
    fixed = FixedValues(solver)
    set_option = fixed.library._ZN10CaDiCaL3006Solver3setEPKci
    set_option.argtypes = [ctypes.c_void_p, ctypes.c_char_p, ctypes.c_int]
    set_option.restype = ctypes.c_bool
    for name, value in ({"seed": SEED} | OPTIONS[arm]).items():
        assert set_option(fixed.pointer, name.encode(), value), name
    return solver


class MallocStats(ctypes.Structure):
    _fields_ = [("blocks_in_use", ctypes.c_uint), ("size_in_use", ctypes.c_size_t),
                ("max_size_in_use", ctypes.c_size_t), ("size_allocated", ctypes.c_size_t)]


def diagnostic_memory():
    stats = MallocStats()
    query = ctypes.CDLL(None).malloc_zone_statistics
    query.argtypes = [ctypes.c_void_p, ctypes.POINTER(MallocStats)]
    query.restype = None
    query(None, ctypes.byref(stats))
    return dict(python_blocks=sys.getallocatedblocks(),
                python_search_traced_bytes=tracemalloc.get_traced_memory()[0],
                malloc_live_bytes=stats.size_in_use, malloc_reserved_bytes=stats.size_allocated,
                peak_rss_bytes=peak_rss())


def search(arm, mode, packet_path, output, start, cap, extra):
    limit_reads([packet_path, output, output.with_suffix(".json.tmp"), extra])
    packet = read(packet_path)
    backend, _, remedy = arm.partition("+")
    prepare = prune_readers if remedy == "M2" or mode == "domains" else lambda *_: None
    build = {"M3": path_pool, "M3R": return_path_pool}.get(remedy, free_pool)
    if mode == "toys":
        write(output, toys(lambda: make_solver(backend), build, prepare))
        return
    with make_solver(backend) as solver:
        pool = build(solver, packet)
        formula = pool.formula
        initial = formula.counts()
        loaded_rss = peak_rss()
        solver.set_phases(formula.phases)
        fixed = FixedValues(solver)
        native, values = NativeCounts(fixed), ProjectedModel(fixed)
        consistent, implied = solver.propagate()
        assert not implied and solver.accum_stats()["decisions"] == 0
        built = awake()-start
        domains = prepare(solver, pool) if consistent else None
        if mode == "domains":
            assert domains is not None and domains["consistent"]
            write(output, dict(status="PASS", domains=domains, build_and_root_seconds=built,
                               initial_cnf=initial, sat=solver.accum_stats()))
            return
        if domains is not None:
            consistent = domains["consistent"]
        assumptions = []
        if mode == "supplied":
            key = read(extra)
            assert replay(packet | {"sites": key["readers"]}, key, "W4") == 9
            assumptions = key_literals(pool, key)
        if mode == "block":
            blocked = read(extra)
            assert replay(packet | {"sites": blocked["readers"]}, blocked, "W4") == 9
            block_readers(pool, blocked["readers"])
            hint = rotate_key(blocked, 1)
            assert replay(packet | {"sites": hint["readers"]}, hint, "W4") == 9
            solver.set_phases(key_literals(pool, hint))
        first_model, last, certificate = None, 0, None
        status = "CAPPED" if consistent else ("UNSAT_ROOT" if pool.names is None else "UNSAT")
        memory = []
        released = 0
        relief = None
        if backend == "relief":
            relief = ctypes.CDLL(None).malloc_zone_pressure_relief
            relief.argtypes = [ctypes.c_void_p, ctypes.c_size_t]
            relief.restype = ctypes.c_size_t
        if mode == "diagnose":
            tracemalloc.start()

        def snapshot():
            nonlocal last
            last = awake()
            native_counts, sat = native.counts(), solver.accum_stats()
            if mode == "diagnose":
                memory.append(dict(seconds=round(last-start, 3), clauses=native_counts, sat=sat,
                                   cumulative_pressure_relief_bytes=released, **diagnostic_memory()))
            write(output, dict(status=status, elapsed=last-start, build_and_root_seconds=built,
                               initial_cnf=initial, load_peak_rss_bytes=loaded_rss,
                               native_clauses=native_counts, sat=sat, topology=dict(pool.topology),
                               first_model_seconds=first_model, certificate=certificate,
                               memory=memory, reader_domains=domains,
                               search_cnf=formula.counts()))

        snapshot()
        while status == "CAPPED" and awake() < start+cap-.3:
            solver.conf_budget(240)
            solver.dec_budget(max(12_000, 2*formula.variables))
            found = solver.solve_limited(assumptions=assumptions)
            if relief is not None:
                released += relief(None, 0)
            if found is False:
                status = "UNSAT"
            elif found is True:
                first_model = awake()-start
                certificate = pool.extract(values)
                assert replay(packet | {"sites": certificate["readers"]}, certificate, "W4") == 9
                if mode == "block":
                    assert certificate["readers"] != blocked["readers"]
                if mode == "supplied":
                    assert all(certificate[field] == key[field] for field in ("q", "T", "readers"))
                status = "SAT"
            if awake()-last >= (1 if mode == "diagnose" else 4):
                snapshot()
        snapshot()


if __name__ == "__main__":
    arm, mode, packet, output, start, cap, extra = sys.argv[1:]
    search(arm, mode, Path(packet), Path(output), float(start), float(cap),
           None if extra == "-" else Path(extra))
