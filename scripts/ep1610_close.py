"""Collect local reproduction hashes and harvest compact SAT metadata."""
from ep1610_runtime import OUT, ROOT, WORK, checkpoint
from fm1577_common import GIB, read
from hr1604_runtime import pin


def close():
    trials = [read(p) for p in sorted(OUT.glob("RUN_*.json"))]
    files = [path for path in WORK.rglob("*") if path.is_file()]
    removed = []
    scratch = tuple(WORK / leaf for leaf in ("cache", "tmp", "logs"))
    for path in files:
        if path.stat().st_size >= GIB and any(path.is_relative_to(leaf) for leaf in scratch):
            removed.append(pin(path))
            path.unlink()
    keep = [path for path in files if path.exists()]
    required = [path for path in keep if path.is_relative_to(WORK / "inputs")
                or path.is_relative_to(WORK / "certificates")]
    raw = []
    for trial in trials:
        spec = trial["output"]
        if spec:
            path = ROOT / spec["path"]
            assert pin(path) == spec, path
            raw.append(spec)
    assert trials and all(r["reaped"] for r in trials)
    diagnostics = [pin(WORK / f"logs/{trial['tag']}.log") for trial in trials
                   if trial["status"] == "ERROR"]
    checkpoint("RETENTION", status="COMPLETE", kept_file_count=len(keep),
               kept_bytes=sum(path.stat().st_size for path in keep),
               retained_inputs_and_certificates=[pin(p) for p in sorted(required)],
               raw_run_outputs=raw, retained_error_logs=diagnostics, removed_gib_scratch=removed,
               original_stage_commands=[
                   "~/eyeloop/venv/bin/python -B scripts/ep1610_archive.py",
                   "~/eyeloop/venv/bin/python -B scripts/ep1610_pins.py",
                   "~/eyeloop/venv/bin/python -B scripts/ep1610_run.py baseline",
                   "~/eyeloop/venv/bin/python -B scripts/ep1610_stages.py diagnosis",
                   "Use the mode order in PLAN.md for ep1610_stages.py toys and benchmark",
               ],
               input_regeneration=[
                   "mkdir -p generated/ep1610/inputs",
                   "PYTHONPATH=scripts ~/eyeloop/venv/bin/python -B -c "
                   "'from ep1610_archive import PANEL, export; [export(case) for case in PANEL]'",
               ],
               trials_reaped=len(trials),
               sum_child_cpu_seconds=round(sum(x["cpu_seconds"] for x in trials), 3),
               max_child_rss_bytes=max(x["peak_rss_bytes"] for x in trials))


if __name__ == "__main__":
    close()
