"""Verify the archived puzzle readers and run the two diagnostic arms."""

from argparse import ArgumentParser
from collections import deque
from itertools import pairwise
from math import floor
from pathlib import Path
import os
import shutil
import signal
import subprocess
import sys
from time import process_time, sleep
from unittest.mock import patch

import cg2100_runtime as archive
import cx2108_run as two
import sf2097_search as one
from cd2089_banks import pattern
from cx2108_model import CribJoin, crib_tree, prepare, replay, verify_key
from dr2012_model import CELLS, LENGTHS, MIN_CORRECT, encrypt, make_key
from ft1578_runtime import ROOT, awake, environment, free_disk, interruptible, pin, read, task_info, utc, verify, write
from wf1995_portfolio import next_slice

OUT = ROOT / "results/twomoverdiag_2111_20261130"
WORK = OUT / "generated"
BUILD = WORK / "build"
OLD = two.OUT
FROZEN = OLD / "CX2108_V1.json"
SOURCE = BUILD / "cx2108-v1"
START = OUT / "START.json"
RESERVE = 180
ORDER = ("EN1", "FI1", "EN2", "FI2", "EN3", "FI3")
SIZES = range(8, 17)
HORIZON = max(LENGTHS)


def cutoff():
    return read(START)["start_awake"] + 14400


def checkpoint(name, **fields):
    now = awake()
    result = dict(utc=utc(), awake_s=round(14400 - cutoff() + now, 3),
                  remaining_awake_s=round(cutoff() - now, 3),
                  free_bytes=shutil.disk_usage(ROOT).free, **fields)
    write(OUT / f"{name}.json", result)
    print(name, result.get("status"), result["awake_s"], flush=True)
    return result


def begin(name, seconds):
    now = awake()
    if now >= cutoff() - RESERVE:
        raise TimeoutError("Four-hour awake limit with closeout reserve")
    free_disk()
    deadline = min(cutoff() - RESERVE, now + seconds)
    checkpoint(name + "_START", status="RUNNING", stage_limit_awake=deadline)
    return deadline


def check(deadline):
    if awake() >= deadline:
        raise TimeoutError("Stage awake limit")


def load(entry):
    return read(ROOT / verify(entry)["path"])


def known_key(packet, key, join_type, deadline):
    packet = two.baseline_packet(packet, key) | dict(pinned_sites=key["sites"], pinned_deck=key["deck"])
    tree = crib_tree(packet)
    extra = key["movers"][1]
    join = join_type(packet, tree, extra, prepare(packet, tree, extra), 30)
    try:
        for matrix, move in zip(join.move_rows, key["moves"], strict=True):
            for row, origin in zip(matrix, move, strict=True):
                if row[origin] is not None:
                    join.f.add([row[origin]])
        join.extend(HORIZON)
        witness = join.next_key(lambda: check(deadline))
        assert witness == key
        verify_key(packet, witness, HORIZON)
    finally:
        join.solver.delete()


def stage0():
    from cx2108_oracle import check as toys

    deadline = begin("STAGE0", 1200)
    check(read(START)["start_awake"] + 1200)
    deadline = min(deadline, read(START)["start_awake"] + 1200)
    started = process_time()
    SOURCE.mkdir(parents=True, exist_ok=True)
    frozen = two.trust_freeze()
    shutil.copyfile(ROOT / frozen["naming"]["path"], BUILD / "names.json")
    verify(frozen["naming"], BUILD / "names.json")
    for entry in frozen["solver_files"]:
        target = SOURCE / Path(entry["path"]).name
        # The controller runs these same bytes from scripts/. Workers load the reconstructed copy.
        if target.name != "cx2108_run.py":
            verify(entry, ROOT / "scripts" / target.name)
        shutil.copyfile(ROOT / entry["path"], target)
        verify(entry, target)
    with patch.multiple(archive, BUILD=BUILD, time_left=lambda: deadline - awake() + archive.RESERVE):
        builds = archive.rebuild()
    assert len(panels := toys()) == 12
    check(deadline)
    with patch.object(two, "check", lambda: check(deadline)):
        case, key, packet = two.draw("known-2111", frozen["books"]["EN3"], "td2111/stage0/known")
    known_key(packet, key, CribJoin, deadline)
    assert sum(a == b for row in case["glyphs"] for a, b in pairwise(row)) == 0
    target = WORK / "known.json"
    write(target, dict(key=key, packet=packet))
    check(deadline)
    checkpoint("STAGE0", status="PASS", builds=builds, frozen=pin(FROZEN), known=pin(target),
               toy_panels=panels, comparisons=48, bodies=len(LENGTHS), cells=CELLS, doubles=0,
               controller_cpu_s=process_time()-started)


