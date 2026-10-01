"""Read-only cached Steam depot provenance audit for the Noita substrate.

This parses only the public-format manifest and compares named binaries/WAK.
It never reads credentials, contacts Steam, launches the game, or edits the
installation. A matching cached manifest is not a verified Steam signature.
"""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import struct
import zlib

ROOT = Path(__file__).resolve().parents[1]
PAYLOAD = 0x71F617D0
METADATA = 0x1F4812BE
SIGNATURE = 0x1B81B817
END = 0x32C415AB
SOURCES = [
    "https://github.com/SteamRE/SteamKit/blob/84c990c3982eedb5abd733116b987c9870a0dccb/SteamKit2/SteamKit2/Types/DepotManifest.cs",
    "https://github.com/ValvePython/steam/blob/26166e047b66a7be10bdf3c90e2e14de9283ab5a/protobufs/content_manifest.proto",
]


def varint(data: bytes, cursor: int) -> tuple[int, int]:
    value = 0
    for shift in range(0, 70, 7):
        if cursor >= len(data):
            raise ValueError("truncated varint")
        byte = data[cursor]
        cursor += 1
        value |= (byte & 127) << shift
        if not byte & 128:
            if value > 0xFFFFFFFFFFFFFFFF:
                raise ValueError("varint exceeds uint64")
            return value, cursor
    raise ValueError("overlong varint")


def fields(data: bytes) -> dict[int, list[int | bytes]]:
    result: dict[int, list[int | bytes]] = {}
    cursor = 0
    while cursor < len(data):
        tag, cursor = varint(data, cursor)
        number, wire = tag >> 3, tag & 7
        if not number:
            raise ValueError("zero protobuf field")
        if wire == 0:
            value, cursor = varint(data, cursor)
        elif wire in (1, 5):
            size = 8 if wire == 1 else 4
            if cursor + size > len(data):
                raise ValueError("truncated fixed field")
            value = int.from_bytes(data[cursor:cursor + size], "little")
            cursor += size
        elif wire == 2:
            size, cursor = varint(data, cursor)
            if cursor + size > len(data):
                raise ValueError("truncated length-delimited field")
            value = data[cursor:cursor + size]
            cursor += size
        else:
            raise ValueError(f"unsupported protobuf wire type {wire}")
        result.setdefault(number, []).append(value)
    return result


def single(obj: dict, key: int, default=None):
    vals = obj.get(key, [])
    if len(vals) > 1:
        raise ValueError(f"duplicated scalar field {key}")
    return vals[0] if vals else default


def parse_manifest(data: bytes) -> tuple[dict, list[dict]]:
    cursor = 0
    sections = {}
    while cursor < len(data):
        if cursor + 4 > len(data):
            raise ValueError("truncated section magic")
        magic, = struct.unpack_from("<I", data, cursor)
        cursor += 4
        if magic == END:
            if cursor != len(data):
                raise ValueError("bytes after end marker")
            break
        if magic not in (PAYLOAD, METADATA, SIGNATURE) or magic in sections:
            raise ValueError("unknown/duplicated manifest section")
        if cursor + 4 > len(data):
            raise ValueError("truncated section length")
        size, = struct.unpack_from("<I", data, cursor)
        cursor += 4
        if cursor + size > len(data):
            raise ValueError("truncated manifest section")
        sections[magic] = data[cursor:cursor + size]
        cursor += size
    else:
        raise ValueError("missing end marker")
    if set(sections) != {PAYLOAD, METADATA, SIGNATURE}:
        raise ValueError("missing manifest section")
    meta = fields(sections[METADATA])
    encrypted = bool(single(meta, 4, 0))
    if encrypted:
        raise ValueError("encrypted filenames: no key acquisition authorized")
    mappings = []
    for blob in fields(sections[PAYLOAD]).get(1, []):
        obj = fields(blob)
        raw_name = single(obj, 1, b"").decode("utf-8")
        name = raw_name.rstrip("\x00 \n\t").replace("\\", "/")
        if not name or name.startswith("/") or ".." in name.split("/") or ":" in name:
            raise ValueError("unsafe manifest filename")
        chunks = []
        for chunk_blob in obj.get(6, []):
            chunk = fields(chunk_blob)
            chunks.append({
                "sha1": single(chunk, 1, b"").hex(),
                "offset": single(chunk, 3, 0),
                "bytes": single(chunk, 4, 0),
            })
        mappings.append({
            "filename": name,
            "bytes": single(obj, 2, 0),
            "sha1": single(obj, 5, b"").hex(),
            "filename_sha1_matches": hashlib.sha1(
                raw_name.rstrip("\x00 \n\t").lower().encode("utf-8")
            ).digest() == single(obj, 4),
            "chunks": sorted(chunks, key=lambda item: item["offset"]),
        })
    crc = zlib.crc32(struct.pack("<I", len(sections[PAYLOAD])) + sections[PAYLOAD])
    clear_crc = single(meta, 9, 0)
    summary = {
        "depot_id": single(meta, 1),
        "manifest_gid": str(single(meta, 2)),
        "created_utc": datetime.fromtimestamp(single(meta, 3, 0), timezone.utc).isoformat(),
        "filenames_encrypted": encrypted,
        "mapping_count": len(mappings),
        "payload_crc_clear": clear_crc,
        "computed_payload_crc": crc,
        "clear_crc_matches": crc == clear_crc,
        "signature_section_bytes": len(sections[SIGNATURE]),
        "signature_verified": False,
        "manifest_sha256": hashlib.sha256(data).hexdigest(),
    }
    return summary, mappings


