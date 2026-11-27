"""Verify the archived synthetic L1249 panel and the earlier W4 solver."""

from datetime import datetime, timezone
from hashlib import sha256
import json
import os
from resource import RUSAGE_CHILDREN, getrusage
from stat import S_IRUSR
from time import process_time, sleep

from ft1578_runtime import Child, ROOT, awake, environment, free_disk, interruptible, pin, read, utc, verify, write
from jm1896_toys import checks as w4_toys
from lw1780_layout import physical
from ml1870_data import cuts
from rc1879_moves import key_grade
from rf1892_run import PRIOR, VAULT, archive, locked, packet, proposals
from se1731_panel import checked, confirm_pushed

OUT = ROOT / "results/jointl_1906_20261127"
WORK = OUT / "generated"
W4 = ROOT / "results/jointmenu_1896_20261127"
W4_CLONE = ROOT.with_name("NoitaEyePuzzle-lane2")
CASES = ("S1", "S2", "S3", "S4", "shuffle")
START_UTC = "2026-11-27T07:55:24+00:00"
AWAKE_LIMIT, CPU_LIMIT, ARM_CPU = 12600, 6000, 1200
CLOSEOUT_SECONDS = 180


def setup():
    free_disk()
    OUT.mkdir(parents=True, exist_ok=True)
    environment(WORK / "tmp")
    for directory in ("logs", "solve"):
        (WORK / directory).mkdir(exist_ok=True)
    interruptible()
    if read(OUT / "start.json") is None:
        elapsed = (datetime.now(timezone.utc) - datetime.fromisoformat(START_UTC)).total_seconds()
        write(OUT / "start.json", dict(start_utc=START_UTC, start_awake=awake() - elapsed,
                                       clock="CLOCK_UPTIME_RAW", hard_awake_seconds=AWAKE_LIMIT,
                                       total_search_and_control_cpu_seconds=CPU_LIMIT))


def cpu():
    children = getrusage(RUSAGE_CHILDREN)
    return process_time() + children.ru_utime + children.ru_stime


def deadline():
    return read(OUT / "start.json")["start_awake"] + AWAKE_LIMIT - CLOSEOUT_SECONDS


def checkpoint(name, **fields):
    start = read(OUT / "start.json")["start_awake"]
    result = dict(utc=utc(), awake_seconds=round(awake() - start, 3),
                  remaining_awake_seconds=round(start + AWAKE_LIMIT - awake(), 3), **fields)
    write(OUT / (name + ".json"), result)
    print(name, result.get("status"), result["awake_seconds"], flush=True)
    return result


def begin(name):
    if awake() >= deadline():
        raise TimeoutError("Awake closeout reserve reached")
    checkpoint(name + "_start", status="RUNNING", free_bytes=free_disk())


def answers():
    """Load the specifically authorized 1885 synthetic answers after seal lift."""
    seal, lift = (read(archive(label)) for label in ("seal", "lift"))
    assert lift["vault"] == seal["vault"] and lift["vault_relocked"]
    assert lift["status"] == "DIGEST_VERIFIED"
    locked()
    VAULT.chmod(S_IRUSR)
    try:
        descriptor = VAULT.open("rb")
    finally:
        VAULT.chmod(0)
    with descriptor:
        raw = descriptor.read()
    assert len(raw) == seal["vault"]["bytes"]
    assert sha256(raw).hexdigest() == seal["vault"]["sha256"]
    locked()
    return json.loads(raw)


def invoke(entry, packet_path, menu_path, label, allowance):
    """Run one owned solver while measuring its native CPU time and footprint."""
    if awake() >= deadline():
        raise TimeoutError("Awake closeout reserve reached before launch")
    output = WORK / "solve" / f"{label}.json"
    log = WORK / "logs" / f"{label}.log"
    child = Child(entry, (packet_path, menu_path, output, deadline(), allowance - 1),
                  log, deadline() - awake())
    try:
        while child.result is None:
            stop = "cpu" if child.cpu is not None and child.cpu >= allowance - .5 else None
            if child.poll(stop) is None:
                sleep(.15)
    finally:
        if child.result is None:
            child.poll("interrupted")
    timing = child.result
    assert timing["cpu_seconds"] <= allowance and timing["peak_sampled_threads"] <= 1, timing
    if timing["watchdog"]:
        raw = read(output.with_suffix(".progress.json")) or {}
        return raw | {"status": "CAPPED", "reason": timing["watchdog"] + " watchdog"}, timing, output
    assert timing["returncode"] == 0, log
    result = read(output)
    assert result["status"] in {"CAPPED", "PROVED_KEYLESS", "LEGAL_KEY"}, output
    return result, timing, output


