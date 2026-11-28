"""Preregister, draw and run the step 2013 puzzle checks."""
from collections import Counter
from datetime import datetime, timezone
from hashlib import sha256
from itertools import product
import os
from pathlib import Path
import signal
import subprocess
import sys
from statistics import median
from time import CLOCK_UPTIME_RAW, clock_gettime, process_time, sleep
from unittest.mock import patch

import pysat

import wl2011_cases as builder
from wl2011_engine import PREFIX_BUDGETS, RUNGS, branch, membership, second_check
from wl2011_model import Encoding, closure_conflict
from wl2011_replay import audit_word, ladder, verify
from wl2011_run import binary_pins
from wl2011_runtime import pin, read, write
from wi2013_model import (
    CONFIRM_CPU, MOVE, PREMISES, PROBE_CPU, QUERY_CPU, SOLVE_CPU, WEAK_EYE_CPU,
    count_spaces, law_free, prior_counts, probe, project, stretch_list, trimmed_geometry,
)

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/windowimply_2013_20261128"
WORK = OUT / "generated"
OLD = ROOT / "results/windowlegal_2011_20261128"
START = OUT / "START.json"
FREEZE = OUT / "FREEZE.json"
PLANTS = {"EN1": "E", "EN2": "E", "FI1": "F", "FI2": "F"}
CONTROLS = ("W4-EN1", "shuffle-EN1")
DRAW_ATTEMPTS = 16
THREADS = ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "VECLIB_MAXIMUM_THREADS", "NUMEXPR_NUM_THREADS")


def check_clock(reserve=0):
    start = read(START)
    elapsed = clock_gettime(CLOCK_UPTIME_RAW) - start["conservative_uptime_origin"]
    if elapsed + reserve >= start["hard_awake_seconds"]:
        raise TimeoutError(f"Measured awake cap reached at {elapsed:.3f} s")
    return elapsed


def check_disk():
    from shutil import disk_usage
    free = disk_usage(OUT).free
    if free < 6 * 2**30:
        raise OSError(f"Free disk below 6 GiB: {free} bytes")
    return free


def receipt(name, **fields):
    row = dict(utc=datetime.now(timezone.utc).isoformat(),
               awake_seconds=round(check_clock(), 3), **fields)
    write(OUT / f"{name}.json", row)
    print(name, row.get("status", ""), row["awake_seconds"], flush=True)
    return row


def git(*args):
    return subprocess.check_output(["git", "-c", "pack.threads=1", *args], cwd=ROOT,
                                   timeout=55).strip()


def fresh_seed(label, attempt=0):
    if attempt:
        label = f"retry-{attempt}/{label}"
    return int.from_bytes(sha256(f"WINDOWIMPLY2013/v1/{label}".encode()).digest()[:8], "big")


def seed_table():
    return {label: [{kind: fresh_seed(name, attempt) for kind, name in {
        "source": f"source/fresh/{label.rsplit('-', 1)[-1]}",
        "fork": f"source/fork-colors/fresh/{label.rsplit('-', 1)[-1]}",
        "bank": f"{label}/bank", "moves": f"{label}/moves",
        "conditional_move": f"{label}/conditional-space", "shuffle": label,
    }.items()} for attempt in range(DRAW_ATTEMPTS)] for label in (*PLANTS, *CONTROLS)}


def load_eye(windows):
    return project(read(OLD / "EYE_WINDOWS.json"), windows)


