"""Preflight, freeze and supervise the bounded Finnish practice puzzle ladder."""

import argparse
from datetime import datetime
from functools import partial
import os
from pathlib import Path
import shutil
import subprocess
from time import sleep
import traceback

from ft1578_runtime import Child, ROOT, awake, interruptible, pin, read, utc, verify, write
from nj1606_common import check_packet, grade, launch_resources, replay, resources, setup
from nj1606_job import kill_owned

OUT = ROOT / "results/split43_1665_20261123"
WORK = ROOT / "generated/split43_1665"
ARCHIVE = ROOT.parent / "NoitaEyePuzzle-lane3/generated/h43_1607"
PRIOR = ROOT / "results/hidden43fi_1607_20261122"
TAGS = ("37-fi-960", "43-fi-960", "43-fi-960-shuffle", "43-fi-899", "43-fi-899-shuffle")
CAP = 4 * 3600
CLOSEOUT = 240
FREEZE = OUT / "FREEZE.json"
BRIDGE = WORK / "deadline.dylib"


def checkpoint(label, **row):
    elapsed = awake() - read(OUT / "START.json")["start_awake"]
    write(OUT / f"{label}.json", dict(utc=utc(), awake_seconds=round(elapsed, 3),
                                     remaining_awake_seconds=round(CAP-elapsed, 3), **row))
    print(label, row.get("status"), round(elapsed, 3), flush=True)


def start(start_utc):
    WORK.mkdir(parents=True, exist_ok=True)
    OUT.mkdir(parents=True, exist_ok=True)
    (WORK / ".gitignore").write_text("*\n")
    setup(WORK / "tmp")
    if read(OUT / "START.json") is None:
        elapsed = (datetime.fromisoformat(utc()) - datetime.fromisoformat(start_utc)).total_seconds()
        write(OUT / "START.json", dict(start_utc=start_utc, start_awake=awake()-elapsed,
              hard_awake_seconds=CAP, recorded_utc=utc(), **resources()))


def begin(stage):
    deadline = read(OUT / "START.json")["start_awake"] + CAP - CLOSEOUT
    if awake() >= deadline:
        raise TimeoutError("No research time remains before the closeout reserve")
    checkpoint(stage + "_START", status="RUNNING", research_deadline_awake=deadline)
    return deadline


def child_run(script, args, label, cap, on_progress=lambda: None):
    sample = launch_resources()
    log = WORK / (label + ".log")
    child = Child(script, args, log, cap)
    child.proc.kill = partial(kill_owned, child.proc.pid)
    heartbeat = awake() + 60
    try:
        while (timing := child.poll("threads" if child.peak_threads > 1 else None)) is None:
            on_progress()
            if awake() >= heartbeat:
                print(label, round(child.elapsed, 1), "awake seconds", flush=True)
                heartbeat += 60
            sleep(.25)
        return timing | dict(launch_resources=sample, log=pin(log))
    finally:
        if child.result is None:
            child.poll("interrupted")


def archive_inputs():
    manifest = read(PRIOR / "PACKETS.json")
    copied = {}
    for tag in TAGS:
        info = manifest["inputs"][tag]
        files = {role: info[role] for role in ("packet", "root", "answer") if role in info}
        if "export" in info:
            files["prefix"] = info["export"]["prefix"]
        for role, spec in files.items():
            name = Path(spec["path"]).name
            source, destination = ARCHIVE / name, WORK / name
            verify(spec, source)
            if not destination.exists():
                shutil.copyfile(source, destination)
            copied.setdefault(tag, {})[role] = verify(spec, destination)
        data = read(ROOT / copied[tag]["packet"]["path"])
        check_packet(data, int(tag[:2]))
        assert sum(x is not None for body in data["crib"] for x in body) == int(tag.split("-")[2])
        if tag.endswith("-shuffle"):
            original = read(ROOT / copied[tag.removesuffix("-shuffle")]["packet"]["path"])
            assert data["crib"] == original["crib"]
            assert all(x is None or cipher[i] == old[i] for cipher, old, crib in
                       zip(data["ciphertext"], original["ciphertext"], data["crib"], strict=True)
                       for i, x in enumerate(crib))
    return copied


