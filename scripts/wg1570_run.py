"""Run and grade the bounded WALLGROW270 synthetic comparison."""

from collections import Counter
from dataclasses import replace
from datetime import datetime, timezone
from pathlib import Path
import os
import re
import shutil
import signal
import subprocess
import sys
import time
from unittest.mock import patch

WORK = Path("generated/wg1570")
OUT = Path("results/wallgrow270_1570_20261121")
ARCHIVE = Path("results/untiedfloor_1562_20261121")
LANE3 = Path("/Users/vycdev/code/NoitaEyePuzzle-lane3/generated")
PYTHON = "/Users/vycdev/eyeloop/venv/bin/python"
WORKER = "scripts/wg1570_worker.py"
GIB = 1 << 30
LABELS = ("en0", "en1", "fi0", "fi1")
SHUFFLE = "en0-shuffle"

for directory in ("cache", "tmp", "inputs", "assets", "archive", "answers", "outputs", "certificates"):
    (WORK / directory).mkdir(parents=True, exist_ok=True)
for key in ("TMPDIR", "TMP", "TEMP"):
    os.environ[key] = str((WORK / "tmp").resolve())
for key in ("XDG_CACHE_HOME", "PYTHONPYCACHEPREFIX", "CLANG_MODULE_CACHE_PATH"):
    os.environ[key] = str((WORK / "cache").resolve())
for key in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "VECLIB_MAXIMUM_THREADS",
            "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "BLIS_NUM_THREADS"):
    os.environ[key] = "1"
os.environ["PYTHONDONTWRITEBYTECODE"] = "1"

import ag1539_grade as grading
from cn1420_run import resident
from cs1464_engine import prefix_packet
from nm1399_run import physical
from sc1409_replay_io import native_input, pin, read, verify, write
from sc1409_replay_sat import awake
from wg1570_worker import CPU_CAP, practice_case

START = read(OUT / "START.json")
RUN_END = START["awake_clock"] + START["hard_awake_seconds"] - 180


def checkpoint(name, **fields):
    row = dict(utc=datetime.now(timezone.utc).isoformat(), awake_seconds=round(awake()-START["awake_clock"], 3),
               remaining_seconds=round(RUN_END + 180 - awake(), 3),
               free_bytes=shutil.disk_usage(WORK).free, **fields)
    write(OUT / f"{name}.json", row)
    print(name, row.get("status", ""), row["awake_seconds"], flush=True)
    return row


def copy_pinned(source, expected, dest):
    shutil.copy2(source, dest)
    actual = pin(dest)
    assert (actual["sha256"], actual["bytes"]) == (expected["sha256"], expected["bytes"]), (source, dest)
    return actual


def expect_pin(path, expected):
    return verify(dict(expected, path=str(path)))


def jobs(tasks):
    """Supervise and reap only the children started by this batch."""
    assert 1 <= len(tasks) <= 2
    children, rows = {}, {}
    try:
        for tag, command, awake_cap in tasks:
            began = awake()
            free = shutil.disk_usage(WORK).free
            if free < 6 * GIB or began + awake_cap > RUN_END:
                raise RuntimeError(f"{tag}: free bytes {free}; awake time remaining {RUN_END-began:.1f} s")
            dest = WORK / "outputs" / f"{tag}.log"
            argv = [str(part) for part in command]
            if argv[2:4] == [WORKER, "solve"]:
                argv.append(str(began + awake_cap - 1))
            with dest.open("w") as log:
                child = subprocess.Popen(argv, stdout=log, stderr=subprocess.STDOUT)
            partner = next((other for other, *_ in tasks if other != tag), None)
            row = dict(command=argv, launched_utc=datetime.now(timezone.utc).isoformat(),
                       free_bytes_before=free, concurrent_partner=partner, budget_seconds=CPU_CAP,
                       awake_watchdog_seconds=awake_cap)
            children[tag] = child, began, 0, dest, row
        while children:
            for tag, (child, began, peak, dest, row) in list(children.items()):
                peak = max(peak, resident(child.pid))
                pid, status, usage = os.wait4(child.pid, os.WNOHANG)
                reason = None
                if not pid and (peak >= 4*GIB or awake() - began >= row["awake_watchdog_seconds"]):
                    reason = "memory" if peak >= 4*GIB else "awake-time"
                    child.kill()
                    pid, status, usage = os.wait4(child.pid, 0)
                if not pid:
                    children[tag] = child, began, peak, dest, row
                    continue
                child.returncode = os.waitstatus_to_exitcode(status)
                peak = max(peak, usage.ru_maxrss)
                if peak >= 4*GIB:
                    reason = "memory"
                elif child.returncode == -signal.SIGXCPU:
                    reason = "cpu-kernel"
                rows[tag] = dict(row, watchdog=reason, returncode=child.returncode,
                                 reaped=True, peak_rss_bytes=peak, awake_seconds=awake()-began,
                                 cpu_seconds=usage.ru_utime+usage.ru_stime, log=pin(dest))
                write(WORK / "outputs" / f"{tag}.timing.json", rows[tag])
                del children[tag]
            if children:
                time.sleep(0.25)
    finally:
        for child, *_ in children.values():
            child.kill()
            child.wait()
    return rows


