"""Run and checkpoint the EPFIN30 opened-puzzle experiments with one worker."""
import ctypes
import os
import shutil
import signal
import subprocess
import sys
import time

from epf1495_common import (
    ARCHIVE, DIAG, GIB, GRID, OUT, PYTHON, WORK, awake, check_headroom, checkpoint,
    clock, entries, historical, pin, read, remaining, setup, verify, write,
)

setup()

from cn1420_run import resident
from cl1466_engine import load_case
from ds1484_packets import replay
from lr1434_score import Model, select
from sc1409_replay_io import text_hash


PROBES = 300
FIX_BUDGET = 1200
MISSES = ("pilot_fi0", "dev_fi0", "sealed_en0", "deck31_fi0")
REGRESSIONS = ("pilot_en1", "sealed_fi1")
TARGETS = ("pilot_fi0", "sealed_en0", "deck31_fi0", "pilot_en1", "sealed_fi1", "shuffle")
ORACLES = ("deck", "hidden10")


def run_worker(tag, case, arm, cap, limit):
    path = WORK / "outputs" / f"{tag}.json"
    timing = path.with_suffix(".timing.json")
    if timing.is_file():
        record = read(timing)
        assert (record["cap"], record["limit"], record["arm"]) == (cap, limit, arm)
        assert record["output"] == pin(path)
        return record
    check_headroom(cap)
    paths = [verify(case[k]) for k in ("clause", "root")]
    truth = [verify(case["answer"])] if arm in ORACLES else []
    log = path.with_suffix(".log")
    before = clock()
    began = awake()
    cmd = [PYTHON, "-B", "scripts/epf1495_worker.py", *paths, path, str(began + cap - .65),
           str(limit), str(began), arm, *truth]
    with log.open("w") as stream:
        child = subprocess.Popen(cmd, stdout=stream, stderr=subprocess.STDOUT, start_new_session=True)
    peak = 0
    watchdog = None
    try:
        while True:
            peak = max(peak, resident(child.pid))
            pid, status, usage = os.wait4(child.pid, os.WNOHANG)
            if pid:
                break
            if shutil.disk_usage(WORK).free < 6 * GIB or peak >= 4 * GIB or awake() - began >= cap:
                watchdog = ("disk" if shutil.disk_usage(WORK).free < 6 * GIB
                            else "memory" if peak >= 4 * GIB else "time")
                child.kill()
                pid, status, usage = os.wait4(child.pid, 0)
                break
            time.sleep(.5)
        child.returncode = os.waitstatus_to_exitcode(status)
    finally:
        if child.returncode is None:
            child.kill()
            child.wait()
    assert path.is_file(), f"{tag} before snapshot, see {log}"
    assert child.returncode == 0 or watchdog == "time", (tag, watchdog, log)
    assert max(peak, usage.ru_maxrss) < 4 * GIB
    record = dict(start=before, cap=cap, limit=limit, arm=arm, watchdog=watchdog, output=pin(path),
                  log=pin(log), returncode=child.returncode, awake_seconds=round(awake() - began, 4),
                  cpu_seconds=usage.ru_utime + usage.ru_stime, peak_rss_bytes=max(peak, usage.ru_maxrss))
    write(timing, record)
    return record


def baseline(label, arm):
    source, key = ARCHIVE[label][arm]
    row = historical(label, arm)
    return dict(source=f"{source}.json/cases/{key}", time_cap=row["timing"]["budget_seconds"],
                first_model_seconds=row["first_model_seconds"], conflicts=row["conflicts"],
                status=row["status"], models=row["models"], certificates=row["certificates"],
                best_correct=row["best_correct"], C1_correct=row["C1"]["correct"] if row["C1"] else None,
                readable_by_old4=row["readable"], initial_cnf=row["initial_cnf"])


def first_result(timing, case):
    row = read(verify(timing["output"]))
    assert row["replay_rejections"] == 0
    records = row["certificates"]
    assert len(records) <= 1
    correct = old4 = None
    if records:
        packet = load_case(verify(case["clause"]))
        text = replay(packet.packet(), records[0]["witness"])
        truth = replay(packet.packet(), read(verify(case["answer"])))
        correct = sum(x == y for x, y in zip(truth, text, strict=True))
        old4 = Model(packet).score(records[0]["witness"]["plaintext"], 4)
    return dict(time_cap=timing["cap"], first_model_seconds=row["first_model_seconds"],
                conflicts=row["sat"]["conflicts"], status=row["status"], models=row["complete_sat_models"],
                certificates=len(records), best_correct=correct, old4=old4,
                initial_cnf=row["initial_cnf"], fixed=row["root_fixed"], timing=timing)


