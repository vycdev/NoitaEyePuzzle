"""Run hard-timed single-row checks on a shared, immutable Noita E+P root."""
from collections import Counter
from itertools import count, zip_longest
import json
import os
from pathlib import Path
import select
import shutil
import signal
import sys
import time

from pysat.solvers import Cadical300

from cg1426_pool import ProjectedModel, peak_rss
from cn1420_run import resident
from mc1533_assume import eager, literals
from rp1536_common import WORK, awake, read, watch, write
from rp1536_probe import build
from sc1409_replay_io import parse, text_hash


def candidates(census):
    letters = [str(x) for x in census["letters"]]
    by_letter = [list(enumerate(census["rows"][x]["rows"])) for x in letters]
    ordinal = count()
    for round_rows in zip_longest(*by_letter):
        for letter, item in zip(letters, round_rows, strict=True):
            if item is not None:
                index, row = item
                yield next(ordinal), letter, index, row


def bounded(run, cap=3):
    """Time the forked call and delivery, with an owned PID memory watchdog."""
    rd, wr = os.pipe()
    began = awake()
    deadline = began + cap
    pid = os.fork()
    if pid == 0:
        os.close(rd)
        signal.signal(signal.SIGALRM, signal.SIG_DFL)
        left = deadline - awake()
        if left <= 0:
            os._exit(124)
        signal.setitimer(signal.ITIMER_REAL, left)
        try:
            result = run()
            elapsed = awake() - began
            with os.fdopen(wr, "w") as stream:
                json.dump(dict(result=result, elapsed=elapsed), stream, separators=(",", ":"))
        except BaseException:
            import traceback
            traceback.print_exc()
            os._exit(1)
        os._exit(0)

    os.close(wr)
    payload = bytearray()
    status = None
    waited = 0
    observed_peak = 0
    try:
        while True:
            left = deadline - awake()
            if left <= 0:
                status = "TIME"
                break
            observed_peak = max(observed_peak, resident(pid))
            if observed_peak >= 4 * watch.GIB:
                status = "MEMORY"
                break
            ready, _, _ = select.select([rd], [], [], min(left, .12))
            if ready:
                chunk = os.read(rd, 65536)
                if not chunk:
                    break
                payload.extend(chunk)
        if status is not None:
            try:
                os.kill(pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
        waited, wait_status, usage = os.wait4(pid, 0)
    finally:
        os.close(rd)
        if not waited:
            try:
                os.kill(pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
            os.waitpid(pid, 0)

    peak = max(observed_peak, usage.ru_maxrss)
    rc = os.waitstatus_to_exitcode(wait_status)
    if peak >= 4 * watch.GIB:
        return "MEMORY", None, peak
    if status == "TIME" or rc in (124, -signal.SIGALRM):
        return "TIME", None, peak
    if rc != 0:
        raise RuntimeError(f"Owned row worker {pid} exited {rc}")
    result = json.loads(payload)
    if result["elapsed"] > cap:
        return "TIME", None, peak
    return "DONE", result, peak


def qualify():
    with Cadical300(bootstrap_with=[[1], [2, 3]]) as solver:
        t0 = awake()
        assert bounded(lambda: time.sleep(3), .15)[0] == "TIME"
        elapsed = awake() - t0
        step = lambda assumption: bounded(lambda: solver.solve_limited(assumptions=assumption))
        assert step([2])[1]["result"] is True
        assert step([-1])[1]["result"] is False
        assert step([3])[1]["result"] is True
    return dict(status="PASS", forced_timeout_seconds=elapsed, cap_seconds=.15,
                checked=["timeout", "SAT", "UNSAT", "next SAT"], all_reaped=True)


def strengthen(dest, packet, root_path, census_path, stop, invoked):
    census = read(census_path)
    case, root = parse(packet), read(root_path)
    statistics = {str(x): Counter() for x in census["letters"]}
    rejected = {x: [] for x in statistics}
    certificates = []
    stops = Counter()
    longest = attempted = peak = 0
    exhausted = False

    def snapshot():
        write(dest, dict(status="COMPLETE" if exhausted else "CAPPED", calls=attempted,
                         counts=statistics, unsat_indices=rejected, child_stops=stops,
                         longest_completed_call_seconds=longest, peak_child_rss_bytes=peak,
                         children_reaped=attempted, certificates=certificates,
                         solver_startup_seconds=0, replay_rejections=0))

    with Cadical300() as solver:
        encoding = build(solver, case, root)
        assert solver.propagate()[0]
        model = ProjectedModel(eager.FixedValues(solver))
        snapshot()
        last = awake()
        for ordinal, letter, index, row in candidates(census):
            if awake() + 3 >= stop or shutil.disk_usage(WORK).free < 6 * watch.GIB:
                break
            pins = literals(encoding, [(int(letter), row)])
            assert -1 not in pins

            def solve():
                state = solver.solve_limited(assumptions=pins)
                if state is not True:
                    return "UNSAT" if state is False else "UNKNOWN", None
                key, _ = eager.decode(encoding, model)
                assert key["T"][int(letter)] == row
                return "SAT", dict(witness=key, seconds=awake() - invoked,
                                    peak_rss_bytes=peak_rss(), text_sha256=text_hash(key["plaintext"]),
                                    letter=int(letter), row_index=index, ordinal=ordinal)

            status, done, rss = bounded(solve)
            attempted += 1
            peak = max(peak, rss)
            if status == "DONE":
                outcome, cert = done["result"]
                longest = max(longest, done["elapsed"])
                if outcome == "UNSAT":
                    rejected[letter].append(index)
                elif cert:
                    certificates.append(cert)
            else:
                stops[status] += 1
                outcome = "UNKNOWN"
            statistics[letter][outcome] += 1
            if awake() - last >= 20:
                snapshot()
                last = awake()
        else:
            exhausted = True
    snapshot()


if __name__ == "__main__":
    mode, dest, *args = sys.argv[1:]
    if mode == "qualify":
        write(Path(dest), qualify())
    else:
        packet, root, census, stop, invoked = args
        strengthen(Path(dest), packet, root, census, float(stop), float(invoked))
