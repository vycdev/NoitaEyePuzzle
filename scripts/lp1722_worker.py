"""Dispatch explicit solver inputs with task-local temporary output."""
import ctypes
import os
from pathlib import Path
import resource
import sys


def main(entry, mode, *args):
    closed = [Path(path) for path in os.environ.get("LP1722_CLOSED_ANSWERS", "").split(os.pathsep)
              if path]
    if closed:
        def sealed_reads(event, args):
            if event == "open" and isinstance(args[0], (str, bytes, Path)):
                candidate = Path(os.path.abspath(os.fsdecode(args[0])))
                if any(candidate.is_relative_to(path) for path in closed):
                    raise PermissionError("Fresh puzzle answers are sealed")
        sys.addaudithook(sealed_reads)
    memory = os.environ.get("LP1722_MEMORY_DYLIB")
    if memory:
        guard = ctypes.CDLL(memory, mode=16)  # RTLD_NOLOAD
        assert guard.lp1722_memory_limit_mib() == 5120
    if mode == "over-limit":
        # Rejected before pages are allocated.
        bytearray((5 << 30) + 1)
        raise RuntimeError("Oversized allocation was not rejected")
    elif mode == "limits":
        from ft1578_runtime import write

        write(Path(args[0]), dict(address_space=resource.getrlimit(resource.RLIMIT_AS),
                                  allocation_guard_mib=5120 if memory else None))
    elif mode in ("pair", "oracle"):
        import lp1722_pair

        getattr(lp1722_pair, mode)(*map(Path, args))
    elif mode == "generate":
        from lp1722_packets import draw

        draw(args[0], int(args[1]), Path(args[2]))
    elif mode == "exact":
        from ft1578_runtime import ROOT
        import hl1712_worker

        hl1712_worker.WORK = ROOT / "generated/ladder57_1722"
        hl1712_worker.main(mode, *args)
    elif entry == "hf1715_worker.py":
        import hf1715_worker

        hf1715_worker.main(mode, *args)
    else:
        import rn1718_worker

        rn1718_worker.main(mode, *args)


if __name__ == "__main__":
    main(*sys.argv[1:])
