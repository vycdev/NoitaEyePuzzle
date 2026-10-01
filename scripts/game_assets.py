"""Read-only local-build audit; never executes Noita or writes its installation.

The offline corpus does not require this optional local-game audit. A WAK
reader is implemented directly from its bounded table format; executable
immediates are checked as bytes. --disassemble additionally needs Capstone.
"""
from __future__ import annotations

import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import re
import struct
import sys

from corpus import ROOT, NAMES, parse_constants


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def wak_index(data: bytes) -> dict[str, tuple[int, int]]:
    if len(data) < 16:
        raise ValueError("truncated WAK header")
    version, count, first, padding = struct.unpack_from("<4I", data)
    if version != 0 or padding != 0 or count > 1000000 or not 16 <= first <= len(data):
        raise ValueError("unexpected WAK header")
    index = {}
    cursor = 16
    for _ in range(count):
        if cursor + 12 > first:
            raise ValueError("truncated WAK entry")
        offset, size, n = struct.unpack_from("<3I", data, cursor)
        cursor += 12
        if cursor + n > first or offset < first or offset + size > len(data):
            raise ValueError("WAK entry out of bounds")
        name = data[cursor:cursor + n].decode("utf-8")
        cursor += n
        if not name.startswith("data/") or ".." in name.split("/") or name in index:
            raise ValueError("invalid/duplicate WAK path")
        index[name] = (offset, size)
    if cursor != first:
        raise ValueError("WAK index end differs from first data offset")
    return index


def pe_sections(data: bytes) -> tuple[int, list[dict]]:
    if data[:2] != b"MZ":
        raise ValueError("not a PE executable")
    pe = struct.unpack_from("<I", data, 0x3c)[0]
    if data[pe:pe + 4] != b"PE\x00\x00":
        raise ValueError("missing PE signature")
    machine, count = struct.unpack_from("<2H", data, pe + 4)
    optional_size = struct.unpack_from("<H", data, pe + 20)[0]
    opt = pe + 24
    if machine != 0x14c or struct.unpack_from("<H", data, opt)[0] != 0x10b:
        raise ValueError("expected x86 PE32")
    base = struct.unpack_from("<I", data, opt + 28)[0]
    sections = []
    for i in range(count):
        off = opt + optional_size + i * 40
        name = data[off:off + 8].split(b"\0")[0].decode("ascii")
        virtual_size, rva, raw_size, raw_offset = struct.unpack_from("<4I", data, off + 8)
        if raw_offset + raw_size > len(data):
            raise ValueError("PE section out of bounds")
        sections.append(dict(name=name, rva=rva, raw_offset=raw_offset, raw_size=raw_size,
                             virtual_size=virtual_size))
    return base, sections


def executable_audit(data: bytes, pairs: list[list[tuple[int, int]]]) -> dict:
    base, sections = pe_sections(data)
    text = next(s for s in sections if s["name"] == ".text")
    raw = text["raw_offset"]
    code = data[raw:raw + text["raw_size"]]
    expected = Counter(lo for g in pairs for lo, hi in g)
    # Observed MSVC local [ebp-0x4c] holds the low half. This matches x86
    # encoding, not arbitrary byte occurrences, and is checked against all150.
    lows = [(raw + m.start(), int.from_bytes(m[1], "little"))
            for m in re.finditer(rb"\xc7\x45\xb4(.{4})", code, re.S)]
    selected = [(offset, lo) for offset, lo in lows if lo in expected]
    if not selected:
        return {"sha256": sha(data), "bytes": len(data), "image_base": base, "sections": sections,
                "status": "No matching [ebp-0x4c] Eye initializer; raw-word absence checked separately",
                "all150_low_words_match": False,
                "raw_low_word_hits": sum(struct.pack("<I", lo) in data for g in pairs for lo, hi in g),
                "raw_nonzero_high_word_hits": sum(struct.pack("<I", hi) in data for g in pairs for lo, hi in g if hi)}
    if Counter(lo for off, lo in selected) != expected:
        raise ValueError("local constant-low instruction multiset differs")
    lo_start, lo_end = min(off for off, lo in selected), max(off for off, lo in selected)
    explicit = []
    for off, lo in selected:
        # High-half moves can have intervening register/stack instructions.
        high = re.search(rb"\xc7\x45\xb8(.{4})", data[off + 7:off + 24], re.S)
        if high:
            explicit.append((lo, int.from_bytes(high[1], "little")))
    explicit_expected = Counter((lo, hi) for g in pairs for lo, hi in g if hi)
    explicit_match = Counter((lo, hi) for lo, hi in explicit if hi) == explicit_expected
    if [lo for off, lo in selected] != [lo for g in pairs for lo, hi in g]:
        raise ValueError("local low-word order differs from canonical messages")
    start = data.rfind(b"\x55\x8b\xec", max(raw, lo_start - 512), lo_start)
    if start < 0:
        raise ValueError("initializer alignment not found")
    va = lambda offset: base + text["rva"] + offset - raw
    return {"sha256": sha(data), "bytes": len(data), "image_base": base,
            "sections": sections, "low_instruction_count": len(selected),
            "all150_low_words_match": True, "explicit_high_pair_count": len(explicit),
            "all146_nonzero_pairs_match": explicit_match,
            "first_low_file_offset": lo_start, "last_low_file_offset": lo_end,
            "low_words_in_canonical_group_order": True,
            "initializer_file_offset": start, "initializer_va": va(start),
            "eye_constants": [{"message": n, "pairs": g} for n, g in zip(NAMES, pairs)]}