def intake():
    receipt("STAGE0_START", status="START", free_bytes=check_disk())
    frozen = read(OLD / "FREEZE.json")
    draws = read(OLD / "DRAWS.json")["cases"]
    binary = binary_pins()
    assert binary == frozen["native_binary_sha256"] and pysat.__version__ == frozen["pysat"]
    for path, expected in frozen["source_pins"].items():
        assert pin(ROOT / path) == expected, path
    assert pin(OLD / "EYE_LAYOUT.json") == frozen["eye_window_geometry"]
    assert pin(OLD / "EYE_WINDOWS.json") == read(OLD / "EYE_ACCESS.json")["packet"]
    assert read(OLD / "EYE_ACCESS.json")["source"] == frozen["eye_glyph_commitment"]
    assert read(OLD / "EYE_RESULTS.json")["status"] == "COMPLETE"
    for edition, expected in frozen["protocol"]["books"].items():
        assert pin(builder.book_path(edition)) == expected, edition
    for label, expected in frozen["protocol"]["seeds"].items():
        edition = label.rsplit("-", 1)[-1]
        names = {"source": f"source/fresh/{edition}", "fork": f"source/fork-colors/fresh/{edition}",
                 "bank": f"{label}/bank", "moves": f"{label}/moves",
                 "conditional_move": f"{label}/conditional-space", "shuffle": label}
        assert {k: builder.seed(v) for k, v in names.items()} == expected, label
        for key, seed_kind in (("source_seed", "source"), ("bank_seed", "bank"),
                               ("move_seed", "moves"), ("seed", "shuffle")):
            if key in draws[label]:
                assert draws[label][key] == expected[seed_kind], (label, key)

    layout = read(OLD / "EYE_LAYOUT.json")
    eye = read(OLD / "EYE_WINDOWS.json")
    for field in ("lengths", "n", "opening_pairs", "windows"):
        assert layout[field] == eye[field], field
    original_audit = law_free(eye, eye["windows"])
    four_glyph_geometry = [[i, s + 4, j, t + 4, w - 8] for i, s, j, t, w in eye["windows"]]
    four_glyph_audit = law_free(eye, four_glyph_geometry)
    windows, extra_removals, trim_audit = trimmed_geometry(eye)
    assert trim_audit["injective"]
    trimmed = layout | {"windows": windows}
    pairs = {(i, s + d, j, t + d) for i, s, j, t, width in windows for d in range(width)}
    trimmed_eye = project(eye, windows)
    audits = {}
    books = None
    for label in PLANTS:
        old_packet = OLD / "generated" / label / "packet.json"
        old_witness = old_packet.with_name("witness.json")
        if old_packet.exists() and old_witness.exists():
            packet, truth = read(old_packet), read(old_witness)
            assert pin(old_packet) == draws[label]["packet"], label
            provenance = "saved step 2011 packet"
        else:
            books = books or builder.load_books()
            with patch.object(builder, "check_clock", check_clock):
                text, detail = builder.draw_source(layout, books[label], f"fresh/{label}",
                                                   builder.source_parts(layout))
                packet, truth, _ = builder.draw(layout, "A", label, text, detail)
            assert json_pin(packet) == draws[label]["packet"], label
            provenance = "regenerated step 2011 packet"
        packet = project(packet, windows)
        audit = law_free(packet, windows)
        assert audit["injective"], label
        assert verify(packet, windows, truth, *MOVE, 12), label
        entries, cells, distinct = audit_word(packet, truth)
        audits[label] = dict(provenance=provenance, audit=audit, checked_entries=entries,
                             paired_cells_with_multiplicity=cells, distinct_arrows_per_map=distinct)

    eye_closure = closure_conflict(trimmed_eye, list(enumerate(windows, 1)))
    assert eye_closure is None
    tiny_priors = 0
    for width in range(11):
        for limit in range(1, 6):
            direct = Counter(bits.count("1") for row in product("01", repeat=width)
                             if "11" not in (bits := "".join(row)) and "0" * (limit + 1) not in bits)
            assert prior_counts(width, limit) == dict(direct)
            tiny_priors += 1
    receipt("STAGE0", status="PASS", prior_count_toy_checks=tiny_priors, frozen_sources=len(frozen["source_pins"]),
            native_binaries=binary, audited_seed_groups=len(frozen["protocol"]["seeds"]),
            eye_packet_pin=pin(OLD / "EYE_WINDOWS.json"), old_freeze_pin=pin(OLD / "FREEZE.json"),
            original_audit=original_audit, four_glyph_audit=four_glyph_audit, trimmed_audit=trim_audit,
            trimmed_chart_closure_conflict=bool(eye_closure), extra_removals=extra_removals,
            layout=trimmed, unique_aligned_pairs=len(pairs), legacy_practice=audits)


def json_pin(data):
    import json
    content = (json.dumps(data, indent=2, sort_keys=True) + "\n").encode()
    return {"bytes": len(content), "sha256": sha256(content).hexdigest()}


