"""Tier 1 S01: expanded CRC dictionary screen, with exact union accounting.

Only stdlib; downloaded inputs are inert text data. Build the candidate union
and calibrate its chance coverage before inspecting the real target hits.
Bulk source dictionaries stay under ignored generated/. No game code executes.
"""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import csv
from datetime import datetime, timezone
import hashlib
import html
import json
import math
from pathlib import Path
import random
import re
import struct
import time
import unicodedata
import xml.etree.ElementTree as ET
import zlib

ROOT = Path(__file__).resolve().parents[1]
MASK = 0xFFFFFFFF
KNOWN = {0xACF68674, 0x7486F6AC}
CATALOGUE = "https://reveng.sourceforge.io/crc-catalogue/17plus.htm"
# name, polynomial (normal), init, reflected, xorout, check(123456789)
PARAMS = [
    ("ISO-HDLC", 0x04C11DB7, MASK, True, MASK, 0xCBF43926),
    ("JAMCRC", 0x04C11DB7, MASK, True, 0, 0x340BC6D9),
    ("BZIP2", 0x04C11DB7, MASK, False, MASK, 0xFC891918),
    ("MPEG-2", 0x04C11DB7, MASK, False, 0, 0x0376E6E7),
    ("CKSUM", 0x04C11DB7, 0, False, MASK, 0x765E7680),
    ("ISCSI", 0x1EDC6F41, MASK, True, MASK, 0xE3069283),
    ("AIXM", 0x814141AB, 0, False, 0, 0x3010BF7F),
    ("AUTOSAR", 0xF4ACFB13, MASK, True, MASK, 0x1697D06A),
    ("BASE91-D", 0xA833982B, MASK, True, MASK, 0x87315576),
    ("CD-ROM-EDC", 0x8001801B, 0, True, 0, 0x6EC2EDC4),
    ("MEF", 0x741B8CD7, MASK, True, 0, 0xD2C22F51),
    ("XFER", 0x000000AF, 0, False, 0, 0xBD0BE338),
]


def swap(v: int) -> int:
    return int.from_bytes(v.to_bytes(4, "little"), "big")


def table(poly: int, reflected: bool) -> tuple[int, ...]:
    if reflected:
        poly = int(f"{poly:032b}"[::-1], 2)
    out = []
    for b in range(256):
        c = b if reflected else b << 24
        for _ in range(8):
            c = ((c >> 1) ^ (poly if c & 1 else 0)) if reflected else (
                ((c << 1) ^ (poly if c & 0x80000000 else 0)) & MASK)
        out.append(c)
    return tuple(out)


TABLES = {(p, r): table(p, r) for _, p, _, r, _, _ in PARAMS}


def crc(data: bytes, param: tuple) -> int:
    name, poly, init, reflected, xorout, _ = param
    if name == "ISO-HDLC":
        return zlib.crc32(data)
    if name == "JAMCRC":
        return zlib.crc32(data) ^ MASK
    t = TABLES[poly, reflected]
    c = init
    if reflected:
        for b in data:
            c = (c >> 8) ^ t[(c ^ b) & 255]
    else:
        for b in data:
            c = ((c << 8) & MASK) ^ t[((c >> 24) ^ b) & 255]
    return c ^ xorout


def sha(p: Path) -> dict:
    data = p.read_bytes()
    return {"path": str(p), "size_bytes": len(data),
            "sha256": hashlib.sha256(data).hexdigest()}


def dump(p: Path, data: dict) -> None:
    p.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n",
                 encoding="utf-8", newline="\n")


def constants(text: str) -> list[list[tuple[int, int]]]:
    groups = []
    group = []
    for line in text.splitlines():
        if "$num++;" in line and group:
            groups.append(group)
            group = []
        m = re.search(r"\$message\[\$num\]\[\] = \[\s*(0x[0-9a-f]+),\s*(0x[0-9a-f]+)\s*\]", line)
        if m:
            group.append(tuple(int(x, 16) for x in m.groups()))
    if group:
        groups.append(group)
    assert len(groups) == 9 and sum(map(len, groups)) == 150
    return groups


def pack(stream: str) -> list[tuple[int, int]]:
    n = 0
    out = []
    for ch in stream:
        proposed = 7 * n + int(ch) + 1
        if proposed * 7 > (1 << 64) - 1:
            out.append((7 * n & MASK, 7 * n >> 32))
            n = int(ch) + 1
        else:
            n = proposed
    if n:
        out.append((7 * n & MASK, 7 * n >> 32))
    return out


