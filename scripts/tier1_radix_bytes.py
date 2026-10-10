#!/usr/bin/env python3
"""A45 Tier 1: literal radix83 integer packing into bytes.

No game execution, archive extraction, charset/key search, or decoded payload
writing. Exact named files only; stdlib. Owned results/generated contains only
menu/null diagnostics, not decompressed payloads.
"""

from __future__ import annotations

import argparse
from collections import Counter
import hashlib
import json
import math
from pathlib import Path
import random
import time
import unicodedata
import zlib


RADIX = 83
HEADER = 16
TRIALS = 199
SEED = 202610100045
CAP = 64 * 1024
ALPHABET = " ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ"
UNKNOWN = len(ALPHABET)
ROOT_DEFAULT = Path(r"C:\Users\Vycto\Documents\GitHub\NoitaEyePuzzle")
CHAR_INDEX = {c: i for i, c in enumerate(ALPHABET)}


def receipt(path: Path) -> dict:
    b = path.read_bytes()
    return {"path": str(path.resolve()), "bytes": len(b),
            "sha256": hashlib.sha256(b).hexdigest()}


def save(path: Path, value) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def integer(labels) -> int:
    v = 0
    for label in labels:
        assert 0 <= label < RADIX
        v = v * RADIX + label
    return v


def digits(value: int, count: int) -> tuple[int, ...]:
    result = [0] * count
    for i in range(count - 1, -1, -1):
        value, result[i] = divmod(value, RADIX)
    assert value == 0
    return tuple(result)


def width(count: int) -> int:
    # Exact ceil(n*log2(83)/8), avoiding floating precision and retaining zeros.
    return ((RADIX ** count - 1).bit_length() + 7) // 8


def pack(labels, mode: str, phase: int | None, endian: str) -> tuple[bytes, int, int]:
    if mode == "whole_frame_integer":
        assert phase is None
        return integer(labels).to_bytes(width(len(labels)), endian), 0, 0
    assert mode == "five_labels_four_bytes" and phase in range(5)
    prefix = phase
    usable = len(labels) - prefix
    complete = usable // 5
    tail = usable - 5 * complete
    data = b"".join(integer(labels[prefix + 5 * j:prefix + 5 * j + 5]).to_bytes(4, endian)
                    for j in range(complete))
    return data, prefix, tail


def utf8_tokens(data: bytes) -> tuple[list[int], dict]:
    """Fixed left-to-right UTF8 grammar; invalid bytes retained individually.

    Strict decoding of one candidate character prevents overlong sequences,
    surrogate code points and >U+10FFFF. A failure emits one invalid token and
    advances exactly one byte. This is a parser, not a searched offset menu.
    """
    tokens = []
    valid_bytes = invalid_bytes = outside = supported = 0
    i = 0
    while i < len(data):
        first = data[i]
        n = 1 if first < 0x80 else 2 if 0xC2 <= first <= 0xDF else 3 if 0xE0 <= first <= 0xEF else 4 if 0xF0 <= first <= 0xF4 else 0
        ch = None
        if n and i + n <= len(data):
            try:
                ch = data[i:i + n].decode("utf-8", errors="strict")
            except UnicodeDecodeError:
                pass
        if ch is None:
            tokens.append(UNKNOWN)
            invalid_bytes += 1
            i += 1
            continue
        valid_bytes += n
        i += n
        upper = unicodedata.normalize("NFC", ch).upper()
        if upper in CHAR_INDEX:
            tokens.append(CHAR_INDEX[upper])
            supported += 1
        elif ch.isspace():
            tokens.append(0)
            supported += 1
        else:
            # A syntactically valid but unsupported character is not guessed
            # into a letter or space. No case-fold expansions are manufactured.
            tokens.append(UNKNOWN)
            outside += 1
    return tokens, {"packed_bytes": len(data), "valid_UTF8_bytes": valid_bytes,
                    "invalid_UTF8_bytes": invalid_bytes,
                    "supported_language_tokens": supported,
                    "out_of_alphabet_codepoint_tokens": outside,
                    "complete_UTF8": invalid_bytes == 0}


