"""Reproduce the primary reports under a checked source-only input allowlist."""

import json
import sys
import time

# Installing the audit hook before loading any adapter is intentional.
from receipt_audit import OBSERVED, pin
import audit


def main():
    start = time.monotonic()
    original_outputs = audit.OUTPUT
    original_bulk = audit.BULK
    independent = original_bulk / "primary_reproduction"
    audit.OUTPUT = independent / "receipts"
    audit.BULK = independent / "bulk"
    assert len(sys.argv) == 1
    audit.main()
    comparison = {}
    for arm in audit.ARMS:
        basename = f"{arm.lower()}.json"
        before = json.loads((original_outputs / basename).read_text())
        after = json.loads((audit.OUTPUT / basename).read_text())
        before.pop("runtime_seconds")
        after.pop("runtime_seconds")
        assert before == after, arm
        comparison[arm] = {"all_fields_except_runtime_equal": True, **pin(audit.OUTPUT / basename)}
    filename = "synthetic_stubs_all.json"
    assert (original_bulk / filename).read_bytes() == (audit.BULK / filename).read_bytes()
    receipt = {"arm_receipts": comparison, "stub_bytes_identical": True,
               "observed_open_paths": sorted(str(path.relative_to(audit.ROOT)) for path in OBSERVED),
               "runtime_seconds": time.monotonic() - start}
    print(audit.write_json(original_outputs / "reproduction.json", receipt), flush=True)


if __name__ == "__main__":
    main()
