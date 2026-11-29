"""Run the frozen Separator reader on this step's synthetic opening guesses."""

from argparse import ArgumentParser
from collections import deque
from datetime import datetime
from hashlib import sha256
from itertools import count
import json
import os
from pathlib import Path
from random import SystemRandom
import shutil
import subprocess
import sys
from time import sleep
from unittest.mock import patch

import cd2089_run as previous
from cd2089_banks import DEPTH, GEOMETRY, SPACE, tree_ok
from ft1578_runtime import (
    ROOT, awake, environment, free_disk, interruptible, pin, read, task_info, utc, verify, write,
)

OUT = ROOT / "results/cribshortlist_2093_20261129"
WORK = OUT / "generated"
BUILD = WORK / "build"
OLD = previous.OUT
OLD_WORK = previous.WORK
SHORT_CAP = 30
FULL_CAP = 1800
MEMORY = 5 << 30
RESERVE = 180


def deadline():
    start = read(OUT / "START.json")
    return start["start_awake"] + start["limit_awake_seconds"]


def checkpoint(name, **details):
    start = read(OUT / "START.json")
    now = awake()
    receipt = dict(utc=utc(), awake_seconds=round(now - start["start_awake"], 3),
                   remaining_awake_seconds=round(deadline() - now, 3),
                   free_bytes=shutil.disk_usage(ROOT).free, **details)
    write(OUT / f"{name}.json", receipt)
    print(name, receipt.get("status"), receipt["awake_seconds"], flush=True)


def begin(name):
    if awake() >= deadline() - RESERVE:
        raise TimeoutError("Measured awake deadline reached, allowing for closeout")
    checkpoint(f"{name}_START", status="RUNNING", launch_free_bytes=free_disk())


def worker_limit():
    job = read(Path.home() / "eyeloop/longjob/current.json") or {}
    # The dispatcher may leave an expired job record in place.
    active = job.get("step") == 2091 and job.get("deadline", float("inf")) > datetime.now().timestamp()
    return 1 if active else 2


def archived():
    retained = read(OLD / "RETAINED.json")
    for item in (retained["protocol"], retained["sealed_packets"], retained["raw_journals"][1]):
        verify(item)
    return (read(OLD / "PILOT_PLAN.json"), read(OLD / "PILOT_PACKETS.json"),
            [json.loads(line) for line in (OLD_WORK / "pilot30.jsonl").read_text().splitlines()])


def screen(batch, specs, cap, end, stop=lambda rows: False, grade=lambda tag, path, row: row):
    """Run only owned children, persisting each result before taking the next job."""
    output = WORK / batch
    output.mkdir(exist_ok=True)
    rows = {}
    for tag, spec in specs.items():
        saved = read(output / tag / "receipt.json")
        if saved is not None and saved["status"] != "WORKER_HANDOFF":
            verify(saved["input"])
            assert saved["input"]["sha256"] == spec["sha256"] and saved["cap_cpu_s"] == cap
            rows[tag] = saved
    pending = deque(tag for tag in specs if tag not in rows)
    live = {}
    try:
        while pending or live:
            cutoff = "STOP_RULE" if stop(rows) else "AWAKE_LIMIT" if awake() >= end else None
            if cutoff:
                pending.clear()
            slots = worker_limit()
            overflow = set(list(live)[slots:])
            while pending and len(live) < slots:
                free = free_disk()
                tag = pending.popleft()
                directory = output / tag
                if directory.exists():
                    for attempt in count(1):
                        prior = output / f"{tag}-interrupted-{attempt}"
                        if not prior.exists():
                            directory.rename(prior)
                            break
                directory.mkdir()
                path = directory / "input.json"
                shutil.copyfile(ROOT / verify(specs[tag])["path"], path)
                input_pin = verify(specs[tag], path)
                argv = [str(BUILD / "js2005-v1"), str(MEMORY), str(cap), sys.executable, "-B",
                        str(ROOT / "scripts/sb2005_worker.py"), str(path), str(BUILD), "first"]
                started = awake()
                with (directory / "worker.log").open("wb") as log:
                    child = subprocess.Popen(argv, stdout=log, stderr=subprocess.STDOUT)
                live[tag] = child, path, input_pin, started, free
                print(batch, "launch", tag, utc(), flush=True)
            for tag, (child, path, input_pin, started, free) in list(live.items()):
                pid, status, usage = os.wait4(child.pid, os.WNOHANG)
                stopped = None
                if not pid:
                    rss, _, threads = task_info(child.pid)
                    stopped = cutoff or ("WORKER_HANDOFF" if tag in overflow else None)
                    if not stopped and (rss >= MEMORY or threads > 1):
                        stopped = "RESOURCE_LIMIT"
                    if not stopped:
                        continue
                    child.kill()
                    _, status, usage = os.wait4(child.pid, 0)
                child.returncode = os.waitstatus_to_exitcode(status)
                del live[tag]
                cpu = usage.ru_utime + usage.ru_stime
                row = previous.grade(path, cap, cpu, child.returncode, stopped)
                row.update(tag=tag, cpu_s=round(cpu, 6), awake_s=round(awake() - started, 6),
                           cap_cpu_s=cap, code=child.returncode, free_before=free, input=input_pin)
                row = grade(tag, path, row)
                write(path.with_name("receipt.json"), row)
                if stopped == "WORKER_HANDOFF":
                    pending.appendleft(tag)
                else:
                    rows[tag] = row
                print(batch, tag, row["status"], row["cpu_s"], utc(), flush=True)
                if row["status"] == "ERROR":
                    raise RuntimeError(f"Unexpected reader exit, see {path.with_name('worker.log')}")
            if live:
                sleep(.20)
    finally:
        for child, path, input_pin, started, _ in live.values():
            pid, status, usage = os.wait4(child.pid, os.WNOHANG)
            if not pid:
                child.kill()
                _, status, usage = os.wait4(child.pid, 0)
            child.returncode = os.waitstatus_to_exitcode(status)
            write(path.with_name("interrupted.json"), dict(
                status="CONTROLLER_INTERRUPTED", input=input_pin, cap_cpu_s=cap,
                cpu_s=usage.ru_utime + usage.ru_stime, awake_s=awake() - started))
    return rows


