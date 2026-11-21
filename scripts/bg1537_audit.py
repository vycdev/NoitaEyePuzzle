"""Audit the retained 1537 synthetic puzzle pools and their resource receipts."""
import os

from bg1537_run import EN0, EN1, FI0, OUT, ROOT, SHUFFLE, WORK, load_controller, pin, read, verify, write

GIB = 1 << 30
PLAN_COMMIT = "bd1639b66465e46810302dfffadf290a9423aa96"


def audit_case(bg, label, spec):
    from ds1484_packets import replay
    from sc1409_replay_io import parse

    receipt = read(OUT / f"{label.upper()}.json")
    case = parse(verify(spec["packet"])["path"])
    raw = read(verify(receipt["raw"])["path"])
    answer = replay(case.packet(), read(verify(spec["answer"])["path"])) if "answer" in spec else None
    first = receipt["first_certificate_seconds"]
    hard = receipt["timing"]["budget_seconds"]
    cutoff = min(hard, first + 1200) if first is not None and label in (EN1, EN0) else hard
    records = {}
    for row in raw["certificates"]:
        bg.verify_certificate(case, row)
        flat = replay(case.packet(), row["witness"])
        elapsed = raw["solver_startup_seconds"] + row["seconds"]
        assert elapsed <= cutoff, (label, elapsed, cutoff)
        assert row["peak_rss_bytes"] < 4 * GIB and row["text_sha256"] not in records
        records[row["text_sha256"]] = dict(seconds=elapsed, correct=sum(
            a == b for a, b in zip(flat, answer, strict=True)) if answer is not None else None)
    assert len(records) == receipt["legal_certificates_replayed"] == receipt["admitted_certificates"] <= 400
    assert list(records) == receipt["certificate_hashes"]
    best = max((row["correct"] for row in records.values() if row["correct"] is not None), default=None)
    assert best == receipt["best_correct"]
    if records:
        assert next(iter(records.values()))["seconds"] == first
        assert raw["first_model_seconds"] <= first
    else:
        assert first is None
    pick = receipt["C1"]
    selected = records[pick["text_sha256"]] if pick else None
    if pick:
        assert selected["correct"] == pick["correct"] and pick["exact_messages"] == 9
        key = read(verify(pick["witness"])["path"])
        flat = replay(case.packet(), key)
        if answer is not None:
            assert pick["certified_residual_positions"] == [
                index for index, (a, b) in enumerate(zip(flat, answer, strict=True)) if a != b]
    qualifying = [row["seconds"] for row in records.values()
                  if row["correct"] is not None and row["correct"] >= 1007]
    samples = read(OUT / f"{label}-progress.json")
    assert samples[-1]["final"] and samples[-1]["certificates"] == len(records)
    assert receipt["wrong_pick"] == bool(pick and (answer is None or selected["correct"] < 1007))
    return dict(exact_messages_replayed=9 * len(records), pool_size=len(records), pool_best=best,
                selected=selected, c1_rule=receipt["C1_rule"], first_at_98_seconds=min(qualifying, default=None),
                first_model_seconds=raw["first_model_seconds"], first_certificate_seconds=first,
                cutoff_seconds=cutoff, certificates_within_cutoff=True, progress_samples=len(samples),
                wrong_pick=receipt["wrong_pick"], score_floor_count=receipt["readable"],
                passed=receipt["passed"], complete=receipt["complete"])