def freeze():
    check_clock()
    assert not FREEZE.exists()
    intake_result = read(OUT / "STAGE0.json")
    layout = intake_result["layout"]
    assert intake_result["status"] == "PASS" and len(layout["windows"]) == RUNGS[-1]
    stretches = stretch_list(layout)
    receipt("FREEZE", status="PREREGISTERED_BEFORE_FRESH_DRAW",
            source_pins={path: pin(ROOT / path) for path in (
                "scripts/wi2013_model.py", "scripts/wi2013_run.py",
                "results/windowimply_2013_20261128/STAGE0.json",
                "results/windowlegal_2011_20261128/FREEZE.json",
                "results/windowlegal_2011_20261128/EYE_WINDOWS.json")},
            binary_pins=binary_pins(), layout=layout, layout_paired_cells=intake_result["unique_aligned_pairs"],
            seeds=seed_table(), seed_rule="First 64 bits of SHA-256 of WINDOWIMPLY2013/v1/<label>. "
                                         "Fallbacks prefix the label with retry-<zero-based index>/.",
            draw_rule="Use the first draw that passes all law-free checks. Retry source and key "
                      "on a plant, key only for W4. The shuffle preserves the donor projection.",
            variant_A=MOVE, plant_premises=PLANTS, word_limits=PREMISES,
            controls={"W4-EN1": "Matched W4 draw on EN1 source",
                      "shuffle-EN1": "Count-preserving shuffle of EN1 outside visible cells"},
            ladder=ladder(layout), rungs=RUNGS, prefix_budget_fractions=PREFIX_BUDGETS,
            plant_cpu=SOLVE_CPU, eye_cpu=SOLVE_CPU, weak_eye_cpu=WEAK_EYE_CPU,
            probe_cpu=PROBE_CPU, single_assumption_cpu=QUERY_CPU,
            confirmation_cpu=CONFIRM_CPU, maximum_workers=2,
            probes=stretches, prior_counts={name: [prior_counts(b - a, k) for _, a, b in stretches]
                                            for name, k in PREMISES.items()},
            probe_method="Half-open body clocks. Cut the fork-to-start words at every used fork and "
                         "window start. Visit both extrema in list order. Give each unfinished side "
                         "an equal share of remaining CPU, capped at 90 seconds per assumption. "
                         "An unfinished endpoint keeps its prior. A bit score sums local binary "
                         "schedule-count log ratios; no joint entropy claim.",
            gates={"P1": "At least three full-window SAT results with checked physical replay.",
                   "P2": "Every range contains planted truth and the median plant marginal sum is at least five bits."},
            eye_release="Only the archived trimmed relabellings and opening constraints, one "
                        "feasibility run per E/F premise. With P1 failure, 600 CPU s and only "
                        "confirmed UNSAT counts. With P1 pass, 1,200 CPU s and probe only after "
                        "SAT and P2 pass. No letter readers, decoding or Eye witness output.")


def checked_freeze():
    frozen = read(FREEZE)
    name = FREEZE.relative_to(ROOT)
    rev = git("rev-parse", "refs/remotes/origin/main").decode()
    assert git("show", f"{rev}:{name}") == FREEZE.read_bytes().strip(), "Push the freeze first"
    for path, expected in frozen["source_pins"].items():
        assert pin(ROOT / path) == expected, path
    assert binary_pins() == frozen["binary_pins"]
    assert frozen["seeds"] == seed_table()
    return frozen, rev


def source(layout, parts, books, label, attempt):
    with patch.object(builder, "seed", lambda key: fresh_seed(key, attempt)):
        return builder.draw_source(layout, books[label], f"fresh/{label}", parts, PREMISES[PLANTS[label]])


