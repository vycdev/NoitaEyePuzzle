"""Launch a joint solver under the inherited kernel resource guard."""
from pathlib import Path
import sys
from time import process_time

from ft1578_runtime import read, utc, write
from jl1966_cases import at_zero
import mf1956_worker as guard

ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / "results/joinlow_1966_20261128/generated"


def solve(path, mode, version):
    started = process_time()
    case = read(path)
    if "pattern" in case:
        case = at_zero(case)
    if version == "v2":
        from jl1966_model import build, next_key
        model = build(case, mode)
    else:
        from jc1962_model import build, next_key
        model = build(case)
    if mode == "second":
        model.block_replay(read(path.with_name("blocked_replay.json")))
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
        save(("SECOND_CLASS" if witness else "NO_SECOND") if mode == "second"
             else ("KEY" if witness else "KEYLESS"))
    finally:
        model.solver.delete()


def archived(path):
    """Use source copied directly out of the requested git revision."""
    archived_dir = WORK / "d8418e703"
    sys.path.insert(0, str(archived_dir))
    import jc1962_worker
    jc1962_worker.solve(path, "first")


if __name__ == "__main__":
    guard.WORK = WORK
    guard.check_limit()
    action, target, *extra = sys.argv[1:]
    path = Path(target)
    if action == "archived":
        archived(path)
    elif action == "solve":
        solve(path, *extra)
    elif action == "toys":
        from jl1966_toys import validate

        validate(path, extra[0])
    else:
        raise ValueError(action)
