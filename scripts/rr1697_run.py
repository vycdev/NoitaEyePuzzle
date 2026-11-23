"""Supervise step 1697's bounded synthetic puzzle stages."""
import argparse
import os
from pathlib import Path
import shutil
import signal
import subprocess
import sys
import time

from ft1578_runtime import Child, ROOT, awake, environment, free_disk, pin, read, throw_interrupt, utc, verify, write

WORK = ROOT / "generated/rowrefute57_1697"
OUT = ROOT / "results/rowrefute57_1697_20261123"
OLD = ROOT / "results/wholetext57_1694_20261123"
PREVIOUS = ROOT / "generated/wholetext57_1694"
REGRESSION, FINNISH, NULL = "43-en-full", "57-fi-full", "57-fi-null"
LARGER = ("57-en-full", "83-fi-full")
PILOT_CAP = 1200
SOUND_CAP = 550
RELEASE_CAP = 325
STAGE2_CAPS = (900, 3600, 1800)
STAGE3_CAPS = (3600, 2400)
CLOSEOUT = 240
TIMINGS = []
REPORT_DEADLINE = None


def remaining():
    if REPORT_DEADLINE is not None:
        return REPORT_DEADLINE - awake()
    start = read(OUT / "START.json")
    return start["start_awake"] + start["hard_awake_seconds"] - awake()


def stamp(name, **fields):
    left = remaining()
    record = dict(utc=utc(), awake_seconds=round(12600 - left, 3),
                  remaining_seconds=round(left, 3), **fields)
    write(OUT / (name + ".json"), record)
    print(name, fields.get("status", ""), record["awake_seconds"], flush=True)
    return record


def begin(stage, **fields):
    if remaining() <= CLOSEOUT:
        raise TimeoutError("The awake budget has reached the closeout reserve")
    stamp(stage + "_START", status="RUNNING", free_bytes=free_disk(), **fields)


def run_group(specs):
    assert 1 <= len(specs) <= 2
    jobs = {}
    try:
        for name, cap, args in specs:
            if cap <= 0 or remaining() < cap + CLOSEOUT:
                raise TimeoutError(f"{name}: {remaining():.1f} s remaining for a {cap:.1f} s cap")
            jobs[name] = Child("rr1697_worker.py", args, WORK / "run" / f"{name}.log", cap)
        while True:
            statuses = {name: job.poll() for name, job in jobs.items()}
            if all(statuses.values()):
                return statuses
            time.sleep(.2)
    finally:
        for name, job in jobs.items():
            result = job.result if job.result is not None else job.poll("interrupted")
            entry = dict(label=name, **result)
            TIMINGS.append(entry)
            write(WORK / "run" / (name + ".timing.json"), entry)


def run(name, cap, *args):
    return run_group([(name, cap, args)])[name]


def check_child(timing):
    if timing["returncode"] or timing["watchdog"]:
        raise RuntimeError(f"Child failed: {timing}")


def old_packet(label):
    freeze = read(OLD / "FREEZE.json")
    unit = {}
    for field, spec in freeze["inputs"]["units"][label].items():
        source = ROOT / spec["path"]
        if not source.exists():
            unit_spec = read(ROOT / "results/fulltextlong_1578_20261122/INPUTS.json")
            lane_spec = unit_spec["units"][label][field]
            source = ROOT.with_name("NoitaEyePuzzle-lane3") / lane_spec["path"]
            if not source.is_relative_to(ROOT.with_name("NoitaEyePuzzle-lane3") / "generated/ft1578"):
                raise ValueError(f"Unexpected fallback source {source}")
        verify(spec, source)
        destination = WORK / source.relative_to(PREVIOUS) if source.is_relative_to(PREVIOUS) else (
            WORK / ("evaluator" if field == "answer" else "inputs") / Path(spec["path"]).name)
        shutil.copyfile(source, destination)
        unit[field] = verify(spec, destination)
    return unit


def path(unit, field):
    return ROOT / unit[field]["path"]


