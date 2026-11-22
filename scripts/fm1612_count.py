"""Run the separately frozen synthetic count controls after a mask stop."""
import json
import resource
import sys
import time
from pathlib import Path

import fm1612_run as frozen
from tr1611_packets import books, read

HERE = Path(__file__)


def prerequisites():
    assert read(frozen.OUT / "WORKER.json")["reaped"]
    assert read(frozen.OUT / "TOYS.json")["status"] == "PASS"
    assert read(frozen.OUT / "MASK_PILOT.json")["status"] == "PASS"
    assert read(frozen.OUT / "MASK_CONFIRM.json")["status"] == "STOP"
    assert not any((frozen.OUT / f"{name}.json").exists()
                   for name in ("COUNT_PILOT", "COUNT_CONFIRM", "EYE_ATTEMPT"))
    return frozen.verify_protocol()


def amendment():
    assert not (frozen.OUT / "COUNT_CONTINUATION.json").exists()
    prerequisites()
    frozen.write("COUNT_CONTINUATION", dict(
        **frozen.stamp(), runner=frozen.pin(HERE), protocol=frozen.pin(frozen.OUT / "PROTOCOL.json"),
        reason="The initial controller short-circuited at mask confirmation. The task specifies a separate synthetic count pilot and confirmation on a passing count pilot.",
        public_attempt_allowed=False, new_timed_child=False,
        original_seeds_thresholds_sampler_unchanged=True,
    ))


def run():
    plan = prerequisites()
    amendment_record = read(frozen.OUT / "COUNT_CONTINUATION.json")
    assert frozen.pin(HERE) == amendment_record["runner"]
    assert frozen.pin(frozen.OUT / "PROTOCOL.json") == amendment_record["protocol"]
    start = frozen.stamp()
    assert start["free_bytes"] >= frozen.DISK_FLOOR
    frozen.write("COUNT_START", start)
    frozen.ACTIVE_DEADLINE = (frozen.awake() + frozen.HARD_CAP - start["awake_seconds"]
                              - frozen.CLOSEOUT_RESERVE)

    corpus = books()

    def memory_check():
        if resource.getrusage(resource.RUSAGE_SELF).ru_maxrss >= frozen.RSS_CEILING:
            raise MemoryError("2 GiB standalone peak RSS ceiling")

    def panel(check, pilot, direction=None):
        def check_resources():
            check()
            memory_check()

        result = frozen.count_panel(check_resources, plan, corpus, pilot, direction)
        check_resources()
        return result

    try:
        pilot = frozen.stage("count_pilot", lambda check: panel(check, True))
        if pilot["status"] == "PASS":
            frozen.stage("count_confirm", lambda check: panel(check, False, pilot["direction"]))
    finally:
        assert not (frozen.OUT / "EYE_ATTEMPT.json").exists()
        usage = resource.getrusage(resource.RUSAGE_SELF)
        frozen.write("COUNT_WORKER", dict(
            **frozen.stamp(), cpu_seconds=time.process_time(), peak_rss_bytes=usage.ru_maxrss,
            eye_attempted=False,
        ))


if __name__ == "__main__":
    frozen.configure()
    if sys.argv[1:] == ["amend"]:
        amendment()
    elif sys.argv[1:] == ["run"]:
        run()
    else:
        raise SystemExit("Use amend or run")
