"""Find exact terrain-string references in three pinned historical executables.

This anchors an interface used by October Eye placement, not the cipher body.
Only byte candidates are reported; the program never executes game code.
"""

import hashlib
import json
from pathlib import Path
import struct

from game_assets import pe_sections
from eye_native_callers import literal_references


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/historical_eye_callers_v1"


def scan(data, needle):
    base, sections = pe_sections(data)
    anchors = []
    for section in sections:
        if section["name"] not in (".rdata", ".data", ".text"):
            continue
        body = data[section["raw_offset"]:section["raw_offset"] + section["raw_size"]]
        cursor = 0
        while (offset := body.find(needle, cursor)) >= 0:
            va = base + section["rva"] + offset
            refs = []
            for code in sections:
                if code["name"] != ".text":
                    continue
                raw = data[code["raw_offset"]:code["raw_offset"] + code["raw_size"]]
                refs.extend(literal_references(raw, base + code["rva"], va))
            anchors.append({"literal_va": hex(va), "section": section["name"],
                            "file_offset": section["raw_offset"] + offset,
                            "text_pointer_byte_candidates": refs})
            cursor = offset + 1
    return anchors


def main():
    frozen = (OUT / "TERRAIN_SCOPE.json").read_bytes()
    scope = json.loads(frozen)
    for path, expected in scope["source_sha256"].items():
        assert hashlib.sha256((ROOT / path).read_bytes()).hexdigest() == expected, path
    needle = scope["ascii_literal"].encode("ascii") + b"\0"
    assert hashlib.sha256(needle).hexdigest() == scope["literal_sha256"]
    results = {}
    for label, source in scope["inputs"].items():
        data = (ROOT / source["path"]).read_bytes()
        assert hashlib.sha256(data).hexdigest() == source["sha256"], label
        anchors = scan(data, needle)
        refs = sum(len(a["text_pointer_byte_candidates"]) for a in anchors)
        assert len(anchors) <= scope["literal_cap"] and refs <= scope["reference_cap"], "UNKNOWN_CAP"
        results[label] = {"sha256": source["sha256"], "anchors": anchors,
                          "literal_count": len(anchors), "reference_count": refs}
        if label == "october_control":
            assert any(a["literal_va"] == "0xcf4ba8" and
                       "0x5a8f13" in a["text_pointer_byte_candidates"] for a in anchors), "CONTROL_FAILED"
    result = {"status": "BYTE_CANDIDATES_ONLY", "executables": results,
              "scope_sha256": hashlib.sha256(frozen).hexdigest(),
              "limits": "String/pointer matches do not prove instruction boundaries, caller identity, "
                        "Eye payload presence, runtime reachability, or absence. No cipher recovery."}
    with (OUT / "TERRAIN_RESULT.json").open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(result, stream, indent=2)
        stream.write("\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