def preflight():
    begin("STAGE0_WORK")
    old = read(OLD / "FREEZE.json")
    checked = {}
    for spec in (*old["code"], *old["inputs"]["source_code"], old["native_rank"], old["native_sat"]):
        checked[spec["path"]] = verify(spec)
    native = WORK / "rank.dylib"
    shutil.copyfile(ROOT / old["native_rank"]["path"], native)
    inherited = verify(old["native_rank"], native)
    units = {label: old_packet(label) for label in (REGRESSION, FINNISH, NULL, *LARGER)}
    old_stage2 = read(OLD / "STAGE2.json")
    expected = old["inputs"]["initial_cnf"] | {
        NULL: old_stage2["units"][NULL]["arms"]["ranked"]["snapshot"]["base_cnf"]}
    results, jobs = {}, []
    for label in (REGRESSION, FINNISH, NULL):
        unit = units[label]
        dest = WORK / "run" / f"{label}.preflight.json"
        jobs.append((label, dest, (f"base-{label}", 240, (
            "preflight", path(unit, "packet"), path(unit, "root"),
            path(unit, "answer") if label != NULL else "-", dest))))
    for batch in (jobs[:2], jobs[2:]):
        timings = run_group([entry[2] for entry in batch])
        for label, dest, spec in batch:
            check_child(timings[spec[0]])
            observed = read(dest)
            if observed["counts"] != expected[label]:
                raise AssertionError((label, observed["counts"], expected[label]))
            results[label] = dict(observed, timing=timings[spec[0]])
    output = WORK / "run" / "suffix-check.json"
    timing = run("suffix-check", 60, "suffix", path(units[FINNISH], "packet"),
                 path(units[NULL], "packet"), output)
    check_child(timing)
    stamp("STAGE0", status="PASS", units=units, formulas=results,
          pinned_historical_files=list(checked.values()), previous_freeze=pin(OLD / "FREEZE.json"),
          native=inherited, suffix=dict(read(output), timing=timing),
          digest_scope="The archived freeze records input and source hashes plus exact initial counts. "
                       "Two independent current builds also hash every clause in emission order.")


def build_checks():
    from rr1697_rank import BINARY, SOURCE, native_source

    begin("STAGE1_BUILD")
    SOURCE.write_text(native_source())
    compile_timing = run("compile-filter", 100, "compile", SOURCE, "-o", BINARY)
    check_child(compile_timing)
    output = WORK / "run" / "tiny-audit.json"
    audit_timing = run("audit-tiny", 240, "audit", output)
    check_child(audit_timing)
    stamp("AUDIT", status="PASS", compile=compile_timing, audit=audit_timing,
          generated_native=pin(SOURCE), native=pin(BINARY), tiny=read(output))


def freeze_checks():
    from rr1697_windows import (BEFORE, LEVELS, PROBE_BATCH, RELEASE_CONFLICTS,
                                RELEASE_DECISIONS, RELEASE_ROW_SECONDS, SOUND_CONFLICTS,
                                SOUND_DECISIONS, SOUND_ROW_SECONDS, WIDTH, WINDOWS)

    earlier = read(OUT / "STAGE0.json")
    audit = read(OUT / "AUDIT.json")
    assert earlier["status"] == audit["status"] == "PASS"
    old_fit = read(OLD / "STAGE1.json")["units"] | read(OLD / "STAGE2.json")["units"]
    soft = {}
    for label in (REGRESSION, FINNISH, NULL):
        spec = old_fit[label]["smoother"]["soft"]
        source = ROOT / verify(spec)["path"]
        target = WORK / "inputs" / source.name
        shutil.copyfile(source, target)
        soft[label] = dict(staged=verify(spec, target), original=spec)
    stamp("FREEZE", status="FROZEN",
          code=[pin(p) for p in sorted((ROOT / "scripts").glob("rr1697_*"))],
          archived_freeze=earlier["previous_freeze"], audit=pin(OUT / "AUDIT.json"),
          native=audit["native"], generated_native=audit["generated_native"],
          units=earlier["units"], cached_soft=soft,
          windows=dict(width=WIDTH, maximum_per_row=WINDOWS, preceding=BEFORE,
                       scope="Supplied-letter sightings with a following known emission. "
                             "Rank by repeated glyphs spanning the sighting, prefer early and diverse windows. "
                             "Use a shared reset only at offset zero. Other starts are arbitrary permutations."),
          sound=dict(description="Full legal menus for all other observed rows. Direct fixed-neighbour "
                                 "arc proofs and limited exact SAT. A failed assumption core bans any legal "
                                 "row containing the core. UNKNOWN stays. Re-rank all legal survivors "
                                 "in original order to replenish the cut.",
                     row_awake_seconds=SOUND_ROW_SECONDS, shard_awake_seconds=SOUND_CAP,
                     batches=2, candidates_per_batch=PROBE_BATCH, max_single_arc_probes=24,
                     conflicts=SOUND_CONFLICTS, decisions=SOUND_DECISIONS),
          release=dict(description="Freeze each companion row at its post-refutation top two without pins. "
                                   "Test successive target levels via disjunctions. Widen only on UNSAT. "
                                   "Release never forbids a move. Drop the initial pin on a released row.",
                       levels=list(LEVELS), row_awake_seconds=RELEASE_ROW_SECONDS,
                       shard_awake_seconds=RELEASE_CAP, conflicts=RELEASE_CONFLICTS,
                       decisions=RELEASE_DECISIONS),
          budgets=dict(hard_awake_seconds=12600, pilot_per_case_awake_seconds=PILOT_CAP,
                       stage2_search_awake_seconds=list(STAGE2_CAPS),
                       stage3_search_awake_seconds=list(STAGE3_CAPS), stage3_min_remaining_awake_seconds=4500,
                       max_workers=2, child_threads=1, child_rss_limit_bytes=5 << 30, disk_floor_bytes=6 << 30,
                       stage2_search_excludes_prepass_and_uses_pinned_1694_soft_tables=True),
          acceptance="A legal full-deck key re-encrypts every one of the nine messages and independently "
                     "decrypts all supplied letters. Seal before comparing the outcome with planted letters and names.",
          power_gate="Both rows 3 and 20 must contain their planted move in the starting finite cut "
                     "at level 128 or smaller. At most half of the variable rows may be released.",
          stage2_gate="Require the 43 English regression first. Finnish certification with a silent "
                      "or unresolved suffix shuffle qualifies. A shuffle certificate fails Stage 2.",
          commands=["python -B scripts/rr1697_run.py preflight",
                    "python -B scripts/rr1697_run.py build-checks",
                    "python -B scripts/rr1697_run.py freeze",
                    "python -B scripts/rr1697_run.py benchmark"])


