"""Run the count, correctness, pilot and panel stages in frozen order."""
from collections import Counter
from math import ceil
from pathlib import Path
import subprocess
import sys

from cl1466_engine import load_case
from lr1434_score import Model, select
from sc1409_replay_io import pin, read, text_hash, verify, write
from sc1409_sat import SEED
from w4c1471_grade import replay, w4_physical
from w4ep1491_engine import FULL, LATE
from w4ep1491_inputs import (
    ENGLISH, ORIGINAL_COMMIT, PHASE, PILOT, PLANTS, REPAIR, origin_pins, plant_inputs,
    shuffle_input,
)
from w4ep1491_watch import GIB, OUT, PYTHON, WORK, Job, checkpoint, initialize_clock, remaining, setup, supervise

CAP_TEXT = 400
MINIMUM = 1007
CLOSEOUT_SECONDS = 180


def output(label):
    return WORK / "outputs" / f"{label}.json"


def batch(jobs):
    def lane(queue):
        result = {}
        for job in queue:
            result[job.name] = yield job
        return result

    lanes = {f"slot{i}": lane(jobs[i::2]) for i in range(min(2, len(jobs)))}
    return {key: value for rows in supervise(**lanes).values() for key, value in rows.items()}


def check_job(name, cap, manifest, verb, *args):
    return Job(name, cap, lambda _: [PYTHON, "-B", "scripts/w4ep1491_checks.py", verb,
                                    output(name), manifest, *args])


def count_jobs(cases, arm, tag):
    manifest = WORK / "inputs" / f"size_{tag}.json"
    write(manifest, dict(cases=cases))
    job = check_job(f"count_{tag}", 360, manifest, "estimate", arm)
    timing = batch([job])[job.name]
    assert timing["returncode"] == 0
    return read(output(job.name)), timing


def estimate_peak(formulas):
    # Reuse the conservative measured search ratio reported in frozen 1487.
    historical = read(WORK / "original" / "SIZE.json")
    largest = max(formulas, key=lambda name: formulas[name]["cnf"]["clauses"])
    clauses = formulas[largest]["cnf"]["clauses"]
    return dict(largest=largest,
                estimated_search_peak_bytes=ceil(clauses * historical["historical_peak_bytes_per_clause"]),
                estimated_load_bytes=ceil(clauses * historical["historical_load_bytes_per_clause"]))


def prepare():
    checkpoint("STAGE0_PREP_START", status="STARTED")
    cases, assets, config = plant_inputs()
    first_count = output("size_full")
    if first_count.is_file():
        formulas = read(first_count)
        count_timings = {"plants": read(WORK / "outputs" / "size_full.timing.json")}
        assert count_timings["plants"]["returncode"] == 0 and set(formulas) == set(cases)
    else:
        ordered = {"new_en_A": cases["new_en_A"]} | cases
        formulas, timer = count_jobs(ordered, FULL, "plants")
        count_timings = {"plants": timer}
    cases["shuffle"] = shuffle_input()
    null_count, count_timings["shuffle"] = count_jobs({"shuffle": cases["shuffle"]}, FULL, "shuffle")
    formulas.update(null_count)
    form = {FULL: dict(formulas=formulas, **estimate_peak(formulas))}
    arm = FULL
    if form[FULL]["estimated_search_peak_bytes"] > 3.5 * GIB:
        arm = LATE
        late, count_timings["late"] = count_jobs(cases, arm, "late")
        form[arm] = dict(formulas=late, **estimate_peak(late))
    fits = form[arm]["estimated_search_peak_bytes"] <= 3.5 * GIB
    checkpoint("SIZE", status="FITS" if fits else "STOP_MEMORY_ESTIMATE", arm=arm,
               ceiling_bytes=int(3.5 * GIB), builds=form, timing=count_timings)
    write(WORK / "inputs" / "local_pins.json",
          dict(cases=cases, assets=assets, config=config, arm=arm, fits=fits))
    assert fits, "The count-only search peak exceeds 3.5 GiB for both variants"


def stage0():
    local_manifest = WORK / "inputs" / "local_pins.json"
    if not local_manifest.exists():
        prepare()
    spec = read(local_manifest)
    arm = spec["arm"]
    assert spec["fits"]
    jobs = [check_job("toys", 220, local_manifest, "toys", arm),
            check_job("wrong", 160, local_manifest, "wrong", arm, "A_en", "new_en_C1")]
    jobs.extend(check_job("archive_" + label, 250, local_manifest, "archive", label, arm)
                for label in PLANTS)
    timing = batch(jobs)
    checks = {name: read(output(name)) for name in timing}
    assert all(record["returncode"] == 0 and record["watchdog"] is None for record in timing.values())
    assert Counter(row["n"] for row in checks["toys"]["cases"]) == {7: 6, 9: 6}
    assert all(row["replay_rejections"] == 0 for row in checks.values())
    assert checks["wrong"]["wrong_legal_row"] == "UNSAT"
    witness_checks = [checks["archive_" + name] for name in PLANTS]
    assert all(row["status"] == "PASS" and row["planted"] == "SAT" for row in witness_checks)
    archives = sum(row["archive_sat"] for row in witness_checks)
    assert archives >= 50
    checkpoint("STAGE0", status="PASS", arm=arm, timing=timing, checks=checks,
               planted_sat=len(witness_checks), archive_sat=archives,
               peak_child_bytes=max(row["peak_rss_bytes"] for row in timing.values()))


