"""Run the frozen join with N added before it builds the deck transitions."""
from pathlib import Path
import sys
from time import process_time
from unittest.mock import patch

from ft1578_runtime import write
import jl1966_model as baseline
import jl1966_worker as worker
import mf1956_worker as guard
from nj2009_clauses import add_no_doubles


class NoDoubleJoin(baseline.IncrementalJoin):
    def add_move_domains(self):
        moves = super().add_move_domains()
        add_no_doubles(self.f, self.n, self.bank, moves, self.space_site)
        return moves


def build(case, mode="first"):
    with patch.object(baseline, "IncrementalJoin", NoDoubleJoin):
        return baseline.build(case, mode)


def main():
    target, build_dir = map(Path, sys.argv[1:])
    guard.WORK = build_dir
    guard.check_limit()
    original_write = worker.write

    def timed_write(result, data):
        if result.name == "witnesses.json":
            write(target.with_name("first_key_cpu.json"), process_time())
        original_write(result, data)

    # The inherited build calls its own class; the range and search stay intact.
    with (patch.object(baseline, "IncrementalJoin", NoDoubleJoin),
          patch.object(worker, "write", timed_write)):
        worker.solve(target, "first", "v2")


if __name__ == "__main__":
    main()
