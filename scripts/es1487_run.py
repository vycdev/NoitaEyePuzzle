"""Run the eager-suffix comparison and record compact, synthetic-only receipts."""
from collections import Counter
from pathlib import Path
import subprocess
import sys

from es1487_watch import GIB, Job, OUT, PYTHON, WORK, checkpoint, initialize_clock, setup, supervise

from cl1466_engine import load_case
from ds1484_packets import replay
from lr1434_score import Model, select
from sc1409_replay_io import pin, read, text_hash, verify, write

SOURCE = Path("results/deckstep30_1484_20261119")
REVISION = "9f5c8239c"
PANEL = ("en0", "en1", "fi0", "fi1", "null")
THRESHOLDS = Path("results/deckclause_1483_20261119/PINS.json")
MINIMUM = 1007
CAP_TEXT = 400


def output(label):
    return WORK / "outputs" / f"{label}.json"


def batch(jobs):
    def lane(queue):
        for job in queue:
            print("Starting", job.name, flush=True)
            yield job

    queues = [jobs[i::2] for i in range(min(len(jobs), 2))]
    supervise(**{str(i): lane(queue) for i, queue in enumerate(queues)})
    return {job.name: read(output(job.name + ".timing")) for job in jobs}


def committed(path):
    frozen = subprocess.check_output(["git", "show", f"{REVISION}:{path}"], timeout=25)
    assert frozen == path.read_bytes(), path
    return pin(path)


def freeze():
    inputs, stage2, pilot_seal, rest_seal, pins = [SOURCE / (name + ".json") for name in (
        "INPUTS", "STAGE2", "STAGE2_PILOT_SEAL", "STAGE2_REMAINDER_SEAL", "PINS")]
    sources = [committed(path) for path in (inputs, stage2, pilot_seal, rest_seal, pins,
               Path("scripts/lr1434_score.py"), Path("scripts/w4r1482_paths.py"),
               Path("scripts/ds1484_packets.py"), Path("scripts/ds1484_checks.py"))]
    old = read(pins)
    sources.extend(verify(spec) for spec in old["sources"])
    sources.extend(verify(spec) for spec in old["score_assets"])
    sources.extend(verify(spec) for spec in old["C1"]["code"])
    sources.extend(verify(old["C1"][field]) for field in ("thresholds", "source"))
    sources.extend(verify(old[field]) for field in ("root_export", "root_source"))
    seals = {}
    for path in (pilot_seal, rest_seal):
        seal = read(path)
        seals.update({name.removeprefix("dev30_"): row["root"] for name, row in seal["roots"].items()})
        for label in PANEL:
            item = seal["solver_outputs"].get(f"dev30_clause_{label}")
            if item:
                seals[label + "_archive"] = item["files"][0]
    entries = {}
    for label, entry in read(inputs)["cases"].items():
        entries[label] = {field: verify(entry[field]) if entry[field] else None
                          for field in ("clause", "answer")}
        entries[label].update(root=verify(seals[label]), archived_output=verify(seals[label + "_archive"]))
    return checkpoint("PINS", status="FROZEN", revision=REVISION, clause_commit=old["clause_commit"],
                      files=sources, cases=entries, stage1_seconds=600, stage2_seconds=1200, text_cap=CAP_TEXT,
                      minimum_characters=MINIMUM, workers=2, per_child_rss_limit=4 * GIB, disk_floor=6 * GIB,
                      optional_arm="Only if en1 has zero models and the pilot stop rule has not fired.",
                      pilot_stop="Both miss and en1 has no model or higher cumulative conflict count.")


def check_job(name, cap, *extra):
    return Job(name, cap, lambda _: [PYTHON, "-B", "scripts/es1487_checks.py", name.split("_")[0],
                                     output(name), OUT / "PINS.json", *extra])


def stage0():
    checkpoint("STAGE0_START", status="RUNNING")
    manifest = freeze()["cases"]
    estimate_job = check_job("estimate", 100)
    timing = batch([estimate_job])
    formulas = read(output("estimate"))
    # Use the largest final RSS per emitted clause among the pinned 1484
    # runs as an empirical upper estimate. Include process overhead and all
    # search allocations in the calibration, then check actual RSS separately.
    previous = [read(entry["archived_output"]["path"]) for entry in manifest.values()]
    ratio = max(row["peak_rss_bytes"] / row["current_cnf"]["clauses"] for row in previous)
    estimated_rss = max(c["cnf"]["clauses"] for c in formulas.values()) * ratio
    # Also estimate initial allocation separately to distinguish the load
    # from the headroom for later search. The watchdog bounds actual peaks.
    load_ratio = max(row["initial_peak_rss_bytes"] / row["initial_cnf"]["clauses"] for row in previous)
    estimated_load = max(c["cnf"]["clauses"] for c in formulas.values()) * load_ratio
    arm = "E" if estimated_load <= 2.5 * GIB else "E2"
    del previous
    checkpoint("SIZE", status="ESTIMATED", arm=arm, formulas=formulas, estimated_load_bytes=round(estimated_load),
               historical_load_bytes_per_clause=load_ratio, historical_peak_bytes_per_clause=ratio,
               conservative_search_extrapolation_bytes=round(estimated_rss), timing=timing)
    batch([check_job("toys_" + arm, 300, arm), check_job("wrong_" + arm, 300, arm)])
    batch([check_job("archive_en0", 850, "en0", arm), check_job("archive_fi1", 850, "fi1", arm)])
    stage0_finish()


