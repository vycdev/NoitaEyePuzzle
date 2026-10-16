"""111: bounded static literal lookup in two existing October executables."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "results/historical_first_release_v1/generated/payload-2326595580679356504"
OUT = ROOT / "results/historical_localization_lookup_20261016"
NEEDLES = (
    "common.csv", "common_dev.csv", "data/translations",
    "bookdesc_emerald_tablet", "book_emerald_tablet",
    "It is true without lying", "That which is below", "emerald_tablet",
)
ENCODINGS = ("ascii", "utf-16-le")


def matches(data: bytes, needle: bytes) -> list[int]:
    positions = []
    start = 0
    while True:
        pos = data.find(needle, start)
        if pos < 0:
            return positions
        positions.append(pos)
        start = pos + 1


def printable_context(data: bytes, offset: int, needle: bytes, encoding: str) -> str:
    radius = 80 if encoding == "ascii" else 160
    start = max(0, offset - radius)
    end = min(len(data), offset + len(needle) + radius)
    if encoding == "utf-16-le":
        start += (offset - start) % 2
        end -= (end - start) % 2
    raw = data[start:end].decode(encoding, errors="replace")
    return "".join(ch if ch.isprintable() else " " for ch in raw)


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def write_json(path: Path, value: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def main() -> None:
    # Test matching/encoding before either permitted executable is opened.
    assert matches(b"ababa", b"aba") == [0, 2]
    assert matches(b"none", b"common.csv") == []
    synthetic = b"prefix common.csv suffix " + "That which is below".encode("utf-16-le")
    assert matches(synthetic, b"common.csv") == [7]
    assert len(matches(synthetic, "That which is below".encode("utf-16-le"))) == 1
    assert "common.csv" in printable_context(synthetic, 7, b"common.csv", "ascii")
    write_json(OUT / "CONTROL.json", {
        "status": "PASS", "kind": "static-source-literal-lookup-only",
        "checks": 5, "before_cached_binary_reads": True,
        "key_recovery_gate_credit": False,
    })
    result = {
        "status": "UNCLEAR", "manifest": "2326595580679356504",
        "manifest_signature_verified": False,
        "source_code_or_game_executed": False, "new_download_or_login": False,
        "eye_inputs_read": 0, "cipher_trials": 0, "files": [],
        "scope": "Case-sensitive exact ASCII/UTF16LE needles only; not an embedded-resource parser.",
    }
    contexts = []
    for name in ("noita.exe", "noita_dev.exe"):
        path = BASE / name
        entry = {"path": path.relative_to(ROOT).as_posix(), "exists": path.is_file()}
        if not entry["exists"]:
            result["files"].append(entry)
            continue
        if path.stat().st_size > 64 * 1024 * 1024:
            raise RuntimeError(f"Unexpectedly large named source: {name}")
        data = path.read_bytes()
        entry.update(bytes=len(data), sha256=sha(data), needles=[])
        for text in NEEDLES:
            for encoding in ENCODINGS:
                needle = text.encode(encoding)
                positions = matches(data, needle)
                entry["needles"].append({
                    "literal": text, "encoding": encoding,
                    "count": len(positions), "first_offsets": positions[:8],
                })
                if positions:
                    contexts.append({
                        "file": name, "literal": text, "encoding": encoding,
                        "offset": positions[0],
                        "context": printable_context(data, positions[0], needle, encoding),
                    })
        result["files"].append(entry)
    context_path = OUT / "generated/CONTEXTS.json"
    write_json(context_path, contexts)
    context_bytes = context_path.read_bytes()
    result["contexts"] = {
        "path": context_path.relative_to(ROOT).as_posix(),
        "bytes": len(context_bytes), "sha256": sha(context_bytes),
    }
    write_json(OUT / "RESULT.json", result)
    source = Path(__file__).read_bytes()
    write_json(OUT / "MANIFEST.json", {
        "script": {"path": Path(__file__).relative_to(ROOT).as_posix(),
                   "bytes": len(source), "sha256": sha(source)},
        "regenerate": "python scripts/locate_historical_localization.py",
        "dependencies": "Python standard library only; two exact existing cached executables",
        "source_lineage": "October15 manifest cache; recorded signature verification false",
        "generated": result["contexts"],
        "seeds": None, "no_recursive_search": True,
    })
    print(json.dumps({"status": result["status"], "files": [
        {"path": x["path"], "exists": x["exists"],
         "bytes": x.get("bytes"),
         "nonzero_needles": [n for n in x.get("needles", []) if n["count"]]}
        for x in result["files"]
    ], "contexts": result["contexts"]}, ensure_ascii=False))


if __name__ == "__main__":
    main()