def stage1():
    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    from epf1495_stage1 import audit
    cases = entries()
    check_headroom()
    checkpoint("STAGE1_START", status="RUNNING", cap_seconds=PROBES, stop_at_first=True,
               archive_reuse={name: list(ARCHIVE[name]) for name in DIAG},
               tested_arms=list(GRID), aliases={"dev_fi0": "pilot_fi0"},
               oracle_positions="Round 10% of 578 to 58, sample coordinates without replacement using seed 1495",
               criteria="A cause must distinguish the sole distinct archived miss from both E+P success contrasts.")
    count_rows = audit()
    checkpoint("PROPAGATION", cases=count_rows, aliases={"dev_fi0": "pilot_fi0"},
               fixed_scope="Permanent E assignments after root propagation, before adding any P clauses",
               attribution="Shared trie clauses credited to each traversing message. Deduplicated bit definitions are assigned at first emission. Global key clauses are counted separately.")
    gathered = {name: {} for name in DIAG}
    for arm in GRID:
        for name in DIAG:
            if arm in ARCHIVE[name]:
                gathered[name][arm] = baseline(name, arm)
            else:
                print(f"{name} {arm} starting", flush=True)
                tag = f"diag_{name}_{arm}"
                timing = run_worker(tag, cases[name], arm, PROBES, 1)
                gathered[name][arm] = first_result(timing, cases[name])
                row = gathered[name][arm]
                print(f'{name} {arm} finished: first={row["first_model_seconds"]}, conflicts={row["conflicts"]}',
                      flush=True)
            write(WORK / "stage1_partial.json", gathered)
    gathered["dev_fi0"] = gathered["pilot_fi0"]
    checkpoint("STAGE1", status="MEASURED", cases=gathered,
               archive_conflicts="End-of-run conflicts. New-run conflicts stop at first model or cap.")


def stage1_baselines():
    """Repeat the historical baselines where the one-worker schedule allows."""
    assert read(OUT / "STAGE1.json")["status"] == "MEASURED"
    cases = entries()
    menu = (
        ("sealed_fi1", "E+P", 300),
        ("pilot_fi0", "E+P", 300),
        ("pilot_fi0", "E", 300),
        ("pilot_en1", "E+P", 600),
        ("pilot_en1", "E", 600),
    )
    seen, reused = {}, []
    for name, arm, cap in menu:
        # Preserve a full Stage 2 allocation if the controlled diagnosis opens it.
        stage2_reserve = len(TARGETS) * FIX_BUDGET + 240
        if remaining() < stage2_reserve + cap:
            reused.append([name, arm, "archived comparator retained for hard awake budget"])
            continue
        print(f"{name} {arm} current baseline starting", flush=True)
        timing = run_worker(f"diag_{name}_{arm}", cases[name], arm, cap, 1)
        seen.setdefault(name, {})[arm] = first_result(timing, cases[name])
    checkpoint("STAGE1_BASELINES", status="MEASURED", cases=seen, reused=reused)


def stage1_extension():
    """Repeat E on the primary miss at the archival 600-second horizon."""
    case = entries()["pilot_fi0"]
    baselines = read(OUT / "STAGE1_BASELINES.json")["cases"]
    if baselines["pilot_fi0"]["E"]["first_model_seconds"] is not None:
        return
    check_headroom(600)
    checkpoint("STAGE1_EXTENSION_START", status="RUNNING", case="pilot_fi0", arm="E", cap_seconds=600,
               reason="Both fresh 300-second baselines capped. Check E at the original 1487 pilot horizon "
                      "before treating the known archive contrast as a reproduced intervention.")
    timing = run_worker("diag_pilot_fi0_E_600", case, "E", 600, 1)
    result = first_result(timing, case)
    checkpoint("STAGE1_EXTENSION", status="MEASURED", case="pilot_fi0", arm="E", result=result)