def clean(rows):
    for tag, row in rows.items():
        if row["returncode"] or row["watchdog"]:
            raise RuntimeError(f"{tag}: {row['watchdog']}, exit {row['returncode']}: "
                               + Path(row["log"]["path"]).read_text())
    return rows


def py_job(tag, cap, action, *args):
    return tag, [PYTHON, "-B", WORKER, action, *args], cap


def geometry():
    cohort = read("results/tietrim360_1554_20261121/COHORT.json")
    contract = verify(cohort["branch_contract"])
    windows = read(contract["path"])["selections"]["S3"]["original_windows"]
    assert len(windows) == 18
    windows = [{key: w[key] for key in ("id", "i", "s", "j", "t", "n")} for w in windows]
    return dict(synthetic_copy_windows=windows, synthetic_window_receipt=contract)


def prepare():
    historical = read(ARCHIVE / "INPUTS.json")
    frozen = [verify(row) for row in historical["frozen"]]
    assets = {name: copy_pinned(LANE3 / "ep1561/assets" / name, info, WORK / "assets" / name)
              for name, info in historical["assets"].items()}
    exporter_pin = historical["exporter"]
    exporter = copy_pinned(exporter_pin["path"], exporter_pin, WORK / "archive/root_export")["path"]
    base, copied = {}, {}
    for label in (*LABELS, SHUFFLE):
        copied[label] = {}
        for field, info in historical["originals"][label].items():
            source = (LANE3 / "tt1554/inputs" / f"{label}.txt" if field == "packet"
                      else LANE3 / "tt1554/answers" / f"{label}.json")
            dest = WORK / ("archive" if field == "packet" else "answers") / source.name
            copied[label][field] = copy_pinned(source, info, dest)
        case = practice_case(copied[label]["packet"]["path"])
        # Preserve the archived packet bytes; the worker resolves the model assets locally.
        base[label] = replace(case, lm=f"generated/tl1559/assets/{Path(case.lm).name}",
                              source_model=f"generated/tl1559/assets/{Path(case.source_model).name}")

    for original, shuffled, prefix in zip(base["en0"].ciphertext, base[SHUFFLE].ciphertext,
                                          historical["shuffle_preserves_original_prefixes"], strict=True):
        assert original[:prefix] == shuffled[:prefix] and original != shuffled
        assert Counter(original) == Counter(shuffled)
        assert all(a != b for a, b in zip(shuffled, shuffled[1:]))

    cells = [f"{label}-{rung}" for rung in (270, 300, 240) for label in LABELS
             if rung != 300 or label != "en1"] + [f"{SHUFFLE}-270"]
    paths, root_jobs = {}, []
    for cell in cells:
        label, rung = cell.rsplit("-", 1)
        source = base[label]
        framing = historical["prefix_lengths"][rung]
        crib = [line[:n] + [None] * (len(line) - n) for line, n in zip(source.crib, framing, strict=True)]
        assert sum(x is not None for row in crib for x in row) == int(rung)
        case = replace(source, crib=crib)
        old = historical["inputs"][cell]
        packet = WORK / "inputs" / f"{cell}.txt"
        prefix = WORK / "inputs" / f"{cell}.prefix.txt"
        native_input(case, packet, CPU_CAP)
        prefix_packet(case, prefix, 90)
        root = WORK / "inputs" / f"{'en0-270' if label == SHUFFLE else cell}.root.json"
        if label != SHUFFLE:
            old_path = Path(old["root"]["path"])
            if old_path.exists():
                copy_pinned(old_path, old["root"], root)
            else:
                root_jobs.append((f"{cell}-root", [exporter, prefix, root, "root"], 95))
        paths[cell] = dict(packet=expect_pin(packet, old["packet"]), prefix=expect_pin(prefix, old["prefix"]),
                           root_path=str(root), archived_root=old["root"])
    root_timing = {}
    for i in range(0, len(root_jobs), 2):
        root_timing.update(clean(jobs(root_jobs[i:i+2])))
    for cell, row in paths.items():
        path = row.pop("root_path")
        root = read(path)
        assert root["status"] == "ROOT_COMPLETE" and root["root_consistent"]
        row["root"] = pin(path)
        row["root_bytes_match"] = row["root"]["sha256"] == row["archived_root"]["sha256"]
    manifest = dict(inputs=paths, assets=assets, copied=copied, frozen=frozen, exporter=pin(exporter),
                    archived_1562_inputs=pin(ARCHIVE / "INPUTS.json"), root_timing=root_timing, **geometry())
    write(OUT / "INPUTS.json", manifest)
    return manifest