def draw_inputs(frozen, controls=False):
    layout = frozen["layout"]
    books, parts = builder.load_books(), builder.source_parts(layout)
    donor = read(OUT / "PACKETS.json")["cases"]["EN1"] if controls else None
    labels = CONTROLS if controls else PLANTS
    rows = {}
    with patch.object(builder, "check_clock", check_clock):
        for label in labels:
            edition = label.rsplit("-", 1)[-1]
            law = label.split("-", 1)[0] if controls else "A"
            limit = PREMISES[PLANTS[edition]]
            rejected = []
            for attempt in range(DRAW_ATTEMPTS):
                check_clock()
                if law == "shuffle":
                    with patch.object(builder, "seed", fresh_seed):
                        full, truth, info = builder.shuffle(layout, donor["packet"], label)
                else:
                    source_attempt = donor["source_attempt"] if controls else attempt
                    text, detail = source(layout, parts, books, edition, source_attempt)
                    if controls:
                        assert detail["source_seed"] == donor["detail"]["source_seed"]
                    with patch.object(builder, "seed", lambda key: fresh_seed(key, attempt)):
                        full, truth, info = builder.draw(layout, law, label, text, detail)
                packet = project(full, layout["windows"])
                audit = law_free(packet, packet["windows"])
                closure = closure_conflict(packet, list(enumerate(packet["windows"], 1)))
                if audit["injective"] and closure is None:
                    break
                rejected.append({"attempt": attempt, "law_free": audit, "closure_conflict": closure})
                assert law != "shuffle", "The preserved projection must pass the donor checks"
            else:
                raise ValueError(f"Exhausted preregistered draws for {label}")
            write(WORK / f"{label}-input.json", packet)
            if law == "shuffle":
                assert packet == project(donor["packet"], layout["windows"])
            if law == "A":
                assert verify(packet, packet["windows"], truth, *MOVE, limit)
                audit_word(packet, truth)
                member = membership(packet, truth, MOVE, limit)
                write(WORK / f"{label}-truth.json", truth)
            else:
                member, truth, source_attempt = None, None, donor["source_attempt"]
            rows[label] = dict(packet=full, projected_pin=json_pin(packet), detail=info,
                               law_free=audit, closure_conflict=False, truth=truth, membership=member,
                               draw_attempt=attempt, source_attempt=source_attempt, rejected=rejected)
    return rows


def run_branch(packet, limit, cap, progress):
    original = Encoding.solve
    cpu_start = process_time()
    profile = []

    def measured(enc, deadline, assumptions=()):
        before = process_time()
        row = dict(rung=len(enc.charts), solve_start_cpu=before - cpu_start,
                   build_cpu=before - cpu_start - sum(a["total_rung_cpu"] for a in profile),
                   **enc.shape())
        profile.append(row)
        write(progress, {"rungs": profile})
        status, witness, refinements = original(enc, deadline, assumptions)
        row.update(status=status, solve_cpu_seconds=process_time() - before, refinements=refinements,
                   total_rung_cpu=process_time() - cpu_start - sum(a["total_rung_cpu"] for a in profile[:-1]))
        write(progress, {"rungs": profile})
        return status, witness, refinements

    signal.setitimer(signal.ITIMER_PROF, cap - 0.05)
    try:
        with patch.object(Encoding, "solve", measured), patch("wl2011_engine.check_clock", check_clock):
            result, witness = branch(packet, MOVE, limit, cap - 0.45)
    finally:
        signal.setitimer(signal.ITIMER_PROF, 0)
    result["cpu_cap"] = cap
    result["measured_profile"] = profile
    return result, witness