def w4_control():
    """Reproduce FA with 1896's frozen W4 command and saved inputs."""
    start = read(W4 / "jm1896_FA-480_A_START.json")
    old = read(W4 / "jm1896_FA-480_A.json")
    trial = read(W4 / "jm1896_FREEZE.json")
    for spec in trial["code"]:
        if spec["path"] in ("scripts/jm1896_solver.py", "scripts/jm1896_toys.py"):
            verify(spec)
    answer = read(W4 / "jm1896_INTAKE.json")["decks"]["FA"]["truth"]
    specs = dict(packet=start["packet"], menu=start["menu"], answer=answer, old=old["witness"])
    paths = {name: W4_CLONE / spec["path"] for name, spec in specs.items()}
    for name, spec in specs.items():
        verify(spec, paths[name])
    case, truth = (read(paths[name]) for name in ("packet", "answer"))
    assert physical(case, truth, frozen_law=False)["messages"] == 9

    def grade(key):
        replay = physical(case, key, frozen_law=False)
        correct = sum(x == y for a, b in zip(key["plaintext"], truth["plaintext"], strict=True)
                      for x, y in zip(a, b, strict=True))
        return dict(correct=correct, replay=replay)

    archived = grade(read(paths["old"]))
    assert archived == {k: old["grade"][k] for k in archived}
    raw, timing, output = invoke("jm1896_solver.py", paths["packet"], paths["menu"], "FA-480-replay", 300)
    if raw["status"] == "CAPPED":
        assert raw["reason"] == "solver resource limit" or raw["reason"] == "cpu watchdog"
        return dict(mode="archived witness replay", grade=archived, timing=timing)
    assert raw["status"] == "LEGAL_KEY"
    current = grade(raw["key"])
    assert current == archived and current["correct"] == 1025 and old["status"] == "READ"
    return dict(mode="full rerun", grade=current, same_key=raw["key"] == read(paths["old"]),
                input=start["packet"], menu=start["menu"], output=pin(output), timing=timing)


def intake():
    begin("stage0")
    started = cpu()
    try:
        seal = read(archive("seal"))
        lift = read(archive("lift"))
        for label in ("seal", "lift"):
            confirm_pushed(archive(label))
        for tag in CASES:
            assert confirm_pushed(archive(f"decision_{tag}")) == lift["decisions"][tag]
        inputs = {}
        for tag in CASES:
            path = packet(tag)
            case = read(path)
            assert case["n"] == 83 and case["a"] == 27 and len(case["sites"]) == 27
            assert sum(map(len, case["ciphertext"])) == 1027
            assert [sum(x is not None for x in line) for line in case["crib"]] == cuts(600)
            report, starts = proposals(tag)
            entries = []
            pins = {spec["path"]: spec for spec in report["ranked_lists"]}
            for start in sorted(starts, key=lambda item: item["index"]):
                spec = start["proposal"]
                assert pins[spec["path"]] == spec
                checked(spec)
                entries.append({k: start[k] for k in ("index", "hits", "loss", "proposal")})
            inputs[tag] = dict(packet=seal["packets"][tag], decision=pin(archive(f"decision_{tag}")),
                               starts=entries, selected=report["selected"]["index"],
                               reused=report["proposal_reused_from"])
        plant_replays = {}
        vault = answers()
        for tag in CASES[:-1]:
            replay = key_grade(read(packet(tag)), None, vault[tag]["answer"])
            assert replay["status"] == "key found" and replay["replay"]["messages"] == 9
            plant_replays[tag] = replay["replay"]
        assert inputs["shuffle"]["starts"] == inputs["S1"]["starts"]
        parent, null = (read(packet(tag)) for tag in ("S1", "shuffle"))
        assert parent["crib"] == null["crib"] and parent["sites"] == null["sites"]
        assert all(sorted(a) == sorted(b) and a != b for a, b in
                   zip(parent["ciphertext"], null["ciphertext"], strict=True))
        assert all(a[:k] == b[:k] for a, b, k in
                   zip(parent["ciphertext"], null["ciphertext"], cuts(600), strict=True))
        toys = w4_toys()
        w4 = w4_control()
        locked()
    except Exception as error:
        checkpoint("stage0", status="FAILED", reason=repr(error), cpu_seconds=cpu() - started)
        raise
    checkpoint("stage0", status="PASS", inputs=inputs, plant_replays=plant_replays,
               archive_seal=pin(PRIOR / "fp1885_seal.json"), vault_relocked=True, w4_toys=toys, w4=w4,
               ledger=pin(ROOT / "notes/IDEAS.md"), research_map=pin(ROOT / "data/research-map.json"),
               cpu_seconds=round(cpu() - started, 6))


if __name__ == "__main__":
    setup()
    intake()