def zlib_status(data: bytes, prefix: int, tail: int) -> dict:
    """Check RFC1950 at literal byte0 with checksum and EOF, capped output."""
    if prefix or tail:
        return {"status": "UNKNOWN_skipped_labels", "success": False}
    if len(data) < 6:
        return {"status": "invalid_short", "success": False}
    cmf, flg = data[:2]
    if (cmf & 15) != 8 or (cmf >> 4) > 7 or (cmf * 256 + flg) % 31:
        return {"status": "invalid_RFC1950_header", "success": False}
    if flg & 32:
        return {"status": "UNKNOWN_dictionary_required", "success": False}
    decoder = zlib.decompressobj(wbits=15)
    try:
        payload = decoder.decompress(data, max_length=CAP)
    except zlib.error:
        return {"status": "invalid_stream_or_checksum", "success": False}
    size = len(payload)
    # Drop in-memory bytes immediately; they are never decoded as content,
    # written, executed or incorporated in a language metric.
    del payload
    if not decoder.eof:
        status = "UNKNOWN_output_cap" if size == CAP else "invalid_no_EOF"
        return {"status": status, "success": False, "output_bytes": size}
    if decoder.unused_data or decoder.unconsumed_tail:
        return {"status": "invalid_trailing_or_unconsumed_bytes", "success": False, "output_bytes": size}
    return {"status": "valid_checksum_EOF", "success": True, "output_bytes": size}


def model(path: Path) -> dict:
    text = unicodedata.normalize("NFC", path.read_text(encoding="utf-8")).upper()
    text = "".join(c if c in ALPHABET else " " for c in text)
    text = " ".join(text.split())
    counts = Counter(zip(text, text[1:]))
    total = sum(counts.values()) + len(ALPHABET) ** 2
    floor = math.log(1 / total)
    matrix = [[floor] * (UNKNOWN + 1) for _ in range(UNKNOWN + 1)]
    for a, ca in enumerate(ALPHABET):
        for b, cb in enumerate(ALPHABET):
            matrix[a][b] = math.log((counts[ca, cb] + 1) / total)
    return {"matrix": matrix, "floor": floor, "characters": len(text), "source_bigram_pairs": len(text) - 1}


