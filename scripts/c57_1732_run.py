"""One-worker clock and frozen v3 preflight for the 57-card menu study."""
import sys
from time import sleep

from ft1578_runtime import ROOT, Child, awake, environment, free_disk, interruptible, pin, read, utc, verify, write
import l57_1729_run as run

WORK = ROOT / "generated/cover57_1732"
OUT = ROOT / "results/cover57_1732_20261124"
TMP = WORK / "tmp"
HIST = run.WORK
HIST_OUT = run.OUT
OPEN_EN = "opened-57-en0-840"
FI1 = "sealed-57-fi1-840"


def initialize():
    run.WORK, run.OUT, run.TMP, run.RUNS = WORK, OUT, TMP, WORK / "runs"
    run.initialize()
    environment(TMP)
    interruptible()


def launch_local(entry, args, label, cap, end):
    environment(TMP)
    if end - awake() < cap + 1:
        raise TimeoutError(f"Full {cap:g}-second worker allocation unavailable for {label}")
    log = TMP / f"{label}.log"
    child = Child("c57_1732_exec.py", lambda invoked: (
        "exec", entry, *(args(invoked) if callable(args) else args)), log, cap)
    print(label, "worker", child.proc.pid, flush=True)
    try:
        while child.poll("threads" if child.peak_threads > 1 else None) is None:
            sleep(.25)
    finally:
        if child.result is None:
            child.poll("interrupted")
        timing = child.result | dict(label=label, entry=entry, log=pin(log))
        write(log.with_suffix(".timing.json"), timing)
    print(label, timing["returncode"], timing["watchdog"], timing["cpu_seconds"], flush=True)
    return timing


def opened_audit():
    end = run.begin(1, 3600)
    for label in ("opened-en", "opened-fi"):
        destination = OUT / f"AUDIT_{label.upper().replace('-', '_')}.json"
        if read(destination) and read(destination).get("native_arithmetic"):
            continue
        timing = launch_local("audit", (label, destination), label+"-exact", min(600, end-awake()-2), end)
        assert timing["returncode"] == 0 and not timing["watchdog"], (timing, (ROOT/timing["log"]["path"]).read_text())


def inputs(rung, scope, tag):
    return run.pair_of(read(HIST / f"{scope}-{rung}-intake.json")["inputs"][tag])


def frozen_context():
    import hf1715_run as v2

    for name in ("PREREGISTRATION.json", "FREEZE_V3.json"):
        v2.match_commit(run.FREEZE_REV, run.V3 / name)
    spec = read(run.V3 / "FREEZE_V3.json")
    plan = read(run.V3 / "PREREGISTRATION.json")
    assert plan["pipeline"] == "v3" and plan["code"] == spec["code"]
    baseline = v2.verify_baseline()
    assert plan["caps"] == spec["caps"] == baseline["caps"]
    for row in spec["code"]:
        v2.match_commit(run.FREEZE_REV, run.file_of(row))
    v2.match_commit("29ac2f62b", run.file_of(spec["v2"]))
    for row in read(run.file_of(spec["v2"]))["code"]:
        verify(row)
    return spec


def precheck():
    end = run.begin(0, 1200, anchored=True)
    from dt1568_prepare import make_context
    from nj1606_common import replay
    from sc1409_replay_io import text_hash

    spec = frozen_context()
    historical = read(HIST_OUT / "STAGE0.json")
    for field in ("memory_library", "memory_source"):
        verify(historical[field])
    # The inherited launcher loads the pinned Darwin interposer from the 1729
    # location before exec. It dispatches limits using this task's output path.
    guard = run.launch("l57_1729_worker.py", ("limits", run.output("limits")), "limits", 15, end)
    assert guard["returncode"] == 0 and not guard["watchdog"]
    limits = read(run.output("limits"))
    if limits["allocation_guard_mib"] == 5120:
        test = run.launch("l57_1729_worker.py", ("over-limit",), "over-limit", 15, end)
        assert test["returncode"] == 86 and not test["watchdog"], test
        limits["oversized_request_rejected_preallocation"] = True
    else:
        assert limits["address_space"] == [5 * (1 << 30)] * 2

    earlier = read(run.PRIOR / "STAGE4.json")["inputs"]
    packet = read(run.pair_of(earlier["inputs"][OPEN_EN])[0])
    known = read(run.file_of(earlier["commitments"][OPEN_EN]))
    known_replay = replay(packet, known, "L1249")
    null = read(run.pair_of(earlier["inputs"][OPEN_EN + "-shuffle"])[0])
    assert packet["ciphertext"] != null["ciphertext"]
    packet = read(inputs(840, "sealed", FI1)[0])
    decision = read(HIST_OUT / "DECISION_FI1.json")["case"]
    key = read(run.file_of(decision["primary"]["raw"]))["certificate"]["witness"]
    witness = replay(packet, key, "L1249")
    model = make_context(packet["sites"])
    assert model["decrypt"](packet["ciphertext"], key, 57) == key["plaintext"]
    assert model["encrypt"](key["plaintext"], key, 57) == packet["ciphertext"]
    expected = read(HIST_OUT / "GRADE.json")["plants"]["fi1"]
    digest = text_hash(key["plaintext"])
    assert expected["correct"] == 1027 and expected["text_sha256"] == digest and not expected["residuals"]
    assert awake() < end
    return run.checkpoint("STAGE0", status="PASS", free_bytes=free_disk(), freeze=run.FREEZE_REV,
                          code=spec["code"], caps=spec["caps"], limits=limits,
                          memory_library=historical["memory_library"], known_replay=known_replay,
                          fi1=witness | {"key": decision["primary"]["raw"], "text_sha256": digest})


if __name__ == "__main__":
    initialize()
    if sys.argv[1:] == ["precheck"]:
        try:
            precheck()
        except Exception as exc:
            run.checkpoint("STAGE0", status="FAILED", reason=repr(exc))
            raise
    elif sys.argv[1:] == ["opened-audit"]:
        opened_audit()
    else:
        raise ValueError(sys.argv[1:])