def freeze():
    spec = read(WORK / "inputs" / "local_pins.json")
    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    scripts = [f"scripts/w4ep1491_{stem}.py" for stem in ("engine", "checks", "watch", "run", "inputs")]
    dependencies = [f"scripts/{stem}.py" for stem in (
        "w4r1482_paths", "w4l1473_engine", "w4l1473_moves", "w4c1471_engine", "w4c1471_grade",
        "w4c1471_inputs", "cl1466_lean", "cl1466_engine", "cs1464_engine", "cg1426_pool",
        "sc1409_sat", "sc1409_replay_io", "sc1409_replay_sat", "lr1434_score", "pf1451_pool",
        "cn1420_stages", "lb1394_common", "bt1440_run", "nm1399_run", "mc1383_run",
        "ds1484_packets", "cl1466_checks",
    )]
    sources = [REPAIR / f"{stage}.json" for stage in (
        "STAGE0", "STAGE2", "STAGE3", "STAGE3_SUPPLEMENT", "BULK_MANIFEST",
    )] + [PHASE / "STAGE2.json", Path("results/tailenc_1444_20261119/FREEZE.json")]
    checkpoint("FREEZE", status="FROZEN", arm=spec["arm"], port_revision=ORIGINAL_COMMIT,
               original_blobs=origin_pins(), cases=spec["cases"], assets=spec["assets"],
               config=spec["config"], files=[pin(path) for path in (*scripts, *dependencies, *sources)],
               size=pin(OUT / "SIZE.json"), stage0=pin(OUT / "STAGE0.json"),
               known=449, length=1027, n=29, readers="floor(29*x/27)", names="unknown",
               move_bank="1482 rung C for every case", worker_slots=2, child_limit_bytes=4 * GIB,
               disk_floor_bytes=6 * GIB, seed=SEED, score_rule="C1 as frozen in 1444", text_cap=CAP_TEXT,
               pilot_cases=PILOT, pilot_seconds=600, panel_cases=(*ENGLISH, "shuffle", "C_fi"),
               panel_seconds=1200, minimum_characters=MINIMUM, null_rule="C1 abstains and no old4 floor hits",
               pilot_rule="Any best >= 1007, C1 return, or best >= 1482 P+R best + 30",
               panel_rule="At least 3/5 English with 1007 C1 plus exact Finnish C1 and silent shuffle",
               fresh_rule="Only after panel pass. Four fresh alias-checked English plants and matched shuffle. "
                          "3/4 C1 at 1007 or higher with legal all-nine replay and silent shuffle. "
                          "Freeze and push inputs and answer commitments before solving. Seal outputs before grading.",
               equivalence="Both keys are legal and replay all nine ciphertexts exactly.")


def assert_pushed(path):
    local = subprocess.check_output(["git", "show", f"HEAD:{path}"])
    remote = subprocess.check_output(["git", "show", f"origin/main:{path}"])
    assert path.read_bytes() == local == remote, f"Push the frozen {path} before continuing"


def committed():
    path = OUT / "FREEZE.json"
    assert_pushed(path)
    spec = read(path)
    for item in (*spec["files"], *spec["assets"], spec["size"], spec["stage0"]):
        verify(item)
    return spec


def run_job(prefix, label, arm, cap, entries):
    entry = entries[label]
    name = f"{prefix}_{label}"
    packet, root = (verify(entry[field])["path"] for field in ("packet", "root"))
    return Job(name, cap, lambda start: [PYTHON, "-B", "scripts/w4ep1491_engine.py", packet,
                                        root, output(name), start + cap - .8,
                                        CAP_TEXT, start, arm])


