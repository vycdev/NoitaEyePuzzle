"""Clock, one-worker supervision, and v3 preflight for the 899-letter panel."""
from pathlib import Path
import os
from time import sleep

from ft1578_runtime import (
    GIB, ROOT, Child, awake, environment, free_disk, interruptible, pin, read, utc, verify, write,
)

WORK = ROOT / "generated/sealed57_899_1725"
OUT = ROOT / "results/sealed57_899_1725_20261124"
LADDER_WORK = ROOT / "generated/ladder57_1722"
LADDER = ROOT / "results/ladder57_1722_20261124"
V3 = ROOT / "results/rename57_1718_20261124"
BASE = ROOT / "results/hidden57_1712_20261124"
RUNS = WORK / "runs"
TMP = WORK / "tmp"
HARD = 14400
RESERVE = 1500
FREEZE_REV = "67f6a582d"


def initialize():
    for path in (RUNS, TMP, OUT):
        path.mkdir(parents=True, exist_ok=True)
    environment(TMP)
    interruptible()


def hard_end():
    start = read(OUT / "RESUME_START.json") or read(OUT / "START.json")
    return start["start_awake"] + start["hard_awake_seconds"]


def checkpoint(label, **fields):
    remaining = hard_end() - awake()
    row = dict(utc=utc(), awake_seconds=round(HARD - remaining, 3),
               remaining_awake_seconds=round(remaining, 3), **fields)
    write(OUT / f"{label}.json", row)
    print(label, row["awake_seconds"], row.get("status"), flush=True)
    return row


def begin(stage, seconds, *, anchored=False):
    free = free_disk()
    label = f"STAGE{stage}_START"
    old = read(OUT / f"{label}.json")
    if old is None:
        start = hard_end() - HARD if anchored else awake()
        old = checkpoint(label, status="RUNNING", deadline_awake=min(start + seconds, hard_end()),
                         free_bytes=free)
    if awake() >= old["deadline_awake"]:
        raise TimeoutError(f"Stage {stage} awake limit")
    return old["deadline_awake"]


def file_of(spec):
    return ROOT / verify(spec)["path"]


def pair_of(spec):
    return tuple(file_of(spec[field]) for field in ("packet", "root"))


def output(label):
    return RUNS / f"{label}.json"


def launch(entry, args, label, cap, end):
    environment(TMP)
    if end - awake() < cap + 1:
        raise TimeoutError(f"Full {cap:g}-second allocation unavailable for {label}")
    for attempt in range(1, 100):
        log = TMP / f"{label}-{attempt}.log"
        if not log.exists():
            break
    else:
        raise RuntimeError(f"Too many attempts for {label}")
    wrapper = lambda invoked: (entry, *(args(invoked) if callable(args) else args))
    child = Child("s57_1725_exec.py", wrapper, log, cap)
    try:
        while child.poll("threads" if child.peak_threads > 1 else None) is None:
            sleep(.25)
    finally:
        if child.result is None:
            child.poll("interrupted")
        timing = child.result | dict(label=label, entry=entry, log=pin(log))
        write(log.with_suffix(".timing.json"), timing)
        print(label, timing["returncode"], timing["watchdog"], timing["awake_seconds"], flush=True)
    return timing


def bind():
    import hf1715_run as v2
    import rn1718_run as v3
    import sp1710_fresh as frozen
    import sp1710_run as history

    base = BASE / "FREEZE.json"
    caps = read(base)["caps"]
    v2.previous.bind(base, proposal_cap=caps["proposal"], engine_cap=caps["engine"])
    v2.launch = v3.launch = frozen.launch = history.launch = launch
    v2.output = v3.output = frozen.output = history.output = output
    v2.hard_end = hard_end
    return caps


def stage0():
    end = begin(0, 900, anchored=True)
    import hf1715_run as v2
    from dt1568_prepare import make_context
    from hl1712_run import grade_case, witness
    from nj1606_common import replay

    for name in ("PREREGISTRATION.json", "FREEZE_V3.json"):
        v2.match_commit(FREEZE_REV, V3 / name)
    plan, spec = (read(V3 / name) for name in ("PREREGISTRATION.json", "FREEZE_V3.json"))
    assert plan["pipeline"] == "v3" and plan["code"] == spec["code"]
    assert plan["caps"] == spec["caps"] == v2.verify_baseline()["caps"]
    for row in spec["code"]:
        v2.match_commit(FREEZE_REV, file_of(row))
    v2.match_commit("29ac2f62b", file_of(spec["v2"]))
    for row in read(file_of(spec["v2"]))["code"]:
        file_of(row)

    memory_probe = launch("s57_1725_worker.py", ("limits", output("limits")), "limits", 15, end)
    assert memory_probe["returncode"] == 0, memory_probe
    memory = read(output("limits"))
    if memory["allocation_guard_mib"] == 5120:
        probe = launch("s57_1725_worker.py", ("over-limit",), "over-limit", 15, end)
        assert probe["returncode"] == 86 and not probe["watchdog"], probe
        memory["oversized_request_rejected_preallocation"] = True
    else:
        assert memory["address_space"] == [5 * GIB, 5 * GIB]

    for name in ("OPENED_899_INPUTS.json", "OPENED_899_DECISIONS.json", "OPENED_899.json"):
        v2.match_commit("e69ab4174", LADDER / name)
    intake = read(LADDER / "OPENED_899_INPUTS.json")
    tag = "opened-57-fi0-899"
    packet = read(pair_of(intake["inputs"][tag])[0])
    truth = read(file_of(intake["commitments"][tag]))
    assert packet["n"] == 57 and sum(x is not None for row in packet["crib"] for x in row) == 899
    known = replay(packet, truth, "L1249")
    decision = read(LADDER / "OPENED_899_DECISIONS.json")["cases"][tag]
    route, key = witness(decision)
    grade = grade_case(decision, packet, truth)
    expected = read(LADDER / "OPENED_899.json")["plants"][tag]
    assert all(value == expected[field] for field, value in grade.items())
    assert route == "repair" and grade["correct"] == 1027 and not grade["residuals"]
    context = make_context(packet["sites"])
    for candidate in (truth, key):
        assert context["decrypt"](packet["ciphertext"], candidate, 57) == truth["plaintext"]
        assert context["encrypt"](truth["plaintext"], candidate, 57) == packet["ciphertext"]
    assert awake() < end
    return checkpoint("STAGE0", status="PASS", frozen_revision=FREEZE_REV, code=spec["code"],
                      caps=spec["caps"], known_key_case=tag, known_key=known, witness_grade=grade,
                      witness=decision["repair"]["raw"], memory_guard=memory,
                      memory_source=pin(ROOT / "scripts/lp1722_memory.c"))


if __name__ == "__main__":
    import sys

    initialize()
    if sys.argv[1:] == ["precheck"]:
        try:
            stage0()
        except Exception as exc:
            checkpoint("STAGE0", status="FAILED", reason=repr(exc))
            raise
    else:
        raise ValueError(sys.argv[1:])
