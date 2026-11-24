"""Check the kernel footprint limit before loading the frozen solver."""

import ctypes
import mmap
import resource
import signal
import sys

import sh1723_worker as worker


def check_limit(requested):
    library = ctypes.CDLL(str(worker.ASSETS / "sh1723_footprint.dylib"))
    cap = library.sh1723_footprint_limit
    cap.restype = ctypes.c_uint64
    running_limit = cap()
    assert running_limit == requested, (running_limit, requested)
    assert signal.getitimer(signal.ITIMER_PROF)[0] > 0
    assert resource.getrlimit(resource.RLIMIT_CORE) == (0, 0)
    print(f"FOOTPRINT_ACTIVE {running_limit}", flush=True)


def probe():
    with mmap.mmap(-1, 128 << 20, flags=mmap.MAP_PRIVATE | mmap.MAP_ANON) as block:
        for offset in range(0, len(block), mmap.PAGESIZE):
            block[offset] = 1
    print("128 MiB committed", flush=True)


if __name__ == "__main__":
    if sys.argv[2] == "footprint-probe":
        check_limit(int(sys.argv[1]))
        probe()
    elif sys.argv[2] == "footprint-check":
        check_limit(int(sys.argv[1]))
    else:
        if sys.argv[2].startswith("repair"):
            check_limit(int(sys.argv[1]))
            from sh1723_read_compat import install

            install()
        worker.check_limit = check_limit
        worker.main()
