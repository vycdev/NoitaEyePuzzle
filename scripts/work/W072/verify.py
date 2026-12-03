"""Audit W072 receipts and independently rerun the original fixed seeded trial."""

import ast
import hashlib
import io
import json
import re
import time
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

import screen

ROOT = screen.ROOT
HERE = screen.HERE
OUTPUTS = ROOT / "results/work/W072"
PROTOCOL = ROOT / "notes/work/WORK_W072.md"
MAIN_RESULTS = (
    "primary", "census", "oracle", "neighbors", "joint", "anchor_budget",
    "sensitivity", "copy_probability", "redacted_chart", "one_mask",
)
SINGLE_PRIORS = {
    "census": "primary",
    "joint": "primary",
    "copy_probability": "census",
    "redacted_chart": "joint",
    "one_mask": "joint",
}


def hash_text(value):
    return hashlib.sha256(value.encode()).hexdigest()


def protocol_text(note, index):
    marker = f"### Follow-up {index}" if index else "## Test as fixed before running\n"
    section = note.split(marker, 1)[1]
    return section.split("\n### Follow-up", 1)[0].split("\n## What was run", 1)[0].strip()


def audit_pins():
    note = PROTOCOL.read_text(encoding="utf-8")
    inputs = set(screen.W012.CORPORA.values())
    corpus_receipts = {}
    archived_hashes = {}
    scripts = {}
    sizes = {}
    for index, name in enumerate(MAIN_RESULTS):
        path = OUTPUTS / f"{name}.json"
        data = json.loads(path.read_text(encoding="utf-8"))
        expected_protocol = protocol_text(note, index)
        assert hash_text(expected_protocol) == data["protocol_sha256"]
        freeze = re.search(r"Frozen (\S+Z)", expected_protocol)[1]
        assert freeze < data["started_utc"] <= data["finished_utc"]
        assert set(data["inputs"]) == inputs
        for input_path, identity in data["inputs"].items():
            corpus = ROOT / input_path
            assert corpus.stat().st_size == identity["bytes"]
            assert screen.digest(corpus) == identity["sha256"]
            corpus_receipts[input_path] = identity
        assert data["command"] == f"python3 -B scripts/work/W072/{'screen' if name == 'primary' else name}.py"
        for filename, expected in data["scripts"].items():
            source_path = HERE / filename
            if name == "primary" and filename == "screen.py":
                source_path = Path(screen.W012.__file__)
            assert screen.digest(source_path) == expected
            scripts[str(source_path.relative_to(ROOT))] = expected
        for dependent, expected in data.get("prior_receipts", {}).items():
            assert archived_hashes[dependent.removesuffix(".json")] == expected
        if name in SINGLE_PRIORS:
            assert archived_hashes[SINGLE_PRIORS[name]] == data["prior_receipt_sha256"]
        sizes[name] = path.stat().st_size
        assert sizes[name] < 1024 ** 2
        archived_hashes[name] = screen.digest(path)
    assert sum(sizes.values()) < 5 * 1024 ** 2
    for script in HERE.glob("*.py"):
        ast.parse(script.read_text(encoding="utf-8"), filename=script.name)
    return corpus_receipts, archived_hashes, sizes, scripts


def primary_rerun():
    """Capture a new run without replacing the immutable primary receipt."""
    destination = OUTPUTS / "primary.json"
    archived = json.loads(destination.read_text(encoding="utf-8"))
    observed = {}

    def record(path, value, *, encoding):
        assert path == destination and not observed
        observed.update(json.loads(value))
        return len(value)

    with patch.object(Path, "write_text", record), redirect_stdout(io.StringIO()):
        screen.main()
    changed = {"started_utc", "finished_utc", "elapsed_seconds", "protocol_sha256"}
    assert {k: v for k, v in observed.items() if k not in changed} == {
        k: v for k, v in archived.items() if k not in changed
    }
    return {
        "elapsed_seconds": observed["elapsed_seconds"],
        "audited_queries": observed["audited_queries_including_repeated_patterns"],
        "all_scientific_fields_equal": True,
    }


def main():
    utc, t0 = screen.W012.utc(), time.monotonic()
    books, archived, sizes, scripts = audit_pins()
    fresh_primary = primary_rerun()
    receipt = {
        "work_item": "W072", "stage": "closeout-verification",
        "started_utc": utc, "finished_utc": screen.W012.utc(),
        "elapsed_seconds": round(time.monotonic() - t0, 6),
        "command": "python3 -B scripts/work/W072/verify.py",
        "verifier_sha256": screen.digest(Path(__file__)),
        "corpus_inputs": books, "archived_result_sha256": archived,
        "archived_result_sizes": sizes, "scripts_sha256_by_relative_path": scripts,
        "primary_exact_rerun": fresh_primary,
        "primary_receipt_note": (
            "The primary receipt used basenames for two screen.py files and retained W012's hash. "
            "Census and subsequent stages separately pin the W072 implementation. This audit "
            "records both full paths and preserves the original primary receipt."
        ),
    }
    (OUTPUTS / "verification.json").write_text(json.dumps(receipt, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("Verified", len(archived), "receipts and all deterministic primary fields.")


if __name__ == "__main__":
    main()
