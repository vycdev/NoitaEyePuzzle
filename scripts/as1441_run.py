"""Reproduce and run the fixed scheduling comparison on revealed Noita practice puzzles."""
import argparse
from hashlib import sha256
from itertools import permutations, zip_longest
from pathlib import Path
import shutil
import subprocess
import sys

from lb1394_common import GIB, ROOT, awake, load, pin, rows, utc, verify_pin, write
from pt1436_gate import need, physical
import pt1436_practice as practice
import pt1436_watch as watch

WORK = ROOT / "generated/as1441"
OUT = ROOT / "results/agesched_1441_20261119"
PREVIOUS = ROOT / "results/pass716to38_1436_20261118"
ORIGINAL = ROOT / "generated/nc1393/fast"
BINARY = WORK / "fast"
PLAN = OUT / "PROTOCOL.json"
PARENT = "ec50eabd0"
MODES = ("OFF", "AGE", "LDS", "RANDOM")
HARD_CASES = ("EN_c", "en1")
FI0_CAP = 2100
GIB_RSS = 4 * GIB
GRADING_RESERVE = 360
PILOT_CAP = 600

watch.WORK, watch.OUT = WORK, OUT


def run_path(tag, suffix=""):
    return WORK / "runs" / f"{tag}.json{suffix}"


def committed(path, revision):
    return subprocess.check_output(["git", "show", f"{revision}:{path.relative_to(ROOT)}"],
                                   timeout=15)


def setup():
    for directory in (OUT, WORK, *(WORK / name for name in ("inputs", "runs", "cache", "tmp"))):
        directory.mkdir(parents=True, exist_ok=True)
    (WORK / ".gitignore").write_text("*\n")
    if not (OUT / "START.json").exists():
        write(OUT / "START.json", dict(utc=utc(), start_awake=awake(),
              first_free_bytes=shutil.disk_usage(ROOT).free, workers=2, hard_seconds=watch.HARD,
              rss_limit_bytes=GIB_RSS, disk_floor_bytes=6 * GIB))
    watch.setup()


def historical_plan():
    path = PREVIOUS / "PROTOCOL.json"
    need(path.read_bytes() == committed(path, PARENT), "1436 frozen protocol differs")
    return load(path)


def verified(spec):
    return ROOT / verify_pin(spec)["path"]


def packet(tag, spec, cap, *, enum_limit=0, tracked=True):
    source = verified(spec)
    lines = source.read_text().splitlines()
    header = lines[0].split()
    header[3:5] = [str(cap), str(enum_limit)]
    lines[0] = " ".join(header)
    if not tracked:
        _, *options = lines[-1].split()
        lines[-1] = " ".join(("-", *options))
    path = WORK / "inputs" / f"{tag}.txt"
    path.write_text("\n".join(lines) + "\n")
    return path


def frozen_replay():
    watch.checkpoint("STAGE0_START")
    plan = historical_plan()
    base = PREVIOUS / "PROTOCOL.json"
    pins = [pin(base)]
    for spec in [*plan["assets"].values(), *plan["scripts"], plan["selector"]["guard"],
                 plan["selector"]["r2"], plan["engine_freeze"]]:
        pins.append(verify_pin(spec))
    for case in plan["cases"].values():
        for key in ("source", "input", "witness", "tracker"):
            if case[key]:
                pins.append(verify_pin(case[key]))
    for spec in load(verified(plan["engine_freeze"]))["code"]:
        pins.append(verify_pin(spec))
    original_build = load(ROOT / "results/nodecost2_1393_20261117/BUILD_fast.json")
    pins.extend(verify_pin(spec) for spec in (original_build["source"], original_build["binary"],
                                             *original_build["headers"]))
    verify_pin(plan["engine"], ORIGINAL)
    history = load(PREVIOUS / "STAGE2.json")["results"]
    for case in (*HARD_CASES, practice.NULL):
        pins.append(verify_pin(history[case]["input"]))
    write(OUT / "STAGE0_PINS.json", dict(freeze=PARENT, pins=pins,
          replay_reference=pin(PREVIOUS / "STAGE2.json")))
    tag = "replay_EN_c"
    inp = packet(tag, history["EN_c"]["input"], 300)
    timing = watch.children([(tag, [ORIGINAL, inp, run_path(tag)], 318)])[tag]
    native = result(tag, timing)
    trace = run_path(tag, ".expansions.jsonl")
    observed = None
    for row in rows(trace):
        if row["truth"]:
            observed = {key: row[key] for key in ("node", "depth")}
    old = history["EN_c"]["trace"]["last_truth_expansion"]
    expected = {key: old[key] for key in ("node", "depth")}
    passed = (observed == expected and native["status"] == "CAPPED" and
              native["elapsed_seconds"] >= 300 and native["frontier_cap"] == 3911)
    watch.checkpoint("STAGE0", passed=passed, expected=expected, observed=observed, timing=timing,
                     input=pin(inp), trace=pin(trace), native={key: native[key] for key in
                     ("status", "expanded", "elapsed_seconds", "frontier_cap")})
    need(passed, "Frozen EN_c trace prefix differs")


