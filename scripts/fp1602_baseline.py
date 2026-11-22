"""Unchanged step 1583 Phase A, with read-only counters at 60-second points."""
import ctypes
from pathlib import Path
import sys

import cf1583_worker
from ck1571_transport import CheckedCadical
from cl1466_engine import load_case
from fm1577_common import awake, read, write
from fm1577_worker import limit_reads
from fp1602_telemetry import Telemetry


def main(packet, output, stop, library):
    ctypes.CDLL(None).pthread_set_qos_class_self_np(9, 0)
    started = awake()
    limit_reads([packet, output, output.with_suffix(".json.tmp"), library])
    opened = read(packet)
    case = load_case(packet)
    samples = []
    next_sample = 60

    class Instrumented(CheckedCadical):
        def __enter__(self):
            super().__enter__()
            self.telemetry = Telemetry(self, library)
            return self

        def __exit__(self, *args):
            self.telemetry.close()
            return super().__exit__(*args)

    def constructor():
        nonlocal solver
        solver = Instrumented()
        return solver

    def publish(row):
        nonlocal next_sample
        elapsed = awake() - started
        if not samples or elapsed >= next_sample or row["status"] != "SEARCHING":
            samples.append(dict(elapsed=elapsed, target=0 if not samples else next_sample,
                                sat=row["sat"], **solver.telemetry.counts()))
            while next_sample <= elapsed:
                next_sample += 60
            write(output, row | dict(samples=samples))

    solver = None
    cf1583_worker.CheckedCadical = constructor
    cf1583_worker.search("prefix", opened, case, deadline=stop, publish=publish)


if __name__ == "__main__":
    packet, output, end, library = sys.argv[1:]
    main(Path(packet), Path(output), float(end), Path(library))
