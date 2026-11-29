"""Resume P19 from its original sealed sheets after the runner was interrupted."""

import os
from pathlib import Path

from sw2075_run import (OUT, PROTOCOL, ROOT, WORK, awake, begin, check, checkpoint, extension,
                       git_freeze, grade_sheet, panel, pin, read, solve, summary, verify, write)
from ft1578_runtime import interruptible


def resume():
    plan = git_freeze()
    end = begin("STAGE2_RESUME")
    commitments = read(OUT / "STAGE2_INPUTS.json")
    verify(commitments["protocol"])
    assert not (OUT / "STAGE2_SEAL.json").exists() and not (OUT / "STAGE2.json").exists()
    original = read(OUT / "STAGE2_PROGRESS.json")
    sealed = original["sealed"].copy()
    assert set(sealed) == set(plan["gate"]["tag_sizes"])
    for entry in sealed.values():
        verify(entry)

    interrupted = WORK / "stage2" / "interrupted"
    interrupted.mkdir()
    old = interrupted / "STAGE2_PROGRESS.json"
    write(old, original)
    remaining = {}
    discarded = {}
    for label, spec in commitments["sheets"].items():
        verify(spec["packet"])
        if label in sealed:
            continue
        remaining[label] = {k: spec[k] for k in ("packet", "cap", "slice")}
        folder = (ROOT / spec["packet"]["path"]).parent
        prior = sorted(path for path in folder.iterdir() if path.suffix in {".in", ".out", ".log"})
        if not prior:
            continue
        archive = interrupted / label
        archive.mkdir()
        for path in prior:
            path.rename(archive / path.name)
        kicks = sorted(archive.glob("K-*.in"), key=lambda p: p.stat().st_mtime_ns)
        assert len(kicks) == 2 and kicks[-1].with_suffix(".out").stat().st_size == 0
        second_cap = float(kicks[-1].read_text().splitlines()[0].split()[3])
        discarded[label] = dict(files=len(prior), archive=str(archive.relative_to(ROOT)),
                                outputs=[pin(p) for p in sorted(archive.glob("*.out"))],
                                cpu_before_incomplete_native=round(spec["cap"] - 5 - 2 * second_cap, 6),
                                incomplete_native_cpu_upper_allowance=round(second_cap, 6))
    checkpoint("STAGE2_RESUME", status="RUNNING_ORIGINAL_PACKETS", pid=os.getpid(),
               original_progress=pin(old), completed_sheets=sorted(sealed),
               resumed_sheets=sorted(remaining), interrupted_ungraded=discarded,
               reason="Original tool session became unavailable with two incomplete native outputs. "
               "Completed sealed sheets remain in the panel. Restart two interrupted controls on "
               "their unchanged packets, with their interrupted attempts retained separately.")

    def save(label, folder, result):
        path = folder / "sealed.json"
        write(path, result)
        sealed[label] = pin(path)
        checkpoint("STAGE2_PROGRESS", status="RUNNING", sealed=sealed)
        print(label, "solver CPU seconds", result["cpu_s"], flush=True)

    solve(remaining, plan["knobs"], end, save)
    assert sealed.keys() == commitments["sheets"].keys()
    seal = checkpoint("STAGE2_SEAL", status="SEALED_BEFORE_GRADING", sheets=sealed)
    rows = {}
    for label, spec in commitments["sheets"].items():
        check(end)
        data = read(ROOT / verify(spec["answer"])["path"])
        result = read(ROOT / verify(seal["sheets"][label])["path"])
        rows[label] = grade_sheet(label, data, result, (ROOT / spec["answer"]["path"]).parent)
    stats = summary(rows)
    passed = (stats["reads"] >= plan["gate"]["required_reads"]
              and stats["wrong_site_zero_sheets"] == stats["control_keys"] == 0)
    checkpoint("STAGE2", status="P19_PASS" if passed else "P19_FAIL", **stats)
    extension_plan = plan["extension"]
    if end - awake() < extension_plan["total_cap"] + 60:
        checkpoint("STAGE3", status="NOT_RUN_TIME_RESERVATION", remaining_awake_s=round(end - awake(), 3))
        return
    end = begin("STAGE3")
    fragments = read(ROOT / verify(commitments["fragments"])["path"])
    tasks, fragments = extension(plan["inputs"], fragments, end)
    stats = summary(panel("STAGE3", tasks, plan, end, fragments))
    assert stats["cpu_s"] <= extension_plan["total_cap"]
    checkpoint("STAGE3", status="REPORT_ONLY", **stats)


if __name__ == "__main__":
    interruptible()
    try:
        resume()
    except Exception as exc:
        checkpoint("RESUME_ERROR", status="INTERRUPTED", error=repr(exc))
        raise