def build():
    need(load(OUT / "STAGE0.json")["passed"], "Frozen EN_c replay must pass before building")
    watch.checkpoint("STAGE1_START")
    previous_path = ROOT / "results/nodecost2_1393_20261117/BUILD_fast.json"
    previous = load(previous_path)
    parent = [verify_pin(spec) for spec in (previous["source"], previous["binary"],
                                          *previous["headers"])]
    evaluator = ROOT / "scripts/mc1383_eval.h"
    need(evaluator.read_bytes() == committed(evaluator, PARENT), "1436 evaluator header differs")
    parent.append(pin(evaluator))
    source, patch = WORK / "fast.cpp", ROOT / "scripts/as1441_solver.patch"
    patch_call = ["patch", "-s", "-o", source.with_suffix(".tmp"),
                  ROOT / previous["source"]["path"], "-i", patch]
    patched = watch.children([("patch", patch_call, 15)])["patch"]
    need(patched.get("returncode") == 0 and not patched.get("watchdog"), "Source patch failed")
    source.with_suffix(".tmp").replace(source)
    command = ["clang++", "-O3", "-std=c++17", "-Wno-deprecated-declarations", "-I",
               ROOT / "scripts", source, "-o", BINARY]
    timing = watch.children([("build", command, 60)])["build"]
    need(timing.get("returncode") == 0 and not timing.get("watchdog"), "Native build failed")
    watch.checkpoint("BUILD", timing=timing, argv=list(map(str, command)), patched=patched,
                     parent_receipt=pin(previous_path), parent=parent,
                     artifacts=[pin(p) for p in (source, BINARY,
                         ROOT / "scripts/as1441_order.h", patch)])


def result(tag, timing):
    need(timing.get("returncode") == 0 and not timing.get("watchdog"),
         f"{tag} did not complete: {timing}")
    return load(run_path(tag))


