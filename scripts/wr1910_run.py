"""Checkpoints and inputs for the step 1910 W4 practice puzzle."""
from datetime import datetime, timezone
from pathlib import Path
from resource import RUSAGE_CHILDREN, getrusage
from shutil import copy2
import sys
from time import process_time, sleep
from unittest.mock import patch

from ft1578_runtime import Child, ROOT, awake, environment, free_disk, pin, read, task_info, utc, verify, write

WORK = ROOT / "generated/widenrow_1910"
OUT = ROOT / "results/widenrow_1910_20261127"
LANE2 = ROOT.with_name("NoitaEyePuzzle-lane2")
OLD = ROOT / "results/jointmenu_1896_20261127"
START_UTC = "2026-11-27T08:57:26+00:00"
AWAKE_LIMIT = 12600
ARM_CPU = 1500
PROPOSER_CPU = 1100
STEP_CPU = 7000
RESERVE = 180
PROCESS_START = process_time()
DECKS = ("EN1-600", "FA-480", "FB-480", "shuffle-480")
TAGS = {"EN1-600": "EN1", "FA-480": "FA", "FB-480": "FB", "FA-360": "FA",
        "shuffle-480": "FA", "shuffle-600": "EN1"}


def receipt(label):
    return OUT / f"wr1910_{label}.json"


def local(tag, kind):
    return WORK / "inputs" / f"wr1910_{tag}.{kind}.json"


def archived(label):
    return read(OLD / f"jm1896_{label}.json")


def remaining():
    return read(receipt("START"))["start_awake"] + AWAKE_LIMIT - awake()


def cpu():
    children = getrusage(RUSAGE_CHILDREN)
    return process_time() - PROCESS_START + children.ru_utime + children.ru_stime


def checkpoint(label, **fields):
    row = dict(utc=utc(), awake_seconds=round(AWAKE_LIMIT - remaining(), 3),
               awake_remaining=round(remaining(), 3), invocation_cpu_seconds=round(cpu(), 6),
               **fields)
    write(receipt(label), row)
    print(label, row.get("status"), row["awake_seconds"], flush=True)
    return row


def begin(label, **fields):
    if remaining() <= RESERVE:
        raise TimeoutError(f"Awake closeout reserve reached before {label}")
    return checkpoint(label + "_START", status="RUNNING", free_bytes=free_disk(), **fields)


def copy_input(spec, path):
    source = LANE2 / spec["path"]
    verify(spec, source)
    copy2(source, path)
    return verify(spec, path)


def intake():
    inputs = {}
    old, freeze = archived("INTAKE"), archived("FREEZE")
    answers = {tag: {kind: copy_input(old["decks"][tag][kind], local(tag, kind))
                     for kind in ("truth", "windows")} for tag in ("EN1", "FA", "FB")}
    for tag in DECKS:
        menu = archived(("FA" if tag == "FA-480" else tag) + "_MENUS")
        rung = freeze["data"][tag]
        inputs[tag] = {kind: copy_input(rung[kind], local(tag, kind)) for kind in ("packet", "mask")}
        inputs[tag]["menu"] = copy_input(menu["domains"]["arms"]["A"]["input"], local(tag, "A"))
        inputs[tag]["supply"] = {k: rung[k] for k in ("supplied", "contiguous", "effective")}
        inputs[tag]["archive_weak_rows"] = menu["domains"]["weakness"]["flagged"]
        for start in menu["proposals"]:
            verify(start, LANE2 / start["path"])
        inputs[tag]["verified_start_count"] = len(menu["proposals"])
    assets = {name: copy_input(spec, WORK / "assets" / name)
              for name, spec in (old["native_assets"] | {"ex1890_detect.dylib": old["detector"]}).items()}
    witness = copy_input(archived("FA-480_A")["witness"], local("FA-480", "archived-key"))
    return dict(decks=inputs, evaluators=answers, assets=assets, archived_fa_witness=witness)


def run_child(tag, arm, entry, args, limit):
    out = WORK / "solve" / f"wr1910_{tag}.{arm}.json"
    log = WORK / "logs" / f"wr1910_{tag}.{arm}.log"
    deadline = awake() + remaining() - RESERVE
    job = Child(entry, (*args, out, deadline, limit - 1), log, deadline - awake())
    try:
        while True:
            _, used, _ = task_info(job.proc.pid)
            timing = job.poll("cpu" if used is not None and used >= limit - .4 else None)
            if timing:
                break
            sleep(.25)
    finally:
        if job.result is None:
            job.poll("interrupted")
    raw = read(out)
    if timing["watchdog"] or raw is None:
        if timing["watchdog"] is None:
            raise RuntimeError(f"{tag} {arm} failed. See {log.relative_to(ROOT)}.")
        raw = (read(out.with_suffix(".progress.json")) or {}) | {
            "status": "CAPPED", "reason": timing["watchdog"] + " watchdog"}
    return raw, timing


def grade(packet, truth, key):
    from fl1887_intake import certify
    from lw1780_layout import physical

    if truth is None:
        return dict(replay=physical(packet, key, frozen_law=False))
    with patch("fl1887_intake.remaining", remaining):
        return certify(packet, truth, key)


def stage0():
    from ex1890_exposure import digest
    from lw1780_layout import physical

    begin("STAGE0")
    manifest = intake()
    write(receipt("INPUTS"), manifest)
    replay = {}
    for tag in DECKS:
        packet = read(local(tag, "packet"))
        if tag == "shuffle-480":
            original = read(local("FA-480", "packet"))
            assert all(packet[k] == original[k] for k in original if k != "ciphertext")
            assert digest(packet["ciphertext"]) == archived("FREEZE")["data"][tag]["ciphertext_sha256"]
            replay[tag] = {"status": "UNPLANTED_CONTROL", "matches_archive": True}
            continue
        check = physical(packet, read(local(TAGS[tag], "truth")), frozen_law=False)
        assert check == dict(messages=9, letters=1027, forward=True, reverse=True, decoded=True)
        replay[tag] = check
    baseline = {}
    for tag in ("FA-480", "EN1-600"):
        raw, timing = run_child(tag, "A", "jm1896_solver.py", (local(tag, "packet"), local(tag, "A")), ARM_CPU)
        key = raw.pop("key", None)
        if tag == "FA-480":
            assert key == read(local(tag, "archived-key"))
            certificate = grade(read(local(tag, "packet")), read(local("FA", "truth")), key)
            assert certificate["read"] and certificate["correct"] == 1025
            raw["grade"] = certificate
            raw["archived_key_exact_match"] = True
        else:
            assert raw["status"] == "PROVED_KEYLESS" and key is None
            search = archived("EN1-600_A")["search"]
            assert raw["reason"] == search["reason"] and raw["propagation"] == search["propagation"]
            raw["archived_proof_path_match"] = True
        baseline[tag] = dict(timing=timing, result=raw)
    checkpoint("STAGE0", status="PASS", round_trips=replay, original_arm=baseline)


def main():
    environment(WORK / "tmp")
    OUT.mkdir(parents=True, exist_ok=True)
    if not receipt("START").exists():
        elapsed = (datetime.now(timezone.utc) - datetime.fromisoformat(START_UTC)).total_seconds()
        write(receipt("START"), dict(utc=START_UTC, start_awake=awake() - elapsed,
                                     clock="CLOCK_UPTIME_RAW", awake_limit=AWAKE_LIMIT,
                                     cpu_limit=STEP_CPU, workers_max=2))
    {"intake": stage0}[sys.argv[1]]()


if __name__ == "__main__":
    main()
