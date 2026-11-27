"""One solver process. The native launcher sets its memory and CPU ceilings before exec."""
from pathlib import Path
import sys
from time import process_time

from cm1959_intake import WORK
from cm1959_model import build
from ft1578_runtime import read, utc, write
import mf1956_worker as baseline


def solve(path, mode):
    case = read(path)
    built_at = process_time()
    result = path.with_name("status.json")
    model = build(case)
    if mode == "second":
        model.block_replay(read(path.with_name("blocked_replay.json")))
    start = process_time()
    saved = -10.0
    rejected = 0
    witnesses = 0

    def checkpoint(state):
        write(result, dict(status=state, utc=utc(), shape=model.shape(),
                           build_cpu_seconds=round(start - built_at, 6),
                           search_start_cpu=start, search_cpu_seconds=round(process_time() - start, 6),
                           rejected_relaxations=rejected, witness_count=witnesses,
                           solver=model.solver.accum_stats()))

    def progress():
        nonlocal saved
        elapsed = process_time() - start
        if elapsed - saved >= 5:
            checkpoint("SEARCHING")
            saved = elapsed

    def observe(*_):
        nonlocal rejected
        rejected += 1

    checkpoint("SEARCHING")
    key = baseline.next_key(model, progress, observe)
    if key is not None:
        q, move, plain = key
        write(path.with_name("witnesses.json"), [dict(q=q, separator_row=move, plaintext=plain)])
        witnesses = 1
    if mode == "second":
        checkpoint("SECOND_CLASS" if key else "NO_SECOND")
    else:
        checkpoint("KEY" if key else "KEYLESS")
    model.solver.delete()


def main():
    baseline.WORK = WORK
    baseline.check_limit()
    action, target, *extra = sys.argv[1:]
    if action == "solve":
        solve(Path(target), *extra)
    elif action == "toys":
        from cm1959_toys import validate
        path = Path(target)
        trials = validate(lambda rows: write(path, dict(status="RUNNING", trials=rows)))
        write(path, dict(status="PASS", trials=trials, count=len(trials)))
    else:
        raise SystemExit(action)


if __name__ == "__main__":
    main()
