"""Run frozen copy-class bags on the opened TIETRIM360 practice puzzles."""
from datetime import datetime, timezone
import ctypes
import json
import os
from pathlib import Path
import shutil
import signal
import subprocess
import sys
from unittest.mock import patch

# Set thread and cache limits before loading the puzzle modules.
WORK = Path("generated/bg1557")
OUT = Path("results/tiebag360_1557_20261121")
for variable in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "VECLIB_MAXIMUM_THREADS",
                 "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "BLIS_NUM_THREADS", "RAYON_NUM_THREADS"):
    os.environ[variable] = "1"
for variable in ("TMPDIR", "TEMP", "TMP"):
    os.environ[variable] = str((WORK / "tmp").resolve())
for variable in ("XDG_CACHE_HOME", "PYTHONPYCACHEPREFIX", "CLANG_MODULE_CACHE_PATH"):
    os.environ[variable] = str((WORK / "cache").resolve())

import ag1539_grade as grade
from bg1535_run import verify_certificate
from bg1557_checks import ASSETS, NULL, ORDER, SNAP, groups_for, load_local, root_path, source, truth_path
from ct1544_worker import matches
from ds1484_packets import replay
from lr1434_score import Model
import pf1474_select as c1
from sc1409_replay_io import pin, read, verify, write
from sc1409_replay_sat import awake
import sc1556_run as watchdog

GIB = 1 << 30
RESERVE = 300
BAG_CAP = 300
CONTROL_CAP = 1200
CHECKS = Path("scripts/bg1557_checks.py")
FROZEN = ("PLAN.md", "START.json", "PINS.json", "MASKS.json", "STAGE0.json")


def deadline():
    start = read(OUT / "START.json")
    return start["awake_clock"] + start["hard_awake_seconds"]


def checkpoint(name, **fields):
    now = awake()
    start = read(OUT / "START.json")["awake_clock"]
    row = dict(utc=datetime.now(timezone.utc).isoformat(), awake_seconds=round(now-start, 3),
               remaining_seconds=round(deadline()-now, 3), free_bytes=shutil.disk_usage(WORK).free,
               **fields)
    write(OUT / f"{name}.json", row)
    print(name, fields.get("status", ""), row["awake_seconds"], flush=True)
    return row


def children(jobs):
    # Reuse the two-child, per-PID wait4 and RSS watchdog from the preceding experiment.
    launched = {}

    def stamped(name, command):
        def launch(start):
            launched[name] = start
            return command(start)
        return launch

    with patch.object(watchdog, "WORK", WORK):
        result = watchdog.children([(name, cap, stamped(name, command)) for name, cap, command in jobs],
                                   deadline() - RESERVE)
    for name, row in result.items():
        row["start_awake"] = launched[name]
    return result


def validate_publication():
    for path in [*(OUT / name for name in FROZEN), CHECKS, Path(__file__).relative_to(Path.cwd())]:
        blob = subprocess.check_output(["git", "show", f"origin/main:{path}"], timeout=20)
        assert blob == path.read_bytes(), path
    data = read(OUT / "PINS.json")
    for record in [*data["prior"], data["prior_plan"], *data["dependencies"].values(), *data["assets"]]:
        verify(record)
    for records in data["inputs"].values():
        for key, record in records.items():
            if key != "answer":
                verify(record)


def checked(name, cap, *args):
    result = children([(name, cap, lambda _: [CHECKS, *args])])[name]
    if result["returncode"] != 0 or result["watchdog"]:
        raise RuntimeError(Path(result["log"]["path"]).read_text()[-4000:])
    return result


def stage0():
    checkpoint("STAGE0_START", status="RUNNING")
    records = {}
    try:
        checked("prepare", 180, "prepare")
        labels = read(OUT / "PINS.json")["inputs"]
        for label in labels:
            output = WORK / "outputs" / f"{label}-formula.json"
            timing = checked(f"{label}-formula", 180, "formula", label, output)
            records[label] = dict(read(output), timing=timing)
        toy_output = WORK / "outputs" / "toy.json"
        toy_timing = checked("toy", 120, "toy", toy_output)
        checkpoint("STAGE0", status="PASS", formulas=records, toy=read(toy_output), toy_timing=toy_timing)
    except Exception as error:
        checkpoint("STAGE0", status="FAILED", completed=records, reason=str(error))
        raise


