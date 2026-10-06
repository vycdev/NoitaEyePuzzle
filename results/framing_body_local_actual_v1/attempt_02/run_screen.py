"""Per-body independent fractionation screen; actual input only after STARTED checks."""
from __future__ import annotations

import hashlib
import importlib.util
import itertools
import json
import re
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
OUT = Path(__file__).resolve().parent
STARTED = OUT / "STARTED.json"
BRIEF = ROOT / "scratch/luna_breadth_brief_v3.md"
INPUT = ROOT / "scratch/luna_first_eight_input_v1.json"


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verify_freeze() -> dict:
    marker = json.loads(STARTED.read_text(encoding="utf-8"))
    if marker.get("status") != "STARTED":
        raise ValueError("STARTED marker state")
    if marker.get("source_sha256") != sha(Path(__file__)):
        raise ValueError("screen source changed after STARTED")
    for relative, expected in marker["pinned_files"].items():
        path = ROOT / relative
        if sha(path) != expected:
            raise ValueError(f"pinned file changed: {relative}")
    m = re.search(r"(?m)^SHA256: ([0-9a-f]{64})\r?$", BRIEF.read_text(encoding="utf-8"))
    if not m or m.group(1) != marker["brief_input_sha256"]:
        raise ValueError("literal brief digest mismatch")
    return marker


def main() -> None:
    marker = verify_freeze()
    # Import the exact frozen attempt_02 full-vector decoder only after all source
    # and controls pins have passed. Input bytes are first read below this line.
    helper = ROOT / marker["decoder_source"]
    spec = importlib.util.spec_from_file_location("frozen_roundtrip_controls", helper)
    if spec is None or spec.loader is None:
        raise RuntimeError("cannot load pinned decoder")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    blob = INPUT.read_bytes()
    observed_digest = hashlib.sha256(blob).hexdigest()
    if observed_digest != marker["brief_input_sha256"]:
        raise ValueError("first-eight input digest differs from literal brief digest")
    body_rows = json.loads(blob)["body_rows"]
    expected_lengths = marker["menu"]["body_lengths"]
    if [len(body) for _, body in body_rows] != expected_lengths:
        raise ValueError("body length mismatch")
    if any(type(value) is not int or not 0 <= value <= 82 for _, body in body_rows for value in body):
        raise ValueError("input label outside canonical 0..82")
    if len(body_rows) != 8:
        raise ValueError("expected exactly eight bodies")

    start = time.monotonic()
    perms = list(itertools.permutations(range(3)))
    body_results = []
    total = 0
    for body_index, (name, body) in enumerate(body_rows):
        rows = []
        for perm in perms:
            for reverse in (False, True):
                for period in range(1, len(body) + 1):
                    decoded = module.decode_vector(body, perm, reverse, period)
                    packed = bytes(25 * a + 5 * b + c for a, b, c in decoded)
                    rows.append({
                        "permutation": list(perm),
                        "direction": "reverse" if reverse else "forward",
                        "period": period,
                        "support": len(set(decoded)),
                        "decoded_vector_sha256_packed_0_124_bytes": hashlib.sha256(packed).hexdigest(),
                    })
                    total += 1
        body_results.append({
            "body_index": body_index,
            "name": name,
            "body_length": len(body),
            "minimum_support": min(row["support"] for row in rows),
            "settings_with_support_le_30": sum(row["support"] <= 30 for row in rows),
            "settings_checked": len(rows),
            "settings": rows,
        })
    elapsed = time.monotonic() - start
    if elapsed > marker["menu"]["process_cap_seconds"]:
        with (OUT / "TIMEOUT.json").open("x", encoding="utf-8", newline="\n") as f:
            json.dump({"status": "UNKNOWN_TIMEOUT", "elapsed_seconds": elapsed, "settings_completed": total}, f, indent=2)
            f.write("\n")
        raise TimeoutError("screen exceeded frozen process cap")
    result = {
        "status": "COMPLETED",
        "scope": "Necessary per-body support filter for independent fixed digit-slot permutation, whole-digit direction and reset-aligned period; passing does not prove one pooled shared codebook.",
        "input_sha256": observed_digest,
        "brief_input_sha256": marker["brief_input_sha256"],
        "menu": marker["menu"],
        "total_settings": total,
        "decoded_vector_digest_encoding": "For each recovered triple (a,b,c), append one byte 25*a+5*b+c (0..124), then SHA-256 the full ordered byte vector.",
        "elapsed_seconds": elapsed,
        "bodies": body_results,
    }
    with (OUT / "result.json").open("x", encoding="utf-8", newline="\n") as f:
        json.dump(result, f, indent=2)
        f.write("\n")
    completion = {"status": "COMPLETED", "result_sha256": sha(OUT / "result.json"),
                  "input_sha256": observed_digest, "total_settings": total}
    with (OUT / "COMPLETION.json").open("x", encoding="utf-8", newline="\n") as f:
        json.dump(completion, f, indent=2)
        f.write("\n")


if __name__ == "__main__":
    main()