def preflight():
    deadline = begin("STAGE0")
    sample = launch_resources()
    paths = archive_inputs()
    row = paths["43-fi-960"]
    output = WORK / "preflight.json"
    args = ["keyed", output, *(ROOT / row[k]["path"] for k in ("packet", "root", "answer"))]
    timing = child_run("sp1665_checks.py", args, "preflight", min(180, deadline-awake()))
    raw = read(output)
    assert timing["returncode"] == 0 and timing["watchdog"] is None and raw["status"] == "PASS", timing
    checkpoint("STAGE0", **raw, timing=timing, preflight_resources=sample, copied=paths,
               source_manifest=pin(PRIOR / "PACKETS.json"))


def exactness():
    from sp1665_search import POLICY

    deadline = begin("STAGE1")
    policy_path, output = WORK / "policy.json", WORK / "tiny.json"
    write(policy_path, POLICY)
    timing = child_run("sp1665_checks.py", ["tiny", output, policy_path], "tiny", min(240, deadline-awake()))
    raw = read(output)
    assert timing["returncode"] == 0 and timing["watchdog"] is None and raw["status"] == "PASS", timing
    checkpoint("STAGE1", **raw, timing=timing)


def freeze():
    from sp1665_search import POLICY

    begin("FREEZE")
    assert all(read(OUT / f"STAGE{i}.json")["status"] == "PASS" for i in (0, 1))
    launch_resources()
    bridge_source = ROOT / "scripts/cw1656_deadline.cpp"
    subprocess.run(["clang++", "-std=c++17", "-O2", "-dynamiclib", bridge_source, "-o", BRIDGE],
                   cwd=ROOT, check=True, timeout=60)
    import platform

    import numpy
    import pysat
    import pysolvers

    sources = ("sp1665_checks.py", "sp1665_run.py", "sp1665_search.py", "sp1665_worker.py",
               "cw1656_deadline.cpp", "cw1656_worker.py", "ft1578_runtime.py", "ft1578_worker.py",
               "fm1577_common.py", "fm1577_encoding.py", "fm1577_worker.py", "kn25_1493_eager.py",
               "ck1571_worker.py", "cg1426_pool.py", "sc1409_sat.py", "sc1409_replay_sat.py",
               "dc1483_lean.py", "w4r1482_paths.py", "nj1606_common.py")
    checkpoint("FREEZE", status="FROZEN", law="L1249", framing="floor readers, shared reset, fixed +1 advance",
               inputs={tag: {k: v for k, v in paths.items() if k in ("packet", "root")}
                       for tag, paths in read(OUT / "STAGE0.json")["copied"].items()},
               historical_decoder=pin(PRIOR / "FROZEN_1606.json"),
               scripts=[pin(ROOT / "scripts" / name) for name in sources],
               native_timer=pin(BRIDGE), native_sat=pin(Path(pysolvers.__file__)),
               environment=dict(python=platform.python_version(), machine=platform.machine(),
                                numpy=numpy.__version__, pysat=pysat.__version__, solver="CaDiCaL 3.0.0"),
               split=POLICY, seed=1409, workers=1, total_awake_cap_s=CAP, rss_cap_bytes=5 * 2**30,
               initial="Rank known letters by descending prefix use, then ascending letter ID. Use up to two "
                       "stock move types in that order with two or more viable arms. Rank binary site flags "
                       "by summed log(1 + implied assignments) over both arms, then letter rank and site. "
                       "Order pieces by summed log(1 + implied assignments) for their chosen arms, "
                       "descending, then lexicographic arm indices. Type arms are identity, triangle, "
                       "swaps. Site arms are stationary, moved.",
               schedule="Use one incremental stock E+P solver. Unit propagation rejects empty pieces. "
                        "Visit remaining pieces in FIFO order; after three root visits, split unresolved "
                        "pieces on one remaining best-ranked site flag. Append children in score order. "
                        "Confirmed UNSAT cores also close queued pieces containing the core. "
                        "Repeat the final terminal conflict allowance until outcome or cap.",
               selection="Block each projected prefix key whose deterministic full decode fails. "
                         "Seal the first legal all-nine replay. Count any replay on a shuffle as an alarm. "
                         "The grader opens the archived plant answer separately after hashing the seal.",
               success="At least 1026 of 1027 match with forward, inverse and reset replay of all nine bodies. "
                       "A residual is certified only by a legal key reproducing the same nine messages. "
                       "Feasibility on opened synthetic data only, zero recovery-gate credit.",
               projection="Pass on a legal all-nine replay, full closure, or projected root closure by 5400 s. "
                          "Use the slower root-closure rate across the post-partition and second-half "
                          "intervals. Initial propagation and partially closed roots do not earn rate credit.",
               caps=dict(anchor=1500, pilot=900, main_including_pilot=5400, shuffle=1800,
                         optional_plant=5400, optional_shuffle=1800),
               dispatch="Anchor must pass before the 43-card pilot. After a passing pilot, the main uses "
                        "its same live solver and cumulative clock, then dispatches the 960 shuffle. "
                        "Run the optional 899 pair only after a qualifying 960 read and silent 960 shuffle. "
                        "Reserve the shuffle cap and closeout time before the optional plant.")
    shutil.copyfile(FREEZE, WORK / FREEZE.name)


