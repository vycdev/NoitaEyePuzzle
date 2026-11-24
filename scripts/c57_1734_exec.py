"""Install the 5 GiB limit before exec and dispatch one puzzle worker."""
import ctypes
import os
from pathlib import Path
import resource
import sys

from c57_1734_run import GUARD, WORK, initialize

LIMIT = 5 << 30


def exec_guard(entry, *args):
    env = os.environ.copy()
    try:
        resource.setrlimit(resource.RLIMIT_AS, (LIMIT, LIMIT))
    except (OSError, ValueError):
        assert GUARD.is_file()
        env["DYLD_INSERT_LIBRARIES"] = env["LP1722_MEMORY_DYLIB"] = str(GUARD)
    os.execve(sys.executable, [sys.executable, "-B", __file__, "worker", entry, *args], env)


def dispatch(entry, mode, *args):
    if mode in {"over-limit", "limits"}:
        from l57_1729_worker import main
        return main(entry, mode, *args)
    if entry == "rank":
        from c57_1734_oracle import measure
        return measure(*args)
    if entry == "calibrate":
        from c57_1734_order import calibrate
        return calibrate(*args)
    if entry == "order":
        from c57_1734_order import revise
        return revise(*args)
    if entry == "draw":
        from c57_1734_packets import draw
        return draw(*args)

    import hl1712_worker

    hl1712_worker.WORK = WORK
    if mode in {"archive", "exact", "start"}:
        if mode == "archive":
            import he1699_engine
            import wt1694_solver

            if ".v5-oracle." in args[2]:
                he1699_engine.LEVELS = wt1694_solver.LEVELS = (2, 8, 32, 1024, None)
                if ".depth32." in args[2]:
                    import c57_1734_engine

                    c57_1734_engine.ASSETS = he1699_engine.ASSETS
                    c57_1734_engine.LEVELS = he1699_engine.LEVELS
                    return c57_1734_engine.main("core", *args)
            elif ".v6-depth32." in args[2]:
                import c57_1734_engine

                c57_1734_engine.ASSETS = he1699_engine.ASSETS
                return c57_1734_engine.main("core", *args)
        return hl1712_worker.main(mode, *args)
    if entry == "hf1715_worker.py":
        import hf1715_worker
        return hf1715_worker.main(mode, *args)
    if entry == "rn1718_worker.py":
        import rn1718_worker
        return rn1718_worker.main(mode, *args)
    raise ValueError((entry, mode))


if __name__ == "__main__":
    action, *args = sys.argv[1:]
    if action == "exec":
        exec_guard(*args)
    else:
        assert action == "worker"
        if os.environ.get("LP1722_MEMORY_DYLIB"):
            assert ctypes.CDLL(str(GUARD), mode=16).lp1722_memory_limit_mib() == 5120
        else:
            assert resource.getrlimit(resource.RLIMIT_AS) == (LIMIT, LIMIT)
        initialize()
        closed = [Path(path) for path in os.environ.get("C57_1734_EVALUATORS", "").split(os.pathsep)
                  if path]
        if closed:
            def evaluator_reads(event, arguments):
                if event == "open" and isinstance(arguments[0], (str, bytes, Path)):
                    candidate = Path(os.path.abspath(os.fsdecode(arguments[0])))
                    if any(candidate.is_relative_to(path) for path in closed):
                        raise PermissionError("Puzzle evaluator files are outside solver inputs")
            sys.addaudithook(evaluator_reads)
        dispatch(*args)
