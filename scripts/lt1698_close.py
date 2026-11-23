"""Summarize completed panels and retain the step 1698 replay files."""

from lt1698_runtime import (ARCHIVE, ASSETS, EVALUATOR, INPUTS, OUT, ROOT, RUNS, TMP, WORK,
                            awake, checkpoint, hard_end, pin, read, setup, verify, write)

GIB = 2**30


def tracked():
    opened = {str(level): data for level in (840, 868)
              if (data := read(OUT / f"OPENED{level}.json"))}
    sealed = read(OUT / "STAGE3.json") or {}
    passed = sealed.get("status") == "PASS"
    return dict(date="2026-11-23", step=1698, cards=37, family="L1249", alphabet=27,
                readers="floor(37*letter/27)", messages=9, letters=1027,
                tested_supplied=[int(level) for level in opened],
                opened={level: {key: row[key] for key in ("qualifying_plants", "plant_outcomes",
                                                         "shuffle_outcomes", "passed")}
                        for level, row in opened.items()},
                sealed_status=sealed.get("status", "UNFINISHED"), sealed_reads=sealed.get("qualifying_plants"),
                sealed_shuffles_silent=sealed.get("silent_shuffles"),
                proposed_tracked_supplied=sealed["supplied"] if passed else 899,
                tracked_evidence="1698 fresh sealed four-pair panel" if passed else "1696 fresh sealed four-pair panel",
                arm="P8", nominal_proposal_seconds=600, nominal_seconds_per_arm=900,
                owner_gate_credit=0, actual_input_runs=0)


def close():
    setup()
    checkpoint("CLOSEOUT_START", status="RUNNING", deadline_awake=hard_end())
    timings = sorted((read(path) for path in WORK.rglob("*.timing.json")), key=lambda row: row["launched_utc"])
    assert all(row["reaped"] for row in timings)
    paths = sorted(p for p in WORK.rglob("*") if p.is_file())
    initial_bytes = retained = sum(p.stat().st_size for p in paths)
    removed = []
    cleanup = [p for p in paths if p.is_relative_to(TMP)
               and (".export.json" in p.name or p.name.endswith(".prefix.txt"))]
    cleanup += [p for p in paths if p.is_relative_to(WORK / "sources/catalogue")
                and p.name.endswith((".zip", ".partial"))]
    for path in sorted(cleanup, key=lambda p: p.stat().st_size, reverse=True):
        if retained <= GIB:
            break
        receipt = pin(path)
        path.unlink()
        removed.append(receipt)
        retained -= receipt["bytes"]
    retained_paths = [p for p in paths if p.exists()]
    archive_dirs = (ARCHIVE, ASSETS, EVALUATOR, INPUTS, RUNS, WORK / "sources")
    stage0 = read(OUT / "STAGE0.json") or {}
    sealed = read(OUT / "SEALED_INPUTS.json") or {}
    commitments = sealed.get("answer_commitments", {}).copy()
    for panel in stage0.get("panels", {}).values():
        commitments.update(panel["answers"])
    for receipt in commitments.values():
        path = ROOT / receipt["path"]
        assert path.is_relative_to(EVALUATOR) and path.stat().st_size == receipt["bytes"]
    stage3 = read(OUT / "STAGE3.json") or {}
    closed_answers = ({ROOT / row["path"]: row for row in sealed["answer_commitments"].values()}
                      if stage3.get("status") == "PACKETS_ONLY_HARD_LIMIT" else {})
    kept = [closed_answers[p] if p in closed_answers else pin(p) for p in retained_paths
            if (any(p.is_relative_to(d) for d in archive_dirs) or p.name.endswith(".readings.txt") or p.name.startswith("farthest-"))
            and not p.name.endswith((".log", ".timing.json"))]
    for receipt in commitments.values():
        if ROOT / receipt["path"] not in closed_answers:
            verify(receipt)

    write(OUT / "TRACKED_ROW.json", tracked())
    write(OUT / "REPLAY_MANIFEST.json", dict(files=kept, removed=removed,
              answer_commitments=commitments,
              seeds_and_cuts="STAGE0.json, FREEZE.json and any SEALED_INPUTS.json",
              dependency_pins="FREEZE.json",
              python="/Users/vycdev/eyeloop/venv/bin/python",
              stages=["lt1698_preflight.py stage0", "lt1698_preflight.py stage0_joint",
                      "lt1698_preflight.py stage1",
                      "lt1698_run.py stage2", "lt1698_run.py stage3"],
              raw_witness="Arm snapshot's certificate.witness, or a complete ending selection's witness.",
              verifier="scripts/nj1606_common.py replay(packet, witness, 'L1249')"))
    checkpoint("CLOSEOUT", status="COMPLETE" if awake() < hard_end() else "HARD_LIMIT_REACHED",
               owned_children=len(timings),
               child_cpu_seconds=round(sum(row["cpu_seconds"] for row in timings), 3),
               child_awake_seconds=round(sum(row["awake_seconds"] for row in timings), 3),
               max_child_peak_rss_bytes=max((row["peak_rss_bytes"] for row in timings), default=0),
               max_sampled_child_threads=max((row["peak_sampled_threads"] for row in timings), default=0),
               initial_bulk_bytes=initial_bytes, retained_bytes=retained,
               removed_bytes=initial_bytes - retained, retained_files=len(retained_paths),
               child_receipts=timings)


if __name__ == "__main__":
    close()