def worker(kind, label, premise, cap):
    check_clock(25)
    check_disk()
    limit, cap = PREMISES[premise], int(cap)
    name = f"{kind}-{label}"
    output = WORK / f"{name}.json"
    progress = WORK / f"{name}-progress.json"
    frozen = read(FREEZE)
    if label.startswith("Eye-"):
        packet = load_eye(frozen["layout"]["windows"])
    else:
        packet = read(WORK / f"{label}-input.json")
    if kind in ("pilot", "eye"):
        result, witness = run_branch(packet, limit, cap, progress)
        result.update(premise=premise, checked_full_witness=False)
        if witness is not None:
            assert verify(packet, packet["windows"], witness, *MOVE, limit)
            audit_word(packet, witness)
            result["checked_full_witness"] = True
            if kind == "pilot" or cap == SOLVE_CPU and read(OUT / "STAGE2.json")["p2_passed"]:
                write(WORK / f"{name}-model.json", witness)
        write(output, result)
    elif kind == "probe":
        known = WORK / f"{'eye' if label.startswith('Eye-') else 'pilot'}-{label}-model.json"
        if label == CONTROLS[1]:
            known = WORK / "pilot-EN1-model.json"
        witness = read(known) if known.exists() else None
        truth = read(WORK / f"{label}-truth.json") if label in PLANTS else None

        def checkpoint(rows, queries):
            write(progress, dict(ranges=rows, queries=queries, cpu_seconds=process_time()))

        deadline = process_time() + cap - 0.75
        signal.setitimer(signal.ITIMER_PROF, cap - 0.05)
        try:
            result = probe(packet, frozen["probes"], limit, witness, truth, deadline, checkpoint)
        finally:
            signal.setitimer(signal.ITIMER_PROF, 0)
        write(output, result | {"premise": premise, "cpu_cap": cap})
    elif kind == "confirm":
        initial = read(WORK / f"eye-{label}.json")
        before = process_time()
        signal.setitimer(signal.ITIMER_PROF, cap - 0.05)
        try:
            result = second_check(packet, MOVE, limit, initial, cap - 0.45)
        finally:
            signal.setitimer(signal.ITIMER_PROF, 0)
        core = [packet["windows"][i - 1] for i in result["core"]]
        result["law_free"] = law_free(packet, core)
        result["cpu_seconds"] = process_time() - before
        write(output, result | {"premise": premise, "cpu_cap": cap, "status": "COMPLETE"})
    else:
        raise ValueError(kind)


def run_jobs(kind, jobs):
    queue = iter(jobs)
    active, results = {}, {}
    env = os.environ | {var: "1" for var in THREADS} | {
        "PYTHONDONTWRITEBYTECODE": "1", "TMPDIR": str(WORK / "tmp")}
    try:
        while True:
            while len(active) < 2 and (job := next(queue, None)) is not None:
                label, premise, cap = job
                check_clock(45)
                check_disk()
                name = f"{kind}-{label}"
                path = WORK / f"{name}.json"
                assert not path.exists(), f"Unexpected previous result: {name}"
                with path.with_suffix(".log").open("w") as log:
                    child = subprocess.Popen([sys.executable, "-B", __file__, "worker",
                                              kind, label, premise, str(cap)],
                                             cwd=ROOT, env=env, stdout=log, stderr=log)
                active[label] = (child, path, premise, cap)
            if not active:
                return results
            check_clock(30)
            for label, (child, path, premise, cap) in list(active.items()):
                pid, result, usage = os.wait4(child.pid, os.WNOHANG)
                if not pid:
                    continue
                code = child.returncode = os.waitstatus_to_exitcode(result)
                cpu = usage.ru_utime + usage.ru_stime
                if code == 0:
                    row = read(path)
                elif code == -signal.SIGPROF:
                    progress = path.with_name(f"{path.stem}-progress.json")
                    partial = read(progress) if progress.exists() else {}
                    row = dict(status="CAPPED", premise=premise, cpu_cap=cap, method="CPU timer",
                               progress=partial, cpu_seconds=cap)
                    if kind in ("pilot", "eye"):
                        profile = partial.get("rungs", [])
                        if profile and "status" not in profile[-1]:
                            profile[-1].update(status="CAPPED", solve_cpu_seconds=max(
                                0.0, cap - profile[-1]["solve_start_cpu"]))
                        row.update(deepest_rung=profile[-1]["rung"] if profile else 0,
                                   measured_profile=profile)
                else:
                    raise RuntimeError(f"{path.stem} exited {code}: {path.with_suffix('.log').read_text()[-2400:]}")
                results[label] = row | {"child_cpu_seconds": cpu}
                write(WORK / f"{kind}-checkpoint.json", results)
                print(f"{kind} {label} {row['status']} ({cpu:.3f} process CPU s)", flush=True)
                del active[label]
            if active:
                sleep(2)
    finally:
        for child, _, _, _ in active.values():
            if child.poll() is None:
                child.terminate()
        for child, _, _, _ in active.values():
            try:
                child.wait(timeout=5)
            except subprocess.TimeoutExpired:
                child.kill()
                child.wait()