def disassemble(data: bytes, audit: dict, name: str) -> dict:
    try:
        import capstone
        if not hasattr(capstone, "Cs"):
            raise ImportError("Capstone files are unreadable in this execution context")
    except ImportError as error:
        raise RuntimeError("Use --deps pointing to an isolated capstone==5.0.9 install") from error
    engine = capstone.Cs(capstone.CS_ARCH_X86, capstone.CS_MODE_32)
    start = audit["initializer_file_offset"]
    va = audit["initializer_va"]
    instructions = []
    end = None
    calls = Counter()
    for insn in engine.disasm(data[start:start + 20000], va):
        instructions.append(f"{insn.address:08x}  {insn.bytes.hex():<26} {insn.mnemonic} {insn.op_str}")
        if insn.mnemonic == "call":
            calls[insn.op_str] += 1
        if insn.mnemonic == "ret" and start + insn.address - va > audit["last_low_file_offset"]:
            end = start + insn.address - va + insn.size
            break
    if end is None:
        raise ValueError("initializer return not found")
    output = ROOT / "results" / f"{name}_eye_initializer.asm"
    output.write_text("\n".join(instructions) + "\n", encoding="utf-8", newline="\n")
    from importlib.metadata import version
    return {"capstone_distribution_version": version("capstone"), "capstone_api_version": capstone.__version__, "file_end": end,
            "code_sha256": sha(data[start:end]), "instruction_count": len(instructions),
            "call_counts": dict(calls), "assembly": str(output.relative_to(ROOT)).replace("\\", "/")}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("game_root", type=Path)
    parser.add_argument("--disassemble", action="store_true")
    parser.add_argument("--deps", type=Path)
    args = parser.parse_args()
    if args.deps:
        sys.path.insert(0, str(args.deps.resolve()))
    pairs = parse_constants((ROOT / "data/raw/xkeeper_noita_eyes.php").read_text("utf-8"))
    archive = (args.game_root / "data/data.wak").read_bytes()
    index = wak_index(archive)
    keyword_hits = {}
    patterns = [b"lumikki", b"snow white", b"weird_eye", b"eye_message", b"cipher", b"encrypt", b"decrypt"]
    for pattern in patterns:
        hits = []
        for name, (off, size) in index.items():
            if pattern in archive[off:off + size].lower():
                hits.append(name)
        keyword_hits[pattern.decode("ascii")] = hits
    unique_words = sorted({struct.pack("<2I", lo, hi) for g in pairs for lo, hi in g})
    word_hits = []
    for word in unique_words:
        cursor = 0
        while (pos := archive.find(word, cursor)) >= 0:
            owner = next((name for name, (off, size) in index.items() if off <= pos < off + size), None)
            word_hits.append({"hex": word.hex(), "archive_offset": pos, "asset": owner,
                              "relative_offset": pos - index[owner][0] if owner else None})
            cursor = pos + 1
    binaries = {}
    for filename in ["noita.exe", "noita_dev.exe"]:
        data = (args.game_root / filename).read_bytes()
        result = executable_audit(data, pairs)
        if args.disassemble and result["all150_low_words_match"]:
            result["disassembly"] = disassemble(data, result, filename.removesuffix(".exe"))
        binaries[filename] = result
    result = {"status": "LOCAL READ-ONLY STATIC AUDIT; not a game run or whole-code audit",
              "source": {"installation": str(args.game_root),
                         "version_hash": (args.game_root / "_version_hash.txt").read_text().strip(),
                         "branch": (args.game_root / "_branch.txt").read_text().strip()},
              "wak": {"sha256": sha(archive), "bytes": len(archive), "entry_count": len(index),
                      "literal_keyword_hits": keyword_hits, "unique_u64_word_count": len(unique_words),
                      "packed_word_hits": word_hits}, "binaries": binaries,
              "limits": ["Only installed current build, not historical Eye-introduction build.",
                         "Installation version metadata is not a cryptographic stock-build authentication; the executable includes .detour sections.",
                         "Low-word and high-pair match is a finite instruction check, not semantic execution proof.",
                         "Substring misses do not exclude encoded/implicit asset references or external clue sources.",
                         "No full game binary/archive is distributed; local entitlement is required to rerun this optional audit."]}
    (ROOT / "results/game_assets.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({"version": result["source"], "wak_files": len(index), "keyword_hits": keyword_hits,
                      "packed_word_hits": len(word_hits),
                      "binary_checks": {n: {k: v for k, v in r.items() if k in ["sha256", "all150_low_words_match", "all146_nonzero_pairs_match", "explicit_high_pair_count", "disassembly"]} for n, r in binaries.items()}}, indent=2))


if __name__ == "__main__":
    main()
