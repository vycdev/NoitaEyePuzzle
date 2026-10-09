"""Locate byte-level references to the verified October Eye constructor.

Candidates require disassembly before being called instructions or live callers.
No game execution; no May executable or ciphertext input is read.
"""

import hashlib
import json
from pathlib import Path
import struct

from game_assets import pe_sections


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/historical_eye_callers_v1"


def relative_references(code, origin, target):
    rows = []
    for i in range(max(0, len(code) - 4)):
        if code[i] in (0xE8, 0xE9):
            displacement = struct.unpack_from("<i", code, i + 1)[0]
            if (origin + i + 5 + displacement) & 0xFFFFFFFF == target:
                rows.append({"va": hex(origin + i),
                             "opcode": hex(code[i]),
                             "bytes": code[i:i + 5].hex()})
    return rows


def literal_references(code, origin, target):
    needle, start, result = struct.pack("<I", target), 0, []
    while (found := code.find(needle, start)) >= 0:
        result.append(hex(origin + found))
        start = found + 1
    return result


def controls():
    # Both displacement signs, E8/E9, a near miss, truncated operand, and wrap.
    positive = b"\xE8" + struct.pack("<i", 0x1200 - 0x1005)
    negative = b"\xE9" + struct.pack("<i", 0x1200 - 0x1305)
    assert relative_references(positive, 0x1000, 0x1200) == [
        {"va": "0x1000", "opcode": "0xe8", "bytes": positive.hex()}]
    assert relative_references(negative, 0x1300, 0x1200) == [
        {"va": "0x1300", "opcode": "0xe9", "bytes": negative.hex()}]
    assert not relative_references(positive, 0x1000, 0x1201)
    assert not relative_references(positive[:4], 0x1000, 0x1200)
    assert relative_references(b"\xE8\x10\0\0\0", 0xFFFFFFF0, 5)
    assert literal_references(b"\x55\x78\x56\x34\x12\x78\x56\x34\x12",
                              0x2000, 0x12345678) == ["0x2001", "0x2005"]
    return 6


def main():
    count = controls()
    protocol_bytes = (OUT / "SCOPE.json").read_bytes()
    protocol = json.loads(protocol_bytes)
    for name, expected in protocol["source_sha256"].items():
        assert hashlib.sha256((ROOT / name).read_bytes()).hexdigest() == expected, name
    data = (ROOT / protocol["input"]).read_bytes()
    assert hashlib.sha256(data).hexdigest() == protocol["input_sha256"]
    base, sections = pe_sections(data)
    target = int(protocol["target_va"], 16)
    rows = []
    for section in sections:
        if section["name"] not in protocol["sections"]:
            continue
        origin = base + section["rva"]
        raw = data[section["raw_offset"]:section["raw_offset"] + section["raw_size"]]
        relative = relative_references(raw, origin, target) if section["name"] == ".text" else []
        absolute = literal_references(raw, origin, target)
        rows.append({"section": section, "relative_byte_candidates": relative,
                     "absolute_byte_candidates": absolute})
    total = sum(len(r["relative_byte_candidates"]) + len(r["absolute_byte_candidates"])
                for r in rows)
    result = {"status": "CANDIDATES_ONLY" if total <= protocol["candidate_cap"] else "UNKNOWN_CAP",
              "controls_passed": count, "candidate_count": total, "sections": rows,
              "scope_sha256": hashlib.sha256(protocol_bytes).hexdigest(),
              "limits": "Byte matches, not verified instructions, pointer uses, or runtime reachability. "
                        "No negative absence inference and no May input."}
    with (OUT / "REFERENCES.json").open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(result, stream, indent=2)
        stream.write("\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