def stage0_finish():
    arm = read(OUT / "SIZE.json")["arm"]
    names = ("toys_" + arm, "wrong_" + arm, "archive_en0", "archive_fi1")
    times = {name: read(output(name + ".timing")) for name in names}
    checks = {name: read(output(name)) for name in names}
    assert all(row["reaped"] and row["watchdog"] in {None, "time"} for row in times.values())
    remainders = []
    for label in ("en0", "fi1"):
        name = "archive_" + label
        if times[name]["watchdog"] == "time":
            assert checks[name]["status"] == "RUNNING"
            remainders.append(check_job(f"archive_tail_{label}", 1050, label, arm, checks[name]["tested"]))
    if remainders:
        checkpoint("STAGE0_ARCHIVE_RESUME", status="RUNNING", completed_batches=checks)
        retry = batch(remainders)
        assert all(row["reaped"] and row["watchdog"] is None for row in retry.values())
        times.update(retry)
        for name in retry:
            checks[name.replace("_tail", "")] = read(output(name))
    assert Counter(row["n"] for row in checks["toys_" + arm]["cases"]) == {7: 6, 9: 6}
    assert [checks[f"archive_{label}"]["archive_sat"] for label in ("en0", "fi1")] == [346, 400]
    assert all(row["replay_rejections"] == 0 for row in checks.values())
    checkpoint("STAGE0", status="PASS", arm=arm, timing=times, checks=checks,
               historical_fi0_model_note="Use the stage 2 grading-audit totals as the final baseline.")


def run_job(prefix, label, arm, cap, entries):
    entry = entries[label]
    name = f"{prefix}_{label}"
    return Job(name, cap, lambda start: [PYTHON, "-B", "scripts/es1487_engine.py", entry["clause"]["path"],
                                         entry["root"]["path"], output(name), start + cap - .8,
                                         CAP_TEXT, start, arm])


def grade(name, timing, entry):
    path = output(name)
    result = read(path) if path.is_file() else {}
    case = load_case(entry["clause"]["path"])
    packet = case.packet()
    truth = read(entry["answer"]["path"]) if entry["answer"] else None
    reference = replay(packet, truth) if truth else None
    startup = result.get("solver_startup_seconds", 0)
    candidates = [row for row in result.get("certificates", []) if
                  row["seconds"] + startup <= timing["budget_seconds"] and row["peak_rss_bytes"] < 4 * GIB]
    complete = bool(result and timing["reaped"] and (timing["returncode"] == 0 or timing["watchdog"] == "time"))
    assert len(candidates) <= CAP_TEXT
    assert not result.get("replay_rejections", 0)
    texts = [replay(packet, row["witness"]) for row in candidates]
    assert len(set(texts)) == len(texts)
    assert all(text_hash(row["witness"]["plaintext"]) == row["text_sha256"] for row in candidates)
    best = chosen = None
    readable = 0
    if candidates:
        selection, scores = select(Model(case), candidates, read(THRESHOLDS)["scoring_rule"]["thresholds"])
        readable = sum(row["old4"] >= -2.46 for row in scores)
        residuals = [None if reference is None else [i for i, (left, right) in enumerate(zip(text, reference, strict=True))
                                                    if left != right] for text in texts]
        if reference is not None:
            best = len(reference) - min(map(len, residuals))
        index = selection["C1"]
        if index is not None:
            differences = residuals[index]
            chosen = dict(scores[index], exact_messages=9, equivalent=reference is not None,
                          residual_positions=differences,
                          correct=None if differences is None else len(reference) - len(differences))
    build_time = result.get("build_and_root_seconds")
    search_time = result["elapsed"] - build_time if build_time is not None else None
    conflicts = result.get("sat", {}).get("conflicts")
    return dict(status=result.get("status", "BEFORE_SNAPSHOT"), timing=timing,
                output=pin(path) if path.is_file() else None, evaluable=complete,
                first_certificate_seconds=candidates[0]["seconds"] + startup if candidates else None,
                first_model_seconds=result.get("first_model_seconds"), models=result.get("complete_sat_models"),
                replay_rejections=result.get("replay_rejections"), certificates=len(candidates),
                best_correct=best, C1=chosen, readable=readable,
                pass_98=bool(complete and truth and chosen and chosen["correct"] >= MINIMUM),
                null_clean=complete and chosen is None and readable == 0 if truth is None else None,
                conflicts=conflicts, conflict_rate=conflicts / search_time if search_time else None,
                peak_rss_bytes=timing["peak_rss_bytes"], initial_rss_bytes=result.get("initial_peak_rss_bytes"),
                initial_cnf=result.get("initial_cnf"), final_cnf=result.get("current_cnf"),
                topology=result.get("topology"), build_seconds=build_time, search_seconds=search_time)


