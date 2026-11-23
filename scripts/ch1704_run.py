"""Supervise the frozen one-worker 57-card practice stages."""

from collections import Counter
import json
from importlib.metadata import version
import os
from pathlib import Path
import shutil
import signal
import subprocess
import sys

from ft1578_runtime import (
    Child, GIB, ROOT, awake, environment, free_disk, pin, read, throw_interrupt, utc, verify, write,
)

WORK = ROOT / "generated/corehit57_1704"
OUT = ROOT / "results/corehit57_1704_20261123"
environment(WORK / "ch1704_tmp")

from ch1704_inputs import (
    BOOK, BOOK_CATALOGUE, BOOK_URL, FRESH, GEOMETRY, LADDER, MAIN, MARGIN_SCALE, PILOTS, PLANTS,
    RANKER, REGRESSION, REPLAYS, SEEDS, options, read_truth, taskfile,
)
from ch1704_native import NATIVE_COPY, NATIVE_LIBRARY, NATIVE_SECONDS
from ch1704_solver import (
    CORE_CHECKS, CORE_NATIVE_SECONDS, CORE_SECONDS, NARROW_SECONDS, SHARED_BUILD_SECONDS,
    SHARED_SECONDS, SIZE_LIMIT, minimum_hit, stock,
)
from rr1702_solver import used_rows
from sc1409_replay_io import text_hash

START = read(OUT / "START.json")
END = START["start_awake"] + START["hard_awake_seconds"]
CLOSEOUT = 150
STAGE2_SECONDS = 2100
PILOT_SECONDS = 900
MAIN_SECONDS = 2400
OPTIONAL_SECONDS = 1200
LABEL83 = "83-fi-full"


def stamp(name, **fields):
    elapsed = round(awake() - START["start_awake"], 3)
    obj = dict(utc=utc(), awake_seconds=elapsed, remaining_seconds=round(END - awake(), 3), **fields)
    write(OUT / f"{name}.json", obj)
    print(name, obj.get("status"), elapsed, flush=True)
    return obj


def begin(n, cap=None, *, from_start=False):
    now = awake()
    deadline = END - CLOSEOUT
    if cap is not None:
        deadline = min(deadline, (START["start_awake"] if from_start else now) + cap)
    stamp(f"STAGE{n}_START", status="CLOCK_CHECKED", deadline_awake=deadline, free_bytes=free_disk())
    return deadline


def child(label, entry, args, deadline, cap, *, bounded=False):
    if awake() >= deadline:
        raise TimeoutError(f"No time left for {label}")
    seconds = min(cap, deadline - awake())
    log = taskfile(label, "log")
    timing = Child(entry, args, log, seconds).wait()
    timing.update(label=label, log=pin(log), entry=entry)
    write(taskfile(label, "timing.json"), timing)
    print(label, round(timing["awake_seconds"], 2), timing["watchdog"], flush=True)
    if timing["peak_sampled_threads"] > 1:
        raise RuntimeError(f"{label} exceeded one worker thread")
    limited = timing["watchdog"] in ("time", "memory")
    if timing["returncode"] and not (limited and bounded):
        raise RuntimeError(f"{label} failed: {log.read_text()[-3500:]}")
    return timing


def prep(tag, action, deadline, cap=180):
    dest = taskfile(tag, "json")
    timing = child(tag, "ch1704_inputs.py", (action, dest), deadline, cap)
    return read(dest), timing


def journal(label):
    path = taskfile(label, "events.jsonl")
    if path.is_file():
        with path.open() as stream:
            return [json.loads(line) for line in stream if line.endswith("\n")]
    return []


