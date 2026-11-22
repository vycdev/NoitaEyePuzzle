"""Bounded solver child for the W4 reset-prefix puzzle."""
import ctypes
from pathlib import Path
import sys
from time import process_time

from fm1577_common import awake, read, write
from fm1577_worker import limit_reads
from lf1591_worker import make_solver
from rc1596_loop import Checker
from rc1596_run import EXPECTED


def verify(packet, evidence, output, started, cap):
    with make_solver("space-efficient") as solver:
        checker = Checker(solver, packet)
        counts = checker.pool.formula.counts()
        assert counts == EXPECTED, counts
        assert checker.root_ok
        rows = []
        for core in evidence:
            start, cpu = awake(), process_time()
            status, _ = checker.query(core["learned"], min(start+25, started+cap-1),
                                      2_000_000, lambda: None)
            rows.append(dict(source=core["source"], choices=len(core["learned"]),
                             answer="UNSAT" if status is False else "SAT" if status else "UNKNOWN",
                             awake_seconds=awake()-start, cpu_seconds=process_time()-cpu))
            write(output, dict(status="CHECKING", formula=counts, cores=rows))
            assert status is False, rows[-1]
        write(output, dict(status="PASS", formula=counts, topology=dict(checker.pool.topology),
                           sat=solver.accum_stats(), cores=rows))


def main():
    mode, packet, output, start, cap, extra = sys.argv[1:]
    packet = None if packet == "-" else Path(packet)
    extra = None if extra == "-" else Path(extra)
    output = Path(output)
    ctypes.CDLL(None).pthread_set_qos_class_self_np(9, 0)
    limit_reads([packet, extra, output, output.with_suffix(".json.tmp")])
    if mode == "verify":
        verify(read(packet), read(extra), output, float(start), int(cap))
        return
    from pr1597_prefix import work
    work(mode, packet, output, float(start), int(cap), extra)


if __name__ == "__main__":
    main()
