"""Record the 37-card practice frontier and the files needed for replay."""

from lt1696_preflight import ARMS
from lt1696_runtime import (ARCHIVE, ASSETS, EVALUATOR, INPUTS, OUT, ROOT, RUNS, TMP, WORK, awake,
                           checkpoint, hard_end, pin, read, setup, write)

GIB = 2**30


def stages():
    return {name: read(OUT / f"{name}.json") for name in ("STAGE2", "STAGE2_930", "STAGE3")}


def tracked(study):
    opened = study["STAGE2"] or {}
    diagnostic = study["STAGE2_930"] or {}
    sealed = study["STAGE3"] or {}
    passed = sealed.get("status") == "PASS"
    return dict(
        date="2026-11-23", step=1696, cards=37, family="L1249", alphabet=27,
        readers="floor(37*letter/27)", messages=9, letters=1027, tested_supplied=899,
        opened_reads={arm: opened.get("qualifying_plants", {}).get(arm) for arm in ARMS},
        opened_shuffles_silent=opened.get("silent_shuffles"),
        opened_shuffles_with_keys=opened.get("shuffle_keys"),
        report_only_930_reads=diagnostic.get("qualifying_plants"),
        selected_arm=opened.get("selected"),
        sealed_status=sealed.get("status", "UNFINISHED"),
        sealed_reads=sealed.get("qualifying_plants"),
        sealed_shuffles_silent=sealed.get("silent_shuffles"),
        proposed_tracked_supplied=899 if passed else 960,
        tracked_evidence="1696 fresh sealed four-pair panel" if passed else "1691 fresh sealed four-pair panel",
        nominal_proposal_seconds=600, nominal_seconds_per_arm=900, owner_gate_credit=0, actual_input_runs=0,
    )


def close():
    setup()
    checkpoint("CLOSEOUT_START", status="RUNNING", deadline_awake=hard_end())
    study = stages()
    timings = sorted((read(path) for path in WORK.rglob("*.timing.json")), key=lambda r: r["launched_utc"])
    assert all(t["reaped"] for t in timings)
    paths = sorted(p for p in WORK.rglob("*") if p.is_file())
    initial_bytes = total = sum(p.stat().st_size for p in paths)
    removed = []
    if total > GIB:
        scratch = [p for p in paths if p.is_relative_to(TMP)
                   and p.name.endswith((".export.json", ".prefix.txt", ".log"))]
        scratch += [p for p in paths if p.name.endswith((".zip", ".partial"))
                    and p.is_relative_to(WORK / "sources/catalogue")]
        for path in sorted(scratch, key=lambda p: p.stat().st_size, reverse=True):
            if total <= GIB:
                break
            removed.append(pin(path))
            total -= removed[-1]["bytes"]
            path.unlink()
    protected = (ARCHIVE, ASSETS, INPUTS, RUNS, WORK / "sources")
    paths = [p for p in paths if p.exists()]
    kept = [pin(p) for p in paths if any(p.is_relative_to(directory) for directory in protected)
            and not p.name.endswith((".log", ".timing.json"))]
    preflight = read(OUT / "STAGE0.json") or {}
    sealed = read(OUT / "SEALED_INPUTS.json") or {}
    answer_pins = list((preflight.get("panel", {}).get("answers", {}) | sealed.get("answer_commitments", {})).values())
    assert all((ROOT / row["path"]).is_relative_to(EVALUATOR) and
               (ROOT / row["path"]).stat().st_size == row["bytes"] for row in answer_pins)
    check_command = [
        "/Users/vycdev/eyeloop/venv/bin/python", "-B", "-c",
        "import sys; sys.path.insert(0,'scripts'); from nj1606_common import replay; "
        "from ft1578_runtime import read; "
        "print(replay(read(sys.argv[1]),read(sys.argv[2])['certificate']['witness'],'L1249'))",
        "<solver-input.packet.json>", "<arm-snapshot.json>",
    ]
    commands = [
        ["/Users/vycdev/eyeloop/venv/bin/python", "-B", f"scripts/{script}.py", stage]
        for script, stage in (("lt1696_preflight", "stage0"), ("lt1696_preflight", "stage1"),
                              ("lt1696_run", "stage2"), ("lt1696_run", "stage3"))
    ]
    if (OUT / "SOURCE_RETRY.json").is_file():
        commands.append(["/Users/vycdev/eyeloop/venv/bin/python", "-B", "scripts/lt1696_source_retry.py", "resume"])
    write(OUT / "REPLAY_MANIFEST.json", dict(files=kept, sealed_and_opened_answer_commitments=answer_pins,
              removed=removed, dependencies="FREEZE.json pins the solver, inputs, compiled assets and dependencies.",
              seeds_and_cuts="STAGE0.json, FREEZE.json and, if produced, SEALED_INPUTS.json",
              commands=commands, source_fetch_environment=dict(NO_PROXY="*", no_proxy="*"),
              clock="Anchor START.json and STAGE0_START.json to the new measured awake start for a new run.",
              replay=check_command))
    write(OUT / "TRACKED_ROW.json", tracked(study))
    checkpoint("CLOSEOUT", status="COMPLETE" if awake() < hard_end() else "HARD_LIMIT_REACHED",
               owned_children=len(timings),
               child_cpu_seconds=round(sum(row["cpu_seconds"] for row in timings), 3),
               child_awake_seconds=round(sum(row["awake_seconds"] for row in timings), 3),
               max_child_peak_rss_bytes=max((row["peak_rss_bytes"] for row in timings), default=0),
               max_sampled_child_threads=max((row["peak_sampled_threads"] for row in timings), default=0),
               initial_bulk_bytes=initial_bytes, retained_bytes=total,
               removed_bytes=initial_bytes-total, retained_files=len(paths), child_receipts=timings)


if __name__ == "__main__":
    close()