def frozen():
    manifest = OUT / "FREEZE.json"
    freeze = read(manifest)
    free_disk()
    committed = subprocess.check_output(["git", "show", f"HEAD:{manifest.relative_to(ROOT)}"], cwd=ROOT)
    assert committed == manifest.read_bytes(), "Commit the freeze before running the pilot"
    old = read(OLD / "FREEZE.json")
    current_engine = [*old["code"], *old["inputs"]["source_code"], old["native_sat"]]
    for spec in (*freeze["code"], freeze["archived_freeze"], freeze["audit"],
                 freeze["native"], freeze["generated_native"], *current_engine):
        verify(spec)
    for spec in freeze["cached_soft"].values():
        verify(spec["staged"])
    for unit in freeze["units"].values():
        for field in ("packet", "root"):
            verify(unit[field])
    return freeze


def soft_table(freeze, label):
    cached = freeze["cached_soft"].get(label)
    if cached:
        return ROOT / cached["staged"]["path"], None
    soft = WORK / "run" / f"{label}.soft.npz"
    info = WORK / "run" / f"{label}.smoother.json"
    timing = run(f"smooth-{label}", 132, "smooth", path(freeze["units"][label], "packet"), soft, info)
    check_child(timing)
    return soft, dict(pin=pin(soft), timing=timing, details=read(info))


def check_shards(label, action, packet, input_path, cap):
    jobs = []
    for shard in range(2):
        output = WORK / "run" / f"{label}.{action}-{shard}.json"
        spec = (f"{action}-{label}-{shard}", cap, (action, packet, input_path, output, shard))
        jobs.append((output, spec))
    timings = run_group([spec for _, spec in jobs])
    rows = {}
    for output, spec in jobs:
        check_child(timings[spec[0]])
        shard = read(output)
        assert shard["status"] == "DONE" and not rows.keys() & shard["rows"].keys()
        rows.update(shard["rows"])
    return rows, list(timings.values())