def job(label, arm, cap):
    name = f"{label}-{arm}"
    groups = groups_for(label, arm)
    path = WORK / "inputs" / "masks" / f"{name}.json"
    path.parent.mkdir(exist_ok=True)
    write(path, dict(nonsingleton_classes=groups))
    raw = WORK / "outputs" / f"{name}.json"
    assert not raw.exists(), raw
    return (name, cap, lambda t: [CHECKS, "solve", source(label), root_path(label), raw,
                                   t + cap - .8, t, path])


def load_bag(label, arm, timing, entries, by_text, scorer, case):
    name = f"{label}-{arm}"
    raw_path = WORK / "outputs" / f"{name}.json"
    raw = read(raw_path) if raw_path.is_file() else {}
    formula = read(OUT / "STAGE0.json")["formulas"][label]
    expected = (formula["all_off"] if arm == "background" else
                formula["all_on"] if arm == "hard" else formula["bags"][int(arm)])
    assert not raw.get("replay_rejections")
    if raw:
        assert raw["initial_cnf"] == expected["counts"]
    status = {"time": "CAPPED", "memory": "MEMORY"}.get(
        timing["watchdog"], raw.get("status", "NO_RESULT") if timing["returncode"] == 0 else "CRASH")
    startup = raw.get("solver_startup_seconds", 0)
    groups = groups_for(label, arm)
    accepted = []
    path = WORK / "certificates" / f"{name}.jsonl"
    for row in raw.get("certificates", []):
        elapsed = row["seconds"] + startup
        if elapsed > timing["budget_seconds"] or row["peak_rss_bytes"] >= 4 * GIB:
            continue
        verify_certificate(case, row)
        key = row["witness"]
        flat = c1.verify_key(case, key)
        assert len(flat) == 1027 and matches(key["plaintext"], groups)
        accepted.append(row)
        if flat not in by_text:
            entry = dict(rank=len(entries) + 1, flat=flat, witness=key,
                         text_sha256=row["text_sha256"], old4=scorer.score(key["plaintext"], 4),
                         S=scorer.score(key["plaintext"], 5), arms=[])
            by_text[flat] = entry
            entries.append(entry)
        by_text[flat]["arms"].append(dict(arm=arm, seconds=elapsed))
    assert len(accepted) <= 400 and len({row["text_sha256"] for row in accepted}) == len(accepted)
    with path.open("w") as stream:
        for row in accepted:
            stream.write(json.dumps(row, separators=(",", ":")) + "\n")
    return dict(arm=arm, status=status, timing=timing, certificates=len(accepted),
                first_certificate_seconds=accepted[0]["seconds"] + startup if accepted else None,
                certificate_file=pin(path), cnf=expected, sat=raw.get("sat"),
                solver_snapshot=pin(raw_path) if raw else None)


def select_and_grade(label, name, times):
    case = load_local(source(label))
    c1.ASSETS = ASSETS
    entries, by_text = [], {}
    scorer = Model(case)
    bags = [load_bag(label, arm, timing, entries, by_text, scorer, case)
            for arm, timing in times.items()]
    pool = c1.Pool(source(label), case, entries, {})
    chosen, rule = c1.choose_c1(pool, c1.ranked(pool))
    first = min((dict(arm=row["arm"], seconds=row["first_certificate_seconds"],
                      total_seconds=round(row["timing"]["start_awake"] - bags[0]["timing"]["start_awake"]
                                          + row["first_certificate_seconds"], 6))
                 for row in bags if row["first_certificate_seconds"] is not None),
                key=lambda row: row["total_seconds"], default=None)
    stats = dict(label=label, engine=grade.EAGER, bags=bags,
                 status="CAPPED" if all(row["solver_snapshot"] is not None and row["status"] in
                                       {"CAPPED", "UNSAT_ROOT", "UNSAT", "EXHAUSTED", "TEXT_LIMIT"}
                                       for row in bags) else "INCOMPLETE",
                 certificates=len(entries), raw_certificates=sum(row["certificates"] for row in bags),
                 first_certificate=first, readable_pool=sum(row["old4"] >= grade.FLOOR for row in entries),
                 C1_rule=rule, C1_pick_sha256=chosen["text_sha256"] if chosen else None,
                 C1_pick_arms=chosen["arms"] if chosen else [])
    checkpoint(f"{name}_SEAL", **stats)
    if label != NULL:
        verify(read(OUT / "PINS.json")["inputs"][label]["answer"])
    with (patch.object(grade, "SHUFFLE", NULL), patch.object(grade, "load_case", load_local),
          patch.object(grade, "packet", source), patch.object(grade, "answer", truth_path)):
        result = grade.grade((stats, entries, chosen))
    if label != NULL and chosen:
        truth = replay(case.packet(), read(truth_path(label)))
        picked = replay(case.packet(), chosen["witness"])
        differences = [idx for idx, (a, b) in enumerate(zip(truth, picked, strict=True)) if a != b]
        assert picked == chosen["flat"] and result["C1_correct"] == 1027 - len(differences)
        result.update(residual_positions=differences, certified_equivalent=True, exact_messages=9)
    checkpoint(name, **result)
    return result