def controls() -> dict:
    assert fields(b"\x08\x96\x01\x12\x03abc\x1d\x04\x03\x02\x01") == {
        1: [150], 2: [b"abc"], 3: [0x01020304]
    }
    rejects = 0
    for malformed in (b"\x08\x80", b"\x12\x04abc", b"\x00", b"\x0d\x00"):
        try:
            fields(malformed)
        except ValueError:
            rejects += 1
    assert rejects == 4
    fake = (struct.pack("<II", PAYLOAD, 0) + struct.pack("<II", METADATA, 0)
            + struct.pack("<II", SIGNATURE, 0) + struct.pack("<I", END))
    summary, maps = parse_manifest(fake)
    assert maps == [] and summary["signature_verified"] is False
    return {"wire_type_positive_control": True, "malformed_inputs_rejected": rejects,
            "empty_manifest_parsed": True}


def audit_manifest(manifest: Path, game_root: Path, initializer_span: tuple[int, int]) -> dict:
    summary, mappings = parse_manifest(manifest.read_bytes())
    summary["source_path"] = str(manifest.resolve())
    approved = {"noita.exe", "noita_dev.exe", "data/data.wak"}
    selected = []
    for mapping in mappings:
        if mapping["filename"].lower() not in approved:
            continue
        path = game_root / mapping["filename"]
        row = {key: value for key, value in mapping.items() if key != "chunks"}
        row["installed_file_exists"] = path.is_file()
        if not path.is_file():
            selected.append(row)
            continue
        data = path.read_bytes()
        row.update({"installed_bytes": len(data), "installed_sha1": hashlib.sha1(data).hexdigest(),
                    "installed_sha256": hashlib.sha256(data).hexdigest()})
        row["size_matches"] = row["bytes"] == row["installed_bytes"]
        row["sha1_matches"] = row["sha1"] == row["installed_sha1"]
        chunk_rows = []
        for chunk in mapping["chunks"]:
            start, end = chunk["offset"], chunk["offset"] + chunk["bytes"]
            item = dict(chunk)
            item["available"] = end <= len(data)
            if item["available"]:
                item["installed_sha1"] = hashlib.sha1(data[start:end]).hexdigest()
                item["sha1_matches"] = item["sha1"] == item["installed_sha1"]
            else:
                item["sha1_matches"] = False
            if mapping["filename"].lower() == "noita.exe":
                item["contains_complete_eye_initializer_span"] = (
                    start <= initializer_span[0] and end >= initializer_span[1]
                )
            chunk_rows.append(item)
        row["chunks_cover_complete_file"] = (
            bool(chunk_rows) and chunk_rows[0]["offset"] == 0
            and chunk_rows[-1]["offset"] + chunk_rows[-1]["bytes"] == mapping["bytes"]
            and all(left["offset"] + left["bytes"] == right["offset"]
                    for left, right in zip(chunk_rows, chunk_rows[1:]))
        )
        row["chunk_count"] = len(chunk_rows)
        row["matching_chunks"] = sum(c["sha1_matches"] for c in chunk_rows)
        row["mismatched_chunk_records"] = [c for c in chunk_rows if not c["sha1_matches"]]
        row["eye_initializer_chunk_records"] = [c for c in chunk_rows
                                                  if c.get("contains_complete_eye_initializer_span")]
        selected.append(row)
    summary["named_target_files"] = selected
    return summary


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--depotcache", type=Path, default=Path(r"C:\Program Files (x86)\Steam\depotcache"))
    parser.add_argument("--game-root", type=Path, default=Path(r"C:\Program Files (x86)\Steam\steamapps\common\Noita"))
    parser.add_argument("--output", type=Path, default=ROOT / "results/mechanism_probe.json")
    args = parser.parse_args()
    # This span includes all constants and the constructor return, as recorded
    # by the root's separate Capstone audit; no account/app manifest is read.
    game_audit = json.loads((ROOT / "results/game_assets.json").read_text("utf-8"))
    binary = game_audit["binaries"]["noita.exe"]
    start = binary["initializer_file_offset"]
    end = binary["disassembly"]["file_end"]
    result = {
        "status": "cached_depot_provenance_check_not_a_cipher_decoder",
        "primary_format_sources": SOURCES,
        "controls": controls(),
        "installed_depot_manifest": "881101_1707227655636660075.manifest",
        "eye_initializer_file_span": [start, end],
        "manifests": [audit_manifest(path, args.game_root, (start, end))
                      for path in sorted(args.depotcache.glob("88110*.manifest"))],
        "limits": ["Cached manifest signature is not cryptographically verified.",
                   "A cached SHA1 match establishes local consistency, not a trusted Valve signature.",
                   "A matching constructor chunk does not authenticate other executable chunks or a global call graph.",
                   "No cipher generator, plaintext, operation, or body decoder is inferred."],
    }
    args.output.write_text(json.dumps(result, indent=2) + "\n", "utf-8", newline="\n")
    print(json.dumps({"output": str(args.output), "controls": result["controls"],
                      "manifests": [{"path": row["source_path"], "created": row["created_utc"],
                                     "depot": row["depot_id"], "signature_bytes": row["signature_section_bytes"],
                                     "crc_matches": row["clear_crc_matches"],
                                     "targets": row["named_target_files"]}
                                    for row in result["manifests"]]}, indent=2))


if __name__ == "__main__":
    main()
