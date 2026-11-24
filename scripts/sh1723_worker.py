"""Run a frozen proposal, repair, reranking pass or ranked search on one packet."""

import ctypes
import errno
import mmap
import os
from pathlib import Path
import resource
import signal
import sys

from ft1578_runtime import ROOT, awake, read

WORK = ROOT / "generated/sealedhidden83_1723"
ASSETS = WORK / "assets"


def check_limit(requested):
    library = ctypes.CDLL(str(ASSETS / "sh1723_vm.dylib"))
    reserved = library.sh1723_reserved_vm
    reserved.restype = ctypes.c_uint64
    soft, hard = resource.getrlimit(resource.RLIMIT_AS)
    assert soft == hard and 0 < soft - reserved() <= requested, (soft, hard, reserved())
    assert 0 < signal.getitimer(signal.ITIMER_PROF)[0] and resource.getrlimit(resource.RLIMIT_CORE) == (0, 0)


def probe(requested):
    import numpy
    import pysat.solvers
    import scipy.optimize

    # Reserve virtual addresses without committing physical pages.
    with mmap.mmap(-1, requested - (1 << 30)):
        try:
            with mmap.mmap(-1, 1 << 30):
                raise AssertionError("A second mapping escaped the hard VM ceiling")
        except OSError as error:
            assert error.errno == errno.ENOMEM
    with mmap.mmap(-1, 64 << 20) as scratch:
        scratch[0] = 1
    print("Worker dependencies load and simultaneous private VM is kernel-bounded", flush=True)


def main():
    requested, phase, *args = sys.argv[1:]
    check_limit(int(requested))
    if phase == "probe":
        probe(int(requested))
        return
    if phase == "proposal":
        import he1699_engine
        import ms1705_worker
        from hl1720_worker import proposal

        ms1705_worker.ASSETS = he1699_engine.ASSETS = ASSETS
        packet, root, schedule, output, index, cap = args
        proposal(*map(Path, (packet, root, schedule, output)), int(index), float(cap), False)
        return

    import hl1720_read

    hl1720_read.ASSETS = ASSETS
    packet, root, proposal, soft, output = map(Path, args[:5])
    end, parent = float(args[5]), int(args[6])
    first = Path("-")
    if phase.startswith("repair"):
        from sp1710_run import make_first

        first = make_first(read(proposal), soft, output.with_suffix(".first.json"))
    invoked = awake()
    hl1720_read.dispatch(phase, packet, root, proposal, soft, first, output,
                        str(invoked), str(end - invoked), str(parent))


if __name__ == "__main__":
    main()
