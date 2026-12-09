"""Pin W435 source, compact receipts and bulk transcripts for exact replay."""

import sys
from pathlib import Path

from prepare import GEN, HOME, OLD, OLD_GEN, OUT, ROOT
from support import load, save, sha
import pysat


def item(path):
    return {"path": str(path.relative_to(ROOT)), "bytes": path.stat().st_size, "sha256": sha(path)}


def main():
    preflight = load(OUT / "preflight.json")
    campaign = load(OUT / "campaign.json")
    proof_replays = load(OUT / "proof_replays.json")
    audit = load(OUT / "independent_replay.json")
    assert campaign["state"] != "running"
    known_bulk = {"masked_packets.json", "physical_packets.json", "supplied_histories.json",
                  "later_seeds.json", "prelaunch_campaign.json", "pre_replay_cap_campaign.json",
                  "tiny_unrestricted.rup"}
    known_bulk.update(f"followup_{test}.rup.gz" for test in ("valid", "premature", "truncated"))
    for record in campaign["records"]:
        known_bulk.update(record[key] for key in ("trace", "proof") if record.get(key))
    sources = [ROOT / path for path in (
        "data/derived/messages.json", "data/derived/trigrams.csv", "notes/work/WORK_W392.md",
        "notes/work/WORK_W415.md", "results/work/W392/accepted_upper.json",
        "results/work/W392/frontier.json", "results/work/W374/historical.json",
        "scripts/work/W415/packets.py", "scripts/work/W415/pinned.py",
        "scripts/work/W415/calibrate.py", "scripts/work/W415/euler_orbit.py",
        "scripts/work/W415/chart_walk.cpp", "scripts/work/W392/root_rup.cpp",
        "scripts/work/W374/incremental_rup.py",
    )]
    sources.extend(OLD / f"{name}.json" for name in
                   ("summary", "manifest", "packets", "later", "eye_replay", "euler_orbit"))
    results = [path for path in sorted(OUT.glob("*.json")) if path.name != "manifest.json"]
    assert all(path.stat().st_size < 1024**2 for path in results)
    assert sum(path.stat().st_size for path in results) < 5 * 1024**2
    save(OUT / "manifest.json", {
        "python": sys.version, "pysat": pysat.__version__,
        "archived_w415_witness_directory": str(OLD_GEN),
        "archives_pinned_by": "results/work/W415/later.json and results/work/W415/manifest.json",
        "commands_from_repository_root": [
            'export TMPDIR="$PWD/generated/work_W435"',
            "mkdir -p scripts/work/W435 results/work/W435 generated/work_W435",
            "~/eyeloop/venv/bin/python -B scripts/work/W435/prepare.py",
            "~/eyeloop/venv/bin/python -B scripts/work/W435/run.py "
            "--stop-before <UTC-writeup-reserve> --prior-cpu-allowance 88",
            "~/eyeloop/venv/bin/python -B scripts/work/W435/replay_more.py "
            "--stop-before <UTC-writeup-reserve>",
            "~/eyeloop/venv/bin/python -B scripts/work/W435/audit.py",
            "~/eyeloop/venv/bin/python -B scripts/work/W435/manifest.py",
        ],
        "recorded_continuation": {
            "checkpoint": "generated/work_W435/pre_replay_cap_campaign.json",
            "command": "~/eyeloop/venv/bin/python -B scripts/work/W435/run.py "
                       "--stop-before 2026-12-09T20:20:00Z --prior-cpu-allowance 2 --resume",
        } if campaign.get("resume_utc") else None,
        "scripts": [item(path) for path in sorted(HOME.glob("*.py"))],
        "inputs_and_reference_sources": [item(path) for path in sources],
        "results": [item(path) for path in results],
        "bulk": [item(GEN / name) for name in sorted(known_bulk) if (GEN / name).is_file()],
        "search_preflight_cpu_seconds": campaign["search_preflight_cpu_seconds"],
        "replay_cpu_seconds": campaign["replay_cpu_seconds"] + proof_replays["cpu_seconds"] +
        audit["cpu_seconds"],
        "cohort_sha256": preflight["packet_sha256"],
        "decision": audit["decision"],
        "note": "notes/work/WORK_W435.md",
    })


if __name__ == "__main__":
    main()