def fixtures(models: dict) -> dict:
    assert RADIX ** 5 < 2 ** 32
    for n in (1, 2, 5, 16, 83, 137):
        assert 256 ** width(n) >= RADIX ** n
        if width(n):
            assert 256 ** (width(n) - 1) < RADIX ** n
        for value in (0, 1, RADIX ** n - 1):
            source = digits(value, n)
            for endian in ("big", "little"):
                raw, prefix, tail = pack(source, "whole_frame_integer", None, endian)
                assert len(raw) == width(n) and prefix == tail == 0
                assert digits(int.from_bytes(raw, endian), n) == source
    assert pack((0,) * 5, "five_labels_four_bytes", 0, "big")[0] == b"\x00" * 4
    assert pack((0, 0, 0, 0, 1), "five_labels_four_bytes", 0, "big")[0] == b"\x00\x00\x00\x01"
    assert pack((0, 0, 0, 0, 1), "five_labels_four_bytes", 0, "little")[0] == b"\x01\x00\x00\x00"
    for phase in range(5):
        raw, prefix, tail = pack(tuple(range(12)), "five_labels_four_bytes", phase, "big")
        assert prefix == phase and len(raw) // 4 * 5 + prefix + tail == 12
        for j in range(len(raw) // 4):
            assert digits(int.from_bytes(raw[j * 4:j * 4 + 4], "big"), 5) == tuple(range(12))[phase + j * 5:phase + j * 5 + 5]
    valid = "A åäö\t\n".encode("utf-8")
    tokens, stats = utf8_tokens(valid)
    assert stats["valid_UTF8_bytes"] == len(valid) and stats["invalid_UTF8_bytes"] == 0
    assert tokens == [CHAR_INDEX[c] for c in "A ÅÄÖ  "]
    malformed = (b"\xc0\x80", b"\xed\xa0\x80", b"\xf4\x90\x80\x80", b"\xe2\x82", b"\xff")
    for raw in malformed:
        tokens, stats = utf8_tokens(raw)
        assert stats["invalid_UTF8_bytes"] == len(raw) and all(t == UNKNOWN for t in tokens)
    for value in range(256):
        raw = bytes([value])
        tokens, stats = utf8_tokens(raw)
        assert stats["valid_UTF8_bytes"] == int(value < 128)
    tokens, stats = utf8_tokens("☃".encode("utf-8"))
    assert tokens == [UNKNOWN] and stats["valid_UTF8_bytes"] == 3 and stats["out_of_alphabet_codepoint_tokens"] == 1
    compressed = zlib.compress(b"literal fixture")
    assert zlib_status(compressed, 0, 0)["success"]
    broken = compressed[:-1] + bytes([compressed[-1] ^ 1])
    assert not zlib_status(broken, 0, 0)["success"]
    assert not zlib_status(compressed[:-1], 0, 0)["success"]
    assert not zlib_status(compressed + b"X", 0, 0)["success"]
    assert not zlib_status(compressed, 1, 0)["success"]
    assert zlib_status(zlib.compress(b"X" * (CAP + 1)), 0, 0)["status"] == "UNKNOWN_output_cap"
    for m in models.values():
        assert m["matrix"][0][UNKNOWN] == m["matrix"][UNKNOWN][0] == m["floor"]
    return {
        "literal_integer_roundtrips": "Both byte orders, zero/one/max values and fixed widths for n1,2,5,16,83,137",
        "five_label_groups": "Explicit big/little known vectors and all five phases retain prefix/tail accounting; no modulo",
        "UTF8": "All256 singleton bytes, valid Finnish letters/whitespace, overlong/surrogate/out-of-range/truncated/invalid fixtures",
        "unsupported_codepoint": "Valid UTF8 snowman retained as a language-floor token, not a letter or space",
        "zlib": "Known valid fixture succeeds; corrupted checksum, truncation, trailing bytes and unknown labels fail; >64KiB output remains UNKNOWN",
        "scorer": "UNKNOWN boundary bigrams equal the source-language floor",
        "scope": "Local implementation fixtures only, not held-out recovery validation",
    }


def menu() -> list[dict]:
    result = []
    for frame in ("whole_canonical_message", "header16_body"):
        for reverse in (False, True):
            for endian in ("big", "little"):
                for mode, phases in (("five_labels_four_bytes", range(5)), ("whole_frame_integer", (None,))):
                    for phase in phases:
                        result.append({"id": len(result), "frame": frame, "reverse_labels": reverse,
                                       "byte_order": endian, "packing": mode, "phase": phase})
    assert len(result) == 48
    return result


def evaluate(messages: dict, models: dict, candidates: list[dict], permutation: list[int], retain: bool = False) -> dict:
    best = {"language": None, "UTF8_coverage": None, "zlib_successful_frames": None}
    menu_details = []
    for candidate in candidates:
        totals = Counter()
        pair_counts = Counter()
        frame_details = {}
        for name, message in messages.items():
            labels = tuple(permutation[x] for x in message["values"])
            if candidate["frame"] == "header16_body":
                labels = labels[HEADER:]
            if candidate["reverse_labels"]:
                labels = labels[::-1]
            raw, prefix, tail = pack(labels, candidate["packing"], candidate["phase"], candidate["byte_order"])
            tokens, stats = utf8_tokens(raw)
            unknown = prefix + tail
            literal_tokens = [UNKNOWN] * prefix + tokens + [UNKNOWN] * tail
            framed = [0] + literal_tokens + [0]
            pair_counts.update(zip(framed, framed[1:]))
            status = zlib_status(raw, prefix, tail)
            totals.update({k: int(v) for k, v in stats.items()})
            totals["skipped_prefix_labels_UNKNOWN"] += prefix
            totals["skipped_tail_labels_UNKNOWN"] += tail
            totals["UNKNOWN_label_tokens"] += unknown
            totals["zlib_successful_frames"] += status["success"]
            totals["fully_valid_UTF8_frames_without_UNKNOWN_labels"] += stats["complete_UTF8"] and unknown == 0
            if retain:
                frame_details[name] = {**stats, "skipped_prefix_labels_UNKNOWN": prefix,
                                       "skipped_tail_labels_UNKNOWN": tail,
                                       "zlib": status,
                                       "first32_language_tokens": [ALPHABET[t] if t < UNKNOWN else "UNKNOWN" for t in literal_tokens[:32]]}
        denominator = sum(pair_counts.values())
        totals["scored_pairs_with_boundaries"] = denominator
        coverage = totals["valid_UTF8_bytes"] / (totals["packed_bytes"] + totals["UNKNOWN_label_tokens"])
        for language, model_info in models.items():
            matrix = model_info["matrix"]
            score = sum(count * matrix[a][b] for (a, b), count in pair_counts.items()) / denominator
            if best["language"] is None or score > best["language"]["score"]:
                best["language"] = {"score": score, "candidate": candidate, "corpus": language,
                                    "counts": dict(totals)}
                if retain:
                    best["language"]["per_message"] = frame_details
        if best["UTF8_coverage"] is None or coverage > best["UTF8_coverage"]["score"]:
            best["UTF8_coverage"] = {"score": coverage, "candidate": candidate, "counts": dict(totals)}
            if retain:
                best["UTF8_coverage"]["per_message"] = frame_details
        successes = totals["zlib_successful_frames"]
        if best["zlib_successful_frames"] is None or successes > best["zlib_successful_frames"]["score"]:
            best["zlib_successful_frames"] = {"score": successes, "candidate": candidate, "counts": dict(totals)}
            if retain:
                best["zlib_successful_frames"]["per_message"] = frame_details
        if retain:
            menu_details.append({"candidate": candidate, "counts": dict(totals),
                                 "UTF8_coverage": coverage,
                                 "zlib_status_counts": dict(Counter(v["zlib"]["status"] for v in frame_details.values()))})
    if retain:
        best["menu_diagnostics"] = menu_details
    return best


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root-inputs", type=Path, default=ROOT_DEFAULT)
    args = parser.parse_args()
    started = time.perf_counter()
    work = Path(__file__).resolve().parents[1]
    out = work / "results/tier1_radix_bytes_20261010"
    paths = {"messages": work / "data/derived/messages.json",
             "finnish": work / "data/reference_texts/kalevala_finnish_pg7000.txt",
             "english": work / "data/reference_texts/kalevala_english_pg5186.txt",
             "idea_ledger": args.root_inputs / "notes/IDEAS.md",
             "research_map": args.root_inputs / "data/research-map.json",
             "scorer_definition_read_only": args.root_inputs / "scripts/tier1_themes.py",
             "prior_A44_receipt": work / "results/tier1_numeric_isomorphs_20261010/RESULT.json"}
    ledger = paths["idea_ledger"].read_text(encoding="utf-8")
    research = json.loads(paths["research_map"].read_text(encoding="utf-8"))
    # Read the named scorer definition without importing or executing it.
    scorer_definition = paths["scorer_definition_read_only"].read_text(encoding="utf-8")
    assert "math.log((counts[a, b] + 1) / total)" in scorer_definition
    prior = json.loads(paths["prior_A44_receipt"].read_text(encoding="utf-8"))
    duplicate = {"ledger_rows": [line for line in ledger.splitlines() if "A45" in line],
                 "map_matches": [{k: node[k] for k in ("id", "title", "rule", "limits") if k in node}
                                 for node in research.get("nodes", [])
                                 if any(term in json.dumps(node).lower() for term in ("radix83 packing", "radix-83 packing", "numeric byte serialization"))],
                 "prior_A44": {"hypothesis": prior["hypothesis"], "status": prior["status"]},
                 "distinction": "A44 exact passage affine substitutions and the documented base7 game storage are different from this literal radix83 byte serialization"}
    models = {name: model(paths[name]) for name in ("finnish", "english")}
    local_checks = fixtures(models)
    print("literal packing, UTF8, zlib checksum/EOF/cap fixtures passed", flush=True)
    messages = json.loads(paths["messages"].read_text(encoding="utf-8"))["messages"]
    assert all(all(isinstance(x, int) and 0 <= x < RADIX for x in message["values"]) for message in messages.values())
    candidates = menu()
    actual = evaluate(messages, models, candidates, list(range(RADIX)), retain=True)
    rng = random.Random(SEED)
    rows = []
    for trial in range(TRIALS):
        perm = list(range(RADIX))
        rng.shuffle(perm)
        row = evaluate(messages, models, candidates, perm)
        rows.append({"trial": trial, **row})
        if (trial + 1) % 25 == 0:
            print(f"null {trial + 1}/{TRIALS}", flush=True)
    metrics = {}
    for metric in ("language", "UTF8_coverage", "zlib_successful_frames"):
        observed = actual[metric]["score"]
        values = [row[metric]["score"] for row in rows]
        exceed = sum(v >= observed for v in values)
        p = (exceed + 1) / (TRIALS + 1)
        metrics[metric] = {"observed": observed, "exceedances": exceed,
                           "p_add_one_menu": p, "p_Bonferroni3": min(1, 3 * p),
                           "null_min": min(values), "null_max": max(values), "null_mean": sum(values) / len(values)}
        if metric != "UTF8_coverage":
            metrics[metric]["p_Bonferroni2_primary"] = min(1, 2 * p)
    language_signal = metrics["language"]["p_Bonferroni2_primary"] <= .01
    zlib_signal = actual["zlib_successful_frames"]["score"] > 0 and metrics["zlib_successful_frames"]["p_Bonferroni2_primary"] <= .01
    status = "SIGNAL" if language_signal or zlib_signal else "NOTHING"
    numerical = (f"A45 {status}:48 byte cases/96 language cases; language{metrics['language']['observed']:.9f}, "
                 f"p={metrics['language']['p_add_one_menu']:.3f}/primary-corrected{metrics['language']['p_Bonferroni2_primary']:.3f}; "
                 f"UTF8coverage{metrics['UTF8_coverage']['observed']:.6f}, "
                 f"p={metrics['UTF8_coverage']['p_add_one_menu']:.3f}/corrected{metrics['UTF8_coverage']['p_Bonferroni3']:.3f}; "
                 f"zlibframes{metrics['zlib_successful_frames']['observed']},p={metrics['zlib_successful_frames']['p_add_one_menu']:.3f}/primary-corrected{metrics['zlib_successful_frames']['p_Bonferroni2_primary']:.3f}.")
    print(numerical, flush=True)
    diagnostics = actual.pop("menu_diagnostics")
    result = {
        "idea": "A45", "tier": 1, "date": "2026-10-10", "status": status,
        "hypothesis": "The literal83 labels serialize binary bytes as fixed radix83 integers",
        "duplicate_check": duplicate,
        "packing": {"radix": RADIX, "zero_retained": True,
                    "five_labels_four_bytes": "Read five labels most-significant radix digit first; exact integer0..83^5-1 becomes four big/little bytes, no modulo",
                    "five_label_maximum_integer": RADIX ** 5 - 1,
                    "whole_frame_integer": "All n labels form one most-significant-first radix83 integer; fixed width ceil(n*log2(83)/8), computed exactly from(83^n-1).bit_length, retaining leading zero bytes",
                    "frames": "Entire canonical message including header, or canonical body after16 labels; no physical/fragments or cross-message concatenation",
                    "directions": "Forward/reverse labels inside each selected frame before integer packing",
                    "byte_orders": "Big/little endian within each four-byte group or the whole-frame fixed byte width; group order follows label order",
                    "group_phases": "Fixed0..4 skipped labels before grouping; each skipped prefix and incomplete-tail label emits one UNKNOWN token. No guessed padding or arbitrary resynchronization",
                    "byte_cases": len(candidates), "language_cases": 2 * len(candidates)},
        "UTF8": {"grammar": "Strict RFC3629 sequences, deterministic left-to-right; failed next-character parse advances one byte and retains one invalid token",
                 "coverage": "Valid UTF8 bytes/(packed bytes+one UNKNOWN unit per skipped label); all byte values, including controls/NUL, remain in this calibrated syntax metric",
                 "interpretation": "Syntax validity and packing's inherent integer/byte validity alone are not evidence of plaintext; coverage cannot trigger SIGNAL",
                 "complete": "Whole-frame complete UTF8 requires0 malformed bytes and0 skipped-label UNKNOWNs"},
        "language": {"alphabet": ALPHABET, "normalization": "Each valid UTF8 code point NFC/uppercased; a single supported letter or whitespace maps literally to alphabet. No case expansions; all other code points receive floor tokens",
                     "score": "Existing S07 add-one source joint-bigram mean over all within-frame tokens plus virtual spaces at both frame boundaries. Malformed bytes, unsupported code points and skipped-label UNKNOWNs have floor-valued rows/columns; no errors dropped",
                     "models": "Two named complete Kalevala corpora, fixed before Eye evaluation; both choices inside the menu maximum",
                     "source_summaries": {name: {k: value for k, value in m.items() if k != "matrix"} for name, m in models.items()}},
        "zlib": {"rule": "RFC1950 header only at byte0; no skipped-label UNKNOWNs, CM=8,CINFO<=7,FCHECK mod31. No raw deflate/gzip/header scans or external dictionaries",
                 "success": "Stdlib zlib verifies the stream/checksum and reachesEOF, with no unused/unconsumed/trailing bytes and output<=65536 bytes",
                 "unknown": "Preset-dictionary or output-cap cases remain UNKNOWN and never successes",
                 "metric": "Maximum number of fully valid compressed frames among the nine messages under one common byte setting",
                 "payload": "Decompressed bytes exist only in capped memory during format validation; never written, decoded for language or executed"},
        "statistics": {"null": "199 common83-label bijections, one shared across all nine messages before byte packing; all48 settings searched anew per trial",
                       "preserves": "Original0..82 range, equality/header-copy/adjacent-inequality structure, per-message lengths and every framing/phase/UNKNOWN rule",
                       "seed": SEED, "trials": TRIALS, "metrics": metrics,
                       "family_correction": "Each metric already uses its entire actual/null menu maximum; Bonferroni2 covers the two primary language/zlib metrics. Coverage is diagnostic and cannot promote; Bonferroni3 over all three reported metrics is also shown conservatively. Ties count as exceedances",
                       "success_rule": "Primary Bonferroni2 p<=.01 in language or nonzero zlib success; UTF8 coverage alone never promotes",
                       "pre_evaluation_accounting": "Before any Eye scoring, recognized Bonferroni3 minimum.015 at199 controls; kept the already nonpromoting coverage as diagnostic and fixed the two-primary-metric family. Menu/scorer unchanged",
                       "resolution": "199 controls give minimum raw p.005 and minimum two-primary corrected p.010; three-metric diagnostic minimum.015"},
        "observed": actual, "implementation_checks": local_checks,
        "sources": [
            {"title": "RFC3629 UTF8", "url": "https://www.rfc-editor.org/rfc/rfc3629", "scope": "Fixed valid-byte grammar, section4"},
            {"title": "RFC1950 ZLIB", "url": "https://www.rfc-editor.org/rfc/rfc1950", "scope": "Header, checksum and end-of-stream requirements"},
            {"title": "Python zlib documentation", "url": "https://docs.python.org/3/library/zlib.html", "scope": "decompressobj,max_length,eof,unused_data,unconsumed_tail"},
            {"title": "Python integer byte conversions", "url": "https://docs.python.org/3/library/stdtypes.html#int.to_bytes", "scope": "Literal fixed-width conversion and endian"}],
        "numerical_line": numerical,
        "limitations": [
            "Tier1 bounded serialization screen, not a binary/radix/compression cipher-family exclusion or plaintext recovery. All nine messages reused, not held out",
            "Only radix83, fixed5->4 and complete-frame integers, UTF8 and RFC1950 at byte0. No keys, charset menu, alternative packing, header offsets or transformed compressed content",
            "UNKNOWN omitted-label locations remain penalized; apparent syntax coverage cannot make such candidates complete literal decoders",
            "Whole-frame leading bytes inherit fixed-width radix restrictions; common-label nulls calibrate this imposed structure rather than treating it as independent validity evidence",
            "Two-primary-metric correction and199 controls have limited p resolution; coverage remains diagnostic and a conservative three-metric correction is also reported; the broader accumulated idea search is not corrected",
        ], "elapsed_seconds": time.perf_counter() - started,
    }
    save(out / "generated/MENU_DIAGNOSTICS.json", diagnostics)
    save(out / "generated/NULL.json", {"seed": SEED, "rows": rows})
    save(out / "RESULT.json", result)
    save(out / "INPUTS.json", {"idea": "A45", "inputs": {name: receipt(path) for name, path in paths.items()},
                              "owned_paths": [str(Path(__file__).resolve()), str(out)],
                              "script": receipt(Path(__file__)),
                              "generated": {name: receipt(out / "generated" / name) for name in ("MENU_DIAGNOSTICS.json", "NULL.json")},
                              "dependencies": "Python3 standard library only; zlib runtime=" + zlib.ZLIB_RUNTIME_VERSION,
                              "seed": SEED,
                              "regeneration_command_powershell": f"python '{Path(__file__).resolve()}' --root-inputs '{args.root_inputs.resolve()}'"})
    print(f"elapsed_seconds={result['elapsed_seconds']:.3f}", flush=True)


if __name__ == "__main__":
    main()
