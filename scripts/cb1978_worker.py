"""Run one Separator16 practice search inside the existing CPU guard."""
from pathlib import Path
import sys
from time import process_time

from ft1578_runtime import read, utc, write
from jl1966_cases import at_zero
from jl1966_model import build as baseline, next_key


def solve(path, mode, families, cap):
    started = process_time()
    case = at_zero(read(path))
    if families == "legacy":
        model = baseline(case, mode)
    else:
        from cb1978_model import build
        model = build(case, "second" if mode == "classes" else mode,
                      "" if families == "off" else families)
    if mode in ("second", "classes") and hasattr(model, "site"):
        model.block_replay(read(path.with_name("blocked_replay.json")))
    built = process_time()
    last = -5.0
    rejected = 0
    samples = []
    witnesses = []
    exhausted = False
    planned_marks = iter([*range(0, cap, 300), cap - 5])
    next_mark = next(planned_marks)
    metrics = None
    if hasattr(model, "site"):
        from cb1978_metrics import CadicalMetrics
        metrics = CadicalMetrics(model.solver)

    def save(status):
        stats = model.solver.accum_stats()
        progress_metrics = metrics.read(model.site) if metrics else {}
        write(path.with_name("status.json"), dict(
            status=status, utc=utc(), shape=model.shape(), build_cpu_seconds=round(built - started, 6),
            search_cpu_seconds=round(process_time() - built, 6), rejected_relaxations=rejected,
            solver=stats, progress_metrics=progress_metrics, class_search_exhausted=exhausted))

    def progress():
        nonlocal last, next_mark
        now = process_time()
        elapsed = now - built
        if metrics is not None and now >= next_mark:
            samples.append(dict(target_cpu_seconds=next_mark, observed_cpu_seconds=round(now, 3),
                                horizon=model.active, rejected_relaxations=rejected,
                                conflicts=model.solver.accum_stats()["conflicts"],
                                **metrics.read(model.site)))
            write(path.with_name("timeline.json"), samples)
            next_mark = next(planned_marks, float("inf"))
        if elapsed - last >= 5:
            save("SEARCHING")
            last = elapsed

    def observe():
        nonlocal rejected
        rejected += 1

    try:
        while witness := next_key(model, progress, observe):
            witnesses.append(witness)
            write(path.with_name("witnesses.json"), witnesses)
            if mode != "classes":
                break
            model.block_replay(witness["plaintext"])
        exhausted = mode == "classes" and witness is None
        save(("SECOND_CLASS" if witnesses else "NO_SECOND") if mode in ("second", "classes")
             else ("KEY" if witnesses else "KEYLESS"))
    finally:
        model.solver.delete()


if __name__ == "__main__":
    action, *args = sys.argv[1:]
    if action == "solve":
        target, mode, families, cap = args
        solve(Path(target), mode, families, int(cap))
    else:
        from cb1978_validate import compare_toys, planted
        {"toys": compare_toys, "planted": planted}[action](*map(Path, args))
