"""Run one exact phase A remedy with the pinned 1583 search loop."""
import ctypes
from pathlib import Path
import sys

import cf1583_worker
from cf1583_worker import prefix_packet
from ck1571_transport import CheckedCadical
from cl1466_engine import load_case
from fm1577_common import awake, read, replay, write
from fm1577_worker import limit_reads
from fp1602_ports import PortMovePool
from fp1602_telemetry import Telemetry


def main(remedy, packet, output, stop, library):
    ctypes.CDLL(None).pthread_set_qos_class_self_np(9, 0)
    assert remedy in ("ports-prefix", "ports-linked", "ports-full")
    started = awake()
    limit_reads([packet, output, output.with_suffix(".json.tmp"), library])
    data = read(packet)
    case = load_case(packet)
    samples = []
    next_sample = 60
    solver = None
    pool = None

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

    def build(native, puzzle, law):
        nonlocal pool
        assert law == "W4"
        pool = PortMovePool(native, puzzle, linked_plane=remedy == "ports-linked")
        return pool

    def publish(row):
        nonlocal next_sample
        elapsed = awake()-started
        if not samples or elapsed >= next_sample or row["status"] != "SEARCHING":
            samples.append(dict(elapsed=elapsed, target=0 if not samples else next_sample,
                                sat=row["sat"], **solver.telemetry.counts()))
            while next_sample <= elapsed:
                next_sample += 60
            enriched = row | dict(samples=samples, topology=dict(pool.topology),
                                  initial_families=pool.formula.family_counts())
            if row["certificate"] is not None:
                paired = prefix_packet(data)
                certificate = row["certificate"]
                clipped = certificate | {"plaintext": [line[:len(crib)] for line, crib in
                                                         zip(certificate["plaintext"], paired["crib"],
                                                             strict=True)]}
                assert replay(paired, clipped, "W4") == len(paired["crib"])
                enriched["prefix_certificate"] = clipped
            write(output, enriched)

    cf1583_worker.CheckedCadical = constructor
    cf1583_worker.build = build
    cf1583_worker.search("prefix", data, case, deadline=stop, publish=publish)


if __name__ == "__main__":
    remedy, packet, output, end, library = sys.argv[1:]
    main(remedy, Path(packet), Path(output), float(end), Path(library))
