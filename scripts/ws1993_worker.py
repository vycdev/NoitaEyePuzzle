"""Run one widened Separator practice packet under the inherited CPU guard."""
from pathlib import Path
import sys
from time import process_time

from ft1578_runtime import read, utc, write
from jl1966_cases import at_zero
import mf1956_worker as guard
from ws1993_model import build, next_key


def solve(path):
    started = process_time()
    model = build(at_zero(read(path)))
    built = process_time()
    last = -5.0
    rejected = 0

    def save(status):
        write(path.with_name("status.json"), dict(
            status=status, utc=utc(), shape=model.shape(), build_cpu_seconds=round(built - started, 6),
            search_cpu_seconds=round(process_time() - built, 6), rejected_relaxations=rejected,
            solver=model.solver.accum_stats()))

    def progress():
        nonlocal last
        elapsed = process_time() - built
        if elapsed - last >= 5:
            save("SEARCHING")
            last = elapsed

    def observe():
        nonlocal rejected
        rejected += 1

    try:
        witness = next_key(model, progress, observe)
        if witness:
            write(path.with_name("witnesses.json"), [witness])
        save("KEY" if witness else "KEYLESS")
    finally:
        model.solver.delete()


if __name__ == "__main__":
    path = Path(sys.argv[1])
    guard.WORK = Path(__file__).resolve().parents[1] / "results/widesep_1993_20261128/generated"
    guard.check_limit()
    mode, *extra = sys.argv[2:] or ["wide"]
    if mode == "fixed":
        from jl1966_worker import solve as solve_fixed

        assert not extra
        solve_fixed(path, "first", "v2")
    elif mode == "archive-membership":
        from ws1993_toys import archived_membership

        archived_membership(path, *map(Path, extra))
    else:
        assert mode == "wide" and not extra
        solve(path)