def search_case(label, inputs, deadline, cap, *, report_only=False):
    path = taskfile(label, "result.json")
    log = taskfile(label, "events.jsonl")
    args = lambda start: (*inputs, path, log, min(deadline, start + cap) - .8, os.getpid())
    timing = child(f"solve-{label}", "ch1704_solver.py", args, deadline, cap, bounded=True)
    result = read(path) or {}
    events = journal(label)
    closed = [row for row in events if row["status"] == "UNSAT"]
    cores = [frozenset(row["core"]) for row in closed]
    minima = sorted(set(cores) - {x for x in cores if any(y < x for y in cores)},
                    key=lambda x: (len(x), sorted(x)))
    case = stock.load_case(inputs[0])
    rows = tuple(x for x in range(case.a) if x not in case.moves)
    margins = dict(enumerate(read(inputs[2])["margins"]))
    hit = minimum_hit(rows, minima, margins)
    lower = len(hit) if hit is not None else None
    status = result.get("status", "TIME_CAP")
    if status == "RUNNING":
        assert timing["watchdog"] in ("time", "memory")
        status = "MEMORY_CAP" if timing["watchdog"] == "memory" else "TIME_CAP"
    if timing["watchdog"] == "memory":
        status = "MEMORY_CAP"
    verdict_counts = dict(Counter(row["status"] for row in events))
    size_counts = dict(Counter(len(row["freed"]) for row in events))
    sat_events = [row for row in events if row["status"] == "SAT"]
    if status == "CERTIFIED":
        assert result["lower_bound"] == lower
        assert result["certificate"] and len(sat_events) == 1
        assert sat_events[0]["independent"]["messages"] == len(case.crib)
    elif result.get("status") in ("UNRESOLVED", "EXHAUSTED", "TIME_CAP"):
        assert result["lower_bound"] == lower
    elapsed = result.get("seconds") if status == "CERTIFIED" else None
    return dict(label=label, status=("LOWER_BOUND_ONLY" if report_only else status),
                observed_terminal=status, lower_bound=lower, hard_contradiction=hit is None,
                witnessed_minimum_hit=sorted(hit) if hit is not None else None,
                cores_found=len(cores), distinct_cores=len(set(cores)), retained_cores=len(minima),
                retained_core_sample=[sorted(core) for core in minima[:128]],
                core_sizes=dict(Counter(map(len, cores))), sizes_tried=size_counts, verdicts=verdict_counts,
                methods=dict(Counter(row["method"] for row in events)),
                min_calls=sum(row["minimization_checks"] for row in closed),
                certificate_seconds=elapsed if not report_only else None,
                certificate_branch=sat_events[0] if sat_events and not report_only else None,
                inputs=list(map(pin, inputs)), timing=timing,
                journal=pin(log) if log.exists() else None, result=pin(path) if path.exists() else None)


def stage0():
    end = begin(0, START["stage0_seconds"], from_start=True)
    if end <= awake():
        raise TimeoutError("Stage 0 deadline")
    timings = []
    try:
        timings.append(child("build", "ch1704_native.py", ("build",), end, 120))
        assets, timing = prep("stage0-inputs", "archive", end, 300)
        timings.append(timing)
        audit = taskfile("tiny", "json")
        timings.append(child("tiny", "ch1704_checks.py", (audit,), end, 240))
        assert read(audit)["status"] == "PASS"
        packet, root, _ = options("43-en-full")
        reg = search_case(REGRESSION, (packet, root, options(REGRESSION)[2]), end, 450)
        assert reg["status"] == "CERTIFIED", reg
        # Open the keys for round trips in a separate process after this decision.
        stamp("STAGE0_REGRESSION", status="SEALED", trial=reg)
        roundtrips, timing = prep("roundtrips", "roundtrips", end)
        timings.append(timing)
    except (AssertionError, RuntimeError, TimeoutError, OSError) as err:
        stamp("STAGE0", status="FAIL", reason=str(err), timings=timings)
        raise
    stamp("STAGE0", status="PASS", cases=assets, audit=read(audit), prior_pilot=reg,
          roundtrips=roundtrips, timings=timings, native=[pin(NATIVE_LIBRARY), pin(NATIVE_COPY)])


def stage0_native_audit():
    stage = read(OUT / "STAGE0.json")
    assert stage["status"] == "PASS"
    end = min(END - CLOSEOUT, START["start_awake"] + START["stage0_seconds"])
    destination = taskfile("tiny-native", "json")
    try:
        timing = child("tiny-native", "ch1704_checks.py", (destination,), end, 240)
        audit = read(destination)
        assert audit["status"] == "PASS"
    except (AssertionError, RuntimeError, TimeoutError, OSError) as err:
        stamp("STAGE0_NATIVE", status="FAIL", reason=str(err))
        raise
    stamp("STAGE0_NATIVE", status="PASS", independent_audit=audit, timing=timing)