def relabel(m: dict, perm: list[int]) -> str:
    rows = [[-1] * len(row) for row in m["rows"]]
    for tri in m["trigrams"]:
        v = perm[tri["value"]]
        for (r, c), d in zip(tri["coordinates"], (v // 25, (v // 5) % 5, v % 5)):
            assert rows[r][c] == -1
            rows[r][c] = d
    assert all(d >= 0 for row in rows for d in row)
    return "".join("".join(map(str, row)) + "5" for row in rows)


def wak_index(data: bytes) -> dict[str, tuple[int, int]]:
    version, count, first, padding = struct.unpack_from("<4I", data)
    assert version == padding == 0 and count <= 1000000 and 16 <= first <= len(data)
    cursor = 16
    index = {}
    for _ in range(count):
        off, size, n = struct.unpack_from("<3I", data, cursor)
        cursor += 12
        assert cursor + n <= first and off >= first and off + size <= len(data)
        name = data[cursor:cursor + n].decode("utf-8")
        cursor += n
        assert name.startswith("data/") and ".." not in name.split("/") and name not in index
        index[name] = off, size
    assert cursor == first
    return index


def build_strings(generated: Path, wak: Path, translations: Path | None) -> tuple[dict[str, int], dict]:
    strings: dict[str, int] = {}
    counts = Counter()
    sources = {}

    def add(text: str, source: int) -> None:
        text = unicodedata.normalize("NFC", text.strip())
        if text and len(text) <= 256 and any(ch.isalpha() for ch in text):
            strings[text] = strings.get(text, 0) | source
            counts[source] += 1

    for line in (generated / "english_words.txt").read_text("utf-8-sig").splitlines():
        add(line, 1)
    for node in ET.fromstring((generated / "finnish_words.xml").read_text("utf-8-sig")).findall("st/s"):
        add(node.text or "", 2)
    for flag, filename in ((4, "kalevala_finnish_pg7000.txt"), (8, "kalevala_english_pg5186.txt")):
        text = (ROOT / "data/reference_texts" / filename).read_text("utf-8-sig")
        for line in text.splitlines():
            add(line, flag)
        for token in re.findall(r"[^\W\d_]+(?:[-'][^\W\d_]+)*", text, re.UNICODE):
            add(token, flag)
            plain = "".join(c for c in unicodedata.normalize("NFD", token) if not unicodedata.combining(c))
            add(plain, flag)
    archive = wak.read_bytes()
    index = wak_index(archive)
    members = []
    for name, (off, size) in index.items():
        add(name, 16)
        add(Path(name).name, 16)
        add(Path(name).stem, 16)
        if Path(name).suffix.lower() not in {".lua", ".xml", ".txt", ".csv", ".frag", ".vert", ".glsl"}:
            continue
        data = archive[off:off + size]
        try:
            text = data.decode("utf-8-sig")
        except UnicodeDecodeError:
            text = data.decode("latin-1")
        members.append({"name": name, "size_bytes": size, "sha256": hashlib.sha256(data).hexdigest()})
        for literal in re.findall(r'''["']([^"'\r\n]{1,256})["']''', text):
            add(html.unescape(literal), 32)
        for token in re.findall(r"[^\W\d_][\w-]{0,95}", text, re.UNICODE):
            add(token, 32)
        if name.endswith(".txt"):
            for line in text.splitlines():
                add(line, 32)
    add("lumikki", 64)  # Historical arithmetic calibration only.
    if translations:
        with translations.open(encoding="utf-8-sig", newline="") as fh:
            reader = csv.reader(fh)
            header = next(reader)
            selected = [0] + [i for i, cell in enumerate(header) if cell in {"en", "ru", "pt-br", "es-es", "de", "fr-fr", "it", "pl", "zh-cn", "jp", "ko", "fi"}]
            sources["translation_columns"] = [header[i] or "key" for i in selected]
            for row in reader:
                for i in selected:
                    if i >= len(row):
                        continue
                    add(row[i], 128)
                    for token in re.findall(r"[^\W\d_][\w-]{0,95}", row[i], re.UNICODE):
                        add(token, 128)
        sources["translations_provenance"] = "Current local installation common.csv only; not the historicalfirstrelease WAK or an authenticated October build."
    sources["source_flags"] = {1: "dwyl English", 2: "Kotus2006 Finnish", 4: "KalevalaFinnish", 8: "KalevalaEnglish", 16: "WAK paths", 32: "WAK text", 64: "historical calibration", 128: "current local translations"}
    sources["candidate_add_events_by_source"] = dict(counts)
    sources["distinct_strings_by_source"] = {flag: sum(bool(s & flag) for s in strings.values()) for flag in sources["source_flags"]}
    sources["distinct_strings_global"] = len(strings)
    sources["wak_members_total"] = len(index)
    sources["wak_text_members"] = len(members)
    sources["translation_csv_present"] = any("translations" in name for name in index)
    dump(generated / "wak_text_members.json", {"members": members})
    return strings, sources


def byte_forms(text: str):
    seen = set()
    cases = {"original": text, "lower": text.lower(), "upper": text.upper(), "title": text.title()}
    for case, value in cases.items():
        for encoding in ("utf-8", "latin-1", "utf-16le", "utf-16be"):
            try:
                data = value.encode(encoding)
            except UnicodeEncodeError:
                continue
            if data not in seen:
                seen.add(data)
                yield case, encoding, data


def contains(bitmap: bytearray, value: int) -> bool:
    return bool(bitmap[value >> 3] & (1 << (value & 7)))


def novel(bitmap: bytearray, value: int) -> bool:
    return value != 0 and value not in KNOWN and contains(bitmap, value)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--wak", type=Path, required=True)
    parser.add_argument("--translations", type=Path)
    parser.add_argument("--output", type=Path, default=ROOT / "results/tier1_hash_dictionary_20261010")
    parser.add_argument("--trials", type=int, default=999)
    parser.add_argument("--seed", type=int, default=10120261010)
    args = parser.parse_args()
    started = time.monotonic()
    args.output.mkdir(parents=True, exist_ok=True)
    gen = args.output / "generated"
    gen.mkdir(exist_ok=True)
    checks = {p[0]: f"{crc(b'123456789', p):08x}" for p in PARAMS}
    assert all(crc(b"123456789", p) == p[-1] for p in PARAMS)
    bzip = next(p for p in PARAMS if p[0] == "BZIP2")
    assert crc(b"lumikki", bzip) == 0x7486F6AC and swap(crc(b"lumikki", bzip)) == 0xACF68674
    raw = ROOT / "data/raw/xkeeper_noita_eyes.php"
    derived = ROOT / "data/derived/messages.json"
    groups = constants(raw.read_text("utf-8"))
    messages = json.loads(derived.read_text("utf-8"))["messages"]
    targets = defaultdict(list)
    for name, m in messages.items():
        assert relabel(m, list(range(83))) == m["rendered_stream"]
        assert pack(m["rendered_stream"]) == groups[m["engine_id"]]
        for i, pair in enumerate(groups[m["engine_id"]]):
            for half, value in zip(("low", "high"), pair):
                targets[value].append({"message": name, "chunk": i, "half": half})
    strings, source_stats = build_strings(gen, args.wak, args.translations)
    bitmap = bytearray(1 << 29)  # Exact dedup over all 2^32 values; RAM only.
    output_events = byte_events = distinct_outputs = 0
    for i, text in enumerate(strings):
        for _, _, data in byte_forms(text):
            byte_events += 1
            for p in PARAMS:
                value = crc(data, p)
                for v in (value, swap(value)):
                    output_events += 1
                    index, bit = v >> 3, 1 << (v & 7)
                    if not bitmap[index] & bit:
                        bitmap[index] |= bit
                        distinct_outputs += 1
        if i % 100000 == 0:
            print(f"Candidate coverage {i}/{len(strings)}; no target-hit inspection yet", flush=True)
    # The closed byte-swap union needs an orbit-conditioned analytic null.
    palindromes = sum(contains(bitmap, (a << 24) | (b << 16) | (b << 8) | a)
                      for a in range(256) for b in range(256))
    candidate_orbits = (distinct_outputs - palindromes) // 2 - int(contains(bitmap, 0xACF68674))
    orbit_universe = ((1 << 32) - (1 << 16)) // 2 - 1
    target_count = len(set(targets) - {0} - KNOWN)
    assert target_count == 282
    assert all(v != swap(v) for v in targets if v)
    assert not any(swap(v) in targets for v in targets if v)
    rng = random.Random(args.seed)
    random_scores = []
    for _ in range(args.trials):
        chosen = set()
        score = 0
        while len(chosen) < target_count:
            v = rng.getrandbits(32)
            orbit = min(v, swap(v))
            if v == swap(v) or v in KNOWN or orbit in chosen:
                continue
            chosen.add(orbit)
            score += novel(bitmap, v)
        random_scores.append(score)
    p_zero = 1.0
    for i in range(target_count):
        p_zero *= (orbit_universe - candidate_orbits - i) / (orbit_universe - i)
    probs = [p_zero]
    for k in range(target_count):
        probs.append(probs[-1] * (candidate_orbits - k) * (target_count - k) /
                     ((k + 1) * (orbit_universe - candidate_orbits - target_count + k + 1)))
    calibration = {"completed_utc": datetime.now(timezone.utc).isoformat(),
                   "distinct_output_values": distinct_outputs, "output_events": output_events,
                   "distinct_byte_events_within_each_string": byte_events,
                   "candidate_palindromic_values": palindromes,
                   "candidate_orbits_excluding_known": candidate_orbits,
                   "uniform_orbit_universe_excluding_known": orbit_universe,
                   "novel_target_count": target_count,
                   "expected_hits_uniform_orbit": target_count * candidate_orbits / orbit_universe,
                   "uniform_random_target_histogram": dict(sorted(Counter(random_scores).items())),
                   "bitmap_sha256": hashlib.sha256(bitmap).hexdigest(),
                   "null_completed_before_target_hit_inspection": True}
    dump(gen / "CALIBRATION.json", calibration)
    print(json.dumps({"calibrated_expected_hits": calibration["expected_hits_uniform_orbit"],
                      "distinct_outputs": distinct_outputs}), flush=True)
    hit_targets = sorted(v for v in targets if novel(bitmap, v))
    observed = len(hit_targets)
    hits = []
    for i, (text, source_flags) in enumerate(strings.items()):
        for case, encoding, data in byte_forms(text):
            for p in PARAMS:
                value = crc(data, p)
                for order, v in (("numeric", value), ("byte-swapped", swap(value))):
                    if v in targets:
                        hits.append({"string": text, "case": case, "encoding": encoding,
                                     "input_bytes_hex": data.hex(),
                                     "variant": "CRC-32/" + p[0], "order": order,
                                     "raw_crc_hex": f"{value:08x}", "target_hex": f"{v:08x}",
                                     "source_flags": source_flags, "positions": targets[v],
                                     "historical_calibration_orbit": v in KNOWN,
                                     "zero_padding": v == 0})
        if i % 100000 == 0:
            print(f"Target match annotation {i}/{len(strings)}; distinct novel targets={observed}", flush=True)
    storage_scores = []
    for _ in range(args.trials):
        perm = list(range(83))
        rng.shuffle(perm)
        null_values = {v for m in messages.values() for pair in pack(relabel(m, perm)) for v in pair}
        storage_scores.append(sum(novel(bitmap, v) for v in null_values))
    uniform_tail = sum(probs[observed:])
    uniform_mc = (1 + sum(v >= observed for v in random_scores)) / (args.trials + 1)
    storage_mc = (1 + sum(v >= observed for v in storage_scores)) / (args.trials + 1)
    status = "SIGNAL" if observed and uniform_tail <= 0.01 and storage_mc <= 0.01 else "NOTHING"
    source_paths = [raw, derived, ROOT / "data/reference_texts/kalevala_finnish_pg7000.txt",
                    ROOT / "data/reference_texts/kalevala_english_pg5186.txt",
                    ROOT / "data/reference_texts/kalevala_manifest.json", args.wak,
                    gen / "fetch_manifest.json", gen / "wak_text_members.json"]
    if args.translations:
        source_paths.append(args.translations)
    fetch = json.loads((gen / "fetch_manifest.json").read_text("utf-8"))
    source_paths.extend(gen / row["file"] for row in fetch["sources"])
    inputs = {"owned_paths": ["scripts/tier1_hash_dictionary.py", "results/tier1_hash_dictionary_20261010/RESULT.json", "results/tier1_hash_dictionary_20261010/INPUTS.json", "results/tier1_hash_dictionary_20261010/generated/**"],
              "exact_input_files": [sha(p) for p in source_paths], "downloads": fetch,
              "regeneration": f'python scripts/tier1_hash_dictionary.py --wak "{args.wak}"' + (f' --translations "{args.translations}"' if args.translations else '') + f' --trials {args.trials} --seed {args.seed}',
              "dependencies": "Python3.12 stdlib only; generated dictionary sources fetched from recorded pinned URLs",
              "third_party_code_executed": False, "game_executed": False,
              "reserved_inputs_accessed": False, "all_nine_already_public": True,
              "bulk_outputs": [sha(gen / "CALIBRATION.json"), sha(gen / "wak_text_members.json")],
              "script": sha(Path(__file__).resolve())}
    dump(args.output / "INPUTS.json", inputs)
    result = {"idea": "S01", "status": status,
              "hypothesis": "Expanded English/Finnish/game/Kalevala string CRCs hit additional packed Eye halfwords beyond chance.",
              "prior_art": "103834 modern Finnish words/eight CRCvariants already scanned; lumikki is historical, not new evidence.",
              "source_coverage": source_stats, "calibration": calibration,
              "crc_catalogue": CATALOGUE,
              "crc_parameters_and_check_vectors": [{"name": "CRC-32/"+p[0], "poly": f"{p[1]:08x}", "init": f"{p[2]:08x}", "refin_refout": p[3], "xorout": f"{p[4]:08x}", "check_123456789": checks[p[0]]} for p in PARAMS],
              "byte_forms": {"case": ["original", "lower", "upper", "title"], "encodings": ["utf-8", "latin-1", "utf-16le", "utf-16be"], "unicode": "NFC; additionally stripped diacritics for Kalevala tokens", "terminators": "none", "byte_orders": ["numeric", "byte-swapped"]},
              "target_accounting": {"pairs": 150, "occurrences": 300, "distinct_values": len(targets), "distinct_nonzero": len(targets)-1, "zero_occurrences": len(targets[0]), "duplicates": {f"{v:08x}": len(pos) for v,pos in targets.items() if len(pos)>1}, "excluded_historical_orbit": [f"{v:08x}" for v in sorted(KNOWN)], "identity_pack_all_nine": True},
              "observed_new_distinct_targets": observed, "new_target_hex": [f"{v:08x}" for v in hit_targets],
              "annotated_candidate_hit_rows": len(hits),
              "distinct_hit_inputbytes_crc_order_events": len({(h["input_bytes_hex"], h["variant"], h["order"], h["target_hex"]) for h in hits}),
              "hits": hits,
              "null": {"trials": args.trials, "seed": args.seed,
                       "uniform_orbit_hypergeometric_tail": uniform_tail,
                       "uniform_orbit_mc_add_one_tail": uniform_mc,
                       "storage_matched_shared83_label_permutation_add_one_tail": storage_mc,
                       "storage_histogram": dict(sorted(Counter(storage_scores).items())),
                       "storage_mean": sum(storage_scores)/args.trials,
                       "statistic": "number of distinct nonzero matched halfword targets, globally exclude historical lumikki byte-swap orbit; whole variant/case/encoding/order union",
                       "promotion_rule": "At least1new target and both uniform exact tail and storage matched MCtail<=.01"},
              "numerical_line": f"S01 {status}: {observed}new distinct targets; uniform expected={calibration['expected_hits_uniform_orbit']:.6g}, tail={uniform_tail:.6g}; storage MCtail={storage_mc:.6g} ({args.trials}controls).",
              "limitations": ["Tier1 finite screen; not an exclusion or decoder.", "No fresh message9 holdout; all nine were public and used.", "Uniform orbit null is conditional candidate coverage, not original historical reverse-search significance.", "Storage null fixes observed graph/rows/packing and varies one shared83-label assignment; not every possible authored storage null.", "Kotus2024 direct download returnedHTTP403;2006 LGPL mirror used. Existing modern103834wordscan is prior evidence, not rerun.", "Historicalfirstrelease WAK and current-install translationCSV are distinct chronologies; current translation file lacks Finnish column.", "Strings over256characters omitted as whole strings; their words still eligible.", "No morphology expansion, terminalNUL/newline suffixes, arbitrary phrases, cryptographic hashes or other checksum widths.", "Matches inspect arithmetic coincidence only; no chosen source, developer intent, runtime hash or plaintext established."],
              "elapsed_seconds": time.monotonic()-started}
    dump(args.output / "RESULT.json", result)
    print(result["numerical_line"], flush=True)
    print(json.dumps({"owned_outputs": [str(args.output / "RESULT.json"), str(args.output / "INPUTS.json")], "candidate_hit_events": len(hits), "elapsed_seconds": result["elapsed_seconds"]}), flush=True)


if __name__ == "__main__":
    main()
