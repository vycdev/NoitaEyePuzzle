"""Reproduce the W328 receipts in a source-allowlisted checkout with no Eye inputs."""

import argparse
from pathlib import Path
import shutil
import subprocess
import sys
import time
import urllib.request

import screen
from stretch import DATA


ROOT = screen.ROOT
OWNED = screen.HERE
DEPENDENCIES = (
    "scripts/corpus.py",
    "scripts/tier1_numeric_isomorphs.py",
    "scripts/work/W012/screen.py",
    "scripts/work/W150/prepare.py",
)
SOURCES = tuple(str(path.relative_to(ROOT)) for path in (screen.VERSE, screen.PROSE))
ARCHIVES = tuple(f"generated/work_W328/{key}.xml" for key, _ in DATA)
PLAN = (
    ("replay.py", "fixtures", None),
    ("screen.py", "freeze", "freeze"),
    ("screen.py", "calibration", "calibration"),
    ("screen.py", "holdout", "holdout"),
    ("replay.py", "verify", "replay"),
    ("followups.py", "enumeration", "enumeration"),
    ("followups.py", "strict", "strict"),
    ("followups.py", "exact_vector", "exact_vector"),
    ("followups.py", "census", "census"),
    ("adaptive.py", "adaptive", "adaptive"),
    ("adaptive.py", "matched_lines", "matched_lines"),
    ("adaptive.py", "word_noise", "word_noise"),
    ("stretch.py", "endpoints", "endpoints"),
    ("stretch.py", "archive", "archive"),
    ("stretch.py", "hard_count", "hard_count"),
    ("lexical.py", None, "lexical"),
    ("dose.py", "dose", "dose"),
    ("dose.py", "formula", "formula"),
    ("priority.py", None, "dose_priority"),
)
VOLATILE = {"utc", "complete_utc", "wall_s"}


def fetch_archive():
    for key, title in DATA:
        url = f"https://aineistot.finlit.fi/exist/apps/skvr/api/document/main/{key}.xml"
        out = screen.GENERATED / f"{key}.xml"
        if out.exists():
            continue
        with urllib.request.urlopen(url, timeout=15) as response:
            data = response.read(150001)
            assert len(data) <= 150000 and response.headers.get_content_type() == "application/xml"
        receipt = screen.RESULTS / "archive.json"
        if receipt.exists():
            import hashlib
            expected = screen.read_json(receipt)["sources"][title]["sha"]
            assert expected == {"bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}
        with out.open("xb") as handle:
            handle.write(data)


def verified_reproduction():
    clock = time.monotonic()
    protocol = screen.GENERATED / "primary_protocol.md"
    freeze = screen.read_json(screen.RESULTS / "freeze.json")
    assert screen.fingerprint(protocol) == freeze["protocol_note_before_results"]
    for path, digest in freeze["inputs_and_code"].items():
        assert screen.fingerprint(ROOT / path) == digest
    scratch = screen.GENERATED / "isolated"
    scratch.mkdir()
    scripts = sorted(str(path.relative_to(ROOT)) for path in OWNED.glob("*.py"))
    for path in (*scripts, *DEPENDENCIES, *SOURCES, *ARCHIVES):
        dst = scratch / path
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / path, dst)
    (scratch / "results/work/W328").mkdir(parents=True)
    (scratch / "notes/work").mkdir(parents=True)
    shutil.copyfile(protocol, scratch / "notes/work/WORK_W328.md")
    receipts = {}
    log = screen.GENERATED / "isolated_run.log"
    with log.open("x", encoding="utf-8") as handle:
        for script, stage, receipt in PLAN:
            args = [sys.executable, "-B", f"scripts/work/W328/{script}"]
            if stage:
                args.append(stage)
            subprocess.run(args, cwd=scratch, check=True, stdout=handle,
                           stderr=subprocess.STDOUT, timeout=180)
            print("Replayed", script, stage or "", flush=True)
            if receipt:
                relative = f"results/work/W328/{receipt}.json"
                observed = screen.read_json(scratch / relative)
                expected = screen.read_json(ROOT / relative)
                assert {k: v for k, v in observed.items() if k not in VOLATILE} == {
                    k: v for k, v in expected.items() if k not in VOLATILE
                }, relative
                receipts[relative] = screen.fingerprint(ROOT / relative)
    bulk = {
        str(path.relative_to(ROOT)): screen.fingerprint(path)
        for path in screen.GENERATED.glob("*.json")
    }
    for path, receipt in bulk.items():
        assert screen.fingerprint(scratch / path) == receipt
    total_bytes = sum(item["bytes"] for item in receipts.values())
    largest = max(item["bytes"] for item in receipts.values())
    assert total_bytes < 5 * 1024**2 and largest < 1024**2
    checks = {
        "complete_utc": screen.utc(),
        "wall_s": round(time.monotonic() - clock, 6),
        "reproduced_receipts": receipts,
        "reproduced_bulk": bulk,
        "inputs_and_code": {
            path: screen.fingerprint(ROOT / path)
            for path in (*scripts, *DEPENDENCIES, *SOURCES, *ARCHIVES)
        },
        "initial_protocol": screen.fingerprint(protocol),
        "commands_after_archived_inputs": [
            ["python3", "-B", f"scripts/work/W328/{script}", *([stage] if stage else [])]
            for script, stage, _ in PLAN
        ],
        "compact_receipt_bytes_before_manifest": total_bytes,
        "largest_compact_receipt": largest,
        "volatile_fields": sorted(VOLATILE),
        "python_version": sys.version.split()[0],
        "isolated_tree_source_data": list((*SOURCES, *ARCHIVES)),
        "eye_data": False,
    }
    screen.write_json(screen.RESULTS / "manifest.json", checks)
    print(f"{len(receipts)} receipts and {len(bulk)} generated files reproduced.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fetch-archive", action="store_true", help="Fetch the four exact SKVR XML files")
    args = parser.parse_args()
    if args.fetch_archive:
        fetch_archive()
    else:
        verified_reproduction()


if __name__ == "__main__":
    main()