def freeze():
    end = begin(1)
    assert read(OUT / "STAGE0.json")["status"] == "PASS" and awake() < end
    assert read(OUT / "STAGE0_NATIVE.json")["status"] == "PASS"
    sources = [pin(ROOT / "scripts" / name) for name in (
        "ch1704_run.py", "ch1704_solver.py", "ch1704_inputs.py", "ch1704_checks.py",
        "ch1704_native.py", "rr1702_solver.py", "rr1702_inputs.py", "rr1702_checks.py",
        "wt1694_solver.py", "wt1694_rank.cpp", "ck1571_worker.py", "ck1571_transport.py",
        "kn25_1493_eager.py", "w4r1482_paths.py", "dt1568_paths.py", "rx1254_soft.py",
        "nh1266_soft.py", "mb1405_decode.cpp", "tt1298_search.cpp", "ft1578_runtime.py",
        "mb1405_moves.h", "mv1401_matching.h", "mb1405_transport.h", "sc1409_replay_sat.py",
        "sc1409_sat.py", "cg1426_pool.py", "dc1483_lean.py",
        "ds1484_packets.py", "nm1399_run.py", "cs1464_engine.py", "sc1409_replay_io.py",
        "eg1279_generator.py", "eg1279_common.py", "eg1279_priors.py", "tq1283_common.py",
    )]
    import pysolvers
    stamp("FREEZE", status="FROZEN", stage0=pin(OUT / "STAGE0.json"),
          native_audit=pin(OUT / "STAGE0_NATIVE.json"),
          runtime=dict(python=sys.version, packages={name: version(name)
                       for name in ("numpy", "scipy", "python-sat")}, pysolvers=pin(pysolvers.__file__)),
          inputs={k: list(map(pin, options(k))) for k in REPLAYS},
          input83=list(map(pin, options(LABEL83)[:2])), sources=sources,
          assets=list(map(pin, (NATIVE_LIBRARY, NATIVE_COPY, RANKER, GEOMETRY, LADDER, BOOK))),
          search=dict(size_bound=SIZE_LIMIT, core_max_tests=CORE_CHECKS, core_seconds=CORE_SECONDS,
                      native_root_seconds=NATIVE_SECONDS, per_native_sat_minimize=CORE_NATIVE_SECONDS,
                      narrowed_solve_seconds=NARROW_SECONDS, shared_build_seconds=SHARED_BUILD_SECONDS,
                      shared_solve_seconds=SHARED_SECONDS,
                      objective="Minimum cardinality, then minimum sum of quantized top-one minus "
                      "top-two row log scores, then ascending row tuple.",
                      score_scale=MARGIN_SCALE,
                      rules="Assume each variable move equals its start unless freed. Reset names are "
                      "phases only. Use 1702 fixed stretches, inherited full-prefix propagation, "
                      "the reduced 1702 build and then the shared gated build on hard branches. "
                      "Minimize only with certified contradictions. Capped candidates may be set aside "
                      "for a second try and never count as cores.",
                      acceptance="Independent legal forward and backward replay of every complete "
                      "message, including all suffix cells. A cap provides no contradiction."),
          stage2=dict(seconds=STAGE2_SECONDS, max_per_start=PILOT_SECONDS, seeds=SEEDS, starts=PILOTS,
                      book=BOOK_CATALOGUE, mirror=BOOK_URL,
                      source="Archived 1279 P prose projection and L1249 key with floor readers. "
                      "Use PG 10481, distinct from Hirsalassa and Kalevala.",
                      corruptions="Seeded samples of used rows with a distinct rank-three-or-later "
                      "alternative that changes replay by itself. Choose the highest-ranked eligible "
                      "alternative in the frozen top-128 export. Use real smoother reset phases.",
                      gate="At least three of four independent certificates before their 900-second "
                      "caps and the 2,100-second shared deadline; real smoother first choice last "
                      "with remaining time and no gate weight."),
          stage3=dict(order=MAIN, max_per_case=MAIN_SECONDS, matched=True,
                      pairing="The archived 1694 Finnish suffix shuffle, preserving its 899 known "
                      "cells and the full nine-message control framing. Shorten the two Finnish "
                      "slots equally only if the hard deadline would otherwise forbid both.",
                      gate="Finnish certificate and no shuffle certificate."),
          stage4=dict(max_per_case=OPTIONAL_SECONDS, gate="Finnish certificate, silent shuffle and "
                      "at least 40 awake minutes available before closeout."),
          resources=dict(workers=1, threads_per_worker=1, max_rss_bytes=5 * GIB,
                         hard_seconds=START["hard_awake_seconds"], closeout_seconds=CLOSEOUT),
          reads="Search audit hook admits just the exported packet, root, first choice and its own "
          "scratch and output. Evaluator assets are opened only by the generation, round-trip and "
          "post-decision grading paths. No real puzzle input.",
          command="/Users/vycdev/eyeloop/venv/bin/python -B scripts/ch1704_run.py <stage>")


