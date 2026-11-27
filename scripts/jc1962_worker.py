"""Run a joint search under the pre-exec CPU and private memory ceilings."""
from pathlib import Path
import sys
from time import process_time

from ft1578_runtime import read, utc, write
from jc1962_intake import WORK
from jc1962_model import build, next_key
import mf1956_worker as guard


def solve(path, mode):
    began = process_time()
    model = build(read(path))
    if mode == "second":
        model.block_replay(read(path.with_name("blocked_replay.json")))
    started = process_time()
    status_path = path.with_name("status.json")
    rejected = 0
    last = -10.0

    def checkpoint(status):
        write(status_path, dict(status=status, utc=utc(), shape=model.shape(),
                                build_cpu_seconds=round(started - began, 6),
                                search_cpu_seconds=round(process_time() - started, 6),
                                rejected_relaxations=rejected, solver=model.solver.accum_stats()))

    def progress():
        nonlocal last
        elapsed = process_time() - started
        if elapsed - last >= 5:
            checkpoint("SEARCHING")
            last = elapsed

    def observe():
        nonlocal rejected
        rejected += 1

    witness = next_key(model, progress, observe)
    if witness is not None:
        write(path.with_name("witnesses.json"), [witness])
    if mode == "second":
        checkpoint("SECOND_CLASS" if witness else "NO_SECOND")
    else:
        checkpoint("KEY" if witness else "KEYLESS")
    model.solver.delete()


if __name__ == "__main__":
    guard.WORK = WORK
    guard.check_limit()
    action, target, *extra = sys.argv[1:]
    if action == "solve":
        solve(Path(target), *extra)
    elif action == "toys":
        from jc1962_toys import validate

        path = Path(target)
        rows = validate(lambda rows: write(path, dict(status="RUNNING", cases=rows)))
        write(path, dict(status="PASS", cases=rows, count=len(rows)))
    else:
        raise ValueError(action)