def prepare_old():
    plants = read(OLD / "PACKETS.json")["cases"]
    target = WORK / "sheets"
    result = {}
    for tag in ORDER:
        paths = {}
        plant = plants[tag]
        directory = target / tag
        directory.mkdir(parents=True, exist_ok=True)
        for field in ("answer", "baseline", "development"):
            item = plant[field]
            path = directory / f"{field}.json"
            shutil.copyfile(ROOT / verify(item)["path"], path)
            paths[field] = verify(item, path)
        key = load(paths["answer"])["key"]
        source = load(paths["baseline"])
        verify_key(source, key, HORIZON)
        space_size, extra_size = plant["widths"]
        ladder = directory / "ladder.json"
        write(ladder, source | {"space_width": [space_size, space_size]})
        plain, prefixes = key["plaintext"], source["prefixes"]
        single = make_key(key["deck"], 1, key["sites"], key["moves"][0])
        glyphs = encrypt(single, plain)
        assert replay(dict(key, movers=key["movers"][:1], moves=key["moves"][:1]), plain) == glyphs
        doubles = sum(a == b for body in glyphs for a, b in pairwise(body))
        if not doubles:
            twin = directory / "twin.json"
            write(twin, dict(n=source["n"], reader_count=source["reader_count"], width=0,
                             ciphertext=glyphs, pattern=pattern(prefixes)))
            paths["twin"] = pin(twin)
        result[tag] = dict(paths, ladder=pin(ladder), space_size=space_size, extra_size=extra_size,
                           unique_firings=plant["unique_second_firings"],
                           per_body_firings=plant["second_firings"], twin_doubles=doubles)
    return result


def prereg(cases):
    rules = dict(
        historical_baseline="0/6; cx2108-v1 with second site and row supplied; ceiling 1,200 CPU s",
        twins="Change only the second move, preserve text, reset deck, space move and readers. Discard twin if an adjacent double appears, without redraw.",
        twin_solver="Step 2097 frozen js2005-v1, 30 s initial ascending size screen, then cold 60/120/240/... s rounds on 8..16. Retain all initial sizes as in 2097, retire later proofs.",
        twin_cpu_s=1200, ladder_cpu_s=600, workers=2,
        ladder="Frozen cx2108-v1 with second move, second site and exact space size supplied.",
        metrics="Per-size CPU, branch horizon, build/search CPU and conflict counts/rates from checkpoints. OS CPU reaped on every worker. Truncated samples marked.",
        grading="First legal full witness, 1,007 of 1,027 named cells, physical re-encryption of all nine bodies.",
        a="At least four kept twins read and historical baseline 0/6: second-mover encoding cost.",
        b="At most two kept twins read: original budget too hard here; rerun unmodified cx2108-v1 at 2,400 CPU s.",
        c="At least four ladder reads: repair size handling.",
        overlap="If (c) overlaps with another condition, use (c) for the repair because size-only supply holds the two-mover model fixed. Report both observations.",
        otherwise="Select one repair from measured bottleneck.",
        attempts="Run all kept twins and all ladder cases despite early misses. Launch in interleaved language order. Keep named results with the exact branch and CPU usage.",
        stage2="At least 6/8 including one fresh read; 12 prior toys plus at least 4 new, known-key replay and all six opened planted branches verified. Freeze before drawing fresh books.",
        eyes="Synthetic development only.",
    )
    checkpoint("PREREG", status="FROZEN", rules=rules, sources={
        "cx2108": pin(FROZEN), "portfolio": pin(archive.ARCHIVE / "PORTFOLIO_PLAN.json"),
        "driver": pin(ROOT / "scripts/td2111_run.py"), "worker": pin(ROOT / "scripts/td2111_worker.py"),
    }, opened=cases)


