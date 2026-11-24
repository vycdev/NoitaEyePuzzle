"""Load the 1729 allocation guard before executing a task-owned worker."""
import ctypes
import os
from pathlib import Path
import resource
import sys

from l57_1729_worker import main as inherited

LIMIT = 5 * (1 << 30)
LIBRARY = (Path(__file__).resolve().parents[1] /
           "generated/ladder57_840_1729/tmp/lp1722_memory.dylib")


def exec_guard(entry, *args):
    env = os.environ.copy()
    try:
        resource.setrlimit(resource.RLIMIT_AS, (LIMIT, LIMIT))
    except (OSError, ValueError):
        if not LIBRARY.is_file():
            raise
        env["DYLD_INSERT_LIBRARIES"] = str(LIBRARY)
        env["LP1722_MEMORY_DYLIB"] = str(LIBRARY)
    os.execve(sys.executable, [sys.executable, "-B", str(Path(__file__)), "worker",
                               entry, *args], env)


def menu_depth(proposal):
    """Align the final ranked cutoff with the generated menu's width."""
    if not str(proposal).endswith((".v5-proposal.json", ".v5-first.json")):
        return
    import he1699_engine
    import wt1694_solver
    from c57_1732_run import OUT
    from ft1578_runtime import read

    depth = read(OUT / "MENU_RULE.json")["maximum_depth"]
    he1699_engine.LEVELS = wt1694_solver.LEVELS = (2, 8, 32, depth, None)


if __name__ == "__main__":
    action, *args = sys.argv[1:]
    if action == "exec":
        exec_guard(*args)
    else:
        assert action == "worker"
        entry, *values = args
        if os.environ.get("LP1722_MEMORY_DYLIB"):
            guard = ctypes.CDLL(str(LIBRARY), mode=16)
            assert guard.lp1722_memory_limit_mib() == 5120
        else:
            assert resource.getrlimit(resource.RLIMIT_AS) == (LIMIT, LIMIT)
        if entry == "audit":
            from c57_1732_audit import measure

            measure(values[0], Path(values[1]))
        elif entry == "menu":
            from c57_1732_trial import menu_worker

            menu_worker(*map(Path, values))
        elif values[0] == "exact":
            if values[7] == "shuffle":
                menu_depth(values[3])
            import hl1712_worker

            hl1712_worker.WORK = Path(__file__).resolve().parents[1] / "generated/cover57_1732"
            hl1712_worker.main(*values)
        else:
            if values[0] == "archive":
                menu_depth(values[3])
            inherited(entry, *values)
