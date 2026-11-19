"""Run the frozen clause and tail engines on the opened 3/8 puzzle practice inputs."""
from dataclasses import replace
import ctypes
import os
from pathlib import Path
import shutil
import signal
import subprocess
import time

from cn1420_run import resident
from cn1420_stages import load_numpy, validate_witness
from lr1434_score import Model
from pf1451_pool import (
    MINIMUM, OUT, WORK, archived_fresh, awake, check, checkpoint, config, decide, framed,
    pin, published_freeze, read, replay_archive, utc, verified, write,
)
from sc1409_replay_io import native_input, parse
from to1442_search import SPAN_SECONDS, TIME_SLACK, WIDTHS, anchor, collect_span, ranks

PYTHON = Path("/Users/vycdev/eyeloop/venv/bin/python")
ROOT_LIMIT = 90
SEARCH_SECONDS = 1800
REPAIR_SECONDS = 1200
PILOT_SECONDS = 600
GIB = 1 << 30
CLOSE_RESERVE = 180
KNOWN_TAGS = ("en1", "fi1", "en0", "null_en0")


def deadline():
    return read(OUT / "START.json")["start_awake"] + 14400


def child(name, command, cap):
    start = awake()
    free = shutil.disk_usage(WORK).free
    check(free >= 6 * GIB, f"{name}: free disk below 6 GiB")
    check(start + cap < deadline() - CLOSE_RESERVE, f"{name}: awake cap leaves insufficient time")
    logged = WORK / "outputs" / f"{name}.log"
    argv = list(map(str, command))
    watchdog, maximum = None, 0
    launched = utc()
    with logged.open("w") as stream:
        process = subprocess.Popen(argv, stdout=stream, stderr=subprocess.STDOUT, process_group=0)
    try:
        while True:
            maximum = max(maximum, resident(process.pid))
            waited, status, metrics = os.wait4(process.pid, os.WNOHANG)
            if waited:
                break
            if maximum >= 4 * GIB or awake() - start >= cap:
                watchdog = "memory" if maximum >= 4 * GIB else "time"
                try:
                    os.killpg(process.pid, signal.SIGKILL)
                except ProcessLookupError:
                    pass
                _, status, metrics = os.wait4(process.pid, 0)
                break
            time.sleep(min(.1, max(.001, start + cap - awake())))
        process.returncode = os.waitstatus_to_exitcode(status)
    finally:
        if process.returncode is None:
            try:
                os.killpg(process.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
            process.wait()
    elapsed = awake() - start
    maximum = max(maximum, metrics.ru_maxrss)
    if maximum >= 4 * GIB:
        watchdog = "memory"
    result = dict(command=argv, launched_utc=launched, free_bytes_before=free, budget_seconds=cap,
                  awake_seconds=elapsed, watchdog=watchdog, peak_rss_bytes=maximum,
                  returncode=process.returncode, reaped=True, log=pin(logged))
    write(WORK / "outputs" / f"{name}.timing.json", result)
    check(process.returncode == 0 or watchdog, f"{name} failed, see {logged}")
    return result


def prepare(tag, case, root_binary):
    packet = WORK / "inputs" / f"{tag}.txt"
    native_input(case, packet, SEARCH_SECONDS, stop_first=False)
    check(parse(packet) == case, f"{tag}: clause serializer changed framing")
    known = [[x for x in crib if x is not None] for crib in case.crib]
    trimmed = replace(case, ciphertext=[line[:len(crib)]
                                        for line, crib in zip(case.ciphertext, known, strict=True)],
                      crib=known)
    root_packet = packet.with_suffix(".root-input.txt")
    root = packet.with_suffix(".root.json")
    native_input(trimmed, root_packet, ROOT_LIMIT)
    timing = child(f"{tag}_root", [root_binary, root_packet, root, "root"], ROOT_LIMIT)
    check(root.exists() and read(root)["status"] in ("ROOT_COMPLETE", "UNSAT"),
          f"{tag}: root export did not complete")
    return packet, root, timing


def search(tag, case, packet, root, cap):
    start = awake()
    dest = WORK / "outputs" / f"{tag}.json"
    timing = child(tag, [PYTHON, "-B", "scripts/cg1426_pool.py", "solve", "B", packet, root, dest,
                         start + cap - .8, 400, start, "adaptive"], cap)
    raw = read(dest) if dest.exists() else {"status": "BEFORE_SNAPSHOT", "certificates": []}
    records = []
    for row in raw["certificates"]:
        if row["seconds"] <= cap and row["peak_rss_bytes"] < 4 * GIB:
            validate_witness(case, row)
            records.append(row)
    trace = {key: raw.get(key) for key in ("status", "root_fixed", "fixed", "build_and_root_seconds",
              "complete_sat_models", "rejected_partial_models", "deepest_model_replay_by_message", "sat")}
    return records, dict(trace=trace, certificates=len(records), first_certificate_seconds=(
        records[0]["seconds"] if records else None), child=timing, output=pin(dest) if dest.exists() else None)


def repair(tag, mode, case, packet, records):
    if not records:
        return [], dict(status="NO_CLAUSE_LEADER", spans=[], awake_seconds=0)
    start = awake()
    model = Model(case)
    leader = max(records, key=lambda row: model.score(row["witness"]["plaintext"]))["witness"]
    value = model.score(leader["plaintext"])
    previous = None
    all_tails, spans = [], []
    status = "CASE_CAP"
    library = config()["root"]["path"]
    while awake() < start + REPAIR_SECONDS:
        if value == previous:
            status = "NO_IMPROVEMENT"
            break
        previous = value
        for message in ranks(model, leader):
            widths = {}
            for width in (*WIDTHS, "whole"):
                widths.setdefault(anchor(case, leader, message, width), str(width))
            for width in widths.values():
                cap = min(SPAN_SECONDS, start + REPAIR_SECONDS - awake() - .25,
                          deadline() - awake() - CLOSE_RESERVE - 8)
                if cap < TIME_SLACK + 2:
                    return all_tails, dict(status=status, spans=spans, awake_seconds=awake()-start)
                stem = f"{tag}_{mode}_span{len(spans)+1:03}"
                seed = WORK / "inputs" / f"{stem}.json"
                dest = WORK / "outputs" / f"{stem}.json"
                write(seed, dict(witness=leader))
                command = [PYTHON, "-B", "scripts/te1444_search.py", packet, seed, mode, dest, library,
                           awake() + cap - .35, message+1, width, "panel"]
                timing = child(stem, command, cap)
                span = collect_span(dest, cap, timing["watchdog"]) if dest.exists() else None
                candidates = span["candidates"] if span else []
                for row in candidates:
                    validate_witness(case, row)
                all_tails.extend(candidates)
                best = max(candidates, key=lambda row: row["R2"], default=None)
                improved = best is not None and best["R2"] > value
                if improved:
                    leader, value = best["witness"], best["R2"]
                spans.append(dict(message=message+1, width=width, candidates=len(candidates), accepted=improved,
                                  status=span["status"] if span else "BEFORE_SNAPSHOT",
                                  child=timing, output=pin(dest) if dest.exists() else None))
    return all_tails, dict(status=status, spans=spans, awake_seconds=awake()-start)


def fresh():
    frozen = published_freeze()
    start = read(OUT / "STAGE2.json")
    check(not start["status"].startswith("STOP"), "Stage 2 stop forbids fresh searches")
    preflight = read(OUT / "STAGE0.json")["fresh"]
    cases = {tag: framed(pool.packet, pool.language) for tag, pool in archived_fresh().items()}
    root_binary = verified(frozen["root_program"])

    def source(tag):
        pool = archived_fresh()[tag]
        truth = read(verified(preflight[tag]["answer"])) if preflight[tag]["answer"] else None
        return truth, replay_archive(pool, cases[tag])

    checkpoint("STAGE3_START", status="PILOT")
    packet, root, root_timing = prepare("en0", cases["en0"], root_binary)
    pilot_records, pilot = search("en0_pilot", cases["en0"], packet, root, PILOT_SECONDS)
    trace = pilot["trace"]
    fixed_root = 29 * len((trace["root_fixed"] or {}).get("unsupplied_moves", []))
    fixed_end = 29 * len((trace["fixed"] or {}).get("unsupplied_moves", []))
    native = frozen["pilot_native"]
    further = fixed_end > max(fixed_root, native["best_search_fixed"])
    pilot.update(root_child=root_timing, fg_depth=native["maximum_depth"],
                 fg_max_fixed_move_cells=native["best_search_fixed"], clause_root_fixed_cells_lower=fixed_root,
                 clause_end_fixed_cells_lower=fixed_end, continued=bool(pilot_records or further))
    checkpoint("PILOT", status="GO" if pilot["continued"] else "STOP_SEARCH", **pilot)
    if not pilot["continued"]:
        checkpoint("STAGE3", status="STOP_AT_PILOT", cases={}, pilot=pin(OUT / "PILOT.json"))
        return

    results, saved = {}, {}
    for tag in (*KNOWN_TAGS, "fi0"):
        checkpoint(f"STAGE3_{tag}_START", status="RUNNING")
        if deadline()-awake() < ROOT_LIMIT + SEARCH_SECONDS + REPAIR_SECONDS + CLOSE_RESERVE + 10:
            results[tag] = dict(status="CLAUSE_DROPPED_AWAKE_CAP")
            break
        if tag == "fi0" and deadline()-awake() < 90 + 3000 + REPAIR_SECONDS + CLOSE_RESERVE + 10:
            results[tag] = dict(status="CLAUSE_DROPPED_AWAKE_CAP")
            break
        case = cases[tag]
        if tag != "en0":
            packet, root, root_timing = prepare(tag, case, root_binary)
        else:
            packet = WORK / "inputs/en0.txt"
            root = packet.with_suffix(".root.json")
            root_timing = pilot["root_child"]
        original, solve = search(f"{tag}_full", case, packet, root, SEARCH_SECONDS)
        tails, repair_notes = repair(tag, "TAILOPT", case, packet, original)
        truth, fg = source(tag)
        groups = [("clause", (pilot_records if tag == "en0" else []) + original),
                  ("TAILENC", tails), ("fg1412", fg)]
        result = decide(case, truth, groups)
        saved[tag] = original
        results[tag] = dict(status="COMPLETE", root=root_timing, search=solve, repair=repair_notes, union=result)
        if tag == "null_en0" and result["c1"] is not None:
            checkpoint("STAGE3", status="STOP_NULL_RETURN", cases=results)
            return
        if result["c1"] and result["c1"]["correct"] < MINIMUM:
            checkpoint("STAGE3", status="STOP_WRONG_RETURN", cases=results, failing_case=tag)
            return
        checkpoint("STAGE3_PROGRESS", status="RUNNING", cases=results)

    shuffled = None
    if deadline()-awake() > REPAIR_SECONDS + CLOSE_RESERVE + 10:
        tag = next((tag for tag in ("en1", "fi1", "en0", "fi0") if saved.get(tag)), None)
        if tag:
            checkpoint("STAGE3_SHUFFLED_START", status="RUNNING")
            case = cases[tag]
            tails, notes = repair(tag, "SHUFFLED", case, WORK / "inputs" / f"{tag}.txt", saved[tag])
            truth, fg = source(tag)
            outcome = decide(case, truth, [("clause", saved[tag]), ("SHUFFLED", tails), ("fg1412", fg)])
            shuffled = dict(tag=tag, repair=notes, union=outcome)
    checkpoint("STAGE3", status="COMPLETE", cases=results, shuffled=shuffled)


if __name__ == "__main__":
    for variable in ("TMPDIR", "TEMP", "TMP"):
        os.environ[variable] = str((WORK / "tmp").resolve())
    os.environ["XDG_CACHE_HOME"] = str((WORK / "cache").resolve())
    os.environ["PYTHONDONTWRITEBYTECODE"] = "1"
    ctypes.CDLL(None).pthread_set_qos_class_self_np(9, 0)
    load_numpy()
    fresh()
