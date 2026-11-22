"""Retain compact validation receipts and construct the unsubmitted request."""

import argparse

from nj1606_common import (BULK, NAME, OUT, ROOT, WORK, decode, pin, read, record, replay,
                           setup, stage, verify, write)


def compact(row):
    certs = row.get("candidates", [])
    fields = ("outcome", "timing", "initial_cnf", "solver_status", "conflicts", "grade", "read",
              "candidate_count", "candidate_scores", "selected_index", "snapshot",
              "certificate_cpu_seconds", "prefix_key_models", "unreadable_prefix_keys",
              "reason", "attempt")
    summary = {k: row[k] for k in fields if k in row}
    summary["certificate_hashes"] = [entry.get("text_sha256") for entry in certs]
    if row.get("selected_index") is not None:
        key = certs[row["selected_index"]]["witness"]
        summary["selected_key"] = {k: key[k] for k in ("q", "T")}
    return summary


def smoke_c1(job, spec, truth):
    from cl1466_engine import load_case
    from lr1434_score import Model, select
    from sc1409_replay_io import text_hash

    case = load_case(ROOT / spec["packet"]["path"])
    case.lm = str(ROOT / verify(job["assets"]["lm_en.bin"])["path"])
    case.source_model = str(ROOT / verify(job["assets"]["S_en.bin"])["path"])
    thresholds = read(ROOT / "results/guard38_1404_20261118/GUARD_THRESHOLDS.json")["cutoffs"]["worst_message"]
    perturbed = [list(row) for row in truth["plaintext"]]
    perturbed[0][-1] = (perturbed[0][-1] + 1) % 27
    texts = (truth["plaintext"], perturbed)
    records = [{"witness": {"plaintext": text}} for text in texts]
    choices, scores = select(Model(case), records, thresholds)
    assert len(scores) == 2 and [row["sha256"] for row in scores] == [text_hash(text) for text in texts]
    assert choices["C1"] in (None, 0, 1)
    return dict(hypothetical_endings=2, choices=choices, scores=scores)


def sanity():
    path = BULK / "sanity/RESULT.json"
    result = read(path)
    required = {
        "w4-29-en": "CERTIFIED", "l1249-29-en-960": "CERTIFIED",
        "w4-33-en-keyed": "KEYED_SAT", "w4-33-fi-keyed": "KEYED_SAT",
        "l1249-43-en-960-keyed": "KEYED_SAT", "l1249-43-en-718-keyed": "KEYED_SAT",
    }
    retry_path = BULK / "sanity-retry/RESULT.json"
    retry = read(retry_path)
    finished = result["finished"] | (retry["finished"] if retry else {})
    failures = [name for name, status in required.items() if finished.get(name, {}).get("outcome") != status]
    for name, entry in finished.items():
        if ("timing" not in entry or not entry["timing"]["reaped"]
                or entry["timing"]["peak_sampled_threads"] > 1
                or entry["timing"]["peak_rss_bytes"] >= 5*2**30
                or entry["timing"]["awake_seconds"] > 600.5):
            failures.append(f"{name} resource or timing check")
        if entry.get("snapshot"):
            verify(entry["snapshot"])
    if finished.get("w4-29-en", {}).get("grade", {}).get("correct") != 1027:
        failures.append("29-card W4 replay")
    if "l1249-29-en-960" in finished and finished["l1249-29-en-960"].get("grade", {}).get("messages") != 9:
        failures.append("29-card L1249 replay")
    job = read(OUT / "JOB.json")
    spec = job["inputs"]["l1249-29-en-960"]
    packet, truth = (read(ROOT / verify(spec[role])["path"]) for role in ("packet", "answer"))
    assert decode(packet, truth) == truth["plaintext"]
    planted_replay = replay(packet, truth, "L1249")
    unsound = result["status"] == "UNSOUND" or retry and retry["status"] == "UNSOUND"
    status = "UNSOUND" if unsound else "FAIL" if failures else "PASS"
    record("STAGE2", status=status, required_failures=failures, controller_status=result["status"],
           peak_workers=result["peak_workers"], result=pin(path),
           retry=pin(retry_path) if retry else None,
           original_l1249={name: compact(row) for name, row in result["finished"].items()
                           if retry and name in retry["finished"]},
           controls={name: compact(row) for name, row in finished.items()},
           planted_l1249_29_decoder=planted_replay, c1_smoke=smoke_c1(job, spec, truth),
           prepared=pin(OUT / "PREPARE.json"), job=pin(OUT / "JOB.json"))



