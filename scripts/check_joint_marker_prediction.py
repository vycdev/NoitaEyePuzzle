"""Check a frozen necessary marker rule using an exact derived-data projection.

The JSON container is parsed; only nine index-0 labels and eight index-1 labels
are selected. No ninth body value is indexed, printed, hashed or analyzed.
"""
import argparse
import hashlib
import json
from pathlib import Path

NAMES = ["east1", "west1", "east2", "west2", "east3", "west3", "east4", "west4", "east5"]
ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "data/derived/messages.json"


def collisions(markers, firsts):
    return [{"marker_record": m, "first_body_record": n, "label": value}
            for m, value in markers.items() for n, first in firsts.items() if value == first]


def run():
    positive = collisions({"a": 30, "b": 31}, {"a": 0, "b": 1}) == []
    negative = collisions({"a": 30, "b": 31}, {"a": 0, "b": 30}) == [
        {"marker_record": "a", "first_body_record": "b", "label": 30}]
    assert positive and negative
    container = json.loads(SOURCE.read_text(encoding="utf-8"))["messages"]
    markers = {name: container[name]["values"][0] for name in NAMES}
    firsts = {name: container[name]["values"][1] for name in NAMES[:8]}
    del container
    projected = {"markers": markers, "first_body_labels_first_eight": firsts}
    found = collisions(markers, firsts)
    return {"status": "MARKER_FAMILY_REJECTED" if found else "MARKER_RULE_COMPATIBLE_ONLY",
            "source_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
            "input_path": "data/derived/messages.json",
            "access_scope": "Parsed all-nine derived JSON container; selected only nine values[0] and first eight values[1]. Ninth body not indexed, displayed, hashed or analyzed. This is not a fresh message9 holdout.",
            "projection": projected,
            "projection_sha256": hashlib.sha256(json.dumps(projected, sort_keys=True, separators=(",", ":")).encode("ascii")).hexdigest(),
            "controls": {"disjoint_pass": positive, "cross_record_collision_rejected": negative},
            "cross_record_collisions": found,
            "universal_rule": "Any common initial deck, distinct alphabet and marker slot sets, and the literal marker/no-state-update policy imply disjoint marker and first-core-label sets. One collision rejects every key in that framing family.",
            "limits": "Only a necessary framing condition. Compatible output is not validation of this core, trailer rule, plaintext or key. Different marker handling is outside this family. Previously known all-nine aggregate facts informed the construction."}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    result = run()
    args.output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(result, indent=2))
