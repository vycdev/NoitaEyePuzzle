"""Run one fixed-budget SAT search and record root propagation on practice decks."""
from pathlib import Path
import sys
from time import process_time

from cb1978_metrics import CadicalMetrics
from ft1578_runtime import read, utc, write
from jl1966_cases import at_zero
from jl1966_model import next_key
from sj1983_model import build


def solve(path, cap, families):
    started = process_time()
    case = at_zero(read(path))
    disclosed = read(path.with_name("support.json"))
    model = build(case, families=families, **disclosed)
    built = process_time()
    metrics = CadicalMetrics(model.solver) if hasattr(model, "support") else None
    if metrics:
        arrows = [{src: flag for src, flag in row.items() if flag is not None} for row in model.moves]
        fixed = {d: src for d, row in enumerate(model.moves) for src, flag in row.items() if flag is None}
    rejected = 0
    timeline = []
    last_sample = float("-inf")

    def sample():
        elapsed = process_time() - started
        result = dict(cpu_seconds=round(elapsed, 6), conflicts=model.solver.accum_stats()["conflicts"],
                      rejected_relaxations=rejected, horizon=getattr(model, "active", None))
        if metrics is not None:
            result.update(metrics.read(model.site))
            arrow_rows = metrics.read(arrows)
            bound_arrows = fixed | arrow_rows["bound_reader_sites"]
            membership = [metrics.fixed(metrics.handle, lit) for lit in model.support]
            result.update(bound_arrows=len(bound_arrows),
                          bound_nonidentity_arrows=sum(d != src for d, src in bound_arrows.items()),
                          arrow_choices=arrow_rows["remaining_reader_choices"] + len(fixed),
                          bound_in=membership.count(1), bound_out=membership.count(-1))
        return result

    def save(status, row):
        write(path.with_name("status.json"), dict(
              status=status, utc=utc(), shape=model.shape(), build_cpu_seconds=round(built - started, 6),
              search_cpu_seconds=round(process_time() - built, 6), rejected_relaxations=rejected,
              solver=model.solver.accum_stats(), propagation=row))

    def progress():
        nonlocal last_sample
        now = process_time() - started
        interval = 1 if now >= cap - 10 else 15
        if now - last_sample >= interval:
            row = sample()
            timeline.append(row)
            write(path.with_name("timeline.json"), timeline)
            save("SEARCHING", row)
            last_sample = now

    def reject():
        nonlocal rejected
        rejected += 1

    try:
        witness = next_key(model, progress, reject)
        if witness:
            write(path.with_name("witnesses.json"), [witness])
        save("KEY" if witness else "KEYLESS", sample())
    finally:
        model.solver.delete()


if __name__ == "__main__":
    path, cap, *flag = sys.argv[1:]
    if flag not in ([], ["--opening-tree"]):
        raise ValueError("Expected optional --opening-tree")
    solve(Path(path), int(cap), "abc" if flag else "")
