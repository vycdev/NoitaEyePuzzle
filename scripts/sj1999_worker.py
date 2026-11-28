"""Time the first witness from the archived Separator reader."""
from pathlib import Path
import sys
from time import process_time

from ft1578_runtime import write
import jl1966_worker as archived
import mf1956_worker as guard


def main():
    target, build_dir, seed = sys.argv[1:]
    path = Path(target)
    guard.WORK = Path(build_dir)
    guard.check_limit()
    original_write = archived.write

    def timed_write(result, data):
        if result.name == "witnesses.json":
            write(path.with_name("first_key_cpu.json"), process_time())
        original_write(result, data)

    archived.write = timed_write
    if int(seed):
        from sj1999_seed import solver_seed

        with solver_seed(int(seed)):
            archived.solve(path, "first", "v2")
    else:
        archived.solve(path, "first", "v2")


if __name__ == "__main__":
    main()
