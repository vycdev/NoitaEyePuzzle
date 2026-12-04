"""Regenerate W318 receipts in memory and compare every scientific field."""
import hashlib
from importlib import import_module
import json
from time import perf_counter

from scripts.check_artifact_budget import MAX_ADDED, MAX_BLOB
from scripts.work.W318 import screen

MODULES = ("screen", "clocks", "transport", "variants", "context", "scaling",
           "gaps", "radius", "aliases", "slips", "disjoint")
VOLATILE = {"start", "end", "elapsed_seconds", "seconds"}


def scientific_fields(receipt):
    return {key: value for key, value in receipt.items() if key not in VOLATILE}


def main():
    start, begin = screen.utc(), perf_counter()
    files = {}

    def compare(filename, output):
        data = (screen.RESULTS / filename).read_bytes()
        recorded = json.loads(data)
        regenerated = json.loads(json.dumps(output))
        recorded = scientific_fields(recorded)
        regenerated = scientific_fields(regenerated)
        for key in recorded.keys() | regenerated.keys():
            assert key in recorded and key in regenerated and recorded[key] == regenerated[key], (filename, key)
        assert len(data) < MAX_BLOB
        files[filename] = {"size": len(data), "sha256": hashlib.sha256(data).hexdigest(),
                           "checked_fields": len(recorded)}
        print("Matched", filename, flush=True)

    original = screen.write_receipt
    try:
        screen.write_receipt = compare
        for module in MODULES:
            import_module(f"scripts.work.W318.{module}").main()
    finally:
        screen.write_receipt = original
    total = sum(row["size"] for row in files.values())
    assert len(files) == 12 and total < MAX_ADDED
    original("reproduction.json", {
        "start": start, "end": screen.utc(), "seconds": perf_counter() - begin,
        "matched_receipts": files, "matched_receipt_bytes": total,
    })


if __name__ == "__main__":
    main()