def stage0():
    checkpoint("STAGE0_START", status="RUNNING")
    try:
        manifest = prepare()
        checks = []
        for cell in ("en0-270", "en0-300"):
            spec = manifest["inputs"][cell]
            checks.append(py_job(cell + "-check", 150, "check", spec["packet"]["path"], spec["root"]["path"],
                                 manifest["copied"]["en0"]["answer"]["path"], ARCHIVE / "STAGE0.json", cell,
                                 WORK / "outputs" / f"{cell}-check.json"))
        timings = clean(jobs(checks))
        timings.update(clean(jobs([py_job("toys", 120, "toy", WORK / "outputs/toys.json")])))
        finish_stage0(timings)
    except Exception as exc:
        checkpoint("STAGE0", status="FAILED", reason=str(exc))
        raise


def finish_stage0(timings, retry=False):
    checks = {k: read(WORK / "outputs" / f"{k}.json") for k in timings}
    assert len(checks) == 3 and all(row["status"] == "PASS" for row in checks.values())
    checkpoint("STAGE0", status="PASS", checks=checks, timing=timings,
               independent_replayed_messages=18, untied=True, toy_watchdog_retry=retry)


def resume_stage0():
    checkpoint("STAGE0_RETRY", status="RUNNING", first_attempt=read(OUT / "STAGE0.json"),
               original_timing=read(WORK / "outputs/toys.timing.json"),
               reason="Use projected model access and compact toy guard IDs for exhaustive enumeration")
    names = ("en0-270-check", "en0-300-check", "toys-tight-ids")
    timings = {name: read(WORK / "outputs" / f"{name}.timing.json") for name in names}
    finish_stage0(clean(timings), retry=True)


def stalled_intervals(raw, windows):
    if raw.get("mode") != "chain" or not raw["curve"] or raw["curve"][-1]["status"] == "SAT":
        return None
    depth = raw["curve"][-1]["block"]
    sizes = raw["planned_lengths"][depth]
    before = raw["planned_lengths"][depth-1] if depth else [0] * len(sizes)
    intervals = []
    for message, (lo, hi) in enumerate(zip(before, sizes, strict=True)):
        if lo == hi:
            continue
        spans = [(w["id"], w[start], w[start] + w["n"]) for w in windows
                 for body, start in (("i", "s"), ("j", "t")) if w[body] == message]
        overlap = sorted(wid for wid, start, end in spans if lo < end and start < hi)
        # Overlap and uncovered intervals are both reported for blocks straddling window ends.
        covered = {i for _, start, end in spans for i in range(max(lo, start), min(hi, end))}
        gap = sum(any(end <= i for _, _, end in spans) for i in range(lo, hi) if i not in covered)
        intervals.append(dict(message=message, start=lo, stop=hi, overlapping_windows=overlap,
                              uncovered_positions=hi-lo-len(covered), post_window_gap_positions=gap))
    return intervals


