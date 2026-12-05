"""Recreate W419 receipts in an ignored directory from the fixed report sections."""

import argparse
import importlib
import json

from verify import RECEIPTS, frozen_sections
from wheel import GENERATED, NOTE, RESULTS, sha, utc, write_json

RUNNERS = ("trial", *RECEIPTS[1:])


def selected_protocols():
    sections = frozen_sections(NOTE.read_text())
    assert len(sections) == len(RUNNERS)
    for i, (name, receipt, section) in enumerate(zip(RUNNERS, RECEIPTS, sections)):
        frozen = json.loads((RESULTS / f"{receipt}.json").read_bytes())["freeze"]
        assert sha(section.encode()) == frozen["protocol_sha256"]
        if i == 0:
            note = f"## Test as fixed before running\n{section}\n\n## What was run\n"
        else:
            note = f"### Follow-up {i} {section}\n\n"
            note += "### Follow-up 4\n" if i == 3 else "## What was run\n"
        yield name, note


def comparable(packet):
    if isinstance(packet, dict):
        return {key: comparable(value) for key, value in packet.items()
                if key not in {"utc", "qualified_utc", "end_utc", "seconds", "path"}}
    if isinstance(packet, list):
        return [comparable(value) for value in packet]
    return packet


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check-only", action="store_true", help="check the retained protocol hashes")
    parser.add_argument("--resume", action="store_true", help="reuse previously verified reproduction outputs")
    options = parser.parse_args()
    protocols = list(selected_protocols())
    if options.check_only:
        print(f"Verified {len(protocols)} reproduction protocols.")
        return
    root = GENERATED / "reproduced"
    for folder in ("results", "bulk"):
        (root / folder).mkdir(parents=True, exist_ok=True)
    checked = []
    for (name, note), receipt in zip(protocols, RECEIPTS):
        path = root / f"{name}_protocol.md"
        output = root / "results" / f"{receipt}.json"
        retained = json.loads((RESULTS / f"{receipt}.json").read_bytes())
        if not (options.resume and output.is_file()):
            path.write_text(note)
            module = importlib.import_module(name)
            module.NOTE = path
            module.RESULTS = root / "results"
            if name == "trial":
                module.GENERATED = root / "bulk"
            module.main()
        replayed = json.loads(output.read_bytes())
        assert comparable(retained) == comparable(replayed), receipt
        checked.append(receipt)
    print(write_json(root / "comparison.json", {"utc": utc(), "equal_receipts": checked}))


if __name__ == "__main__":
    main()