def published():
    path = OUT / "FREEZE.json"
    relative = path.relative_to(ROOT)
    git = lambda *args: subprocess.check_output(["git", *map(str, args)], text=True).strip()
    digest = git("hash-object", relative)
    assert digest == git("rev-parse", f"origin/main:{relative}"), "Freeze missing from origin/main"
    frozen = read(path)
    for spec in [frozen["stage0"], frozen["native_audit"], frozen["runtime"]["pysolvers"], *frozen["sources"], *frozen["assets"], *frozen["input83"],
                 *(p for files in frozen["inputs"].values() for p in files)]:
        verify(spec)
    return git("rev-parse", "origin/main")


def stage1_done():
    commit = published()
    stamp("STAGE1", status="PUBLISHED", origin_main=commit, freeze=pin(OUT / "FREEZE.json"))


def stage2():
    published()
    deadline = begin(2, STAGE2_SECONDS)
    preparations = []
    plant, timing = prep("plant", "plant", deadline)
    preparations.append(timing)
    starts, timing = prep("starts", "starts", deadline, 350)
    preparations.append(timing)
    stamp("PILOT_INPUTS", status="SEALED", plant=plant, **starts)
    trials = []
    for row in [*starts["starts"], dict(starts["real_first"], label=FRESH)]:
        label = row["label"]
        paths = tuple(ROOT / verify(spec)["path"] for spec in row["inputs"])
        if awake() + 2 >= deadline:
            trial = dict(label=label, status="STAGE_DEADLINE")
        else:
            trial = search_case(label, paths, deadline, PILOT_SECONDS)
        trials.append(trial)
        write(taskfile("pilot-progress", "json"), trials)
    scored, real = trials[:4], trials[4]
    passed = sum(r["status"] == "CERTIFIED" for r in scored)
    stamp("STAGE2", status="PASS" if passed >= 3 else "FAIL", pilot_certificates=passed,
          trials=scored, real_first=real, replay=starts["real_first"]["replay"], preparations=preparations,
          decisions_sealed=True)


def stage3():
    published()
    deadline = begin(3)
    if read(OUT / "STAGE2.json")["status"] != "PASS":
        stamp("STAGE3", status="GATED_OFF", reason="Pilot scored fewer than three certificates")
        return
    full = min(MAIN_SECONDS, int((deadline - awake() - 10) / 2))
    trials = []
    for label in MAIN:
        if awake() + 2 >= deadline or full < 1:
            trials.append(dict(label=label, status="HARD_DEADLINE"))
        else:
            cap = full if label != MAIN[-1] else MAIN_SECONDS
            trials.append(search_case(label, options(label), deadline, cap))
        write(taskfile("main-progress", "json"), trials)
    fi, shuffle, _ = trials
    silent = shuffle["status"] not in ("CERTIFIED", "HARD_DEADLINE")
    success = fi["status"] == "CERTIFIED" and silent
    status = ("PASS" if success else "SHUFFLE_KEY" if shuffle["status"] == "CERTIFIED"
              else "INCOMPLETE" if any(t["status"] == "HARD_DEADLINE" for t in trials)
              else "NO_FINNISH_CERTIFICATE")
    stamp("STAGE3", status=status, trials=trials, matched_cap=full, shuffle_silent=silent,
          decisions_sealed=True)


def stage4():
    published()
    deadline = begin(4)
    main = read(OUT / "STAGE3.json")
    if main["status"] != "PASS" or deadline - awake() < 2400:
        stamp("STAGE4", status="GATED_OFF", reason="Requires Finnish certificate, silent shuffle and "
              "40 awake minutes before closeout")
        return
    _, timing = prep("first83", "first83", deadline, 350)
    trial = search_case(LABEL83, options(LABEL83), deadline, OPTIONAL_SECONDS, report_only=True)
    stamp("STAGE4", status="REPORTED", trial=trial, prep=timing, decisions_sealed=True)


