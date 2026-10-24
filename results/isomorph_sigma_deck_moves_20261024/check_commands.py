"""Run only documentation/map checks, with explicit timeouts and UTC guard."""
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import platform
import re
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent
DEADLINE = datetime(2026, 10, 24, 14, 21, 57, tzinfo=timezone.utc)


def main():
    assert datetime.now(timezone.utc) < DEADLINE
    report = ROOT / "notes/ISOMORPH_SIGMA_DECK_MOVES_20261024.md"
    linked = []
    for target in re.findall(r"\]\(([^)]+)\)", report.read_text(encoding="utf-8")):
        if "://" not in target:
            p = (report.parent / target.split("#", 1)[0]).resolve()
            assert p.is_relative_to(ROOT) and p.is_file(), target
            linked.append(target)
    baseline = json.loads((OUT / "BASELINE_MANIFEST.json").read_text(encoding="utf-8"))
    protected = [r for r in baseline["read_exact_paths"] if r["path"] not in
                 ("AGENTS.md", "README.md", "notes/IDEAS.md")]
    for row in protected:
        assert hashlib.sha256((ROOT / row["path"]).read_bytes()).hexdigest() == row["sha256"], row["path"]
    first = (ROOT / "notes/IDEAS.md").read_text(encoding="utf-8").split("\n\n", 1)[0].splitlines()
    assert len(first) == 5 and all(line.endswith(".") for line in first)
    commands = [([sys.executable, "scripts/build_research_map.py"], 60),
                (["node", "tests/test_research_map.cjs"], 60),
                (["git", "diff", "--check"], 30)]
    rows = []
    for args, cap in commands:
        now = datetime.now(timezone.utc)
        assert now < DEADLINE
        start = time.monotonic()
        p = subprocess.run(args, cwd=ROOT, capture_output=True, text=True,
                           timeout=min(cap, (DEADLINE-now).total_seconds()))
        rows.append({"command": args, "timeout_seconds": cap, "start_utc": now.isoformat(),
                     "wall_seconds": round(time.monotonic()-start, 6), "exit_code": p.returncode,
                     "stdout": p.stdout, "stderr": p.stderr})
        assert p.returncode == 0, rows[-1]
    obj = {"status": "PASS", "report_local_links": len(linked), "unchanged_prior_sources": len(protected),
           "daily_summary_sentences": len(first), "python": platform.python_version(),
           "dependencies": "Python standard library; Node only for required research-map tests",
           "checks": rows,
           "staged_artifact_budget": "Run separately after staging this receipt and all final documentation."}
    target = OUT / "CHECKS.json"
    assert not target.exists()
    target.write_text(json.dumps(obj, indent=2)+"\n", encoding="utf-8", newline="\n")
    print(json.dumps({k: v for k, v in obj.items() if k != "checks"}))


if __name__ == "__main__":
    main()