def portfolios(name, case, arm):
    if arm != "split":
        return [run_worker(f"fix_{name}", case, arm, FIX_BUDGET, 400)]
    prefix = run_worker(f"fix_{name}_1", case, "E+P", FIX_BUDGET // 2, 400)
    row = read(verify(prefix["output"]))
    if row["status"] in {"UNSAT", "UNSAT_ROOT", "EXHAUSTED", "TEXT_LIMIT"}:
        return [prefix]
    return [prefix, run_worker(f"fix_{name}_2", case, "E", FIX_BUDGET // 2, 400)]


def grade_fix(label, phases, info):
    case = load_case(verify(info["clause"]))
    packet = case.packet()
    records, first_model, first_certificate = [], None, None
    seen = set()
    models = conflicts = 0
    statuses = []
    elapsed = phases[0]["start"]["awake_seconds"]
    for timing in phases:
        row = read(verify(timing["output"]))
        assert row["replay_rejections"] == 0
        statuses.append(row["status"])
        models += row["complete_sat_models"]
        conflicts += row["sat"]["conflicts"]
        offset = timing["start"]["awake_seconds"] - elapsed
        if first_model is None and row["first_model_seconds"] is not None:
            first_model = offset + row["first_model_seconds"]
        for item in row["certificates"]:
            seconds = item["seconds"] + row["solver_startup_seconds"]
            if seconds > timing["cap"] or item["peak_rss_bytes"] >= 4 * GIB:
                continue
            # The split preserves the 400-text cap and C1 encounter order.
            if item["text_sha256"] in seen or len(records) == 400:
                continue
            seen.add(item["text_sha256"])
            records.append(item)
            if first_certificate is None:
                first_certificate = offset + seconds
    assert len(records) <= 400
    texts = [replay(packet, item["witness"]) for item in records]
    assert len(set(texts)) == len(texts)
    assert all(text_hash(item["witness"]["plaintext"]) == item["text_sha256"] for item in records)
    planted = replay(packet, read(verify(info["answer"]))) if info["answer"] else None
    agreement = [sum(a == b for a, b in zip(text, planted, strict=True)) for text in texts] if planted else []
    thresholds = read(verify(read(OUT / "PINS.json")["grade_assets"][0]))["scoring_rule"]["thresholds"]
    selection, scores = select(Model(case), records, thresholds) if records else ({"C1": None}, [])
    i = selection["C1"]
    chosen = None
    if i is not None:
        differences = ([j for j, (a, b) in enumerate(zip(texts[i], planted, strict=True)) if a != b]
                       if planted else None)
        chosen = dict(scores[i], correct=agreement[i] if planted else None,
                      differences=differences, exact_messages=9, equivalent=bool(planted))
    readable = sum(item["old4"] >= -2.46 for item in scores)
    return dict(label=label, statuses=statuses, first_model_seconds=first_model,
                first_certificate_seconds=first_certificate,
                models=models, certificates=len(records), conflicts=conflicts,
                best_correct=max(agreement, default=None), C1=chosen, readable_by_old4=readable,
                null_clean=i is None and readable == 0 if planted is None else None, replay_rejections=0)


def stage2():
    assert read(OUT / "STAGE1.json")["status"] == "MEASURED"
    plan = read(OUT / "STAGE2_FREEZE.json")
    assert plan["arm"] in ("P1-4", "P5-9", "split", "deck-phase", "hidden-phase") and plan["cause"]
    assert plan["budget_seconds"] == FIX_BUDGET and list(TARGETS) == plan["order"]
    for spec in plan["pins"]:
        verify(spec)
    cases = entries()
    check_headroom()
    checkpoint("STAGE2_START", status="RUNNING", freeze=pin(OUT / "STAGE2_FREEZE.json"))
    outputs = {}
    for name in TARGETS:
        print(f"{name} {plan['arm']} fix starting", flush=True)
        outputs[name] = portfolios(name, cases[name], plan["arm"])
        write(WORK / "stage2_partial.json", outputs)
    checkpoint("STAGE2_SEAL", status="SEALED", outputs=outputs)
    grades = {name: grade_fix(name, timing, cases[name]) for name, timing in outputs.items()}
    gains = [name for name in TARGETS if name in MISSES and (grades[name]["best_correct"] or 0) >= 1007]
    regressions = all((grades[name]["C1"] or {}).get("correct") == 1027 for name in REGRESSIONS)
    passed = len(gains) >= 2 and regressions and grades["shuffle"]["null_clean"]
    grades["dev_fi0"] = grades["pilot_fi0"] | {"label": "dev_fi0", "same_packet_as": "pilot_fi0"}
    plain = {name: baseline(name, "E") if "E" in ARCHIVE[name] else None for name in TARGETS}
    plain["dev_fi0"] = plain["pilot_fi0"]
    checkpoint("STAGE2", status="PASS" if passed else "FAIL", cases=grades, unique_gains=gains,
               both_successes_C1_exact=regressions, shuffle_clean=grades["shuffle"]["null_clean"],
               archived_plain_E=plain)


def stop(signum, _frame):
    raise KeyboardInterrupt(f"Received signal {signum}")


if __name__ == "__main__":
    ctypes.CDLL(None).pthread_set_qos_class_self_np(9, 0)
    for sig in (signal.SIGINT, signal.SIGTERM, signal.SIGHUP):
        signal.signal(sig, stop)
    {"stage1": stage1, "stage1-baselines": stage1_baselines,
     "stage1-extension": stage1_extension, "stage2": stage2}[sys.argv[1]]()