def diff(case, truth, key):
    wrong = [x for x in range(case.a) if truth["T"][x] != key["T"][x]]
    used = set(used_rows(case))
    return dict(names_wrong=sum(x != y for x, y in zip(truth["q"], key["q"], strict=True)),
                names_total=case.n, wrong_rows=wrong, used_wrong=[x for x in wrong if x in used],
                used_total=len(used))


def grade_case(label, packet_label, trial=None):
    proposal = read(options(label)[2])
    case = stock.load_case(options(packet_label)[0])
    truth = read_truth(packet_label, case)
    first = diff(case, truth, proposal["guess"])
    attempted = [set(row["freed"]) for row in journal(label)]
    used, any_rows = set(first["used_wrong"]), set(first["wrong_rows"])
    record = dict(first=first, tried_used_wrong_set=used in attempted,
                  tried_all_wrong_set=any_rows in attempted,
                  tried_superset_of_used_wrong=any(used <= selected for selected in attempted))
    if trial and trial["status"] == "CERTIFIED":
        from nm1399_run import physical

        key = read(taskfile(label, "result.json"))["certificate"]
        physical(case.packet(), key, key["plaintext"], case.names, case.moves)
        record["certified"] = dict(diff(case, truth, key),
                                   same_plaintext=key["plaintext"] == truth["plaintext"],
                                   text_sha256=text_hash(key["plaintext"]))
    return record


def grade():
    stage = read(OUT / "STAGE2.json")
    main = read(OUT / "STAGE3.json")
    assert stage["decisions_sealed"] and (main.get("decisions_sealed") or main["status"] == "GATED_OFF")
    trials = {row["label"]: row for row in [*stage["trials"], stage["real_first"], *main.get("trials", [])]}
    starts = read(taskfile("pilot-starts", "evaluator.json"))
    groups = {label: dict(grade_case(label, FRESH, trials[label]), injected=starts[label])
              for label, _, _ in PILOTS}
    groups[FRESH] = grade_case(FRESH, FRESH, trials[FRESH])
    groups[REGRESSION] = grade_case(REGRESSION, "43-en-full", read(OUT / "STAGE0.json")["prior_pilot"])
    if main.get("decisions_sealed"):
        for label in (MAIN[0], MAIN[-1]):
            groups[label] = grade_case(label, label, trials[label])
    stamp("GRADE", status="AFTER_DECISIONS", cases=groups)


def resources():
    timings = [read(p) for p in sorted(WORK.glob("ch1704_*.timing.json"))]
    stamp("RESOURCES", status="REAPED", timings=timings, children=len(timings),
          reaped=sum(t["reaped"] for t in timings), cpu_seconds=sum(t["cpu_seconds"] for t in timings),
          peak_gib=max(t["peak_rss_bytes"] for t in timings) / GIB,
          max_sampled_threads=max(t["peak_sampled_threads"] for t in timings))
    disposable = (".log", ".timing.json", ".tmp", ".prefix", ".observation.json",
                  ".certificates.jsonl", ".expansions.jsonl", ".texts.jsonl",
                  ".result.root.json", ".root.json.root.json", ".native.root.json", ".soft.npz")
    temporary_names = {taskfile(label, "json").name for label in (
        "tiny", "tiny-native", "pilot-progress", "main-progress", "stage0-inputs",
        "roundtrips", "first83", "plant", "starts",
    )}
    temporary_names.update(taskfile(label, "root.json").name for label in ("tiny", "tiny-native"))
    removed, kept = [], []
    for path in sorted(WORK.glob("ch1704_*")):
        if path.is_dir():
            if path.name == "ch1704_tmp":
                shutil.rmtree(path)
            continue
        if path.name.endswith(disposable) or path.name in temporary_names:
            removed.append(pin(path))
            path.unlink()
        else:
            kept.append(pin(path))
    stamp("RETENTION", status="RECORDED", kept=kept, bytes_kept=sum(row["bytes"] for row in kept),
          removed=removed, rebuild="/Users/vycdev/eyeloop/venv/bin/python -B scripts/ch1704_run.py "
          "stage0, stage0_native_audit, freeze, stage1_done, stage2, stage3, stage4, grade, resources")


if __name__ == "__main__":
    signal.signal(signal.SIGTERM, throw_interrupt)
    actions = {x.__name__: x for x in (stage0, stage0_native_audit, freeze, stage1_done, stage2, stage3, stage4, grade, resources)}
    actions[sys.argv[1]]()
