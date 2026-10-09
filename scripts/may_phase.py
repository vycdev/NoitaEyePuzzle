"""Finite, read-only May/October archive and native structural comparison.

Run: python scripts/may_phase.py freeze|indexes|native|report [--out PATH]
An output directory is never overwritten. No game executable is executed.
"""
from __future__ import annotations

import argparse
from collections import Counter, deque
import hashlib
import json
from pathlib import Path
import re
import struct
import subprocess
import threading
import time

from game_assets import wak_index, pe_sections

ROOT = Path(__file__).resolve().parents[1]
MAY = "results/historical_payload_access_v1/generated/payload-9165522404945525395/"
OCT = "results/historical_first_release_v1/generated/payload-2326595580679356504/"
LLVM = Path(r"C:\Program Files\LLVM\bin\llvm-objdump.exe")
PINNED = {
    MAY + "data/data.wak": "9219b1453a011d1f4a60ee5c1dc091a59ddfe04cf0b0a89c59eda3e69e18ce26",
    OCT + "data/data.wak": "4afafaa1598444488132e9fe80b76ba6ec999496728fef454404e11b6fed3a4f",
    MAY + "noita.exe": "b3ae7b41d771c0d039458c1341e0f7f2e708a3a67891eda253e3abcbb3ffcbe2",
    MAY + "noita_dev.exe": "981d99582b630fd52928d76042abb24c3419eead0e5e8c9b596fa1d3aa3181d9",
    OCT + "noita.exe": "c3c7d0c132033a8282ef4a6106f6f53e8bbf59cb991298eb309969b126c4e965",
}
ASM = {
    "decoder": "results/historical_first_release_v1/generated/retail_initializer.asm",
    "glyph": "results/historical_renderer_v1/generated/october_glyph_init.asm",
    "parser": "results/historical_renderer_v1/generated/october_string_parse.asm",
}
MOTIFS = {
    "digit_decoder": ("decoder", 0x5a8bf3, 0x5a8c34),
    "glyph_builder": ("glyph", 0x5a7740, 0x5a79ab),
    "pixel_loop": ("glyph", 0x5a7930, 0x5a7961),
    "row_parser": ("parser", 0x5a79b0, 0x5a7b20),
    "newline_branch": ("parser", 0x5a7a8c, 0x5a7ab6),
}
LITERALS = [b"weird_eye", b"weird eye", b"eye_message", b"eye message",
            b"eyemessage", b"background_cave_02"]
BACKGROUND = "data/weather_gfx/background_cave_02.png"
SOURCES = ["scripts/may_phase.py", "scripts/game_assets.py", "scripts/corpus.py",
           "notes/MAY_PHASE.md"]


def sha(data):
    return hashlib.sha256(data).hexdigest()


def receipt(path):
    data = path.read_bytes()
    return {"bytes": len(data), "sha256": sha(data)}