def grade(tag, cell, timing, manifest):
    label, rung = cell.rsplit("-", 1)
    packet = Path(manifest["inputs"][cell]["packet"]["path"])
    grading.WORK, grading.OUT, grading.SHUFFLE = WORK, OUT, SHUFFLE
    with (patch.object(grading, "load_case", practice_case),
          patch.object(grading, "packet", lambda _: packet),
          patch.object(grading, "answer", lambda name: manifest["copied"][name]["answer"]["path"])):
        selected = grading.select(tag, label, grading.EAGER, timing)
        stats, entries, chosen = selected
        checkpoint(tag.upper() + "_SEAL", **stats)
        result = grading.grade(selected)
    raw_path = WORK / "outputs" / f"{tag}.json"
    if chosen is not None and label != SHUFFLE:
        case = practice_case(packet)
        truth = read(manifest["copied"][label]["answer"]["path"])
        for key in (truth, chosen["witness"]):
            physical(case.packet(), key, key["plaintext"], case.names, case.moves)
        differences = [i for i, (a, b) in enumerate(zip((x for row in truth["plaintext"] for x in row),
                                                       chosen["flat"], strict=True)) if a != b]
        assert len(differences) == 1027 - result["C1_correct"]
        result.update(residual_positions=differences, certified_equivalent=True, exact_messages=9)

    raw = read(raw_path) if raw_path.exists() else {}
    if timing["watchdog"] == "awake-time" or raw.get("stop_reason") == "awake-time":
        result.update(evaluable=False, hit=False, shuffle_silent=False if label == SHUFFLE else None)
    if raw:
        assert "copy_ties" not in raw["initial_families"]
    curve = raw.get("curve", [])
    for row in curve:
        row["cpu_seconds"] = row["end_cpu"] - row["start_cpu"]
    kept = []
    if entries:
        source = Path(stats["certificate_file"]["path"])
        records = list(grading.complete_lines(source))
        assert len(records) == len(entries)
        candidate_hashes = {records[0]["text_sha256"]}
        if chosen:
            candidate_hashes.add(chosen["text_sha256"])
        kept = [row for row in records if row["text_sha256"] in candidate_hashes]
        compact = OUT / f"{tag.upper()}_CERTIFICATES.json"
        write(compact, kept)
        result["retained"] = pin(compact)
    done = sum(row["status"] == "SAT" for row in curve)
    depth = len(raw.get("planned_lengths", [])) - 1 if raw.get("mode") == "chain" else None
    qualifying = result["evaluable"] and (label != SHUFFLE or raw)
    return checkpoint(tag.upper(), **dict(result, mode=raw.get("mode"), case=cell, rung=int(rung),
                      curve=curve, completed_blocks=done, last_block=curve[-1]["block"] if curve else None,
                      planned_blocks=depth, build_cpu=raw.get("build_cpu"), sat=raw.get("sat"),
                      stop_reason=raw.get("stop_reason"),
                      stalled_intervals=stalled_intervals(raw, manifest["synthetic_copy_windows"]),
                      evaluable=bool(qualifying), admitted_text_hashes=[row["text_sha256"] for row in entries]))


def launch(manifest, *specs):
    tasks = []
    cap = min(2100, int(RUN_END - awake()) - 3)
    if cap < CPU_CAP + 3:
        raise RuntimeError("remaining awake time cannot accommodate the frozen CPU budget")
    for tag, cell, mode in specs:
        row = manifest["inputs"][cell]
        packet, root = [verify(row[k])["path"] for k in ("packet", "root")]
        tasks.append(py_job(tag, cap, "solve", packet, root, WORK / "outputs" / f"{tag}.json", mode))
    timings = jobs(tasks)
    return {tag: grade(tag, cell, timings[tag], manifest) for tag, cell, _ in specs}


def pilot(manifest):
    checkpoint("STAGE1_START", status="RUNNING", plan=pin(OUT / "PLAN.md"),
               code=[pin(Path("scripts") / f"wg1570_{name}.py") for name in ("worker", "encoding", "run")])
    runs = launch(manifest, ("pilot-chain", "en0-300", "chain"), ("pilot-one-shot", "en0-300", "one-shot"))
    chain, one = (runs[f"pilot-{arm}"] for arm in ("chain", "one-shot"))
    archive = read(ARCHIVE / "EN0-300_SEAL.json")
    tc, to = chain["first_certificate_seconds"], one["first_certificate_seconds"]
    passed = bool(chain["evaluable"] and one["evaluable"] and tc is not None and to is not None and tc < to)
    return checkpoint("STAGE1", status="PASS" if passed else "STOP",
                      first_full_cpu={"chain": tc, "one-shot": to},
                      archived_first_awake=archive["first_certificate_seconds"],
                      plateau_length=1027, first_full_comparison="paired CPU through first replayed certificate",
                      reason=None if passed else ("no full chain certificate" if tc is None else
                                                   "paired first-certificate CPU condition not met"))