def score_records(case, records, truth, rule):
    for row in records:
        replay(case, row, w4_physical)
    if truth is not None:
        w4_physical(case.packet(), truth, truth["plaintext"], case.names, case.moves)
    hashes = [row["text_sha256"] for row in records]
    assert len(set(hashes)) == len(hashes)
    selection, scores = select(Model(case), records, rule["thresholds"])
    readable = sum(row["old4"] >= rule["floor"] for row in scores)

    def grade_row(index):
        row = records[index]
        errors = positions = correct = None
        if truth is not None:
            lines = zip(row["witness"]["plaintext"], truth["plaintext"], strict=True)
            differences = [[i for i, (c, ref) in enumerate(zip(text, target, strict=True), 1) if c != ref]
                           for text, target in lines]
            errors = list(map(len, differences))
            positions = [[message, i] for message, line in enumerate(differences, 1) for i in line]
            correct = sum(map(len, truth["plaintext"])) - len(positions)
        return dict(scores[index], correct=correct, errors_by_message=errors,
                    errors_messages_6_7=errors[5:7] if errors else None, residual_positions=positions,
                    exact_messages=9, equivalent_to_plant=(truth is not None))

    index = selection["C1"]
    grades = [grade_row(i) for i in range(len(records))]
    best = max(grades, key=lambda row: row["correct"], default=None) if truth else None
    chosen = grades[index] if index is not None else None
    return dict(best=best, best_correct=best["correct"] if best else None,
                C1=chosen, old4_floor_hits=readable,
                null_silent=chosen is None and readable == 0 if truth is None else None,
                pass_98=bool(chosen and truth and chosen["correct"] >= MINIMUM))


def admitted(result, timing):
    startup = result.get("solver_startup_seconds", 0)
    return [row for row in result.get("certificates", [])
            if row["seconds"] + startup <= timing["budget_seconds"] and row["peak_rss_bytes"] < 4 * GIB]


def grade(name, timing, entry, rule):
    path = output(name)
    result = read(path) if path.is_file() else {}
    case = load_case(entry["packet"]["path"])
    truth = read(verify(entry["answer"])["path"]) if entry["answer"] else None
    startup = result.get("solver_startup_seconds", 0)
    candidates = admitted(result, timing)
    complete = bool(result and timing["reaped"] and (timing["returncode"] == 0 or timing["watchdog"] == "time"))
    assert len(candidates) <= CAP_TEXT and not result.get("replay_rejections", 0)
    if truth:
        assert result.get("status") not in {"UNSAT", "UNSAT_ROOT"}
    scores = score_records(case, candidates, truth, rule)
    scores["pass_98"] &= complete
    if truth is None:
        scores["null_silent"] &= complete
    return dict(status=result.get("status", "BEFORE_SNAPSHOT"), timing=timing,
                output=pin(path) if path.is_file() else None, evaluable=complete,
                first_certificate_seconds=candidates[0]["seconds"] + startup if candidates else None,
                first_model_seconds=result.get("first_model_seconds"), models=result.get("complete_sat_models"),
                replay_rejections=result.get("replay_rejections"), certificates=len(candidates),
                lazy_rejections=result.get("partial_rejections"), exact_replays=9 * len(candidates),
                conflicts=result.get("sat", {}).get("conflicts"),
                peak_rss_bytes=timing["peak_rss_bytes"], initial_rss_bytes=result.get("initial_peak_rss_bytes"),
                initial_cnf=result.get("initial_cnf"), final_cnf=result.get("current_cnf"),
                topology=result.get("topology"), build_seconds=result.get("build_and_root_seconds"), **scores)


def panel(prefix, labels, arm, cap, entries, rule):
    jobs = [run_job(prefix, label, arm, cap, entries) for label in labels]
    timing = batch(jobs)
    outputs = {name: pin(output(name)) if output(name).is_file() else None for name in timing}
    checkpoint(prefix.upper() + "_SEAL", status="SEALED", outputs=outputs, timing=timing)
    grades = {label: grade(job.name, timing[job.name], entries[label], rule)
              for label, job in zip(labels, jobs, strict=True)}
    assert all(grades[label]["output"] == outputs[job.name] for label, job in zip(labels, jobs, strict=True))
    return grades


def comparison(label):
    prior = read(REPAIR / "STAGE3.json")["cases"][f"panel_PR_{label}"]
    pilot_tag = {"A_en": "pilot_PR_A_en", "new_en_C1": "pilot_P_new_en_C1"}[label]
    earlier = read(REPAIR / "STAGE2.json")["cases"][pilot_tag]
    phase = read(PHASE / "STAGE2.json")["cases"][label]
    return {"1482": dict(rung=prior["rung"], seconds=prior["timing"]["budget_seconds"],
                         best_correct=prior["best_correct"], C1=prior["C1"],
                         models=prior["complete_models"], certificates=prior["certificates"],
                         model_seconds=prior["first_raw_from_launch"],
                         certificate_seconds=prior["first_certificate_from_launch"],
                         conflicts=prior["sat"]["conflicts"], peak_rss_bytes=prior["timing"]["peak_rss_bytes"]),
            "1482_pilot": dict(arm=earlier["arm"], rung=earlier["rung"],
                               seconds=earlier["timing"]["budget_seconds"],
                               best_correct=earlier["best_correct"], C1=earlier["C1"],
                               models=earlier["complete_models"], certificates=earlier["certificates"],
                               model_seconds=earlier["first_raw_from_launch"],
                               certificate_seconds=earlier["first_certificate_from_launch"],
                               conflicts=earlier["sat"]["conflicts"],
                               peak_rss_bytes=earlier["timing"]["peak_rss_bytes"]),
            "1486": {field: phase[field] for field in ("rung", "awake_seconds", "best_correct", "C1",
                                                       "certificates", "first_raw_seconds",
                                                       "first_certificate_seconds", "solver_stats",
                                                       "peak_rss_bytes")}}


