"""Write compact hashes for the ignored ENDREPAIR inputs and outputs."""
import sys

from er1459_watch import OUT, WORK, checkpoint, children, ensure_time, setup
from sc1409_replay_io import pin, read, write

PYTHON = "/Users/vycdev/eyeloop/venv/bin/python"


def hashes():
    areas = ("inputs", "answers", "outputs")
    artifacts = [pin(p) for area in areas for p in sorted((WORK / area).iterdir())
                 if p.is_file() and p.stat().st_size and not p.name.startswith("manifest.")]
    write(WORK / "outputs" / "manifest.json", artifacts)


def record():
    ensure_time("4")
    checkpoint("STAGE4_START", status="CLOSEOUT")
    timing = children([("manifest", 180, ["scripts/er1459_manifest.py", "hashes"])])["manifest"]
    assert timing["returncode"] == 0 and timing["reaped"]
    artifacts = read(WORK / "outputs" / "manifest.json")
    checkpoint("BULK_MANIFEST", status="HASHED", artifacts=artifacts, timing=timing,
               freeze=pin(OUT / "FREEZE.json") if (OUT / "FREEZE.json").exists() else None,
               regeneration={
                   "runtime": "Mac arm64, pinned TAILENC root dylib and both frozen R2 tables",
                   "interpreter": PYTHON,
                   "setup": "Create generated/er1459/{inputs,answers,outputs,tmp,cache} and START.json. "
                            "Re-hashing inputs and certificate replay are deterministic. Timing, "
                            "watchdog histories and capped CP-SAT incumbents can vary.",
                   "prepare": "scripts/er1459_preflight.py; scripts/er1459_panel.py prepare",
                   "checks": "scripts/er1459_panel.py checks",
                   "run": "er1459_panel.py pilot; er1459_panel.py panel; er1459_grade.py",
                   "reports": "Each solver command, seed and child budget is in its matching stage receipt.",
               })
    checkpoint("CLOSEOUT", status="RESEARCH_COMPLETE", all_owned_children_reaped=True,
               artifact_count=len(artifacts), generated_bytes=sum(r["bytes"] for r in artifacts))


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "hashes":
        hashes()
    else:
        setup()
        record()
