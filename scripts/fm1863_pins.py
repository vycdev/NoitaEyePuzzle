"""Pin historical public scripts and metadata for the local-menu puzzle check."""
from hashlib import sha256
import json
from pathlib import Path
import subprocess

from ft1578_runtime import ROOT, awake, pin, utc, write

OUT = ROOT / "results/forbidmenu_1863_20261126"
WORK = OUT / "generated"
LENGTHS = [98, 102, 117, 101, 136, 123, 118, 119, 113]
FRAME = "results/commtrim_1761_20261125/PROTOCOL.json"
HISTORY = {
    1804: ("c6710930113b276e9bdfa9460c45b6f70ce89ef3", "forbid_1804",
           ("fb1804_exact.cpp", "fb1804_extend.py", "fb1804_run.py", "fb1804_sources.py"),
           ("FREEZE", "BASE_PATTERNS", "EXTRA_FREEZE", "EXTRA_PATTERNS", "STAGE2", "STAGE3",
            "STAGE4_PILOT", "VERIFY"), "FORBID"),
    1807: ("ffa353e6ca1a5f0dca4ffc327fd4d37ea6b9f239", "jointrule_1807",
           ("jr1807_run.py", "jr1807_data.py", "jr1807_joint.cpp", "jr1807_solver.py"),
           ("FREEZE", "TINY", "STAGE2", "STAGE3"), "JOINTRULE"),
    1810: ("d85919bd0efd1acdd8711c21d50d37cca941c43b", "driftrule_1810",
           ("dr1810_run.py", "dr1810_data.py", "dr1810_sources.py", "dr1810_audit.py",
            "dr1810_drift.py", "dr1810_paths.cpp", "dr1810_sat.py", "dr1810_advance_core.py"),
           ("FREEZE", "SOURCES_FINAL", "STAGE2", "STAGE3", "STAGE4"), "DRIFTRULE"),
}
LEDGERS = ("notes/IDEAS.md", "notes/EYE_FACTS.md")
EXTRA_NOTES = tuple(f"notes/{name}_20261126.md" for name in ("SITEANCHOR", "EXACTTRACK", "TRACKSCALE"))
SEARCH = (r"forbid.?menu|letter.dependent.{0,85}(exact|census)|"
          r"(per.position|per.clock).{0,50}menu|window census|"
          r"menu.{0,80}forbidden|forbidden.{0,80}menu|nondeterministic.{0,80}(local|window)")


def age():
    start = json.loads((OUT / "START.json").read_text())
    elapsed = awake() - start["start_awake"]
    if not 0 <= elapsed < start["hard_awake_seconds"]:
        raise TimeoutError(f"Step 1863 reached the awake deadline at {elapsed:.3f}s")
    return round(elapsed, 3)


def record(name, **fields):
    path = OUT / f"{name}.json"
    if path.exists():
        raise FileExistsError(path)
    write(path, dict(utc=utc(), awake_seconds=age(), **fields))


def history_pins():
    for step, (revision, folder, scripts, receipts, note) in HISTORY.items():
        paths = [f"scripts/{script}" for script in scripts]
        paths += [f"results/{folder}_20261126/{receipt}.json" for receipt in receipts]
        paths += [f"notes/{note}_20261126.md"]
        for path in paths:
            archived = subprocess.check_output(
                ["git", "show", f"{revision}:{path}"], cwd=ROOT, timeout=30
            )
            current = pin(ROOT / path)
            assert current["sha256"] == sha256(archived).hexdigest(), path
            yield dict(step=step, revision=revision, **current)


def stage0():
    record("STAGE0_START", raw_eye_reads=0)
    audited = [*LEDGERS, *EXTRA_NOTES,
               *(f"notes/{entry[-1]}_20261126.md" for entry in HISTORY.values())]
    search = subprocess.run(["rg", "-in", SEARCH, *audited], cwd=ROOT,
                            capture_output=True, text=True, timeout=30)
    assert search.returncode in (0, 1)
    hits = [line.split(":", 2)[:2] for line in search.stdout.splitlines()]
    historical = list(history_pins())
    frame = json.loads((ROOT / FRAME).read_text())["framing"]
    assert frame["lengths"] == LENGTHS and sum(LENGTHS) == 1027
    assert len(frame["opening_pairs"]) == 36
    record(
        "STAGE0", status="PASS", pins=historical, frame=pin(ROOT / FRAME), audited=audited,
        ledger_pattern=SEARCH, matching_line_coordinates=hits,
        facts_reviewed=[91, 94, 95, 96, 97, 117], duplicate=False,
        scope=("1800 used fixed rules and a statistic. 1804 tested one fixed rule per census. "
               "1807 and 1810 still fixed the rule. 1814 and 1816 tried whole-message "
               "tracking for compact fixed rules."),
        body_lengths=LENGTHS, body_glyphs=1027, raw_eye_reads=0,
        rebuild="Archived framing checked here. Actual message reconstruction is conditional on Stage 3.",
    )


if __name__ == "__main__":
    stage0()
