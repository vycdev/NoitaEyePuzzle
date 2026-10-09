"""Replay the bounded May WAK inspection; emit metadata, never asset bodies.

The scopes preceded content inspection. This replay code was written afterward;
it verifies selected source identity, not a blind prediction or semantic absence.
Python standard library only. No game code is executed or imported.
"""

import argparse
import hashlib
import json
from pathlib import Path
import re
import struct


ROOT = Path(__file__).resolve().parents[1]
RECEIPTS = ROOT / "results/historical_wak_source_v1"


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def read_index(stream, size, expected_count):
    header = stream.read(16)
    assert len(header) == 16, "Truncated WAK header"
    version, count, first, padding = struct.unpack("<4I", header)
    assert version == padding == 0 and count == expected_count
    assert 16 <= first <= size
    table = stream.read(first - 16)
    assert len(table) == first - 16
    entries, cursor = {}, 0
    for _ in range(count):
        assert cursor + 12 <= len(table)
        offset, length, name_length = struct.unpack_from("<3I", table, cursor)
        cursor += 12
        assert cursor + name_length <= len(table)
        name = table[cursor:cursor + name_length].decode("utf-8")
        cursor += name_length
        assert name.startswith("data/") and ".." not in name.split("/")
        assert name not in entries and first <= offset <= offset + length <= size
        entries[name] = {"name": name, "offset": offset, "bytes": length}
    assert cursor == len(table)
    return first, entries


def audit():
    index_scope = json.loads((RECEIPTS / "INDEX_SCOPE.json").read_text())
    content_scope = json.loads((RECEIPTS / "CONTENT_SCOPE.json").read_text())
    recorded_index = json.loads((RECEIPTS / "INDEX_RESULT.json").read_text())
    archive = ROOT / index_scope["archive"]
    size, archive_hash = archive.stat().st_size, digest(archive)
    assert size == index_scope["expected_bytes"]
    assert archive_hash == index_scope["expected_sha256"] == content_scope["archive_sha256"]
    with archive.open("rb") as stream:
        first, entries = read_index(stream, size, index_scope["expected_entries"])
        query = index_scope["name_queries"]
        pattern = re.compile(r"(?:^|[/_-])(?:" + "|".join(map(re.escape, query["tokens"]))
                             + r")(?=[/_.-]|$)", re.I)
        hits = [v for name, v in sorted(entries.items())
                if Path(name).suffix.lower() in query["extensions"] and pattern.search(name)]
        world = [{"name": name, "present": name in entries,
                  **({k: entries[name][k] for k in ("offset", "bytes")} if name in entries else {})}
                 for name in query["world_bootstrap_exact"]]
        reconstructed = {"status": "INDEX_ONLY", "archive_sha256": archive_hash, "bytes": size,
                         "entry_count": len(entries), "index_bytes_including_header": first,
                         "name_query_hits": hits, "world_bootstrap": world, "member_content_reads": 0}
        assert reconstructed == recorded_index, "Index receipt mismatch"
        selected = content_scope["members"]
        assert len(selected) == len(set(selected)) == 12
        assert sum(entries[name]["bytes"] for name in selected) == content_scope["total_member_bytes"]
        members = []
        for name in selected:
            entry = entries[name]
            stream.seek(entry["offset"])
            raw = stream.read(entry["bytes"])
            assert len(raw) == entry["bytes"]
            body = raw.decode("utf-8-sig")
            # Lexical references include comments; they are not runtime reachability claims.
            references = sorted(set(re.findall(r"data/[A-Za-z0-9_./-]+", body)))
            members.append({**entry, "sha256": hashlib.sha256(raw).hexdigest(),
                            "lines": len(body.splitlines()), "literal_references": references})
    return {"status": "SELECTED_SOURCE_METADATA_REPRODUCED", "archive_sha256": archive_hash,
            "archive_bytes": size, "entry_count": len(entries), "member_count": len(members),
            "member_bytes": sum(v["bytes"] for v in members), "members": members,
            "source_sha256": digest(Path(__file__)),
            "receipt_sha256": {name: digest(RECEIPTS / name) for name in
                               ("INDEX_SCOPE.json", "INDEX_RESULT.json", "CONTENT_SCOPE.json")},
            "limits": "Only the twelve listed bodies were decoded. Lexical references may be comments. "
                      "No source bodies are saved. Semantic findings are separately reviewed; no absence proof."}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, help="Create a new metadata receipt; refuses overwrite")
    args = parser.parse_args()
    result = audit()
    if args.output:
        with args.output.open("x", encoding="utf-8", newline="\n") as stream:
            json.dump(result, stream, indent=2)
            stream.write("\n")
    else:
        assert result == json.loads((RECEIPTS / "CONTENT_RESULT.json").read_text())
    print(json.dumps({"member_count": result["member_count"], "member_bytes": result["member_bytes"],
                      "metadata_verified": not bool(args.output)}))


if __name__ == "__main__":
    main()
