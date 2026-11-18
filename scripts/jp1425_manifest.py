"""Inventory only the ignored JOINT43 working directory."""
import platform
import sys

from jp1425_runtime import OUT, WORK, load, pin, write


def manifest():
    stage1 = OUT / "STAGE1.json"
    rev = load(stage1)["freeze_commit"] if stage1.exists() else "<published-filter-commit>"
    files = [pin(path) for path in sorted(WORK.rglob("*"))
             if path.is_file() and path.name not in {".gitignore", "REGEN_START.json"}
             and not path.is_relative_to(WORK / "cache")
             and not path.is_relative_to(WORK / "tmp")]
    python = "/Users/vycdev/eyeloop/venv/bin/python -B"
    write(OUT / "BULK_MANIFEST.json", dict(
        files=files, total_bytes=sum(row["bytes"] for row in files),
        environment=dict(python=sys.version, platform=platform.platform(), compiler="Apple clang++ -O3 -std=c++17"),
        regeneration=dict(
            setup="Run in a disposable checkout with the pinned DOMAIN43 build/assets and matching origin/main. Export JP1425_REGENERATE=1 to start a new awake clock. Time-capped search traces can differ with scheduling.",
            commands=[f"{python} scripts/jp1425_replay.py",
                      f"{python} scripts/jp1425_run.py build",
                      f"{python} scripts/jp1425_run.py toy",
                      f"{python} scripts/jp1425_run.py control_counts",
                      f"{python} scripts/jp1425_run.py control",
                      f"{python} scripts/jp1425_run.py count43 {rev}",
                      f"{python} scripts/jp1425_run.py pilot",
                      f"{python} scripts/jp1425_fresh.py {rev}"],
            conditional_panel=[f"{python} scripts/jp1425_run.py panel {tag}"
                               for tag in ("en", "fi", "null")],
            source="Fresh seed, public source and generator pins are in FRESH_SOURCES.json if Stage 3 completed.")))


if __name__ == "__main__":
    manifest()