def toy():
    watch.checkpoint("TOY_START")
    n, alphabet = 7, 3
    identity = list(range(n))
    readers = [n * x // alphabet for x in range(alphabet)]
    q = (2, 4, 1, 6, 3, 0, 5)
    plaintext = (1, 2, 0, 2, 1)
    ct = [q[(readers[x] + t) % n] for t, x in enumerate(plaintext)]
    crib = [plaintext[0], -1, -1, -1, -1]
    assets = historical_plan()["assets"]
    tracker = WORK / "inputs/toy.trace_key.txt"
    tracker.write_text("\n".join(" ".join(map(str, line)) for line in (q, *([identity] * alphabet)))
                       + "\n")
    expected = set()
    for candidate in permutations(identity):
        slots = [(candidate.index(y) - t) % n for t, y in enumerate(ct)]
        if slots[0] == readers[crib[0]] and all(slot in readers for slot in slots):
            expected.add(bytes(readers.index(slot) for slot in slots))
    need(len(expected) > 1, "Toy must have multiple certified answers")
    packets = {}
    for observed in (False, True):
        fields = [[n, alphabet, 4, 35, 0, 1441, 0], [-1] * n, *([identity] * alphabet),
                  [1, 0, 1], [0, readers[crib[0]], ct[0]], [0], [1], [len(ct)], ct, crib,
                  [verified(assets["lm_en.bin"])], [0], ["-"], [verified(assets["S_en.bin"])],
                  [0], [tracker if observed else "-", 0, "frequent"]]
        inp = WORK / "inputs" / f"toy_{int(observed)}.txt"
        inp.write_text("\n".join(" ".join(map(str, line)) for line in fields) + "\n")
        packets[observed] = inp
    tags = {(mode, observed): f"toy_{mode}_{int(observed)}"
            for mode in MODES for observed in packets}
    timings = watch.children([(tag, [BINARY, packets[observed], run_path(tag), "--schedule", mode], 45)
                              for (mode, observed), tag in tags.items()])
    summaries = {}
    for (mode, observed), tag in tags.items():
        native = result(tag, timings[tag])
        need(native["status"] == "ALL" and native["beam_pruned"] == 0,
             f"{tag} did not exhaust the toy")
        actual = set()
        for item in rows(run_path(tag, ".texts.jsonl")):
            witness = item["witness"]
            body, = witness["plaintext"]
            need(witness["T"] == [identity] * alphabet and sorted(witness["q"]) == identity and
                 [witness["q"][(readers[x]+t) % n] for t, x in enumerate(body)] == ct and
                 body[0] == crib[0], f"{tag} failed independent physical replay")
            actual.add(bytes(body))
        need(actual == expected and native["distinct_texts"] == len(expected),
             f"{tag} exhaustive certificate set differs from brute force")
        obs = load(run_path(tag, ".observation.json"))
        if observed:
            need(obs["sequence_sha256"] == summaries[f"toy_{mode}_0"]["sequence_sha256"],
                 f"{mode} expansion order changed with observer")
        summaries[tag] = dict(certificates=len(actual), expanded=native["expanded"], timing=timings[tag],
                              sequence_sha256=obs["sequence_sha256"], status=native["status"])
        schedule_path = run_path(tag, ".schedule.json")
        if schedule_path.is_file():
            summaries[tag]["schedule"] = load(schedule_path)
    need(all(summaries[f"toy_{mode}_0"]["schedule"]["side_pops"] ==
             summaries[f"toy_{mode}_0"]["expanded"] // 4 > 0 for mode in ("AGE", "RANDOM")),
         "Toy did not exercise all fourth-expansion rules")
    need(summaries["toy_LDS_0"]["schedule"]["discrepancy_budget"] > 0,
         "Toy did not reach a nonzero discrepancy budget")
    watch.checkpoint("TOY", passed=True, brute_force_decks=5040, certificates=len(expected),
                     digests=sorted(sha256(text).hexdigest() for text in expected),
                     inputs=[pin(path) for path in (*packets.values(), tracker)], results=summaries)


def run_jobs(stage, entries):
    plan = historical_plan()
    jobs, calls = {}, []
    for tag, case, mode, cap in entries:
        spec = plan["cases"][case]
        inp = packet(tag, spec["input"], cap)
        jobs[tag] = dict(case=case, mode=mode, cap=cap, input=pin(inp), spec=spec)
        calls.append((tag, [BINARY, inp, run_path(tag), "--schedule", mode], cap + 18))
    watch.checkpoint(f"{stage}_START", jobs=[dict(tag=tag, case=case, mode=mode, budget=cap)
                                            for tag, case, mode, cap in entries])
    write(WORK / f"{stage}_jobs.json", jobs)
    timings = watch.children(calls)
    for tag, timing in timings.items():
        jobs[tag]["timing"] = timing
    write(WORK / f"{stage}_jobs.json", jobs)
    watch.checkpoint(f"{stage}_NATIVE", timings=timings)
    return jobs


def grade_one(stage, tag):
    jobs = load(WORK / f"{stage}_jobs.json")
    job = jobs[tag]
    practice.path = run_path
    practice.recover_witnesses = recovered_witnesses
    report = practice.grade(tag, job["case"], job["spec"], job["cap"], practice.BASE_WIDTH,
                            job["timing"], historical_plan()["selector"])
    schedule_path = run_path(tag, ".schedule.json")
    schedule = load(schedule_path) if schedule_path.is_file() else {}
    if report.get("elapsed_seconds"):
        report["nodes_per_second"] = report["expanded"] / report["elapsed_seconds"]
    report.update(schedule=schedule, mode=job["mode"], input=job["input"])
    if (stage == "PANEL" and job["case"] in HARD_CASES and not report.get("success")
            and report.get("trace") and report["trace"]["state"] != "pruned"):
        stall = load(PLAN)["pilot"]["last_queued"][job["case"]]
        report["post_stall_priority"] = priority_diagnostic(tag, job["mode"], stall)
    write(run_path(tag, ".grade.json"), report)


def priority_diagnostic(tag, mode, stall):
    depths = {}
    for row in rows(run_path(tag, ".expansions.jsonl")):
        depth, rank = row["truth_depth"], row["truth_rank"]
        if depth < stall or rank < 1:
            continue
        tally = depths.setdefault(depth, dict(outscored=0, tied_or_best=0, unknown=0))
        # On ordinary turns the popped score is the native best. On side turns
        # a strictly greater popped score proves there was a better contender.
        if row["priority"] > row["truth_priority"]:
            tally["outscored"] += 1
        elif rank == 1 or (mode in ("AGE", "RANDOM") and row["node"] % 4 != 0):
            tally["tied_or_best"] += 1
        else:
            tally["unknown"] += 1
    return depths


def needs_audit(tag, job):
    if job["timing"].get("returncode") != 0 or job["timing"].get("watchdog"):
        return 0
    metadata = [row for row in rows(run_path(tag, ".certificates.jsonl"))
                if row["seconds"] <= job["cap"]]
    if not metadata or load(run_path(tag))["distinct_texts"] <= 1000:
        return 0
    retained = {row["rank"] for row in rows(run_path(tag, ".texts.jsonl"))}
    top = sorted(metadata, key=lambda row: (-row["S"], row["rank"]))[:20]
    target = job["spec"]["witness"]
    exact = (sha256(physical(load(verified(target)), load(verified(job["spec"]["source"])))).hexdigest()
             if target else None)
    if any(row["rank"] not in retained for row in top) or (
            exact is not None and any(row["rank"] not in retained for row in metadata) and
            not any(row["text_sha256"] == exact and row["rank"] in retained for row in metadata)):
        return max(row["rank"] for row in metadata)
    return 0


def recovered_witnesses(tag, case, native, width, cap, original):
    """Give the unchanged 1436 grader only witnesses matching primary ordinals."""
    audit_tag = f"audit_{tag}"
    child = WORK / "runs" / f"{audit_tag}.child.json"
    if not child.is_file():
        return {}, dict(status="No audit child receipt")
    timing = load(child)
    if timing.get("returncode") != 0 or timing.get("watchdog"):
        return {}, dict(timing=timing, status="Audit interrupted")
    streams = zip(rows(run_path(audit_tag, ".certificates.jsonl")),
                  rows(run_path(audit_tag, ".alltexts.jsonl")), strict=True)
    recovered = {}
    for meta, item in streams:
        rank = meta["rank"]
        need(rank == len(recovered)+1 and rank <= len(original) and all(
             meta[key] == original[rank-1][key] for key in ("rank", "S", "old4", "text_sha256")),
             f"{audit_tag} diverged at certificate {rank}")
        recovered[rank] = item["witness"]
    return recovered, dict(timing=timing, matched=len(recovered), expected=len(original),
                           primary_expanded=native["expanded"])


def grade_jobs(stage, jobs):
    calls = []
    for tag, job in jobs.items():
        through = needs_audit(tag, job)
        if through:
            audit = f"audit_{tag}"
            inp = packet(audit, job["spec"]["input"], job["cap"], enum_limit=through, tracked=False)
            calls.append((audit, [BINARY, inp, run_path(audit), "--schedule", job["mode"],
                                  "--retain-all"], job["cap"] + 18))
    if calls:
        watch.checkpoint(f"{stage}_AUDIT_START", tags=[tag for tag, _, _ in calls])
        watch.children(calls)
    calls = [(f"grade_{tag}", [sys.executable, "-B", Path(__file__), "grade", stage, tag], 180)
             for tag in jobs]
    timings = watch.children(calls)
    reports = {}
    for tag, job in jobs.items():
        timing = timings[f"grade_{tag}"]
        if timing.get("returncode") == 0 and not timing.get("watchdog"):
            report = load(run_path(tag, ".grade.json"))
        else:
            report = dict(status="GRADE_INCOMPLETE", timing=timing, case=job["case"],
                          mode=job["mode"], budget=job["cap"], success=False)
        reports[tag] = report
    return reports


def controls():
    need(load(OUT / "TOY.json")["passed"], "The exhaustive toy must pass before fi0")
    entries = [(f"fi0_{mode}", "fi0", mode, FI0_CAP) for mode in MODES]
    jobs = run_jobs("FI0", entries)
    checks = grade_jobs("FI0", jobs)
    old = load(PREVIOUS / "STAGE1.json")["results"]["fi0"]
    off = checks["fi0_OFF"]
    actual = off.get("C1")
    byte_match = False
    if actual:
        verify_pin(old["C1"]["witness"], ROOT / actual["witness"]["path"])
        byte_match = True
    unchanged = (off.get("status") == old["status"] and off.get("expanded") == old["expanded"] and
                 off.get("certificates") == old["certificates"] and
                 (off.get("trace") or {}).get("sequence_sha256") == old["trace"]["sequence_sha256"])
    exhausted = {job["mode"]: job.get("status") in ("ALL", "BEAM_EXHAUSTED")
                 and bool(job.get("C1")) and job["C1"]["correct"] == 1027 for job in checks.values()}
    watch.checkpoint("FI0", results=checks, historical_certificate=old["C1"]["witness"],
                     off_certificate_bytes_match=byte_match, off_full_trace_matches=unchanged,
                     exhausted_and_exact=exhausted)
    need(byte_match, "OFF did not reproduce the 1436 fi0 selected witness bytes")


def freeze():
    watch.checkpoint("FREEZE_START")
    historical = historical_plan()
    prior = load(PREVIOUS / "STAGE2.json")["results"]
    fi0 = load(OUT / "FI0.json")
    need(fi0["off_certificate_bytes_match"], "OFF selected witness must match before pilot")
    old_fi0 = load(PREVIOUS / "STAGE1.json")["results"]["fi0"]
    check_witness = ROOT / fi0["results"]["fi0_OFF"]["C1"]["witness"]["path"]
    need(check_witness.read_bytes() == verified(old_fi0["C1"]["witness"]).read_bytes(),
         "OFF selected witness bytes differ")
    old_trace, = (spec for spec in old_fi0["files"] if spec["path"].endswith(".expansions.jsonl"))
    prefix_length = 0
    with verified(old_trace).open("rb") as old, run_path("fi0_OFF", ".expansions.jsonl").open("rb") as new:
        for first, second in zip_longest(old, new):
            if second is None:
                break
            # A timed interruption can leave the final buffered trace row unfinished.
            if not second.endswith(b"\n"):
                break
            need(first == second, f"OFF trace differs at complete record {prefix_length + 1}")
            prefix_length += 1
    need(prefix_length > 0, "OFF trace is empty")
    watch.checkpoint("OFF_TRACE", complete_matching_records=prefix_length,
                     historical_trace=old_trace, run_trace=pin(run_path("fi0_OFF", ".expansions.jsonl")))
    preflight = [pin(OUT / name) for name in ("START.json", "STAGE0_PINS.json", "STAGE0.json",
                                              "BUILD.json", "TOY.json", "FI0.json", "OFF_TRACE.json")]
    build = load(OUT / "BUILD.json")
    pins = [*preflight, *build["parent"], *build["artifacts"], pin(Path(__file__)),
            pin(PREVIOUS / "PROTOCOL.json")]
    for spec in pins:
        verify_pin(spec)
    write(PLAN, dict(
        status="FROZEN_BEFORE_PILOT", pins=pins,
        reader="L1249 known readers; card names, initial deck and move tables unknown",
        cases=historical["cases"], selector=historical["selector"],
        width=dict(nominal=20000, effective=3911), random_seed=1441,
        fi0_control=dict(seconds=FI0_CAP,
                         repeat=("After the full panel, if the awake clock permits a longer run, "
                                 "repeat each capped fi0 exposure unchanged with the largest "
                                 "available cap under the closeout and grading reserves. "
                                 "The repeat has no role in the pilot or panel decision.")),
        schedules=dict(
            OFF="Native best-first with native tie-breaking.",
            AGE="Every fourth expansion takes the oldest live insertion, others use native order.",
            LDS=("Complete retained discrepancy bands 0, 1, 2, and onward using native priority "
                 "within each band. Count one for each viable child after the first viable child "
                 "in native generation order. Keep deferred states in the same beam with native "
                 "eviction. Keep the certificate pool across passes."),
            RANDOM="Every fourth expansion takes a uniform live frontier member; others use native order."),
        pilot=dict(cases=list(HARD_CASES), modes=["AGE", "LDS"], seconds=PILOT_CAP,
                   last_expanded={case: prior[case]["trace"]["last_truth_expansion"]["depth"]
                                  for case in HARD_CASES},
                   last_queued={case: prior[case]["trace"]["last_visible"]["depth"]
                                for case in HARD_CASES},
                   loss=("If neither schedule expands a compatible state deeper than its "
                         "case's 1436 queued depth, the pilot fails and AGE runs in the panel."),
                   pick=("Otherwise maximize the sum of the deepest compatible popped depth "
                         "on the two cases, then sum of in-budget distinct certificates, then AGE.")),
        panel=dict(
            seconds={case: 2400 if case in HARD_CASES else 1200
                     for case in (*practice.CASES, practice.NULL)},
            random_controls={case: 1200 for case in HARD_CASES},
            drop_order=["RANDOM en1", "RANDOM EN_c", "cut EN_a and fi0 to 600 seconds"],
            rule=historical["criteria"]),
        accounting=dict(cap_inclusive=True, solver_workers=2, disk_floor_bytes=6*GIB,
                        watchdog_rss_bytes=GIB_RSS, hard_awake_seconds=watch.HARD,
                        closeout_seconds=watch.CLOSEOUT, grading_reserve_seconds=GRADING_RESERVE),
        scope="Previously revealed synthetic practice only. The observer supplies diagnostics only.",
    ))
    watch.checkpoint("FREEZE_READY", protocol=pin(PLAN))


def published_plan():
    need(PLAN.read_bytes() == committed(PLAN, "origin/main"),
         "Commit and push the freeze before running the pilot or panel")
    plan = load(PLAN)
    for spec in plan["pins"]:
        verify_pin(spec)
    historical = historical_plan()
    need(plan["cases"] == historical["cases"] and plan["selector"] == historical["selector"],
         "Practice framing or selector differs from the 1436 freeze")
    for spec in [*historical["assets"].values(), *historical["scripts"], plan["selector"]["r2"],
                 plan["selector"]["guard"]]:
        verify_pin(spec)
    return plan


def pilot():
    plan = published_plan()["pilot"]
    entries = [(f"pilot_{mode}_{case}", case, mode, plan["seconds"])
               for mode in plan["modes"] for case in plan["cases"]]
    jobs = run_jobs("PILOT", entries)
    reports = {}
    for tag, job in jobs.items():
        timing = job["timing"]
        report = {key: job[key] for key in ("case", "mode", "input", "timing", "cap")}
        if timing.get("returncode") == 0 and not timing.get("watchdog"):
            native = result(tag, timing)
            need(native["frontier_cap"] == 3911, f"{tag} effective width changed")
            schedule = load(run_path(tag, ".schedule.json"))
            trace = practice_trace(tag, native)
            report.update(status=native["status"], expanded=native["expanded"],
                          nodes_per_second=native["expanded"] / native["elapsed_seconds"],
                          beam_pruned=native["beam_pruned"], frontier_peak=native["frontier_peak"],
                          certificates=sum(row["seconds"] <= job["cap"]
                                           for row in rows(run_path(tag, ".certificates.jsonl"))),
                          depth=schedule["deepest_planted"], schedule=schedule, trace=trace)
        else:
            report.update(status="CHILD_INCOMPLETE", certificates=0, depth=-1)
        reports[tag] = report
    totals = {mode: dict(depth=sum(row["depth"] for row in reports.values() if row["mode"] == mode),
                         certificates=sum(row["certificates"] for row in reports.values()
                                          if row["mode"] == mode))
              for mode in plan["modes"]}
    advanced = any(row["depth"] > plan["last_queued"][row["case"]] for row in reports.values())
    winner = (max(totals, key=lambda mode: (totals[mode]["depth"], totals[mode]["certificates"],
                                           mode == "AGE")) if advanced else "AGE")
    watch.checkpoint("PILOT", results=reports, totals=totals, passed=advanced, winner=winner)


def practice_trace(tag, native):
    practice.path = run_path
    return practice.trace_grade(tag, native, False)


def panel_entries(plan, winner):
    main, random = plan["seconds"], plan["random_controls"]
    entries = [(f"panel_{case}", case, winner, main[case])
               for case in (*HARD_CASES, practice.NULL, "EN_a", "fi0")]
    entries += [(f"random_{case}", case, "RANDOM", random[case]) for case in HARD_CASES]

    def horizon(current):
        free_at = [0, 0]
        for _, _, _, cap in current:
            index = free_at.index(min(free_at))
            free_at[index] += cap + 18
        return max(free_at)

    remaining = watch.HARD - watch.CLOSEOUT - GRADING_RESERVE - watch.elapsed()
    drops = []
    for drop in plan["drop_order"]:
        if horizon(entries) <= remaining:
            break
        drops.append(drop)
        if drop.startswith("RANDOM "):
            tag = "random_" + drop.split()[1]
            entries = [row for row in entries if row[0] != tag]
        else:
            entries = [(tag, case, mode, 600 if case in ("EN_a", "fi0") else cap)
                       for tag, case, mode, cap in entries]
    # Launch the required null first if an unexpectedly short clock threatens the roster.
    if horizon(entries) > remaining:
        entries.sort(key=lambda row: row[1] != practice.NULL)
    return entries, drops, remaining


def panel():
    plan = published_plan()
    pick = load(OUT / "PILOT.json")
    entries, drops, remaining = panel_entries(plan["panel"], pick["winner"])
    watch.checkpoint("PANEL_PICK", pilot=pin(OUT / "PILOT.json"), mode=pick["winner"],
                     drops=drops, remaining_for_children_seconds=remaining)
    jobs = run_jobs("PANEL", entries)
    reports = grade_jobs("PANEL", jobs)
    for tag, report in reports.items():
        trace = report.get("trace") or {}
        case = report["case"]
        if report.get("success") or case == practice.NULL:
            continue
        deepest = report.get("schedule", {}).get("deepest_planted", -1)
        if trace.get("state") == "pruned":
            report["failing_link"] = "pruning"
        elif report.get("link") in ("selection", "witness audit incomplete", "external watchdog"):
            report["failing_link"] = report["link"]
        elif deepest <= plan["pilot"]["last_expanded"].get(case, -1) and report.get("status") == "CAPPED":
            report["failing_link"] = "still diving"
        elif (priorities := report.get("post_stall_priority")) and all(
                row["outscored"] and not row["tied_or_best"] and not row["unknown"]
                for row in priorities.values()):
            report["failing_link"] = "lower score at every observed post-stall depth"
        elif report.get("status") == "CAPPED":
            report["failing_link"] = "time"
        else:
            report["failing_link"] = report.get("link", "grading incomplete")
    passes = sum(bool(reports[f"panel_{case}"].get("success")) for case in practice.CASES)
    clean = bool(reports[f"panel_{practice.NULL}"].get("null_clean"))
    watch.checkpoint("PANEL", winner=pick["winner"], results=reports, passes=passes,
                     clean_null=clean, ready=passes >= 3 and clean, drops=drops)


def extend_controls():
    published_plan()
    controls = load(OUT / "FI0.json")["results"]
    incomplete = [mode for mode in MODES if controls[f"fi0_{mode}"]["status"] == "CAPPED"]
    cap = int(watch.HARD - watch.CLOSEOUT - GRADING_RESERVE - watch.elapsed()) - 25
    if not incomplete or cap <= FI0_CAP:
        watch.checkpoint("FI0_EXTENSION", results={}, incomplete=incomplete,
                         available_seconds=cap, reason="Clock" if incomplete else "All beams exhausted")
        return
    entries = [(f"fi0_extended_{mode}", "fi0", mode, cap) for mode in incomplete]
    results = grade_jobs("FI0_EXTENSION", run_jobs("FI0_EXTENSION", entries))
    watch.checkpoint("FI0_EXTENSION", results=results, extended=incomplete, cap=cap)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage")
    parser.add_argument("detail", nargs="*")
    args = parser.parse_args()
    setup()
    if args.stage == "grade":
        grade_one(*args.detail)
        return
    stages = dict(replay=frozen_replay, build=build, toy=toy, controls=controls,
                  freeze=freeze, pilot=pilot, panel=panel, extend=extend_controls)
    stages[args.stage]()


if __name__ == "__main__":
    main()
