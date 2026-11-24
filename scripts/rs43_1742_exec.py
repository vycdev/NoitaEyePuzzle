"""Install the frozen Darwin allocation guard before entering a puzzle worker."""
import ctypes
import os
from pathlib import Path
import sys

from rs43_1742_runtime import GUARD, ROWS, TMP, WORK


def dispatch(entry, *args):
    assert ctypes.CDLL(str(GUARD), mode=16).lp1722_memory_limit_mib() == 5120
    if entry == "guard-probe":
        bytearray((5 << 30) + 1)
        raise AssertionError("Oversized allocation was admitted")
    if entry == "limits":
        print("Guard active at 5120 MiB")
        return
    vault = WORK / "evaluator"

    def solver_reads(event, values):
        if event == "open" and isinstance(values[0], (str, bytes, Path)):
            path = Path(os.path.abspath(os.fsdecode(values[0])))
            if path.is_relative_to(vault) or ("evaluator" in path.parts and path.name.endswith(".answer.json")):
                raise PermissionError("Practice answers are outside the solver inputs")

    sys.addaudithook(solver_reads)
    if entry == "nj1606_prepare.py":
        assert args[0] == "--export"
        _, export, prefix, output = args
        os.execve(export, [export, prefix, output, "root"], os.environ)
    if entry == "synth":
        from rs43_1742_synth import run

        return run(*map(Path, args))
    if entry in ("menu", "coverage"):
        import c43_1735_menu

        c43_1735_menu.ROWS = ROWS
    if entry == "menu":
        from c43_1735_menu import build

        return build(*map(Path, args[:4]), *(int(arg) for arg in args[4:]))
    if entry == "coverage":
        from c43_1735_menu import audit_depth

        return audit_depth(*map(Path, args))
    assert entry == "ld1719_worker.py", entry
    import ld1719_runtime

    ld1719_runtime.TMP = TMP
    from ld1719_worker import main

    main(*args)


if __name__ == "__main__":
    mode, *args = sys.argv[1:]
    if mode == "worker":
        dispatch(*args)
    else:
        assert GUARD.is_file()
        env = os.environ | {"DYLD_INSERT_LIBRARIES": str(GUARD), "LP1722_MEMORY_DYLIB": str(GUARD)}
        os.execve(sys.executable, [sys.executable, "-B", __file__, "worker", mode, *args], env)
