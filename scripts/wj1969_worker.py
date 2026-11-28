"""Solve an isolated glyph, pattern and window packet under the hard guard."""
from pathlib import Path
import sys
from time import process_time

from ft1578_runtime import read, utc, write
from jl1966_cases import at_zero
import mf1956_worker as guard


def solve(path, mode):
    from wj1969_model import WindowJoin, build, next_key
    from cm1959_model import ImpossibleCrib

    started = process_time()
    packet = read(path)
    case = at_zero({k: v for k, v in packet.items() if k != "windows"})
    model = build(case, packet.get("windows", ()), mode)
    try:
        if mode == "second" and not isinstance(model, ImpossibleCrib):
            model.block_replay(read(path.with_name("blocked_replay.json")))
        built = process_time()
        last = -5.0
        rejects = 0

        def save(status, core=None):
            write(path.with_name("status.json"), dict(status=status, utc=utc(), shape=model.shape(),
                build_cpu_seconds=round(built - started, 6),
                search_cpu_seconds=round(process_time() - built, 6),
                rejected_relaxations=rejects, solver=model.solver.accum_stats(), window_core=core))

        def progress():
            nonlocal last
            if process_time() - built - last >= 5:
                save("SEARCHING")
                last = process_time() - built

        def reject():
            nonlocal rejects
            rejects += 1

        witness = next_key(model, progress, reject)
        if witness:
            write(path.with_name("witnesses.json"), [witness])
        core = model.core() if witness is None and isinstance(model, WindowJoin) else None
        status = ("SECOND_CLASS" if witness else "NO_SECOND") if mode == "second" else (
            "KEY" if witness else "KEYLESS")
        save(status, core)
    finally:
        model.solver.delete()


if __name__ == "__main__":
    work, action, *args = sys.argv[1:]
    guard.WORK = Path(work)
    guard.check_limit()
    if action == "toys":
        from wj1969_toys import validate
        validate(Path(args[0]))
    else:
        solve(Path(args[0]), args[1])
