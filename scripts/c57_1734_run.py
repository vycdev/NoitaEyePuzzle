"""One-worker supervision and immutable inputs for the 57-card practice study."""
from datetime import datetime
import os
import sys
from time import sleep

import c57_1732_run as prior
from ft1578_runtime import ROOT, Child, awake, environment, free_disk, interruptible, pin, read, utc, verify, write
import l57_1729_run as ladder

WORK = ROOT / "generated/top8_57_1734"
OUT = ROOT / "results/top8_57_1734_20261124"
TMP = WORK / "tmp"
GUARD = prior.HIST / "tmp/lp1722_memory.dylib"
ROWS = prior.TMP / "rows.dylib"
CAP = 10800
CLOSEOUT = 240
START_UTC = "2026-11-24T15:04:33+00:00"


def initialize():
    ladder.WORK, ladder.OUT, ladder.TMP, ladder.RUNS = WORK, OUT, TMP, WORK / "runs"
    ladder.HARD = CAP
    ladder.initialize()
    start = OUT / "START.json"
    if not start.exists():
        elapsed = (datetime.fromisoformat(utc()) - datetime.fromisoformat(START_UTC)).total_seconds()
        write(start, dict(start_utc=START_UTC, start_awake=awake()-elapsed,
                          hard_awake_seconds=CAP, clock="CLOCK_UPTIME_RAW",
                          free_bytes=free_disk()))
    environment(TMP)
    interruptible()


def launch(entry, args, label, cap, end):
    environment(TMP)
    if end - awake() < cap + 1:
        raise TimeoutError(f"{label}: a full {cap:g} awake seconds are unavailable")
    for attempt in range(1, 100):
        log = TMP / f"{label}-{attempt}.log"
        if not log.exists():
            break
    else:
        raise RuntimeError(f"Too many launches of {label}")
    child = Child("c57_1734_exec.py", lambda t: ("exec", entry, *(
        args(t) if callable(args) else args)), log, cap)
    try:
        while child.poll("threads" if child.peak_threads > 1 else None) is None:
            sleep(.25)
    finally:
        if child.result is None:
            child.poll("interrupted")
        timing = child.result | dict(label=label, entry=entry, log=pin(log))
        write(log.with_suffix(".timing.json"), timing)
        print(label, timing["returncode"], timing["watchdog"],
              round(timing["cpu_seconds"], 3), flush=True)
    return timing


def bind():
    import hf1715_run as v2
    import rn1718_run as v3
    import sp1710_fresh as frozen
    import sp1710_run as history

    caps = ladder.bind()
    v2.launch = v3.launch = frozen.launch = history.launch = launch
    return caps


def check_worker(timing):
    if timing["returncode"] != 0 or timing["watchdog"]:
        raise RuntimeError((timing, (ROOT / timing["log"]["path"]).read_text()[-6000:]))


def precheck():
    from c57_1732_audit import sealed
    from dt1568_prepare import make_context
    from fm1577_common import LENGTHS
    from hf1715_run import match_commit
    from nj1606_common import replay
    from random import Random
    import secrets
    from sc1409_replay_io import text_hash

    end = ladder.begin(0, 600, anchored=True)
    spec = prior.frozen_context()
    plan_path = prior.OUT / "MENU_RULE.json"
    match_commit("42cd10ce5", plan_path)
    plan = read(plan_path)
    for record in (*plan["code"], *plan["calibration"], plan["native_library"]):
        verify(record)
    memory = read(prior.OUT / "STAGE0.json")["memory_library"]
    verify(memory, GUARD)
    output = ladder.output("limits")
    timing = launch("l57_1729_worker.py", ("limits", output), "limits", 12, end)
    check_worker(timing)
    limits = read(output)
    oversized = launch("l57_1729_worker.py", ("over-limit",), "over-limit", 12, end)
    assert not oversized["watchdog"]
    assert ((limits["allocation_guard_mib"] == 5120 and oversized["returncode"] == 86) or
            (limits["address_space"] == [(5 << 30)] * 2 and oversized["returncode"] != 0))
    seed = secrets.randbits(63)
    rng = Random(seed)
    readers = [57*x//27 for x in range(27)]
    model = make_context(readers)
    key, _ = model["keygen"](seed, 57)
    key["plaintext"] = [[rng.randrange(27) for _ in range(length)] for length in LENGTHS]
    packet = dict(n=57, a=27, sites=readers, names=[], moves=[[0, list(range(57))]],
                  crib=key["plaintext"], ciphertext=model["encrypt"](key["plaintext"], key, 57))
    fresh = replay(packet, key, "L1249")
    assert model["decrypt"](packet["ciphertext"], key, 57) == key["plaintext"]

    stage2 = prior.OUT / "STAGE2.json"
    match_commit("42cd10ce5", stage2)
    grade = read(stage2)["grades"]["fi0"]
    dec = read(ladder.file_of(read(stage2)["decisions"]))["fi0"]
    intake, tag, _ = sealed("fi0")
    packet = read(ladder.pair_of(intake["inputs"][tag])[0])
    raw = dec["primary"]["raw"]
    key = read(ladder.file_of(raw))["certificate"]["witness"]
    exact = replay(packet, key, "L1249")
    assert all(grade[field] == value for field, value in exact.items())
    assert text_hash(key["plaintext"]) == grade["text_sha256"]
    model = make_context(packet["sites"])
    assert model["decrypt"](packet["ciphertext"], key, 57) == key["plaintext"]
    assert model["encrypt"](key["plaintext"], key, 57) == packet["ciphertext"]
    assert awake() < end
    ladder.checkpoint("STAGE0", status="PASS", frozen_v3=ladder.FREEZE_REV, code=spec["code"],
                      v5_revision="42cd10ce5", menu_rule=pin(plan_path), limits=limits,
                      memory_library=memory, over_limit_returncode=oversized["returncode"],
                      fresh_round_trip=fresh | dict(seed=seed),
                      witness_replay=exact | dict(raw=raw, text_sha256=grade["text_sha256"]))


if __name__ == "__main__":
    initialize()
    try:
        precheck()
    except Exception as exc:
        ladder.checkpoint("STAGE0", status="FAILED", reason=repr(exc))
        raise