def stage1():
    if remaining() < 600 + CLOSEOUT_SECONDS:
        raise TimeoutError("Insufficient awake time for the 600-second pilot")
    spec = committed()
    checkpoint("STAGE1_START", status="STARTED")
    cases = panel("pilot", PILOT, spec["arm"], 600, spec["cases"], spec["config"])
    paired = {label: comparison(label) for label in cases}
    triggers = {}
    for label, row in cases.items():
        base = paired[label]["1482"]["best_correct"]
        assert base == {"A_en": 960, "new_en_C1": 944}[label]
        best = row["best_correct"]
        triggers[label] = dict(hit98=best is not None and best >= MINIMUM,
                               C1_return=row["C1"] is not None,
                               gain=None if best is None else best - base)
    qualify = any(cases[label]["evaluable"] and
                  (row["hit98"] or row["C1_return"] or (row["gain"] or 0) >= 30)
                  for label, row in triggers.items())
    checkpoint("STAGE1", status="CONTINUE" if qualify else "STOP_PILOT_RULE",
               arm=spec["arm"], cases=cases, paired=paired, triggers=triggers)


def union(spec, cases):
    archive = read(REPAIR / "BULK_MANIFEST.json")
    paths = {row["path"]: row for row in archive["files"]}
    unions = {}
    for label in PLANTS:
        entry = spec["cases"][label]
        case = load_case(entry["packet"]["path"])
        truth = read(verify(entry["answer"])["path"])
        result = cases.get(label)
        own = admitted(read(result["output"]["path"]), result["timing"]) if result and result["output"] else []
        previous = []
        used = []
        for arm in ("control", "P", "PR"):
            path = f"generated/w4r1482/outputs/panel_{arm}_{label}.json"
            if path in paths:
                used.append(verify(paths[path]))
                previous.extend(read(path)["certificates"])
        for row in previous:
            replay(case, row, w4_physical)
        merged = {}
        for row in (*own, *previous):
            merged.setdefault(row["text_sha256"], row)
        unions[label] = dict(archive=used, added=len(merged) - len(own), unique=len(merged),
                             **score_records(case, list(merged.values()), truth, spec["config"]))
    checkpoint("UNION", status="REPORT_ONLY", encounter_order="E+P, 1482 control, P, PR", cases=unions)


def stage2():
    if read(OUT / "STAGE1.json")["status"] != "CONTINUE":
        checkpoint("STAGE2", status="SKIPPED_BY_PILOT_RULE")
        return
    spec = committed()
    checkpoint("STAGE2_START", status="STARTED")
    labels = spec["panel_cases"]
    if remaining() < 4 * 1200 + CLOSEOUT_SECONDS:
        labels = [label for label in labels if label != "C_fi"]
    if remaining() < 3 * 1200 + CLOSEOUT_SECONDS:
        checkpoint("STAGE2", status="TIME_LIMIT", reason="Cannot fit six required 1200-second calls with two workers")
        return

    cases = panel("panel", labels, spec["arm"], 1200, spec["cases"], spec["config"])
    english = [label for label in ENGLISH if cases[label]["pass_98"]]
    fi = cases.get("C_fi", {}).get("C1")
    finnish_exact = bool(fi and cases["C_fi"]["evaluable"] and fi["correct"] == 1027)
    silent = cases["shuffle"]["null_silent"]
    success = len(english) >= 3 and finnish_exact and silent
    checkpoint("STAGE2", status="PASS" if success else "FAIL",
               arm=spec["arm"], cases=cases, english_98=english, finnish_exact=finnish_exact,
               shuffle_silent=silent, omissions=[label for label in spec["panel_cases"] if label not in labels])
    if remaining() > CLOSEOUT_SECONDS + (3900 if success else 180):
        union(spec, cases)
    else:
        checkpoint("UNION", status="DROPPED_FOR_AWAKE_TIME")


if __name__ == "__main__":
    setup()
    initialize_clock()
    stage = sys.argv[1]
    if stage == "prepare":
        prepare()
    elif stage == "stage0":
        stage0()
    elif stage == "freeze":
        freeze()
    elif stage == "stage1":
        stage1()
    elif stage == "stage2":
        stage2()
    else:
        raise SystemExit(f"Unknown stage {stage}")
