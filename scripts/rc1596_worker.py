"""Own-child entry point for the known-text W4 reader puzzle."""
import ctypes
from pathlib import Path
import sys

from fm1577_common import read, write
from fm1577_worker import limit_reads
from lf1591_paths import return_path_pool
from lf1591_worker import make_solver
from rf1594_domains import r0


def counts(packet):
    with make_solver("space-efficient") as solver:
        pool = return_path_pool(solver, packet)
        r0(pool, packet)
        return dict(status="PASS", formula=pool.formula.counts(), topology=dict(pool.topology))


def main():
    mode, packet, output, start, cap, extra = sys.argv[1:]
    packet = None if packet == "-" else Path(packet)
    extra = None if extra == "-" else Path(extra)
    output = Path(output)
    ctypes.CDLL(None).pthread_set_qos_class_self_np(9, 0)
    limit_reads([packet, extra, output, output.with_suffix(".json.tmp")])
    if mode == "counts":
        write(output, counts(read(packet)))
        return
    from rc1596_loop import search
    if mode == "toys":
        from rc1596_toys import toys
        write(output, toys(float(start)+int(cap)))
        return
    search(mode, read(packet), output, float(start), int(cap), read(extra) if extra else None)


if __name__ == "__main__":
    main()
