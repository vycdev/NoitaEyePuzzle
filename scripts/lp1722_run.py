"""Clock, worker supervision, and inherited pipeline for step 1722."""
from datetime import datetime, timezone
import os
from time import sleep

from ft1578_runtime import GIB, ROOT, Child, awake, environment, free_disk, interruptible, pin, read, utc, verify, write

WORK = ROOT / "generated/ladder57_1722"
OUT = ROOT / "results/ladder57_1722_20261124"
RUNS = WORK / "runs"
TMP = WORK / "tmp"
V3 = ROOT / "results/rename57_1718_20261124"
V2 = ROOT / "results/handoff57_1715_20261124"
BASE = ROOT / "results/hidden57_1712_20261124"
START = "2026-11-24T07:20:10+00:00"
HARD = 14400
RESERVE = 1500
MISS = ("fresh-57-fi1-960", "old-57-en0-960")


def initialize():
    for folder in (OUT, RUNS, TMP):
        folder.mkdir(parents=True, exist_ok=True)
    environment(TMP)
    interruptible()
    if read(OUT / "START.json") is None:
        elapsed = (datetime.now(timezone.utc) - datetime.fromisoformat(START)).total_seconds()
        write(OUT / "START.json", dict(start_utc=START, start_awake=awake()-elapsed,
                                     clock="CLOCK_UPTIME_RAW", hard_awake_seconds=HARD))


def hard_end():
    return read(OUT / "START.json")["start_awake"] + HARD


def checkpoint(label, **fields):
    remaining = hard_end() - awake()
    row = dict(utc=utc(), awake_seconds=round(HARD-remaining, 3),
               remaining_awake_seconds=round(remaining, 3), **fields)
    write(OUT / f"{label}.json", row)
    print(label, row["awake_seconds"], row.get("status"), flush=True)
    return row


def begin(stage, seconds):
    free = free_disk()
    label = f"STAGE{stage}_START"
    old = read(OUT / f"{label}.json")
    if old is None:
        start = hard_end()-HARD if stage == 0 else awake()
        old = checkpoint(label, status="RUNNING", deadline_awake=min(start+seconds, hard_end()),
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
    actual = min(cap, end-awake())
    if actual < 2:
        raise TimeoutError(label)
    for attempt in range(1, 100):
        log = TMP / f"{label}-{attempt}.log"
        if not log.exists():
            break
    else:
        raise RuntimeError(f"Too many attempts for {label}")
    wrapper = lambda invoked: (entry, *(args(invoked) if callable(args) else args))
    worker = Child("lp1722_exec.py", wrapper, log, actual)
    try:
        while worker.poll("threads" if worker.peak_threads > 1 else None) is None:
            sleep(.25)
    finally:
        if worker.result is None:
            worker.poll("interrupted")
        timing = worker.result | dict(label=label, entry=entry, log=pin(log))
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
    return caps


def historical_cases():
    import rn1718_develop as archive

    pairs, answers, _ = archive.inputs()
    fresh_intake = read(V3 / "SEALED_INPUTS.json")
    fresh = read(V3 / "SEALED_DECISIONS.json")["cases"]
    earlier = read(V3 / "STAGE1.json")["cases"]
    rows = {}
    for tag, case in earlier.items():
        rows[f"old-{tag}"] = (pairs[tag], answers[tag], case["selection"])
    for tag, entry in fresh_intake["inputs"].items():
        if not tag.endswith("-shuffle"):
            rows[f"fresh-{tag}"] = (pair_of(entry), file_of(fresh_intake["commitments"][tag]),
                                    fresh[tag]["selection"])
    return rows


def stage0():
    import hf1715_run as v2
    from nj1606_common import decode, replay
    from ss1686_moves import prefix_hits

    end = begin(0, 900)
    v2.verify_baseline()
    for commit, label in (("67f6a582d", "PREREGISTRATION"), ("8de33d291", "SEALED_INPUTS"),
                          ("dd5067626", "SEALED_DECISIONS"), ("d86757327", "STAGE2"),
                          ("d86757327", "STAGE1")):
        v2.match_commit(commit, V3 / f"{label}.json")
    for spec in read(V3 / "FREEZE_V3.json")["code"]:
        verify(spec)
    rows = historical_cases()
    fresh = read(V3 / "STAGE2.json")["plants"]["57-fi1-960"]
    old = read(V3 / "STAGE1.json")["grades"]["57-en0-960"]
    cases = {}
    for label, expected in zip(MISS, [(fresh["proposal_hits"], fresh["reset_names_right"]),
                                      (old["supplied_hits"], old["reset_names"])], strict=True):
        pair, answer, selection = rows[label]
        packet = read(pair[0])
        truth = read(answer)
        proposal = read(file_of(selection["proposal"]))
        first = read(file_of(selection["first"]))
        assert all(proposal[key] == first["guess"][key] for key in ("q", "T"))
        hits = prefix_hits(packet, proposal)
        names = sum(x == y for x, y in zip(proposal["q"], truth["q"], strict=True))
        assert (hits, names) == expected and hits == selection["prefix_hits"]
        cases[label] = dict(supplied_hits=hits, reset_names_right=names,
                            proposal=selection["proposal"], packet=pin(pair[0]))
    timing = launch("lp1722_worker.py", ("limits", output("limits")), "limits", 15, end)
    assert timing["returncode"] == 0, timing
    memory = read(output("limits"))
    if memory["allocation_guard_mib"] == 5120:
        denied = launch("lp1722_worker.py", ("over-limit",), "over-limit", 15, end)
        assert denied["returncode"] == 86, denied
        memory["oversized_request_rejected_preallocation"] = True
    else:
        assert memory["address_space"] == [5*GIB, 5*GIB]
    assert decode(packet, truth) == truth["plaintext"]
    known = replay(packet, truth, "L1249")
    assert awake() < end
    checkpoint("STAGE0", status="PASS", cases=cases, known_key_case=label,
               known_key=known, resource_probe=memory)


if __name__ == "__main__":
    import sys

    initialize()
    if sys.argv[1] == "precheck":
        try:
            stage0()
        except Exception as exc:
            checkpoint("STAGE0", status="FAILED", reason=repr(exc))
            raise
    else:
        from lp1722_stages import main

        main(*sys.argv[1:])
