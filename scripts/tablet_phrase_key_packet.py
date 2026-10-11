"""Select existing authored whole-quotation keys; never open Eye inputs."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import unicodedata

SOURCE = "results/tier1_keyword_autokey_20261010/generated/KEYS.json"
SOURCE_SHA = "40e8bdd6b3aa404a1572742406e338d33f36b93cee3d68448582afd95568b835"
KIND = "October_tablet_whole_quotation"
EXPECTED_IDS = [
    "K0846", "K0919", "K0929", "K0937", "K0960", "K0989",
    "K1016", "K1061", "K1088", "K1098", "K1138", "K1169",
]
OUTPUT = "results/tier1_tablet_phrase_keys_20261010"
INVENTORY = set(
    " " + "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789"
    + "\u00c5\u00c4\u00d6\u00e5\u00e4\u00f6" + ".,:;!?'-\"()/="
)


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def normalize(text: str) -> str:
    text = unicodedata.normalize("NFC", text)
    text = unicodedata.normalize("NFC", text.upper())
    return " ".join(text.split())


def write(path: Path, obj: object) -> bytes:
    path.parent.mkdir(parents=True, exist_ok=True)
    data = (json.dumps(obj, ensure_ascii=True, indent=2) + "\n").encode("utf-8")
    path.write_bytes(data)
    return data


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path.cwd())
    args = parser.parse_args()
    root = args.root.resolve()
    data = (root / SOURCE).read_bytes()
    assert digest(data) == SOURCE_SHA, "Existing keyword packet changed"
    parent = json.loads(data)
    assert len(INVENTORY) == 82
    starters = {key["normalized"] for key in parent["keys"][:8]}
    chosen = [
        key for key in parent["keys"]
        if any(origin.get("kind") == KIND for origin in key["origins"])
        and key["normalized"] not in starters
    ]
    assert [key["id"] for key in chosen] == EXPECTED_IDS
    assert len({key["normalized"] for key in chosen}) == 12
    rows = []
    for key in chosen:
        value = key["normalized"]
        assert normalize(key["literal"]) == value
        assert digest(value.encode("utf-8")) == key["normalization_sha256"]
        unsupported = sorted(set(value) - INVENTORY)
        assert value and not unsupported, (key["id"], unsupported)
        origins = [origin for origin in key["origins"] if origin.get("kind") == KIND]
        rows.append({
            "id": key["id"], "normalized_characters": len(value),
            "raw_characters": len(key["literal"]),
            "normalized_sha256": key["normalization_sha256"],
            "unsupported_characters": unsupported, "origins": origins,
        })
    assert sum(row["normalized_characters"] for row in rows) == 4000
    out = root / OUTPUT
    packet = {
        "schema": 1, "date": "2026-10-10",
        "purpose": "Literal whole-quotation keys, not candidate Eye plaintext",
        "source_packet": {"path": SOURCE, "bytes": len(data), "sha256": digest(data)},
        "selector": "origin.kind == October_tablet_whole_quotation; exclude eight starters",
        "normalization": parent["normalization"],
        "draft_not_final_localization": True,
        "keys": chosen,
    }
    packet_data = write(out / "generated/KEYS.json", packet)
    manifest = {
        "path": "generated/KEYS.json", "bytes": len(packet_data),
        "sha256": digest(packet_data),
        "regenerate": "python scripts/tablet_phrase_key_packet.py --root .",
    }
    source_code = Path(__file__).read_bytes()
    inputs = {
        "date": "2026-10-10", "status": "Source-only input preparation; no Eye access",
        "input_allowlist": [SOURCE],
        "source_packet": packet["source_packet"],
        "script": {"path": "scripts/tablet_phrase_key_packet.py", "bytes": len(source_code),
                   "sha256": digest(source_code)},
        "selector": packet["selector"], "normalization": parent["normalization"],
        "eligibility": "Nonempty normalized phrase; every character in existing complete82 inventory",
        "scope": "Existing archived authored draft selections, not verified final emitted tablet text",
        "generated_manifest": [manifest], "dependencies": "Python3 standard library",
        "regenerate": manifest["regenerate"],
    }
    write(out / "INPUTS.json", inputs)
    write(out / "RESULT.json", {
        "date": "2026-10-10", "status": "READY:12 eligible unchanged full-phrase keys",
        "literal_keys": 12, "normalized_unique_keys": 12, "starter_overlaps": 0,
        "normalized_characters": 4000, "unsupported_characters": 0,
        "rows": rows, "generated_manifest": [manifest],
        "eye_inputs_accessed": 0, "cipher_trials": 0,
    })
    print(json.dumps({"status": "READY", "keys": 12, "source_characters": 4000,
                      "packet": manifest, "eye_inputs_accessed": 0}))


if __name__ == "__main__":
    main()