def launch(out, item, cap, kind, source=SOURCE):
    free = free_disk()
    out.mkdir(parents=True, exist_ok=True)
    assert not (out / "log.txt").exists(), out
    worker = ROOT / "scripts/td2111_worker.py"
    command = [str(BUILD / "js2005-v1"), str(5 << 30), str(cap), sys.executable, "-B",
               str(worker), kind, str(item), str(out), str(cap), str(source)]
    with (out / "log.txt").open("w") as log:
        child = subprocess.Popen(command, cwd=out, stdout=log, stderr=subprocess.STDOUT)
    return child, out, cap, awake(), free


def cpu_stop(child, cap, deadline):
    rss, cpu, threads = task_info(child.pid)
    if awake() >= deadline:
        return "AWAKE_LIMIT"
    if rss >= 5 << 30 or threads > 1:
        return "RESOURCE_LIMIT"
    if cpu is not None and cpu >= cap:
        return "CPU_LIMIT"
    return None


def collect(job, deadline, force=None):
    child, out, cap, started, free = job
    pid, raw, usage = os.wait4(child.pid, os.WNOHANG)
    stop = None
    if not pid:
        stop = force or cpu_stop(child, cap, deadline)
        if stop is None:
            return None
        child.kill()
        _, raw, usage = os.wait4(child.pid, 0)
    child.returncode = code = os.waitstatus_to_exitcode(raw)
    cpu = usage.ru_utime + usage.ru_stime
    native_cap = code in (-signal.SIGPROF, -signal.SIGXCPU) or (code == -signal.SIGKILL and cpu >= cap - 1)
    worker = read(out / "receipt.json") or read(out / "status.json") or read(out / "progress.json") or {}
    status = worker.get("status")
    if stop and stop != "CPU_LIMIT":
        status = stop
    elif stop == "CPU_LIMIT" or native_cap:
        first_key = read(out / "first_key_cpu.json")
        status = ("KEY" if first_key is not None and first_key <= cap
                  and (out / "witnesses.json").is_file() else "CAPPED")
    elif code != 0 or status not in ("KEY", "KEYLESS", "CAPPED"):
        status = "ERROR"
    key = out / "key.json"
    if not key.exists():
        key = out / "witnesses.json"
    if status == "KEY":
        assert key.is_file()
    phases = read(out / "phases.json") or []
    if status == "ERROR":
        worker = worker | {"transport_error": (out / "log.txt").read_text()[-1500:]}
    result = dict(status=status, cpu_s=round(cpu, 6), cap=cap, awake_s=round(awake()-started, 6),
                  exit=code, stop=stop, free_before=free, peak_rss=usage.ru_maxrss,
                  witness=pin(key) if status == "KEY" else None, progress=worker, phases=phases)
    write(out / "reaped.json", result)
    return result