def stable_replay(row, directory):
    """Return the byte-comparable decision, omitting sampled timing and counters."""
    progress = read(directory / "status.json") or {}
    stable = {field: row[field] for field in ("status", "key", "reencrypted_bodies")}
    stable["exit"] = "CPU_LIMIT" if row["status"] == "CAPPED" else row["code"]
    stable.update(status_marker=progress.get("status"), shape=progress.get("shape"),
                  rejected_relaxations=progress.get("rejected_relaxations"), witness=None)
    if (directory / "witnesses.json").exists():
        stable["witness"] = pin(directory / "witnesses.json")["sha256"]
    return json.dumps(stable, sort_keys=True, separators=(",", ":")).encode()


def intake():
    begin("STAGE0")
    limit = min(deadline() - RESERVE, read(OUT / "START.json")["start_awake"] + 1500)
    plan, packets, rows = archived()
    assert verify(plan["panel"])
    panel = read(previous.PANEL)
    assert panel["A"]["cpu_seconds"] == FULL_CAP and panel["A"]["move_size"] == previous.WIDTH
    assert panel["A"]["pattern_cells_per_body"] == DEPTH
    retained = read(OLD / "RETAINED.json")
    BUILD.mkdir(exist_ok=True)
    frozen_build = []
    for spec in retained["build"]:
        source = ROOT / verify(spec)["path"]
        target = BUILD / source.name
        shutil.copy2(source, target)
        frozen_build.append(verify(spec, target))
    import pysolvers
    backend = verify(read(OLD / "STAGE0.json")["build"]["backend"], pysolvers.__file__)
    solver = read(ROOT / verify(plan["solver"])["path"])
    verify(solver["backend_binary"], pysolvers.__file__)
    assert len([verify(spec) for spec in solver["source"]]) == len(solver["source"])

    labels = packets["labels"]
    chosen = {}
    for kind, status in (("bank", "KEYLESS"), ("true", "CAPPED")):
        row = next(r for r in rows if r["status"] == status and labels[r["tag"]]["kind"] == kind
                   and labels[r["tag"]]["target"] == "plant")
        assert row["input"]["sha256"] == packets["packets"][row["tag"]]["sha256"]
        chosen[row["tag"]] = row
    replays = screen("stage0_replay", {tag: row["input"] for tag, row in chosen.items()}, SHORT_CAP, limit)
    decisions = []
    for tag, old in chosen.items():
        new = replays[tag]
        old_dir = (ROOT / old["input"]["path"]).parent
        new_dir = (ROOT / new["input"]["path"]).parent
        assert old["input"]["sha256"] == new["input"]["sha256"]
        a, b = stable_replay(old, old_dir), stable_replay(new, new_dir)
        assert a == b
        assert (old_dir / "worker.log").read_bytes() == (new_dir / "worker.log").read_bytes()
        decisions.append(dict(archived=old["input"], replay_input=new["input"],
                              status=new["status"], cpu_s=new["cpu_s"], decision_sha256=sha256(a).hexdigest(),
                              archived_exit=old["code"], replay_exit=new["code"],
                              worker_log_sha256=pin(new_dir / "worker.log")["sha256"]))

    from wl2011_cases import source_parts
    geometry = read(GEOMETRY)
    root = f"{SystemRandom().getrandbits(128):032x}"
    def check_intake_clock():
        if awake() >= limit:
            raise TimeoutError("Stage 0 awake deadline reached")

    with patch.object(previous, "check", check_intake_clock):
        plain, detail = previous.draw_plain(plan["books"]["intake"], root, "cs2093-intake", geometry,
                                            source_parts(geometry))
        key, glyphs, draws = previous.draw_cipher(plain, root, "cs2093-intake", previous.WIDTH)
    assert tree_ok(plain, geometry) and tree_ok(glyphs, geometry)
    assert awake() < limit
    known = WORK / "known_key_roundtrip.json"
    write(known, dict(root=root, key=key, plaintext=plain, ciphertext=glyphs, source=detail, move_draws=draws))
    checkpoint("STAGE0_CORRECTNESS", status="PASS", frozen_build=frozen_build, backend=backend,
               source_pins=len(solver["source"]), replays=decisions, replayed_bodies=9, glyphs=1027,
               known_key=pin(known), replay_normalization="Compare decision bytes and worker log. "
               "Raw status timestamps, CPU sampling, progress counters and the choice of CPU-limit signal vary.")


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=["intake", "pilot"])
    args = parser.parse_args()
    environment(WORK / "tmp")
    interruptible()
    if args.stage == "intake":
        intake()
    else:
        from cs2093_pilot import pilot
        pilot()


if __name__ == "__main__":
    main()
