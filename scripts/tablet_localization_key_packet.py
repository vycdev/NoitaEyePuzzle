"""Prepare whole current-English fields as literal keys; no Eye input access.

Interpret only literal backslash+n as a line break before the existing key
normalization. This is an explicit text-key hypothesis, not a verified game
runtime operation or authentication of October 2020 wording.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import unicodedata

SOURCE = "results/tier1_final_tablet_keys_20261011/generated/KEYS.json"
SOURCE_SHA = "7a296394104ce65abaa55ddc6c91b858a3c8bb5e3ec2127f01ba0043d60bdda0"
ORIGINAL = "results/tier1_keyword_autokey_20261010/generated/KEYS.json"
ORIGINAL_SHA = "40e8bdd6b3aa404a1572742406e338d33f36b93cee3d68448582afd95568b835"
OUT = "results/tier1_tablet_localization_keys_20261011"
INVENTORY = set(" ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789"
                + "\u00c5\u00c4\u00d6\u00e5\u00e4\u00f6" + ".,:;!?'-\"()/=")
REGENERATE = "python scripts/tablet_localization_key_packet.py --root ."


def sha(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def normalize(text: str) -> str:
    text = unicodedata.normalize("NFC", text)
    return " ".join(unicodedata.normalize("NFC", text.upper()).split())


def write(path: Path, obj: object) -> dict:
    path.parent.mkdir(parents=True, exist_ok=True)
    raw = (json.dumps(obj, ensure_ascii=True, indent=2) + "\n").encode("utf-8")
    path.write_bytes(raw)
    return {"path": path.name, "bytes": len(raw), "sha256": sha(raw)}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path.cwd())
    root = parser.parse_args().root.resolve()
    source_raw = (root / SOURCE).read_bytes()
    original_raw = (root / ORIGINAL).read_bytes()
    assert sha(source_raw) == SOURCE_SHA and sha(original_raw) == ORIGINAL_SHA
    source = json.loads(source_raw)
    original = json.loads(original_raw)
    assert len(source["keys"]) == 28 and len(original["keys"]) == 1176
    assert len(INVENTORY) == 82
    old = {key["normalized"]: key["id"] for key in original["keys"]}
    seen = {}
    chosen, rows = [], []
    escape_count = changed_fields = 0
    for entry in source["keys"]:
        literal = entry["literal"]
        count = literal.count("\\n")
        assert "\\" not in literal.replace("\\n", "")
        display = literal.replace("\\n", "\n")
        normalized = normalize(display)
        unsupported = sorted(set(normalized) - INVENTORY)
        assert normalized and not unsupported
        assert normalize(literal) == entry["normalized"]
        escape_count += count
        changed_fields += bool(count)
        key_id = "LT" + entry["id"][2:]
        duplicate = old.get(normalized) or seen.get(normalized)
        row = {"id": key_id, "raw_field_id": entry["id"],
               "literal_newline_escapes": count,
               "normalized_characters": len(normalized),
               "normalized_sha256": sha(normalized.encode("utf-8")),
               "duplicate_of": duplicate,
               "localization_keys": [o["localization_key"] for o in entry["origins"]]}
        rows.append(row)
        if duplicate:
            continue
        seen[normalized] = key_id
        chosen.append({"id": key_id, "literal": display,
                       "normalized": normalized,
                       "normalization_sha256": row["normalized_sha256"],
                       "literal_aliases": [display], "source_raw_field_id": entry["id"],
                       "origins": entry["origins"], "source_build": entry["source_build"],
                       "source_literal_newline_escapes": count})
    assert escape_count == 78 and changed_fields == 13
    method = "One whole English field per key; replace ONLY literal backslash+n with LF, then NFC/uppercase/NFC/collapsed-whitespace. No token splitting, joining fields, offsets or alternate decoding."
    source_pin = {"path": SOURCE, "bytes": len(source_raw), "sha256": sha(source_raw)}
    old_pin = {"path": ORIGINAL, "bytes": len(original_raw), "sha256": sha(original_raw)}
    out = root / OUT
    manifest = write(out / "generated/KEYS.json", {
        "schema": 1, "date": "2026-10-11", "purpose": "Supplied literal keys, not Eye plaintext",
        "normalization": method, "source_packet": source_pin, "prior_packet": old_pin,
        "current_not_October_wording": True, "runtime_escape_handling_unverified": True,
        "keys": chosen})
    manifest["path"] = "generated/KEYS.json"
    manifest["regenerate"] = REGENERATE
    code = Path(__file__).read_bytes()
    write(out / "INPUTS.json", {
        "date": "2026-10-11", "status": "Source-only key preparation",
        "exact_read_allowlist": [SOURCE, ORIGINAL], "source_packet": source_pin,
        "prior_packet": old_pin, "method": method,
        "script": {"path": "scripts/tablet_localization_key_packet.py", "bytes": len(code), "sha256": sha(code)},
        "scope": "Current local English source; no Finnish column or verified October wording. Escape conversion is an explicit key hypothesis; raw packet is unchanged.",
        "generated_manifest": [manifest], "dependencies": "Python3 standard library",
        "regenerate": REGENERATE})
    result = {"date": "2026-10-11", "status": "READY: whole-field text-key hypothesis",
              "source_fields": 28, "unchanged_fields": 15, "newline_converted_fields": 13,
              "literal_newline_escapes": 78, "new_unique_keys": len(chosen),
              "duplicates_skipped": len(rows) - len(chosen), "unsupported_keys": 0,
              "rows": rows, "generated_manifest": [manifest],
              "eye_inputs_accessed": 0, "cipher_trials": 0}
    write(out / "RESULT.json", result)
    print(json.dumps({k: result[k] for k in ("status", "new_unique_keys", "duplicates_skipped", "eye_inputs_accessed", "cipher_trials")}))


if __name__ == "__main__":
    main()