def twin_search(tag, inputs):
    case = load(inputs["twin"])
    out = WORK / "stage1" / f"T-{tag}"
    screen, events = [], []
    row = None
    for size in SIZES:
        row = yield from twin_job(out, len(screen), case, size, 30)
        screen.append(row | dict(m=size))
        if row["status"] in ("KEY", "AWAKE_LIMIT", "ERROR", "RESOURCE_LIMIT"):
            break
    while row["status"] in ("KEYLESS", "CAPPED"):
        spent = sum(r["cpu_s"] for r in [*screen, *events])
        cap = floor(1200 - spent - 1)
        if cap < 1 or (slice_job := next_slice(events, SIZES, first=60)) is None:
            break
        size = slice_job["m"]
        row = yield from twin_job(out, len(screen)+len(events), case, size, min(cap, slice_job["cpu_ceiling"]))
        events.append(row | slice_job)
    rows = [*screen, *events]
    status = row["status"]
    if status in ("KEYLESS", "CAPPED"):
        status = "KEYLESS" if {r["m"] for r in events if r["status"] == "KEYLESS"} == set(SIZES) else "CAPPED"
    result = dict(status=status, cpu_s=round(sum(r["cpu_s"] for r in rows), 6), slices=rows,
                  spent_by_size={str(size): round(sum(r["cpu_s"] for r in rows if r["m"] == size), 6)
                                 for size in SIZES}, correct=None, read=False, reencrypted_bodies=0)
    if status == "KEY":
        witness = ROOT / verify(row["witness"])["path"]
        planted = load(inputs["answer"])["key"]
        key = make_key(planted["deck"], 1, planted["sites"], planted["moves"][0])
        scored = one.score(dict(key=dict(witness=row["witness"], key_size=size,
                                          input=pin(witness.with_name("input.json")))),
                           dict(key=key, plaintext=planted["plaintext"]))
        result.update(correct=scored["correct"], read=scored["read"], reencrypted_bodies=9,
                      recovered_size=scored["recovered_size"], certified_key=scored["certified_key"])
    return result


def twin_job(out, index, case, size, cap):
    directory = out / f"slice-{index:03}"
    directory.mkdir(parents=True, exist_ok=True)
    source = directory / "input.json"
    data = dict(case, width=size)
    if source.exists():
        assert read(source) == data
    else:
        write(source, data)
    old = read(directory / "reaped.json")
    interrupted = read(OUT / "INTERRUPTED_SLICES.json") or {}
    if old and (old["stop"] == "INTERRUPTED" or str(directory.relative_to(WORK)) in interrupted):
        # Resume the frozen slice and debit the discarded attempt's actual CPU.
        new_cap = floor(cap - old["cpu_s"])
        if new_cap < 1:
            return old | dict(status="CAPPED")
        retry = directory / "retry"
        row = read(retry / "reaped.json")
        if row is None:
            retry.mkdir(exist_ok=True)
            new_source = retry / "input.json"
            write(new_source, data)
            row = yield retry, new_source, new_cap, "twin"
        return row | dict(cpu_s=old["cpu_s"] + row["cpu_s"], cap=cap, interrupted=old)
    if old:
        return old
    return (yield directory, source, cap, "twin")


def two_search(stage, tag, inputs, cap, field, source=SOURCE):
    item = ROOT / verify(inputs[field])["path"]
    out = WORK / stage / tag
    old = read(out / "reaped.json")
    if old and (old["stop"] == "INTERRUPTED" or
                (old["status"] == "ERROR" and not old["phases"]
                 and "too many values to unpack" in (out / "log.txt").read_text())):
        retry = out / "retry"
        restarted_cap = floor(cap - old["cpu_s"])
        row = read(retry / "reaped.json")
        if row is None:
            row = yield retry, item, restarted_cap, "two", source
        row = row | dict(cpu_s=old["cpu_s"] + row["cpu_s"], cap=cap, interrupted=old)
    else:
        row = old if old is not None else (yield out, item, cap, "two", source)
    row = two.report_row(tag, inputs, row, field)
    row["spent_by_size"] = {str(inputs["space_size"]) if field == "ladder" else "8–16": row["cpu_s"]}
    return row