def confirm_freeze():
    spec = read(FREEZE)
    expected = FREEZE.relative_to(ROOT)
    commit = subprocess.check_output(["git", "log", "-1", "--format=%H", "--", expected],
                                     cwd=ROOT, text=True).strip()
    frozen_bytes = subprocess.check_output(["git", "show", f"{commit}:{expected}"], cwd=ROOT)
    assert frozen_bytes == FREEZE.read_bytes() == (WORK / FREEZE.name).read_bytes()
    for item in [*spec["scripts"], spec["native_timer"], spec["native_sat"]]:
        verify(item)
    return spec, commit


def search_run(tag, cap, spec, pilot=False):
    paths = spec["inputs"][tag]
    for item in paths.values():
        verify(item)
    packet, root = (ROOT / paths[role]["path"] for role in ("packet", "root"))
    output, pilot_output = (WORK / f"{tag}.{suffix}.json" for suffix in ("search", "pilot"))
    assert not output.exists() and not pilot_output.exists()
    pilot_reported = False

    def on_progress():
        nonlocal pilot_reported
        if pilot and not pilot_reported and pilot_output.exists():
            pilot_reported = True
            pilot_row = read(pilot_output)
            checkpoint("STAGE2B", **pilot_row, pilot_seal=pin(pilot_output))
            if pilot_row["proceed"]:
                begin("STAGE3")

    def args(started):
        return [packet, root, FREEZE, BRIDGE, output, pilot_output, started, cap, os.getpid(),
                tag.split("-")[2], *(["--pilot"] if pilot else [])]

    timing = child_run("sp1665_worker.py", args, tag, cap, on_progress)
    on_progress()
    raw = read(output) or {}
    seal = pin(output) if raw else None
    cause, result = timing["watchdog"], raw.get("status")
    if cause == "time" and result in (None, "RUNNING"):
        result = "TIME_CAP"
    elif cause == "memory":
        result = "MEMORY_CAP"
    elif cause or timing["returncode"]:
        result = "ERROR"
    grade_row = None
    if raw.get("certificate") is not None and result == "REPLAY":
        witness = raw["certificate"]["witness"]
        data = read(packet)
        if tag.endswith("-shuffle"):
            grade_row = replay(data, witness, "L1249")
            result = "SHUFFLE_REPLAY"
        else:
            answer = read(ROOT / verify(read(OUT / "STAGE0.json")["copied"][tag]["answer"])["path"])
            grade_row = grade(data, answer, witness, "L1249")
            result = "READ" if grade_row["correct"] >= 1026 else "REPLAY_BELOW_THRESHOLD"
        grade_row = {k: v for k, v in grade_row.items() if k not in ("reset_edits", "move_edits")}
    compact = {k: v for k, v in raw.items() if k not in ("certificate", "pieces", "open_frontier", "plans", "status")}
    return checkpoint_row("RUN_" + tag, status=result or "ERROR", input=tag, solver_status=raw.get("status"),
                          seal=seal, grade=grade_row, timing=timing,
                          witness_awake_s=(raw.get("certificate") or {}).get("seconds"), **compact)


