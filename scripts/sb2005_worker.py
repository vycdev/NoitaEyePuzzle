"""Run the frozen js2005-v1 join with the archived key and progress writer."""
from pathlib import Path
import sys
from time import process_time
from unittest.mock import patch

from ft1578_runtime import write
import jl1966_model
import jl1966_worker as worker
from sb2005_model import build


def main():
    target, guard_dir, operation = sys.argv[1:]
    worker.guard.WORK = Path(guard_dir)
    worker.guard.check_limit()
    path = Path(target)
    if operation == "oracle":
        from sb2005_oracle import main as oracle

        oracle(path)
        return
    assert operation == "first"

    def timed_write(result, data):
        if result.name == "witnesses.json":
            write(path.with_name("first_key_cpu.json"), process_time())
        write(result, data)

    with patch.object(jl1966_model, "build", build), patch.object(worker, "write", timed_write):
        worker.solve(path, "first", "v2")


if __name__ == "__main__":
    main()