def finalize_supervisor():
    from shutil import copyfile
    from nj1606_prepare import freeze

    path = OUT / "JOB.json"
    old = read(path)
    archived = OUT / "JOB_FIRST_FREEZE.json"
    assert not archived.exists()
    copyfile(path, archived)
    corrected = {}
    for spec in old["inputs"].values():
        if "root" not in spec:
            continue
        root = ROOT / spec["root"]["path"]
        if root in corrected:
            spec["root"] = corrected[root]["after"]
            continue
        before = verify(spec["root"])
        value = read(root)
        assert value["root_complete"] and value["root_consistent"] and "status" not in value
        write(root, dict(value, status="ROOT_COMPLETE"))
        assert {k: v for k, v in read(root).items() if k != "status"} == value
        spec["root"] = pin(root)
        corrected[root] = dict(before=before, after=spec["root"])
    new = freeze(old["inputs"])
    for field in ("schedule", "sanity_schedule", "inputs", "assets", "candidate_rule", "masked_fit",
                  "read_min_correct"):
        assert old[field] == new[field], field
    assert old["pilot_schedule"][0][0] == new["pilot_schedule"][0][0]
    write(path, new)
    record("SUPERVISOR_UPDATE", status="FROZEN", original=pin(archived), job=pin(path),
           root_metadata_corrections=list(corrected.values()),
           corrections=["Restore the exporter status on all E+P roots. Domain values are identical.",
                        "Use the solver snapshot's CPU units for live progress and let wait4 alone reap children.",
                        "If the pilot produces a legal completion, give its shuffle the remaining Stage 3 time."])


def keep_resume_first():
    base = BULK / "resume-test"
    result, progress, checkpoint = (read(base / leaf) for leaf in ("RESULT.json", "PROGRESS.json", "CHECKPOINT.json"))
    assert result["status"] == "INTERRUPTED" and result["stop"] == "resume_test_interruption"
    assert result["peak_workers"] == result["workers"] == 1 and checkpoint["invocations"] == result["invocations"]
    first = result["finished"]["w4-33-en-keyed"]
    stopped, = result["attempts"]["w4-33-en"]
    assert first["outcome"] == "KEYED_SAT" and progress["finished"]["w4-33-en-keyed"] == "KEYED_SAT"
    assert stopped["reaped"] and stopped["state"] == "interrupted" and stopped["snapshot"]
    assert 120 <= stopped["awake_seconds"] <= 180 and stopped["peak_sampled_threads"] == 1
    assert all(verify(path) for path in (first["snapshot"], stopped["snapshot"]))
    write(base / "FIRST.json", dict(result=result, progress=progress,
                                   checkpoint=pin(base / "CHECKPOINT.json")))


def resume_receipt():
    base = BULK / "resume-test"
    before = read(base / "FIRST.json")
    first = before["result"]
    result, progress, checkpoint = (read(base / leaf) for leaf in ("RESULT.json", "PROGRESS.json", "CHECKPOINT.json"))
    assert result["status"] == "INTERRUPTED" and result["stop"] == "resume_test_interruption"
    assert result["peak_workers"] == result["workers"] == 1 and progress["peak_workers"] == 1
    assert result["invocations"][-1]["skipped_finished"] == ["w4-33-en-keyed"]
    assert checkpoint["invocations"] == result["invocations"]
    old, new = result["attempts"]["w4-33-en"]
    assert old == first["attempts"]["w4-33-en"][0]
    assert new["restart_of"] == old["number"] and new["reaped"] and new["state"] == "interrupted"
    assert new["pid"] != old["pid"] and new["peak_sampled_threads"] == 1
    assert checkpoint["frozen"]["schedule"][0][1]["cap"] == 36000
    assert 45 < new["cap_awake_seconds"] <= old["cap_awake_seconds"] <= 36000
    assert first["finished"] == result["finished"]
    assert first["attempts"]["w4-33-en-keyed"] == result["attempts"]["w4-33-en-keyed"]
    assert len(result["attempts"]["w4-33-en-keyed"]) == 1
    preflight = result["finished"]["w4-33-en-keyed"]
    assert all(verify(path) for path in (preflight["snapshot"], old["snapshot"], new["snapshot"]))
    record("RESUME_TEST", status="PASS", immutable_finished_preflight=compact(preflight),
           stopped_attempts=[old, new], skipped=result["invocations"][-1]["skipped_finished"],
           progress_before=before["progress"], progress_after=progress,
           first_checkpoint=before["checkpoint"], checkpoint=pin(base / "CHECKPOINT.json"),
           result=pin(base / "RESULT.json"))


