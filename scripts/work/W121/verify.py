"""Reproduce the W121 receipts in owned scratch and compare all scientific fields."""

from contextlib import redirect_stdout
from hashlib import sha256
import importlib
from io import StringIO
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from time import perf_counter

import screen


STAGES = {
    "screen": "main.json",
    "replay": "replay.json",
    "inventory": "inventory.json",
    "power": "power.json",
    "two_forks": "two_forks.json",
    "matching": "matching.json",
    "conditional": "conditional.json",
    "observer": "observer.json",
    "robust": "robust.json",
}
PINS = {
    "replay.json": {"main_sha256": "main.json"},
    "inventory.json": {"original_receipt_sha256": "main.json"},
    "power.json": {"input_sha256": "inventory.json"},
    "two_forks.json": {"main_sha256": "main.json", "fresh_sha256": "inventory.json"},
    "conditional.json": {"receipt_sha256": "inventory.json"},
    "observer.json": {"source_receipt_sha256": "inventory.json"},
    "robust.json": {"inventory_sha256": "inventory.json", "observer_sha256": "observer.json"},
}
RUNTIMES = {"preflight_seconds", "tiny_seconds", "seconds_before_write"}


def load_and_check(directory):
    raw = {filename: (directory / filename).read_bytes() for filename in STAGES.values()}
    records = {filename: json.loads(data) for filename, data in raw.items()}
    sizes = {name: len(blob) for name, blob in raw.items()}
    assert max(sizes.values()) < 2**20 and sum(sizes.values()) < 5 * 2**20
    hashes = {name: sha256(blob).hexdigest() for name, blob in raw.items()}
    for module, filename in STAGES.items():
        script = Path(__file__).with_name(f"{module}.py")
        assert records[filename]["script_sha256"] == sha256(script.read_bytes()).hexdigest()
        for field, referenced in PINS.get(filename, {}).items():
            assert records[filename][field] == hashes[referenced]
    return records, sizes, hashes


def stable_fields(record, filename):
    skipped = RUNTIMES | set(PINS.get(filename, {}))
    return {key: value for key, value in record.items() if key not in skipped}


def main():
    start = perf_counter()
    receipts = screen.OUT
    original, sizes, hashes = load_and_check(receipts)
    scratch = screen.ROOT / "generated/work_W121"
    scratch.mkdir(exist_ok=True)
    try:
        with TemporaryDirectory(prefix="verify_", dir=scratch) as name:
            screen.OUT = Path(name)
            for module in STAGES:
                stage = importlib.import_module(module)
                stage.OUT = screen.OUT
                with redirect_stdout(StringIO()):
                    stage.main()
            reproduced, _, _ = load_and_check(screen.OUT)
            for filename in STAGES.values():
                assert stable_fields(original[filename], filename) == stable_fields(
                    reproduced[filename], filename
                ), filename
    finally:
        screen.OUT = receipts
        if not any(scratch.iterdir()):
            scratch.rmdir()
    result = {
        "semantic_matches": list(STAGES.values()),
        "receipt_bytes": sizes,
        "receipt_sha256": hashes,
        "seconds_before_write": perf_counter() - start,
    }
    screen.save("verification.json", result)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