def closeout(bg):
    inputs = read(OUT / "INPUTS.json")
    assert verify(inputs["controller"])["sha256"] == verify(
        dict(inputs["controller"], path=str(ROOT / "scripts/bg1535_run.py")))["sha256"]
    for group in ("assets", "scripts"):
        for source in inputs[group].values():
            assert verify(source["source"])["sha256"] == verify(source["copied"])["sha256"]
    for item in (*inputs["runtime"], *inputs["selector"]):
        verify(item)
    handoff = ROOT / "results/known391_1525_20261120/HANDOFF_CHECK.json"
    dependency_paths = {"scripts/fg1389_run.py", "scripts/k391_1525_run.py", "scripts/kn25_1493_fresh.py"}
    dependencies = [verify(item) for item in read(handoff)["dependencies"] if item["path"] in dependency_paths]
    assert {row["path"] for row in dependencies} == dependency_paths

    cases = {label: audit_case(bg, label, inputs["cases"][label]) for label in (FI0, EN1, SHUFFLE, EN0)
             if (OUT / f"{label.upper()}.json").exists()}
    covered = all(label in cases and cases[label]["complete"] for label in (EN1, SHUFFLE))
    silent = covered and read(OUT / "STAGE2.json")["silent"]
    if covered and cases[EN1]["passed"] and silent:
        verdict = "3/4 opened development cases under the long cap"
    elif covered and not cases[EN1]["passed"]:
        verdict = "time-only explanation falls short on both seed-1409 English cases"
    elif covered:
        verdict = "EN1 passed but the shuffle did not qualify"
    else:
        verdict = "main result and shuffle not both evaluable"
    previous_en0 = read(ROOT / "results/budget29_1535_20261120/391-EN0.json")
    en0_overlap = None
    if EN0 in cases:
        current_en0 = read(OUT / "391-EN0.json")
        en0_overlap = len(set(previous_en0["certificate_hashes"]) & set(current_en0["certificate_hashes"]))
    bg.checkpoint("AUDIT", status="PASS", cases=cases, shuffle_silent=silent, reading_rule=verdict,
                  total_exact_messages_replayed=sum(row["exact_messages_replayed"] for row in cases.values()),
                  english_wrong_picks=sum(cases[label]["wrong_pick"] for label in (EN1, EN0) if label in cases),
                  seed1537=cases.get(EN0, {}).get("passed"), en0_cross_seed_shared_texts=en0_overlap,
                  frozen_plan_commit=PLAN_COMMIT,
                  shuffle_dependencies=dependencies)

    timing_receipts = [read(OUT / f"{label.upper()}.json")["timing"] for label in cases]
    check = OUT / "STAGE0_CHECKS.json"
    if check.exists():
        timing_receipts.append(read(check)["timing"])
    retry = OUT / "STAGE0_LAUNCH_RETRY.json"
    if retry.exists():
        timing = read(retry)["timing"]
        verify(timing["log"])
        timing_receipts.append(timing)

    files = sorted(p for p in WORK.rglob("*") if p.is_file())
    before = sum(path.stat().st_size for path in files)
    removed = []
    if before > GIB:
        expendable = [path for path in files if path.suffix in {".log", ".dump"} or
                      any(part in ("tmp", "cache") for part in path.relative_to(WORK).parts[:-1])]
        for path in expendable:
            removed.append(pin(path))
            path.unlink()
        files = [path for path in files if path.exists()]
    after = sum(path.stat().st_size for path in files)
    write(OUT / "BULK_MANIFEST.json", dict(original_bytes=before, retained_bytes=after,
          retained=[pin(path.relative_to(ROOT)) for path in files], removed=removed))

    start = read(OUT / "START.json")
    remaining = start["awake_clock"] + start["hard_seconds"] - bg.awake()
    bg.checkpoint("CLOSEOUT", status="PASS" if remaining > 0 else "TIME_LIMIT",
                  hard_time_remaining_seconds=round(remaining, 3), conservative_start=start["conservative_start"],
                  start_free_bytes=start["free_bytes_at_clock_sample"], solver_slots=1,
                  children=len(timing_receipts),
                  all_reaped=all(row["reaped"] for row in timing_receipts),
                  minimum_launch_free_bytes=min((row["free_bytes_before"] for row in timing_receipts),
                                               default=None),
                  peak_rss_bytes=max((row["peak_rss_bytes"] for row in timing_receipts), default=None),
                  retained_bytes=after, deleted_files=len(removed), launch_retry=retry.exists(),
                  bulk_manifest=pin(OUT / "BULK_MANIFEST.json"))


if __name__ == "__main__":
    os.chdir(ROOT)
    closeout(load_controller())
