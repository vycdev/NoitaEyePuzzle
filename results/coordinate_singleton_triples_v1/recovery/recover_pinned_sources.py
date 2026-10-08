"""Reverse only the two documented harness edits and check original pins."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
CURRENT = (ROOT / "frozen_controls.py").read_bytes()
PIN1 = "7ef4dbb28fe0dfbd3e298922d3213b5b9a928c01098cabb90fbb259c57414531"
PIN2 = "f06026d4fcdb7bcae6e2d6214eda15a477181a49114ea59b312c2f044f212038"

CURRENT_WIDTH = b'        for width in (control["width"] for control in MENU["positive_controls"]):\n'
OLD_WIDTH = b'        for width in MENU["widths"]:\n'
V2_CROSS = (
    b'        crossing_check = width in (5, 7)\n'
    b'        if crossing_check:\n'
    b'            assert cross_hits > 0\n'
)
V1_CROSS = b'        assert cross_hits > 0\n'
V2_RESULT_FIELD = b'            "crossing_block_case_expected": crossing_check,\n'

if CURRENT.count(CURRENT_WIDTH) != 1:
    raise RuntimeError("the pinned width-menu correction is not uniquely present")
if CURRENT.count(V2_CROSS) != 1 or CURRENT.count(V2_RESULT_FIELD) != 1:
    raise RuntimeError("the pinned crossing-event correction is not uniquely present")

revision_02 = CURRENT.replace(CURRENT_WIDTH, OLD_WIDTH, 1)
revision_01 = revision_02.replace(V2_CROSS, V1_CROSS, 1).replace(V2_RESULT_FIELD, b"", 1)

def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()

found1 = digest(revision_01)
found2 = digest(revision_02)
match1 = found1 == PIN1
match2 = found2 == PIN2

if match1:
    (HERE / "frozen_controls_revision_01_RECOVERED.py").write_bytes(revision_01)
if match2:
    (HERE / "frozen_controls_revision_02_RECOVERED.py").write_bytes(revision_02)

receipt = {
    "method": "reverse only the exact harness edits recorded in ATTEMPT_01.md and ATTEMPT_02.md; no semantic guessing",
    "current_source_sha256": digest(CURRENT),
    "revision_01": {
        "pinned_sha256": PIN1,
        "reconstructed_sha256": found1,
        "recovered_exact_bytes": match1,
        "status": "RECOVERED_EXACT" if match1 else "UNRECOVERABLE_HASH_MISMATCH",
    },
    "revision_02": {
        "pinned_sha256": PIN2,
        "reconstructed_sha256": found2,
        "recovered_exact_bytes": match2,
        "status": "RECOVERED_EXACT" if match2 else "UNRECOVERABLE_HASH_MISMATCH",
    },
    "scope": "source reconstruction only; no controls rerun and no data files read",
}
(HERE / "RECOVERY_RECEIPT.json").write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
print(json.dumps(receipt, indent=2))