def finish_stage3():
    path = BULK / "pilot/RESULT.json"
    result = read(path)
    if not result:
        record("STAGE3", status="PILOT-NOT-RUN", resume=pin(OUT / "RESUME_TEST.json"))
        return
    plant = result["finished"].get("l1249-43-en-960", {})
    null = result["finished"].get("l1249-43-en-960-null")
    for row in (plant, null):
        if row and row.get("snapshot"):
            verify(row["snapshot"])
    outcome = plant.get("outcome")
    stopped = result["status"]
    if stopped == "UNSOUND":
        status = "UNSOUND"
    elif outcome == "TIME_CAP":
        status = "PILOT-CAP43"
    elif outcome == "CERTIFIED" and plant["read"] and null and null["outcome"] in ("UNSAT", "TIME_CAP"):
        status = "PILOT-READ43"
        promoted(plant, null)
    elif outcome in ("C1_ABSTAIN", "CERTIFIED"):
        status = "PILOT-CERTIFIED"
    else:
        status = "PILOT-ERROR"
    record("STAGE3", status=status, job=pin(OUT / "JOB.json"), resume=pin(OUT / "RESUME_TEST.json"),
           result=pin(path), controller_status=stopped, peak_workers=result["peak_workers"],
           plant=compact(plant), shuffle=None if null is None else compact(null))


def promoted(plant, null):
    path = OUT / "JOB.json"
    specification = read(path)
    existing = specification.get("promotion")
    if existing:
        return
    p960, n960, p718, n718 = specification["schedule"][1]
    evidence = dict(correct=plant["grade"]["correct"], null=null["outcome"])
    specification["promotion"] = dict(initial_freeze=pin(path), evidence=evidence,
                                      worker_b=[dict(p718, needs=None), n718, p960, n960])
    write(path, specification)


def draft():
    job = read(OUT / "JOB.json")
    write(OUT / "REQUEST_DRAFT.json",
          dict(name=NAME, step=1606,
               command=["/Users/vycdev/eyeloop/venv/bin/python", "-B", "scripts/nj1606_job.py", "--resume"],
               max_hours=job["max_hours"], workers=job["workers"],
               purpose="Test whether longer search can certify 33-card W4 practice keys in English and Finnish, "
                       "and whether 43-card L1249 prefix keys can recover the hidden English practice endings "
                       "while the matched suffix shuffles stay silent."))
    record("REQUEST_DRAFT_RECEIPT", status="DRAFT_ONLY", request=pin(OUT / "REQUEST_DRAFT.json"),
           job=pin(OUT / "JOB.json"))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("sanity", "finalize-supervisor", "start-stage3", "resume-first", "resume-check", "pilot", "draft"))
    task = parser.parse_args().action
    setup(WORK / "tmp")
    if task == "start-stage3":
        print(stage(3, 3600))
        return
    if task in ("resume-first", "resume-check"):
        stage(3, 3600)
    actions = {"sanity": sanity, "finalize-supervisor": finalize_supervisor,
               "resume-first": keep_resume_first, "resume-check": resume_receipt,
               "pilot": finish_stage3, "draft": draft}
    actions[task]()


if __name__ == "__main__":
    main()