def pass_case(freeze, label):
    unit = freeze["units"][label]
    started = awake()
    begin(f"PASS_{label}")
    packet = path(unit, "packet")
    soft, fit = soft_table(freeze, label)
    sound, sound_times = check_shards(label, "sound", packet, soft, SOUND_CAP)
    sound_path = WORK / "run" / f"{label}.sound.json"
    write(sound_path, sound)
    empty = [int(x) for x, row in sound.items() if row["survivors"] == 0]
    if empty:
        release = {x: dict(level=2, checks=[], reason="SOUND_WINDOW_UNSAT") for x in sound}
        release_times = []
    else:
        release, release_times = check_shards(label, "release", packet, sound_path, RELEASE_CAP)
    filtered = WORK / "run" / f"{label}.filtered.json"
    assert release.keys() == sound.keys()
    write(filtered, dict(sound=sound, release=release))
    elapsed = awake() - started
    if elapsed > PILOT_CAP:
        raise TimeoutError(f"{label} window pass exceeded {PILOT_CAP} awake seconds")
    proofs = {x: {field: row[field] for field in ("windows", "patterns")} for x, row in sound.items()}
    stamp(f"PROOFS_{label}", status="SEALED", rows=proofs, filtered_artifact=pin(filtered),
          elapsed_seconds=elapsed, soft=pin(soft), source=unit["packet"])

    # The evaluator sees the answer only once both passes and their digest exist.
    grade_path = WORK / "run" / f"{label}.pass-grade.json"
    answer = ROOT / verify(unit["answer"])["path"] if "answer" in unit else "-"
    grade_timing = run(f"grade-{label}", 90, "grade", packet, soft, filtered, answer, grade_path)
    check_child(grade_timing)
    grades = read(grade_path)
    ruled_out = grades.get("refuted_planted_rows", [])
    released = sorted(int(x) for x, row in release.items() if row["level"] != 2)
    pilot = stamp(f"PASS_{label}", status="SOUND_ERROR" if ruled_out else "DONE",
                  elapsed_seconds=elapsed, moves_refuted=sum(row["refuted"] for row in sound.values()),
                  direct_moves_refuted=sum(row["direct_refuted"] for row in sound.values()),
                  window_status="UNSAT" if empty else "SURVIVING_MOVES", empty_rows=empty,
                  rows_released=released, variable_rows=len(sound), replay_and_grade=grades,
                  pass_cpu_seconds=sum(t["cpu_seconds"] for t in sound_times + release_times)
                                   + (fit["timing"]["cpu_seconds"] if fit else 0),
                  work_by_row={x: {k: v for k, v in row.items() if k not in (
                      "windows", "ranking", "patterns", "old_first")} | dict(release=release[x])
                      for x, row in sound.items()},
                  timings=dict(sound=sound_times, release=release_times, grading=grade_timing, smoother=fit))
    if ruled_out:
        raise AssertionError(f"Sound window check rejected a planted move on rows {ruled_out}")
    return pilot, soft, filtered


def search_spec(freeze, label, prepass, cap):
    unit = freeze["units"][label]
    _, soft, filtered = prepass
    output = WORK / "run" / f"{label}.search.json"
    def args(start):
        return ("search", path(unit, "packet"), path(unit, "root"), soft, filtered, output,
                start + cap - .4, os.getpid())
    return output, (f"search-{label}", cap, args)


def seal_search(freeze, label, output, timing):
    from wt1694_solver import stock

    raw = read(output) or {}
    key = raw.pop("certificate", None)
    outcome = ("MEMORY" if timing["watchdog"] == "memory" else
               "TIME_CAP" if timing["watchdog"] == "time" else
               "ERROR" if timing["returncode"] else raw.get("status", "ERROR"))
    unit = freeze["units"][label]
    replayed = None
    if outcome == "CERTIFIED":
        case = stock.load_case(path(unit, "packet"))
        try:
            assert len(stock.replay(case.packet(), key)) == 1027
            replayed = 9
        except (AssertionError, TypeError, ValueError, IndexError, KeyError):
            outcome = "REPLAY_ERROR"
    note = stamp(f"SEAL_{label}", status=outcome, timing=timing, snapshot=raw,
                 candidate_file=pin(output) if output.exists() else None,
                 independently_replayed_messages=replayed)
    if outcome == "CERTIFIED" and "answer" in unit:
        truth = read(ROOT / verify(unit["answer"])["path"])
        hit = lambda a, b: sum(x == y for x, y in zip(a, b, strict=True))
        note["grade"] = dict(letters_correct=sum(hit(a, b) for a, b in zip(
            key["plaintext"], truth["plaintext"], strict=True)), names_correct=hit(key["q"], truth["q"]),
            names_total=len(truth["q"]), moves_correct=hit(key["T"], truth["T"]))
    return note


def search_group(freeze, plans):
    jobs = {label: search_spec(freeze, label, prepass, cap) for label, prepass, cap in plans}
    timings = run_group([spec for _, spec in jobs.values()])
    return {label: seal_search(freeze, label, output, timings[spec[0]])
            for label, (output, spec) in jobs.items()}


def run_stage3(freeze):
    begin("STAGE3")
    pilots = {label: pass_case(freeze, label) for label in LARGER}
    due = remaining() - CLOSEOUT - 10
    if due <= 0:
        raise TimeoutError("Stage 3 pilots reached the hard-limit closeout reserve")
    caps = dict(zip(LARGER, STAGE3_CAPS, strict=True))
    results = search_group(freeze, [(x, pilots[x], min(caps[x], due)) for x in LARGER])
    stamp("STAGE3", status="REPORT_ONLY", results=results)
    stamp("LONGJOB_PROPOSAL", status="FOR_LANE_3_REVIEW", runs=[
        dict(label=x, command=["python", "-B", "scripts/rr1697_run.py", "report-unit", x],
             input_pins=freeze["units"][x], soft=pin(pilots[x][1]), pilot=pin(pilots[x][2]),
             search_awake_seconds=caps[x], memory_pilot_bytes=results[x]["timing"]["peak_rss_bytes"],
             outcome=results[x]["status"], workers=1) for x in LARGER],
          frozen_protocol=pin(OUT / "FREEZE.json"), rss_limit_bytes=5 << 30)


