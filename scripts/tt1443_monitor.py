"""Poll the authorized job, perform its frozen handoff, and close out step 1443."""
import signal
import subprocess
import time

from tt1443_closeout import closeout
from tt1443_gate import WAIT_LIMIT, handoff, probe
from tt1443_runtime import HARD, OUT, checkpoint, elapsed, interrupt, load

TERMINAL = {"finished", "failed", "expired", "stopped"}


def monitor():
    for sig in (signal.SIGINT, signal.SIGTERM):
        signal.signal(sig, interrupt)
    last_log = -900
    heartbeat = 0
    while True:
        now = elapsed()
        try:
            state, runner = probe()
        except (subprocess.SubprocessError, FileNotFoundError) as exc:
            state, runner = "status_unavailable", str(exc)
        if now >= WAIT_LIMIT:
            result = checkpoint("PART_A", status="STOP_WAITING", runner_state=state,
                                runner=runner, handoff_touched=False)
            break
        if state in TERMINAL:
            try:
                result = handoff()
            except Exception as exc:
                result = checkpoint("PART_A", status="HANDOFF_ERROR", runner_state=state,
                                    runner=runner, detail=f"{type(exc).__name__}: {exc}")
            break
        if now - last_log >= 900:
            checkpoint(f"A_WAIT_{heartbeat:02d}", status="WAITING", runner_state=state, runner=runner)
            last_log = now
            heartbeat += 1
        time.sleep(max(0, min(60, WAIT_LIMIT - elapsed())))
    assert elapsed() < HARD
    closeout(result)


if __name__ == "__main__":
    if (OUT / "PART_A.json").exists():
        closeout(load(OUT / "PART_A.json"))
    else:
        monitor()