def checkpoint_row(label, **row):
    checkpoint(label, **row)
    return row


def ladder():
    spec, commit = confirm_freeze()
    caps = spec["caps"]
    deadline = begin("STAGE2A")
    checkpoint("FREEZE_COMMIT", status="VERIFIED", commit=commit, freeze=pin(FREEZE))
    anchor = search_run(TAGS[0], min(caps["anchor"], deadline-awake()), spec)
    checkpoint("STAGE2A", status="PASS" if anchor["status"] == "READ" else "STOP",
               run=pin(OUT / ("RUN_" + TAGS[0] + ".json")))
    if anchor["status"] != "READ":
        checkpoint("STAGE2B", status="SKIPPED", reason="37-card anchor did not qualify", projected_total_s=None)
        checkpoint("STAGE3", status="SKIPPED", reason="37-card anchor did not qualify")
        return

    deadline = begin("STAGE2B")
    plant = search_run(TAGS[1], min(caps["main_including_pilot"], deadline-awake()), spec, pilot=True)
    pilot = read(OUT / "STAGE2B.json")
    if not pilot or not pilot.get("proceed"):
        if not pilot:
            checkpoint("STAGE2B", status="STOP", reason="Pilot ended before a valid projection",
                       projected_total_s=None)
        checkpoint("STAGE3", status="SKIPPED", reason="43-card pilot did not project within cap")
        return

    remaining = deadline - awake()
    if remaining <= 2:
        checkpoint("STAGE3", status="TIME_CAP", reason="No time to dispatch the 960 shuffle")
        return
    begin("STAGE3_NULL960")
    shuffle = search_run(TAGS[2], min(caps["shuffle"], remaining), spec)
    silent = shuffle["status"] in ("PREFIX_EXHAUSTED", "TIME_CAP")
    passed = plant["status"] == "READ" and silent
    checkpoint("STAGE3", status="PASS" if passed else "STOP", plant=plant["status"], shuffle=shuffle["status"])
    if not passed:
        checkpoint("STAGE3_OPTIONAL", status="SKIPPED", reason="960 pair did not qualify")
        return

    if deadline-awake() <= caps["optional_shuffle"] + 5:
        checkpoint("STAGE3_OPTIONAL", status="SKIPPED", reason="Insufficient time with shuffle cap reserved")
        return
    begin("STAGE3_OPTIONAL")
    optional = search_run(TAGS[3], min(caps["optional_plant"], deadline-awake()-caps["optional_shuffle"]), spec)
    begin("STAGE3_NULL899")
    optional_null = search_run(TAGS[4], min(caps["optional_shuffle"], deadline-awake()), spec)
    checkpoint("STAGE3_OPTIONAL", status="DONE", plant=optional["status"], shuffle=optional_null["status"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("preflight", "exactness", "freeze", "ladder"))
    parser.add_argument("--start-utc", default="2026-11-23T05:25:51+00:00")
    args = parser.parse_args()
    start(args.start_utc)
    interruptible()
    try:
        {"preflight": preflight, "exactness": exactness, "freeze": freeze, "ladder": ladder}[args.stage]()
    except Exception as error:
        checkpoint({"preflight": "STAGE0", "exactness": "STAGE1", "freeze": "FREEZE_FAILURE",
                    "ladder": "LADDER_ERROR"}[args.stage],
                   status="FAIL", error=repr(error))
        traceback.print_exc()
        raise SystemExit(1)