def benchmark():
    freeze = frozen()
    begin("STAGE1")
    try:
        pilots = {label: pass_case(freeze, label) for label in (REGRESSION, FINNISH, NULL)}
    except AssertionError as error:
        stamp("STAGE1", status="ABORTED", reason=str(error))
        stamp("STAGE2", status="SKIPPED", reason="Pilot correctness check failed")
        stamp("STAGE3", status="SKIPPED", reason="Pilot correctness check failed")
        raise
    finn = pilots[FINNISH][0]
    grades = {x: finn["replay_and_grade"]["plant"][x] for x in ("3", "20")}
    passed = (all(row["reachable"] and row["start_level"] is not None for row in grades.values())
              and 2 * len(finn["rows_released"]) <= finn["variable_rows"])
    stamp("STAGE1", status="PASS" if passed else "POWER_GATE_FAIL", decisive_rows=grades,
          rows_released=finn["rows_released"], variable_rows=finn["variable_rows"],
          receipts=[pin(OUT / f"PASS_{x}.json") for x in pilots])
    if not passed:
        for stage in ("STAGE2", "STAGE3"):
            stamp(stage, status="SKIPPED", reason="Stage 1 power gate failed")
        return

    begin("STAGE2")
    results = search_group(freeze, [(REGRESSION, pilots[REGRESSION], STAGE2_CAPS[0])])
    if results[REGRESSION]["status"] != "CERTIFIED":
        stamp("STAGE2", status="REGRESSION_FAIL", results=results)
        stamp("STAGE3", status="SKIPPED", reason="43 English did not certify")
        return
    for label, cap in zip((FINNISH, NULL), STAGE2_CAPS[1:], strict=True):
        results.update(search_group(freeze, [(label, pilots[label], cap)]))
        stamp("STAGE2_CHECKPOINT", status=results[label]["status"], label=label, results=results)
    success = results[FINNISH]["status"] == "CERTIFIED" and results[NULL]["status"] in ("UNSAT", "TIME_CAP")
    stamp("STAGE2", status="PASS" if success else "FAIL", results=results)
    if not success or remaining() < 4500:
        stamp("STAGE3", status="SKIPPED", reason="Stage 2 did not qualify" if not success
              else "Under 75 awake minutes remained")
        return
    run_stage3(freeze)


def report_unit(label):
    global REPORT_DEADLINE

    freeze = frozen()
    soft = WORK / "run" / f"{label}.soft.npz"
    filtered = WORK / "run" / f"{label}.filtered.json"
    proposal = read(OUT / "LONGJOB_PROPOSAL.json")
    record = next(run for run in proposal["runs"] if run["label"] == label)
    verify(record["soft"], soft)
    verify(record["pilot"], filtered)
    output, spec = search_spec(freeze, label, (None, soft, filtered), record["search_awake_seconds"])
    output = output.with_name(f"{label}.report-{os.getpid()}.json")
    _, cap, args = spec
    REPORT_DEADLINE = awake() + cap + CLOSEOUT + 60
    name = f"report-{label}-{os.getpid()}"
    def report_args(start):
        command = list(args(start))
        command[5] = output
        return command
    timing = run_group([(name, cap, report_args)])[name]
    print(read(output).get("status"), timing, flush=True)


def main():
    environment(WORK / "tmp")
    for name in ("inputs", "evaluator", "run"):
        (WORK / name).mkdir(exist_ok=True)
    for sig in (signal.SIGINT, signal.SIGTERM, signal.SIGHUP):
        signal.signal(sig, throw_interrupt)
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("preflight", "build-checks", "freeze", "benchmark", "report-unit"))
    parser.add_argument("unit", nargs="?", choices=LARGER)
    args = parser.parse_args()
    dispatch = dict(preflight=preflight, **{"build-checks": build_checks},
                    freeze=freeze_checks, benchmark=benchmark)
    if args.action == "report-unit":
        if args.unit is None:
            parser.error("report-unit requires a case")
        report_unit(args.unit)
    else:
        dispatch[args.action]()


if __name__ == "__main__":
    main()