def batch(stage, jobs, deadline, initial=None):
    queue = deque((name, runner, None) for name, runner in jobs.items())
    active = {}
    results = dict(initial or {})

    def advance(name, runner, row):
        try:
            return runner.send(row)
        except StopIteration as done:
            results[name] = done.value
            write(WORK / f"{stage.lower()}-{name}.json", done.value)
            clean = {k: dict(status=v["status"], read=v["read"], cpu_s=v["cpu_s"])
                     for k, v in results.items()}
            checkpoint(stage + "_PROGRESS", status="CHECKPOINT", results=clean)
            print(name, clean[name], flush=True)
            return None

    try:
        while queue or active:
            while queue and len(active) < 2 and awake() < deadline:
                name, runner, args = queue.popleft()
                args = args if args is not None else advance(name, runner, None)
                if args is not None:
                    active[name] = runner, launch(*args)
            if not active:
                break
            for name, (runner, job) in list(active.items()):
                row = collect(job, deadline)
                if row is None:
                    continue
                del active[name]
                args = advance(name, runner, row)
                if args is not None:
                    queue.append((name, runner, args))
            if active:
                sleep(.35)
        # Move observed partial CPU to the ledger without launching another slice.
        for name, runner, args in queue:
            if args is not None:
                advance(name, runner, dict(status="AWAKE_LIMIT", cpu_s=0, cap=0, phases=[],
                                            progress={}, witness=None, stop="AWAKE_LIMIT"))
    finally:
        for runner, job in active.values():
            collect(job, deadline, force="INTERRUPTED")
            runner.close()
    return results


def stage1():
    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    registered = read(OUT / "PREREG.json")
    if registered:
        deadline = read(OUT / "STAGE1_START.json")["stage_limit_awake"]
        cases = registered["opened"]
        checkpoint("STAGE1_TRANSPORT_CORRECTION", status="RESUMED", deadline=deadline,
                   cause="The observer replaced sys.argv while the frozen worker held the original list.",
                   recovery="Mutate argv in place, debit rejected and interrupted launches, resume each existing slice and share worker slots between cases.",
                   amended_driver=pin(ROOT / "scripts/td2111_run.py"),
                   amended_worker=pin(ROOT / "scripts/td2111_worker.py"))
    else:
        deadline = begin("STAGE1", 5700)
        cases = prepare_old()
        prereg(cases)
    jobs, initial = {}, {}
    for tag, inputs in cases.items():
        if inputs["twin_doubles"]:
            initial[f"T-{tag}"] = dict(status="DROPPED_DOUBLES", read=False, correct=None, cpu_s=0,
                                       doubles=inputs["twin_doubles"])
        else:
            jobs[f"T-{tag}"] = twin_search(tag, inputs)
        jobs[f"S-{tag}"] = two_search("stage1", f"S-{tag}", inputs, 600, "ladder")
    rows = batch("STAGE1", jobs, deadline, initial)
    t = sum(r["read"] for label, r in rows.items() if label.startswith("T-"))
    s = sum(r["read"] for label, r in rows.items() if label.startswith("S-"))
    complete = len(rows) == 12 and all(r["status"] not in ("AWAKE_LIMIT", "ERROR", "RESOURCE_LIMIT")
                                        for r in rows.values())
    choice = "c" if s >= 4 else "a" if t >= 4 else "b" if t <= 2 and complete else "profile"
    write(WORK / "stage1-raw.json", rows)
    checkpoint("STAGE1", status="COMPLETE" if complete else "PARTIAL", rows={
        name: {key: row[key] for key in ("status", "read", "correct", "cpu_s")} for name, row in rows.items()
    }, twin_reads=t,
               ladder_reads=s, decision=choice, fired=[k for k, cond in (
                   ("a", t >= 4), ("b", t <= 2 and complete), ("c", s >= 4)) if cond])


def main():
    args = ArgumentParser(description=__doc__)
    args.add_argument("stage", choices=["stage0", "stage1", "diagnose"])
    name = args.parse_args().stage
    environment(WORK / "tmp")
    interruptible()
    try:
        if name in ("stage0", "diagnose"):
            stage0()
    except Exception as error:
        checkpoint("STAGE0", status="FAIL", error=repr(error))
        raise
    if name in ("stage1", "diagnose"):
        stage1()


if __name__ == "__main__":
    main()