def panel(prefix, labels, arm, cap, entries):
    jobs = [run_job(prefix, label, arm, cap, entries) for label in labels]
    timing = batch(jobs)
    # Seal the complete set of candidate outputs before opening answers.
    outputs = {name: pin(output(name)) if output(name).is_file() else None for name in timing}
    checkpoint(prefix.upper() + "_SEAL", status="SEALED", outputs=outputs, timing=timing)
    grades = {label: grade(job.name, timing[job.name], entries[label]) for label, job in zip(labels, jobs, strict=True)}
    assert all(grades[label]["output"] == outputs[job.name] for label, job in zip(labels, jobs, strict=True))
    return grades


def baseline(label):
    row = read(SOURCE / "STAGE2.json")["cases"][label]["clause"]
    fields = ("certificates", "first_certificate_seconds", "first_model_seconds", "models", "rejected_models",
              "best_correct", "C1", "conflicts", "peak_rss_bytes", "pass_98", "null_clean", "status")
    return {field: row[field] for field in fields}


def stage1():
    arm = read(OUT / "STAGE0.json")["arm"]
    entries = read(OUT / "PINS.json")["cases"]
    labels = ("fi0", "en1")
    checkpoint("STAGE1_START", status="RUNNING", arm=arm)
    grades = panel("pilot", labels, arm, 600, entries)
    compare = {label: baseline(label) for label in labels}
    en1, fi0 = grades["en1"], grades["fi0"]
    assert all(row["evaluable"] for row in grades.values()), "pilot did not finish under watchdog"
    stop = not (fi0["certificates"] or en1["certificates"] or en1["models"] or
                en1["conflicts"] > compare["en1"]["conflicts"])
    checkpoint("STAGE1", status="STOP_RULE" if stop else "CONTINUE", arm=arm, cases=grades, baseline_1484=compare,
               stop=stop, optional_eligible=not stop and arm == "E" and en1["models"] == 0)
    if stop:
        checkpoint("STAGE2", status="SKIPPED", reason="Stage 1 stop rule", unrun=list(PANEL))
        checkpoint("STAGE3", status="SKIPPED", reason="No passing Stage 2 panel", gate_generated=False)
        checkpoint("STAGE4", status="SKIPPED", reason="No passing Stage 3 gate", long_job_requested=False)


def optional():
    first = read(OUT / "STAGE1.json")
    assert first["optional_eligible"]
    checkpoint("OPTIONAL_START", status="RUNNING", arm="E+P")
    timing = batch([check_job("toys_E+P", 300, "E+P")])
    tests = read(output("toys_E+P"))
    assert len(tests["cases"]) == 12 and tests["replay_rejections"] == 0
    entries = read(OUT / "PINS.json")["cases"]
    grades = panel("prefix_pilot", ("en1",), "E+P", 600, entries)
    new = grades["en1"]
    # Keep the arm with stronger C1 or, if it abstains, better certified text.
    chosen = "E+P" if new["evaluable"] and new["certificates"] else first["arm"]
    checkpoint("OPTIONAL", status="COMPLETE", cases=grades, timing=timing, toys=tests, chosen=chosen)


def stage2():
    first = read(OUT / "STAGE1.json")
    assert not first["stop"]
    path = OUT / "OPTIONAL.json"
    alternate = read(path) if path.is_file() else {}
    arm = alternate.get("chosen", first["arm"])
    checkpoint("STAGE2_START", status="RUNNING", arm=arm)
    entries = read(OUT / "PINS.json")["cases"]
    grades = panel("dev", PANEL, arm, 1200, entries)
    compare = {label: baseline(label) for label in PANEL}
    passed = sum(grades[label]["pass_98"] for label in PANEL[:-1])
    passes = passed >= 3 and grades["null"]["null_clean"]
    first_en0 = grades["en0"]["first_certificate_seconds"]
    checkpoint("STAGE2", status="PASS" if passes else "FAIL", arm=arm, cases=grades, baseline_1484=compare,
               pass_count=passed, null_clean=grades["null"]["null_clean"],
               en0_time_ratio=first_en0 / compare["en0"]["first_certificate_seconds"] if first_en0 else None)
    if not passes:
        checkpoint("STAGE3", status="SKIPPED", reason="No passing Stage 2 panel", gate_generated=False)
        checkpoint("STAGE4", status="SKIPPED", reason="No passing Stage 3 gate", long_job_requested=False)


if __name__ == "__main__":
    setup()
    initialize_clock()
    stage = sys.argv[1]
    try:
        {"stage0": stage0, "stage0_finish": stage0_finish, "stage1": stage1,
         "optional": optional, "stage2": stage2}[stage]()
    except (Exception, KeyboardInterrupt) as exc:
        checkpoint(stage.upper(), status="ERROR", error=repr(exc))
        raise
