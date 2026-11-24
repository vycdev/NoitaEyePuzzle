"""Pass named inputs through to the frozen 1719 entry points."""

import ctypes
import os
from pathlib import Path
import runpy
import sys


def main(entry, *args):
    library = os.environ["LP1722_MEMORY_DYLIB"]
    guard = ctypes.CDLL(library, mode=16)  # RTLD_NOLOAD
    assert guard.lp1722_memory_limit_mib() == 5120
    if entry == "guard-probe":
        bytearray((5 << 30) + 1)
        raise RuntimeError("Oversized allocation was admitted")
    closed = os.environ.get("BK1726_CLOSED", "")
    if closed:
        def seal(event, values):
            if event == "open" and isinstance(values[0], (str, bytes, Path)):
                path = Path(os.path.abspath(os.fsdecode(values[0])))
                if path.is_relative_to(closed):
                    raise PermissionError("Fresh puzzle answers are sealed")
        sys.addaudithook(seal)
    if entry == "nj1606_prepare.py":
        # This frozen command only execs the named exporter. Preserve dyld injection.
        assert args[0] == "--export"
        _, program, prefix, output = args
        ctypes.CDLL(None).pthread_set_qos_class_self_np(9, 0)
        os.execve(program, [program, prefix, output, "root"],
                  os.environ | {"DYLD_INSERT_LIBRARIES": library})
    script = Path(__file__).with_name(entry)
    if entry == "ld1719_sources.py":
        from bk1726_sources import choose

        choose(*args)
    else:
        sys.argv = [str(script), *args]
        runpy.run_path(str(script), run_name="__main__")


if __name__ == "__main__":
    main(*sys.argv[1:])
