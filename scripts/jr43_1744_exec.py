"""Install the puzzle worker's memory guard before executing any scoring code."""
import os
from pathlib import Path
import sys

import jr43_1744_runtime as rt
import rs43_1742_exec as historical


def dispatch(entry, *args):
    historical.GUARD, historical.ROWS, historical.TMP, historical.WORK = (
        rt.GUARD, rt.ROWS, rt.TMP, rt.WORK
    )
    if entry in ("synth", "joint", "joint-check"):
        import rs43_1742_synth
        rs43_1742_synth.SYNTH = rt.SYNTH
    if entry in ("joint", "joint-check"):
        # Reuse the archived dispatcher's answer lock before importing the pilot.
        historical.dispatch("limits")
        def restrict_answers(event, values):
            if event == "open" and isinstance(values[0], (str, bytes, Path)):
                path = Path(os.path.abspath(os.fsdecode(values[0])))
                if "evaluator" in path.parts:
                    raise PermissionError("Evaluator paths are outside puzzle search")
        sys.addaudithook(restrict_answers)
        from jr43_1744_joint import run, check
        return check(*map(Path, args)) if entry == "joint-check" else run(*map(Path, args))
    historical.dispatch(entry, *args)


if __name__ == "__main__":
    mode, *args = sys.argv[1:]
    if mode == "worker":
        dispatch(*args)
    else:
        assert rt.GUARD.is_file()
        env = os.environ | {"DYLD_INSERT_LIBRARIES": str(rt.GUARD),
                            "LP1722_MEMORY_DYLIB": str(rt.GUARD)}
        os.execve(sys.executable, [sys.executable, "-B", __file__, "worker", mode, *args], env)
