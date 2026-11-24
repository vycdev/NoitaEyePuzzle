"""Load the Darwin footprint guard before any DEFERROW worker code."""
import os
from pathlib import Path
import sys

import dr43_1747_runtime as rt
import rs43_1742_exec as historical


def dispatch(entry, *args):
    historical.GUARD, historical.ROWS, historical.TMP, historical.WORK = (
        rt.GUARD, rt.ROWS, rt.TMP, rt.WORK)
    if entry == "filter":
        historical.dispatch("limits")

        def block_answers(event, values):
            if event == "open" and isinstance(values[0], (str, bytes, Path)):
                if "evaluator" in Path(os.path.abspath(os.fsdecode(values[0]))).parts:
                    raise PermissionError("Practice answer files are outside the puzzle worker")

        sys.addaudithook(block_answers)
        from dr43_1747_filter import run
        return run(*args)
    if entry == "exactness":
        historical.dispatch("limits")
        from dr43_1747_exactness import check
        return check(*map(Path, args))
    return historical.dispatch(entry, *args)


if __name__ == "__main__":
    mode, *args = sys.argv[1:]
    if mode == "worker":
        dispatch(*args)
    else:
        assert rt.GUARD.is_file()
        env = os.environ | {"DYLD_INSERT_LIBRARIES": str(rt.GUARD),
                            "LP1722_MEMORY_DYLIB": str(rt.GUARD)}
        os.execve(sys.executable, [sys.executable, "-B", __file__, "worker", mode, *args], env)