def run_bags(label):
    times = {}
    for first in (0, 2):
        batch = [job(label, str(arm), BAG_CAP) for arm in (first, first + 1)]
        finished = children(batch)
        for arm in (first, first + 1):
            times[str(arm)] = finished[f"{label}-{arm}"]
    return select_and_grade(label, label.upper(), times)


def stage1():
    checkpoint("STAGE1_START", status="RUNNING")
    result = run_bags("en1")
    case = load_local(source("en1"))
    truth = read(truth_path("en1"))
    assert len(replay(case.packet(), truth)) == 1027
    full = groups_for("en1", "hard")
    wrong = [i for i, group in enumerate(full) if not matches(truth["plaintext"], [group])]
    assert len(wrong) == 1
    masks = read(OUT / "MASKS.json")["cases"]["en1"]
    checks = [dict(bag=mask["bag"], dropped_wrong_class=wrong[0] in mask["dropped"],
                   planted_key="SAT" if matches(truth["plaintext"], groups_for("en1", str(mask["bag"])))
                   else "UNSAT") for mask in masks]
    assert checks[0]["planted_key"] == "UNSAT"
    assert all(row["dropped_wrong_class"] == (row["planted_key"] == "SAT") for row in checks)
    power = any(row["planted_key"] == "SAT" for row in checks[1:])
    checkpoint("STAGE1", status="POWERED" if power else "BAG-MISSED", wrong_class=wrong[0],
               planted_key_by_bag=checks, hit_counted=power and result["hit"], run=result)


def stage2():
    labels = read(OUT / "PINS.json")["inputs"]
    checkpoint("STAGE2_START", status="RUNNING")
    runs = {label: run_bags(label) for label in ORDER[1:] if label in labels}
    checkpoint("STAGE2", status="COMPLETE" if all(row["evaluable"] for row in runs.values()) else "INCOMPLETE",
               runs=runs, skipped=[label for label in ORDER[1:] if label not in labels])


def stage3():
    checkpoint("STAGE3_START", status="RUNNING")
    result = run_bags(NULL)
    checkpoint("STAGE3", status="SILENT" if result["shuffle_silent"] else "NOT_SILENT", run=result)


def stage4():
    checkpoint("STAGE4_START", status="RUNNING")
    labels = read(OUT / "PINS.json")["inputs"]
    runs, skipped = {}, {}
    for label in ORDER:
        if label not in labels:
            continue
        free = shutil.disk_usage(WORK).free
        if deadline() - awake() <= CONTROL_CAP + RESERVE + 30 or free < 6 * GIB:
            skipped[label] = "Insufficient awake time for full arms" if free >= 6 * GIB else "Below 6 GiB"
            continue
        # 1554's plan used hard trim only on these fresh plants. Run both controls now.
        arms = ("hard", "background")
        times = children([job(label, arm, CONTROL_CAP) for arm in arms])
        runs[label] = {arm: select_and_grade(label, f"{label.upper()}_{arm.upper()}",
                                             {arm: times[f"{label}-{arm}"]}) for arm in arms}
    checkpoint("STAGE4", status="PARTIAL" if skipped or any(
        not row["evaluable"] for arms in runs.values() for row in arms.values()) else "COMPLETE",
               runs=runs, skipped=skipped)


def interrupt(signum, frame):
    raise KeyboardInterrupt(f"Supervisor received signal {signum}")


if __name__ == "__main__":
    assert ctypes.CDLL(None).pthread_set_qos_class_self_np(9, 0) == 0
    for sig in (signal.SIGTERM, signal.SIGHUP, signal.SIGINT):
        signal.signal(sig, interrupt)
    [action] = sys.argv[1:]
    if action == "stage0":
        stage0()
    elif action == "decode":
        validate_publication()
        for stage in (stage1, stage2, stage3, stage4):
            stage()
    else:
        raise ValueError(action)