def pilot():
    check_clock(50)
    frozen, rev = checked_freeze()
    assert not (OUT / "PACKETS.json").exists()
    receipt("STAGE1_START", status="START", pushed_freeze=rev, free_bytes=check_disk())
    rows = draw_inputs(frozen)
    receipt("PACKETS", status="FROZEN_PRACTICE_PACKETS", cases=rows)
    results = run_jobs("pilot", [(label, premise, SOLVE_CPU) for label, premise in PLANTS.items()])
    assert all(row["status"] != "UNSAT" for row in results.values()), "The planted truth is feasible"
    solved = sum(row["status"] == "SAT" and row["checked_full_witness"] for row in results.values())
    receipt("STAGE1", status="COMPLETE", p1_passed=solved >= 3, solved=solved, cases=results)


def implications():
    check_clock(45)
    pilot_result = read(OUT / "STAGE1.json")
    if not pilot_result["p1_passed"]:
        receipt("STAGE2", status="SKIPPED_P1_FAILED", p2_passed=False, cases={})
        return
    frozen, _ = checked_freeze()
    receipt("STAGE2_START", status="START", free_bytes=check_disk())
    controls = draw_inputs(frozen, controls=True)
    receipt("CONTROL_PACKETS", status="FROZEN_MATCHED_CONTROLS", cases=controls)
    labels = [label for label, row in pilot_result["cases"].items() if row["status"] == "SAT"]
    results = run_jobs("probe", [(label, PLANTS.get(label, "E"), PROBE_CPU)
                                 for label in (*labels, *CONTROLS)])
    truth_checks, scores = 0, []
    for label in labels:
        row = results[label]
        truth = read(WORK / f"{label}-truth.json")
        ranges = row.get("ranges", row.get("progress", {}).get("ranges", []))
        by_stretch = {tuple(item["stretch"]): item["bounds"] for item in ranges}
        limit = PREMISES[PLANTS[label]]
        for stretch in frozen["probes"]:
            _, a, b = stretch
            prior = prior_counts(b - a, limit)
            lo, hi = by_stretch.get(tuple(stretch), [min(prior), max(prior)])
            assert lo <= count_spaces(truth, stretch) <= hi
            truth_checks += 1
        scores.append(sum(item["bits"] for item in ranges))
    score = median(scores)
    receipt("STAGE2", status="COMPLETE", p2_passed=score >= 5, truth_checks=truth_checks,
            plant_count=len(labels), median_plant_marginal_bits=score, cases=results)


def eyes():
    check_clock(50)
    frozen, rev = checked_freeze()
    p1 = read(OUT / "STAGE1.json")["p1_passed"]
    p2 = read(OUT / "STAGE2.json")["p2_passed"]
    cap = SOLVE_CPU if p1 else WEAK_EYE_CPU
    packet = load_eye(frozen["layout"]["windows"])
    receipt("STAGE3_START", status="START", cpu_cap=cap, pushed_freeze=rev,
            free_bytes=check_disk(), trimmed_eye_pin=json_pin(packet))
    results = run_jobs("eye", [(f"Eye-{p}", p, cap) for p in PREMISES])
    confirm = [label for label, row in results.items() if row["status"] == "UNSAT"]
    audit = run_jobs("confirm", [(label, label[-1], CONFIRM_CPU) for label in confirm])
    eligible = [label for label, row in results.items() if p1 and p2 and row["status"] == "SAT"]
    probe_results = run_jobs("probe", [(label, label[-1], PROBE_CPU) for label in eligible])
    for label, result in results.items():
        if result["status"] == "UNSAT":
            result["confirmation"] = audit[label]
        if not p1:
            result["credited_verdict"] = "UNSAT" if audit.get(label, {}).get("confirmed") else "NONE"
        if label in probe_results:
            result["implications"] = probe_results[label]
        (WORK / f"eye-{label}-model.json").unlink(missing_ok=True)
    receipt("STAGE3", status="COMPLETE", only_unsat_eligible=not p1,
            cpu_cap=cap, cases=results)


if __name__ == "__main__":
    action, *args = sys.argv[1:]
    {"intake": intake, "freeze": freeze, "pilot": pilot, "implications": implications,
     "eyes": eyes, "worker": worker}[action](*args)