def duplicate_check():
    # Search the two owner ledgers only. Preserve scope without reading puzzle inputs.
    paths = [Path("notes/IDEAS.md"), Path("data/research-map.json")]
    terms = re.compile(
        r"wallgrow|guard(?:ed|s| literals?).{0,55}(?:message length|position blocks|suffix blocks)"
        r"|(?:incremental|continuation).{0,35}(?:message length|suffix length|position blocks)"
        r"|DATATEMPER|TCPREFIX", re.IGNORECASE)
    hits = {}
    for path in paths:
        value = path.read_text()
        hits[str(path)] = [m.group() for m in terms.finditer(value)]
    exact = any("wallgrow" in match.lower() for matches in hits.values() for match in matches)
    return checkpoint("LEDGER_CHECK", status="DUPLICATE" if exact else "CLEAR", hits=hits,
                      files=[pin(path) for path in paths])


def stages():
    manifest = read(OUT / "INPUTS.json")
    assert read(OUT / "STAGE0.json")["status"] == "PASS" and (OUT / "PLAN.md").is_file()
    if "synthetic_copy_windows" not in manifest:
        manifest.update(geometry())
        write(OUT / "INPUTS.json", manifest)
    if pilot(manifest)["status"] != "PASS":
        for stage in ("STAGE2", "STAGE3A", "STAGE3B", "STAGE3C"):
            checkpoint(stage, status="SKIPPED", reason="Stage 1 power screen")
        checkpoint("SUMMARY", status="GROW-NONE", stage="pilot")
        return

    if duplicate_check()["status"] != "CLEAR":
        checkpoint("SUMMARY", status="STOP-DUPLICATE", stage="ledger check")
        return
    checkpoint("STAGE2_START", status="RUNNING")
    walls = {}
    for batch in ((("en0-270-chain", "en0-270", "chain"), ("en0-270-one-shot", "en0-270", "one-shot")),
                  (("en1-270-chain", "en1-270", "chain"), ("fi0-270-chain", "fi0-270", "chain")),
                  (("fi1-270-chain", "fi1-270", "chain"),)):
        walls.update(launch(manifest, *batch))
    hits = [label for label in LABELS if walls[f"{label}-270-chain"]["hit"]]
    checkpoint("STAGE2", status="COMPLETE", hits=hits, runs=list(walls),
               archive=[pin(ARCHIVE / f"{label.upper()}-270.json") for label in LABELS])
    checkpoint("STAGE3A_START", status="RUNNING")
    controls = launch(manifest, ("fi1-300-chain", "fi1-300", "chain"), ("fi0-300-chain", "fi0-300", "chain"))
    no_loss = all(row["hit"] for row in controls.values())
    checkpoint("STAGE3A", status="PASS" if no_loss else "FAIL", runs=list(controls))
    if RUN_END - awake() >= CPU_CAP + 10:
        checkpoint("STAGE3B_START", status="RUNNING")
        null = launch(manifest, ("en0-shuffle-270-chain", "en0-shuffle-270", "chain"))
        silent = null["en0-shuffle-270-chain"]["shuffle_silent"]
        checkpoint("STAGE3B", status="PASS" if silent else "FAIL", runs=list(null))
    else:
        null = {}
        silent = False
        checkpoint("STAGE3B", status="SKIPPED", reason="remaining awake budget")
    optional = {}
    if hits and null and RUN_END - awake() >= CPU_CAP + 10:
        checkpoint("STAGE3C_START", status="RUNNING")
        label = hits[0]
        tag = f"{label}-240-chain"
        optional = launch(manifest, (tag, f"{label}-240", "chain"))
        checkpoint("STAGE3C", status="COMPLETE", hits=int(optional[tag]["hit"]), run=tag)
    else:
        checkpoint("STAGE3C", status="SKIPPED", reason="remaining awake budget" if hits else "no wall read")
    wrong = sum(row["wrong_pick"] for row in (*walls.values(), *controls.values(), *null.values(), *optional.values()))
    any_cert = any(walls[f"{label}-270-chain"]["certificates"] for label in LABELS)
    verdict = ("GROW-HURTS" if not no_loss else
               "GROW-FIX" if len(hits) >= 3 and silent and not wrong else
               "GROW-DEV" if hits or any_cert else "GROW-NONE")
    checkpoint("SUMMARY", status=verdict, wall_reads=hits, no_loss=no_loss, null_silent=silent,
               wrong_picks=wrong, stage="complete")


if __name__ == "__main__":
    try:
        {"stage0": stage0, "stage0-resume": resume_stage0, "search": stages}[sys.argv[1]]()
    except Exception as exc:
        checkpoint("RUN_ERROR", status="FAILED", reason=str(exc))
        raise
