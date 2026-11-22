"""Route the stock workers' temporary directories to this run."""

from runpy import run_path
import sys

import lg1603_runtime as runtime


if __name__ == "__main__":
    output, stop, script, *args = sys.argv[1:]
    assert script in {"lg1603_prefix.py", "lg1603_worker.py", "lg1603_toys.py",
                      "lg1603_preflight.py"}
    runtime.WORK = runtime.ROOT / "generated/rung1624"
    sys.argv = [script, output, stop, *args]
    run_path(str(runtime.ROOT / "scripts" / script), run_name="__main__")
