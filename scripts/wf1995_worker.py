"""Time the first full witness from the unchanged Separator readers."""
from pathlib import Path
import sys
from time import process_time

from ft1578_runtime import write
import jl1966_worker
import mf1956_worker as guard
import ws1993_worker


def main():
    solver, target, build_dir = sys.argv[1:]
    path = Path(target)
    guard.WORK = Path(build_dir)
    guard.check_limit()
    worker = {"ws1993": ws1993_worker, "jl1966": jl1966_worker}[solver]
    original_write = worker.write

    def timed_write(result, data):
        if result.name == "witnesses.json":
            write(path.with_name("first_key_cpu.json"), process_time())
        original_write(result, data)

    worker.write = timed_write
    if solver == "ws1993":
        worker.solve(path)
    else:
        worker.solve(path, "first", "v2")


if __name__ == "__main__":
    main()