def save(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(value, stream, indent=2, sort_keys=True)
        stream.write("\n")


def checked(name):
    path = ROOT / name
    data = path.read_bytes()
    if sha(data) != PINNED[name]:
        raise ValueError(f"pinned input differs: {name}")
    return data


def freeze(out):
    inputs = {name: receipt(ROOT / name) for name in PINNED}
    assert all(inputs[n]["sha256"] == h for n, h in PINNED.items())
    tool = receipt(LLVM)
    assert tool["sha256"] == "a3be577fb4ce2267477af45614d011c4b12a1e968aee4c8651ea22a3dc55091a"
    save(out / "FROZEN.json", {
        "inputs": inputs, "sources": {n: receipt(ROOT / n) for n in SOURCES},
        "references": {n: receipt(ROOT / n) for n in ASM.values()},
        "llvm": tool, "motifs": MOTIFS, "per_binary_seconds": 1200,
        "per_motif_hit_cap": 64,
        "command": "llvm-objdump --disassemble --disassemble-zeroes --x86-asm-syntax=intel --section=<each executable section> <input>",
        "verdict_rule": "PRESENT requires identified May message data; otherwise UNDETERMINED. A finite structural miss does not prove ABSENT.",
    })


def verify_freeze(out):
    frozen = json.loads((out / "FROZEN.json").read_text("utf-8"))
    for category in ("sources", "references", "inputs"):
        for name, expected in frozen[category].items():
            assert receipt(ROOT / name) == expected, name
    assert receipt(LLVM) == frozen["llvm"]


def indexes(out):
    may, october = checked(MAY + "data/data.wak"), checked(OCT + "data/data.wak")
    mi, oi = wak_index(may), wak_index(october)
    inventory, counts = [], Counter()
    for name in sorted(mi.keys() | oi.keys()):
        record = {"name": name}
        for label, data, index in [("may", may, mi), ("october", october, oi)]:
            if name in index:
                offset, size = index[name]
                record[label] = {"offset": offset, "bytes": size, "sha256": sha(data[offset:offset + size])}
        status = ("october_only" if name not in mi else "may_only" if name not in oi else
                  "identical" if record["may"]["sha256"] == record["october"]["sha256"] else "different")
        record["status"] = status
        counts[status] += 1
        inventory.append(record)
    by_name = {r["name"]: r for r in inventory}
    candidates = [by_name[n] for n in sorted(oi) if re.search(r"eye|eyes|message|puzzle|secret", n, re.I)]
    text_hits = []
    scanned = 0
    for name, (offset, size) in sorted(oi.items()):
        if Path(name).suffix.lower() not in (".lua", ".xml", ".txt", ".csv", ".frag", ".vert"):
            continue
        scanned += 1
        data = october[offset:offset + size].lower()
        hits = {p.decode(): data.count(p) for p in LITERALS if p in data}
        if hits:
            text_hits.append({"name": name, "hits": hits, "comparison": by_name[name]})
    path = out / "generated" / "complete_inventory.json"
    save(path, inventory)
    save(out / "INDEX.json", {
        "may_entries": len(mi), "october_entries": len(oi), "union_entries": len(inventory),
        "counts": dict(counts), "inventory": {"path": "generated/complete_inventory.json", **receipt(path)},
        "later_name_candidates": candidates, "later_text_members_scanned": scanned,
        "literal_hits": text_hits, "native_placement_background": by_name.get(BACKGROUND),
        "identification_limit": "Name candidates and text hits are not Eye-message identifications. Known later message/glyph/placement path is native executable code.",
    })


REGISTERS = {}
for width, names in [
    (8, "al ah bl bh cl ch dl dh"), (16, "ax bx cx dx si di sp bp cs ds es fs gs ss"),
    (32, "eax ebx ecx edx esi edi esp ebp eip"), (64, "rax rbx rcx rdx rsi rdi rsp rbp rip"),
]:
    REGISTERS.update({n: width for n in names.split()})
for prefix, width in [("xmm", 128), ("ymm", 256), ("zmm", 512), ("mm", 64)]:
    REGISTERS.update({f"{prefix}{n}": width for n in range(32)})
MEMORY_WIDTH = {"byte": 8, "word": 16, "dword": 32, "qword": 64, "tbyte": 80,
                "xmmword": 128, "ymmword": 256, "zmmword": 512}


def parse_line(line):
    head, sep, tail = line.partition("\t")
    if not sep:
        return None
    match = re.fullmatch(r"\s*([0-9a-fA-F]+):\s*((?:[0-9a-fA-F]{2}\s*)+)\s*", head)
    if not match:
        return None
    asm = re.sub(r"\s*<[^>]*>", "", tail.strip()).strip()
    return (int(match[1], 16), bytes.fromhex(match[2]), asm)


def normalize(asm):
    fields = asm.lower().split(None, 1)
    if not fields or fields[0] in ("<unknown>", ".byte"):
        return None
    mnemonic = fields[0]
    operands = [x.strip() for x in fields[1].split(",")] if len(fields) == 2 else []
    if mnemonic in ("nop", "int3"):
        return ""
    if len(operands) == 2:
        if mnemonic == "mov" and operands[0] == operands[1] and operands[0] in REGISTERS:
            return ""
        if mnemonic == "lea" and operands[0] in REGISTERS and re.sub(r"\s+", "", operands[1]) == "[" + operands[0] + "]":
            return ""
    classes = []
    for operand in operands:
        if "[" in operand or "ptr" in operand:
            width = next((v for k, v in MEMORY_WIDTH.items() if re.search(r"\b" + k + r"\s+ptr\b", operand)), "?")
            classes.append(f"MEM{width}")
        elif operand in REGISTERS:
            classes.append(f"REG{REGISTERS[operand]}")
        elif re.fullmatch(r"st(?:\([0-7]\))?", operand):
            classes.append("REG80")
        elif re.fullmatch(r"-?(?:0x[0-9a-f]+|[0-9]+)", operand):
            classes.append("IMM")
        else:
            # No address/value fallback: unknown syntax invalidates a match.
            return None
    return mnemonic + ":" + ",".join(classes)


def sections(data):
    base, ss = pe_sections(data)
    pe = struct.unpack_from("<I", data, 0x3c)[0]
    off = pe + 24 + struct.unpack_from("<H", data, pe + 20)[0]
    for i, section in enumerate(ss):
        section["executable"] = bool(struct.unpack_from("<I", data, off + 40 * i + 36)[0] & 0x20000000)
        section["va"] = base + section["rva"]
    return [s for s in ss if s["executable"]]


def bound(data, ss, row):
    address, raw, _ = row
    for section in ss:
        delta = address - section["va"]
        if 0 <= delta and delta + len(raw) <= section["raw_size"]:
            offset = section["raw_offset"] + delta
            assert data[offset:offset + len(raw)] == raw, hex(address)
            return section["name"]
    raise ValueError(f"instruction outside executable sections: {address:x}")


def patterns():
    data = checked(OCT + "noita.exe")
    ss = sections(data)
    result, controls = {}, []
    for name, (source, start, stop) in MOTIFS.items():
        rows = [r for line in (ROOT / ASM[source]).read_text("utf-8-sig").splitlines()
                if (r := parse_line(line)) is not None and start <= r[0] < stop]
        assert rows[0][0] == start and rows[-1][0] + len(rows[-1][1]) == stop, name
        previous = start
        tokens = []
        for row in rows:
            assert row[0] == previous
            previous = row[0] + len(row[1])
            bound(data, ss, row)
            token = normalize(row[2])
            assert token is not None, row
            # Mutate every operand literal and register spelling, retaining width.
            changed = re.sub(r"(?<![a-z_])(?:0x[0-9a-f]+|[0-9]+)(?![a-z_])", "0x123", row[2].lower())
            swaps = {"eax": "ecx", "ecx": "eax", "ebx": "edx", "edx": "ebx",
                     "esi": "edi", "edi": "esi", "ebp": "esp", "esp": "ebp",
                     "al": "bl", "bl": "al", "ah": "bh", "bh": "ah"}
            changed = re.sub(r"\b(?:" + "|".join(swaps) + r")\b", lambda m: swaps[m[0]], changed)
            assert normalize(changed) == token, (row, changed)
            if token:
                tokens.append(token)
        mutated = list(tokens)
        mutated[len(mutated) // 2] = "changed_mnemonic:"
        assert mutated != tokens
        result[name] = tokens
        controls.append({"motif": name, "raw_instructions": len(rows), "normalized_instructions": len(tokens),
                         "bytes": stop - start, "tokens_sha256": sha("\n".join(tokens).encode()),
                         "literal_register_mutation_pass": True, "changed_mnemonic_rejected": True})
    return result, controls


def prefix_table(pattern):
    table, k = [0] * len(pattern), 0
    for j in range(1, len(pattern)):
        while k and pattern[j] != pattern[k]:
            k = table[k - 1]
        if pattern[j] == pattern[k]:
            k += 1
        table[j] = k
    return table


def scan_binary(name, pats, out):
    data = checked(name)
    ss = sections(data)
    command = [str(LLVM), "--disassemble", "--disassemble-zeroes", "--x86-asm-syntax=intel"]
    command += ["--section=" + s["name"] for s in ss] + [str(ROOT / name)]
    counters, unknown = Counter(), Counter()
    coverage = {s["name"]: bytearray(s["raw_size"]) for s in ss}
    hits = {n: [] for n in pats}
    hit_counts = Counter()
    tables = {n: prefix_table(p) for n, p in pats.items()}
    states = {n: 0 for n in pats}
    recent = deque(maxlen=max(map(len, pats.values())))
    last_end, last_section = None, None
    expired = threading.Event()
    error_path = out / "generated" / (Path(name).stem + ("_october" if name.startswith(OCT) else "_may") + "_stderr.txt")
    error_path.parent.mkdir(parents=True, exist_ok=True)
    began = time.monotonic()
    with error_path.open("x", encoding="utf-8") as errors:
        proc = subprocess.Popen(command, stdout=subprocess.PIPE, stderr=errors, text=True, encoding="utf-8", errors="replace")
        def kill():
            expired.set()
            proc.kill()
        timer = threading.Timer(1200, kill)
        timer.start()
        try:
            for line in proc.stdout:
                row = parse_line(line)
                if row is None:
                    if re.match(r"^\s*[0-9a-f]+:", line):
                        counters["unparsed_address_lines"] += 1
                        states = {n: 0 for n in pats}
                        recent.clear()
                    continue
                address, raw, asm = row
                section = bound(data, ss, row)
                sec = next(s for s in ss if s["name"] == section)
                delta = address - sec["va"]
                coverage[section][delta:delta + len(raw)] = b"\1" * len(raw)
                counters["instruction_rows"] += 1
                counters["instruction_bytes"] += len(raw)
                if last_end != address or section != last_section:
                    counters["discontinuities"] += 1
                    states = {n: 0 for n in pats}
                    recent.clear()
                last_end, last_section = address + len(raw), section
                token = normalize(asm)
                if token is None:
                    counters["unknown_rows"] += 1
                    counters["unknown_bytes"] += len(raw)
                    unknown[asm.split(None, 1)[0] if asm else "empty"] += 1
                    states = {n: 0 for n in pats}
                    recent.clear()
                    continue
                if not token:
                    counters["padding_rows"] += 1
                    continue
                recent.append(row)
                for motif, pattern in pats.items():
                    k = states[motif]
                    while k and token != pattern[k]:
                        k = tables[motif][k - 1]
                    if token == pattern[k]:
                        k += 1
                    if k == len(pattern):
                        hit_counts[motif] += 1
                        if len(hits[motif]) < 64:
                            matched = list(recent)[-len(pattern):]
                            calls = [r[2] for r in matched if r[2].startswith("call")]
                            hits[motif].append({"start_va": matched[0][0], "end_va": address + len(raw),
                                                "calls": calls, "first_two_calls_agree": len(calls) >= 2 and calls[0] == calls[1]})
                        k = tables[motif][k - 1]
                    states[motif] = k
            proc.stdout.close()
            code = proc.wait()
        finally:
            timer.cancel()
            if proc.poll() is None:
                proc.kill()
                proc.wait()
    return {"input": name, "sha256": sha(data), "command": command, "seconds": time.monotonic() - began,
            "exit_code": code, "timed_out": expired.is_set(), "counters": dict(counters),
            "unknown_mnemonics": dict(unknown), "sections": [dict(s, decoded_raw_bytes=sum(coverage[s["name"]])) for s in ss],
            "hits": hits, "hit_counts": {n: hit_counts[n] for n in pats},
            "capped_motifs": [n for n in pats if hit_counts[n] > 64], "stderr": receipt(error_path)}


def native(out):
    pats, controls = patterns()
    save(out / "NATIVE_CONTROLS.json", {"motifs": controls})
    for label, name in [("october", OCT + "noita.exe"), ("may_retail", MAY + "noita.exe"),
                        ("may_development", MAY + "noita_dev.exe")]:
        result = scan_binary(name, pats, out)
        if label == "october":
            result["positive_control"] = all(any(h["start_va"] == MOTIFS[n][1] for h in result["hits"][n]) for n in pats)
            assert result["positive_control"], "October positive control failed"
        save(out / ("NATIVE_" + label + ".json"), result)
        print(json.dumps({"completed": label, "hits": result["hit_counts"], "seconds": result["seconds"]}), flush=True)
        if result["timed_out"] or result["exit_code"] != 0:
            break


def report(out):
    archive = json.loads((out / "INDEX.json").read_text("utf-8"))
    native_results = {n: json.loads((out / ("NATIVE_" + n + ".json")).read_text("utf-8"))
                      for n in ("october", "may_retail", "may_development")}
    may_hits = {n: r["hit_counts"] for n, r in native_results.items() if n != "october"}
    save(out / "RESULT.json", {
        "verdict": "UNDETERMINED", "archive_counts": archive["counts"],
        "may_motif_hits": may_hits, "october_positive_control": native_results["october"]["positive_control"],
        "bounded_followup_required": any(any(counts.values()) for counts in may_hits.values()),
        "reason": "A complete archive comparison cannot settle natively generated messages. Structural hits need bounded role/data identification; structural misses cannot exclude changed code.",
        "no_new_download_or_login": True,
    })


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=["freeze", "indexes", "native", "report"])
    parser.add_argument("--out", type=Path, default=ROOT / "results/may_phase_v1")
    args = parser.parse_args()
    out = args.out.resolve()
    if args.mode != "freeze":
        verify_freeze(out)
    globals()[args.mode](out)


if __name__ == "__main__":
    main()
