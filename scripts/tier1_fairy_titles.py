"""A14 Tier1: all titles/whole title words of ONE Finnish Grimm edition.

Public inert text only. BZIP2 CRC, UTF8, byte-swapped historical convention.
All S01 actual target hits excluded; no full dictionary rebuild or A40 rerun.
"""
from __future__ import annotations

import argparse
from collections import Counter
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import random
import re
import time
import unicodedata
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_ROOT = Path(r"C:\Users\Vycto\Documents\GitHub\NoitaEyePuzzle")
OUT = ROOT / "results/tier1_fairy_titles_20261010"
SOURCE_URL = "https://www.gutenberg.org/cache/epub/45046/pg45046.txt"
SOURCE_SHA256 = "b386d3d4aefce523a7e35f6401dce9441b0c4825234516b0d1bbeb3b2ab6bab2"
SEED = 202610100014
TRIALS = 999
MASK = 0xFFFFFFFF
KNOWN = {0xACF68674, 0x7486F6AC}
SOURCE = {
    "title": "Koti-satuja Lapsille ja Nuorisolle",
    "authors": "Jacob and Wilhelm Grimm", "translator": "J.A.Hahnsson",
    "original_edition": "K.E.Holm, Helsinki,1876", "language": "Finnish",
    "ebook": 45046, "page_url": "https://www.gutenberg.org/ebooks/45046",
    "text_url": SOURCE_URL, "release_date": "2014-03-01", "last_update": "2024-10-24",
    "copyright": "Project Gutenberg lists this edition as public domain in the USA; the downloaded text includes its license.",
    "accessed": "2026-10-10",
}
RULE = {
    "source_selection": "One Finnish Grimm collection with a complete50-title contents list; selected from primary Gutenberg metadata before hashchecking.",
    "full_titles": "All50 numbered contents titles. Strip enumeration, join wrapped lines with single spaces, normalize NFC and remove one presentation terminal full stop; preserve internal punctuation and complete hyphenated names.",
    "title_words": "All Unicode alphabetic tokens with internal hyphens/apostrophes retained. No proper-name selection, stop-word deletion, translation, partial-name splitting or alternative punctuation spellings.",
    "cases": ["original", "lower", "upper", "title"],
    "hash_convention": "CRC-32/BZIP2 of UTF8 bytes, then byte-swap the32-bit numeric value. No alternate variants, encodings or byte orders.",
}


def dump(path: Path, value) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, ensure_ascii=True) + "\n", encoding="utf-8")


def receipt(path: Path) -> dict:
    b = path.read_bytes()
    return {"path": str(path.resolve()), "bytes": len(b), "sha256": hashlib.sha256(b).hexdigest()}


def parse_titles(text: str) -> list[dict]:
    # Parse only the complete contents block, never story-body attractive names.
    lines = text.splitlines()
    start = next(i for i, line in enumerate(lines) if line.strip() == "SIS\u00c4LLYS:")
    body_start = next(i for i in range(start + 1, len(lines)) if lines[i].strip() == "1.")
    titles = []
    for line in lines[start + 1:body_start]:
        m = re.match(r"\s*(\d+)\.\s+(.+?)\s*$", line)
        if m:
            titles.append({"ordinal": int(m[1]), "title": m[2]})
        elif line.strip():
            assert titles, "Unattached contents continuation"
            titles[-1]["title"] += " " + line.strip()
    assert [t["ordinal"] for t in titles] == list(range(1, 51)), "Incomplete/malformed source contents; no hash scan"
    for row in titles:
        title = unicodedata.normalize("NFC", " ".join(row["title"].split()))
        row["title"] = title[:-1] if title.endswith(".") else title
        assert row["title"]
    return titles


def fetch_source(generated: Path) -> None:
    data = urlopen(Request(SOURCE_URL, headers={"User-Agent": "NoitaEyePuzzle public text Tier1"}), timeout=60).read()
    sha = hashlib.sha256(data).hexdigest()
    if SOURCE_SHA256:
        assert sha == SOURCE_SHA256, "Primary source changed; exact regeneration refuses to substitute another edition/snapshot"
    text = data.decode("utf-8-sig")
    assert "J. A. Hahnsson" in text and "1876" in text
    titles = parse_titles(text)
    generated.mkdir(parents=True, exist_ok=True)
    path = generated / "pg45046.txt"
    path.write_bytes(data)
    dump(generated / "FETCH.json", {"source": SOURCE, "source_file": receipt(path),
          "fetched_utc": datetime.now(timezone.utc).isoformat(), "complete_title_count": len(titles),
          "source_preflight_before_hashchecking": "PASS: contiguous contents entries1..50 inspected; no target hashchecked in this command.",
          "source_fixed_rule": RULE, "titles": titles})
    print(json.dumps({"preflight": "PASS", "count": len(titles), "sha256": sha,
                      "first": titles[0], "last": titles[-1]}, ensure_ascii=True))


def bzip2_table() -> tuple[int, ...]:
    out = []
    for b in range(256):
        c = b << 24
        for _ in range(8):
            c = ((c << 1) ^ (0x04C11DB7 if c & 0x80000000 else 0)) & MASK
        out.append(c)
    return tuple(out)


def bzip2_crc(data: bytes, table: tuple[int, ...]) -> int:
    c = MASK
    for b in data:
        c = ((c << 8) & MASK) ^ table[((c >> 24) ^ b) & 255]
    return c ^ MASK


def swap(value: int) -> int:
    return int.from_bytes(value.to_bytes(4, "little"), "big")


def constants(text: str) -> list[list[tuple[int, int]]]:
    # Exact S01 helper definition; read-only source hash is in INPUTS.json.
    groups, group = [], []
    for line in text.splitlines():
        if "$num++;" in line and group:
            groups.append(group)
            group = []
        match = re.search(r"\$message\[\$num\]\[\] = \[\s*(0x[0-9a-f]+),\s*(0x[0-9a-f]+)\s*\]", line)
        if match:
            group.append(tuple(int(x, 16) for x in match.groups()))
    if group:
        groups.append(group)
    assert len(groups) == 9 and sum(map(len, groups)) == 150
    return groups


def pack(stream: str) -> list[tuple[int, int]]:
    n, out = 0, []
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


def relabel(message: dict, permutation: list[int]) -> str:
    rows = [[-1] * len(row) for row in message["rows"]]
    for tri in message["trigrams"]:
        v = permutation[tri["value"]]
        for (r, c), d in zip(tri["coordinates"], (v // 25, v // 5 % 5, v % 5)):
            assert rows[r][c] == -1
            rows[r][c] = d
    assert all(d >= 0 for row in rows for d in row)
    return "".join("".join(map(str, row)) + "5" for row in rows)


def source_candidates(titles: list[dict], table: tuple[int, ...]) -> tuple[dict, dict]:
    bases = {}
    word_occurrences = 0
    for row in titles:
        title, ordinal = row["title"], row["ordinal"]
        bases.setdefault(title, []).append({"ordinal": ordinal, "role": "full_title"})
        for word in re.findall(r"[^\W\d_]+(?:[-'][^\W\d_]+)*", title):
            bases.setdefault(word, []).append({"ordinal": ordinal, "role": "title_word"})
            word_occurrences += 1
    strings = {}
    events = 0
    for base, provenance in bases.items():
        for case, variant in (("original", base), ("lower", base.lower()),
                              ("upper", base.upper()), ("title", base.title())):
            variant = unicodedata.normalize("NFC", variant)
            payload = variant.encode("utf-8")
            strings.setdefault(payload, {"string": variant, "provenance": []})["provenance"].append(
                {"case": case, "base": base, "source_entries": provenance})
            events += 1
    hashes = {}
    for payload, row in strings.items():
        raw = bzip2_crc(payload, table)
        stored = swap(raw)
        hashes.setdefault(stored, []).append({"raw_crc_hex": f"{raw:08x}", "stored_hex": f"{stored:08x}",
            "input_bytes_hex": payload.hex(), **row})
    return hashes, {"titles_retained": len(titles), "title_word_occurrences": word_occurrences,
                    "distinct_base_strings": len(bases), "case_events_after_base_dedup": events,
                    "distinct_UTF8_inputs": len(strings), "distinct_stored_hashes": len(hashes),
                    "CRC_input_collisions": len(strings) - len(hashes)}


def target_sets(groups: list) -> tuple[set, set]:
    return ({v for group in groups for pair in group for v in pair},
            {v for group in groups for v in group[0]})


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fetch", action="store_true", help="Download only the exact inert primary text and parse the entireTOC; no hashchecking")
    parser.add_argument("--root-inputs", type=Path, default=DEFAULT_ROOT)
    args = parser.parse_args()
    out, generated = OUT.resolve(), (OUT / "generated").resolve()
    assert out == (ROOT / "results/tier1_fairy_titles_20261010").resolve()
    if args.fetch:
        fetch_source(generated)
        return
    started = time.monotonic()
    paths = {"raw_php": ROOT / "data/raw/xkeeper_noita_eyes.php", "messages": ROOT / "data/derived/messages.json",
             "idea_ledger": args.root_inputs / "notes/IDEAS.md", "research_map": args.root_inputs / "data/research-map.json",
             "S01_helper_definitions_only": args.root_inputs / "scripts/tier1_hash_dictionary.py",
             "S01_RESULT_duplicate_hit_list": args.root_inputs / "results/tier1_hash_dictionary_20261010/RESULT.json",
             "A40_RESULT_selection_context_only": args.root_inputs / "results/tier1_crc_headers_20261010/RESULT.json",
             "primary_source": generated / "pg45046.txt", "source_preflight": generated / "FETCH.json"}
    input_receipts = {n: receipt(p) for n, p in paths.items()}
    fetch = json.loads(paths["source_preflight"].read_text(encoding="utf-8"))
    assert SOURCE_SHA256 and input_receipts["primary_source"]["sha256"] == SOURCE_SHA256
    assert fetch["source_file"]["sha256"] == SOURCE_SHA256 and fetch["source_file"]["bytes"] == input_receipts["primary_source"]["bytes"]
    assert fetch["source_fixed_rule"] == RULE
    titles = parse_titles(paths["primary_source"].read_text(encoding="utf-8-sig"))
    assert titles == fetch["titles"] and len(titles) == 50
    pattern = re.compile(r"A14|Grimm|fairy|Snow.?White|Lumikki", re.I)
    duplicate_check = {name: [line.strip() for line in paths[name].read_text(encoding="utf-8").splitlines()
                              if pattern.search(line)] for name in ("idea_ledger", "research_map")}
    prior = json.loads(paths["S01_RESULT_duplicate_hit_list"].read_text(encoding="utf-8"))
    prior_targets = {int(row["target_hex"], 16) for row in prior["hits"]}
    assert prior_targets == {int(v, 16) for v in prior["new_target_hex"]} | {0xACF68674}
    excluded = prior_targets | KNOWN | {0}
    # Read A40 receipt only to record disclosure context; do not rerun/tune it.
    a40 = json.loads(paths["A40_RESULT_selection_context_only"].read_text(encoding="utf-8"))
    table = bzip2_table()
    assert bzip2_crc(b"123456789", table) == 0xFC891918
    assert bzip2_crc(b"lumikki", table) == 0x7486F6AC
    assert swap(bzip2_crc(b"lumikki", table)) == 0xACF68674
    hashes, coverage = source_candidates(titles, table)
    eligible_hashes = set(hashes) - excluded
    groups = constants(paths["raw_php"].read_text(encoding="utf-8"))
    messages = json.loads(paths["messages"].read_text(encoding="utf-8"))["messages"]
    identity = list(range(83))
    names = list(messages)
    assert [pack(relabel(m, identity)) for m in messages.values()] == groups
    all_targets, headers = target_sets(groups)
    occurrences = Counter(v for group in groups for pair in group for v in pair)
    all_hits, header_hits = all_targets & eligible_hashes, headers & eligible_hashes
    eligible_targets, eligible_headers = all_targets - excluded, headers - excluded
    positions = {}
    for name, group in zip(names, groups):
        for i, pair in enumerate(group):
            for half, value in zip(("low", "high"), pair):
                positions.setdefault(value, []).append({"message": name, "chunk": i, "half": half})
    matched_rows = [{"target_hex": f"{v:08x}", "positions": positions[v],
                     "already_S01_or_known": v in excluded, "new_eligible_hit": v in eligible_hashes,
                     "candidates": hashes[v]} for v in sorted(all_targets & set(hashes))]
    rng = random.Random(SEED)
    null = []
    for _ in range(TRIALS):
        permutation = identity.copy()
        rng.shuffle(permutation)
        null_groups = [pack(relabel(m, permutation)) for m in messages.values()]
        null_all, null_headers = target_sets(null_groups)
        null.append({"new_all_unique_hits": len(null_all & eligible_hashes),
                     "new_header_unique_hits": len(null_headers & eligible_hashes),
                     "all_unique_eligible_targets": len(null_all - excluded),
                     "header_unique_eligible_targets": len(null_headers - excluded),
                     "halfword_occurrences": 2 * sum(map(len, null_groups))})
    all_exceed = sum(row["new_all_unique_hits"] >= len(all_hits) for row in null)
    header_exceed = sum(row["new_header_unique_hits"] >= len(header_hits) for row in null)
    all_p, header_p = (all_exceed + 1) / (TRIALS + 1), (header_exceed + 1) / (TRIALS + 1)
    all_corrected, header_corrected = min(1.0, 2 * all_p), min(1.0, 2 * header_p)
    qualifying = [n for n, p in (("all_halfwords", all_corrected), ("first_low_high_headers", header_corrected)) if p <= .01]
    status = "SIGNAL" if qualifying else "NOTHING"
    M = len(eligible_hashes)
    expectation_all = len(eligible_targets) * M / 2 ** 32
    expectation_header = len(eligible_headers) * M / 2 ** 32
    numerical_line = (f"A14 {status}:50 titles, {coverage['distinct_UTF8_inputs']} UTF8 case inputs, "
                     f"{M} eligible hashes; new hits all/header={len(all_hits)}/{len(header_hits)}; "
                     f"uniform expected={expectation_all:.8f}/{expectation_header:.8f}; "
                     f"null exceed={all_exceed}/999,{header_exceed}/999; corrected p={all_corrected:.3f}/{header_corrected:.3f}.")
    dump(generated / "NULL.json", {"seed": SEED, "trials": null})
    dump(generated / "candidate_hashes.json", {"coverage": coverage, "source_fixed_rule": RULE,
         "hashes": {f"{v:08x}": rows for v, rows in sorted(hashes.items())}})
    result = {
        "idea": "A14", "tier": 1, "date": "2026-10-10", "status": status,
        "hypothesis": "The historical lumikki convention also fingerprints other source-fixed Finnish fairy-tale titles/whole title words.",
        "selection_limit_prominent": "The theme/source cue is historical lumikki and this screen follows S01/A40 disclosure. A40's Coan was already known inS01 before header/case selection. The source choice and known convention are exploratory; this is not independent validation, a positional prediction or a corrected A40 selection claim.",
        "source_preflight": {"status": "PASS", "primary_source": SOURCE, "source_sha256": SOURCE_SHA256,
                             "titles_inspected_before_hashchecking": 50, "complete_title_list": titles,
                             "naming_rule": RULE, "scope_limit": "One old-spelling Finnish collection, not all Grimm tales, modern Finnish titles, Disney dwarf names or a nine-message ordered naming assignment."},
        "duplicate_check": duplicate_check,
        "prior_hits_excluded_globally": {"S01_distinct_hit_targets": sorted(f"{v:08x}" for v in prior_targets),
                                         "historical_lumikki_orbit": sorted(f"{v:08x}" for v in KNOWN),
                                         "zero_padding_excluded": True,
                                         "A40_receipt_status_read_only": a40.get("status"),
                                         "no_novelty_for_COAN": "3f7f2d6f was annotated in S01 and is excluded even if a new source spelling re-matches it."},
        "coverage": {**coverage, "eligible_distinct_hashes": M,
                     "excluded_candidate_hashes": sorted(f"{v:08x}" for v in set(hashes) & excluded),
                     "uniform32bit_expectation_all": expectation_all, "uniform32bit_expectation_headers": expectation_header,
                     "expectation_scope": "Diagnostic M*U/2^32 over distinct eligible hash events and target values; repacking null, rather than uniform model, is the significance control."},
        "target_accounting": {"pairs": sum(map(len, groups)), "halfword_occurrences": sum(occurrences.values()),
                              "unique_values": len(all_targets), "unique_nonzero": len(all_targets - {0}),
                              "zero_occurrences": occurrences[0], "duplicate_value_occurrences": {f"{v:08x}": n for v, n in occurrences.items() if n > 1},
                              "eligible_unique_all": len(eligible_targets), "header_occurrences": 18,
                              "unique_header_values": len(headers), "eligible_unique_headers": len(eligible_headers),
                              "header_rule": "Both low/high halves of the first packed word of each of nine messages, fixed before title hashchecking; no alternative body offsets/header lengths.",
                              "header16_trim": "Not applied: this explicitly searches raw stored halfwords and their fixed first-word headers.",
                              "identity_repacking_all_nine_equals_raw_PHP": True},
        "observed": {"new_distinct_all_hits": len(all_hits), "new_distinct_header_hits": len(header_hits),
                     "new_all_target_hex": sorted(f"{v:08x}" for v in all_hits),
                     "new_header_target_hex": sorted(f"{v:08x}" for v in header_hits),
                     "all_matches_including_excluded_historical": matched_rows},
        "null": {"type": "999 common random83-label bijections, each applied to all nine full glyph packets; physical rows/delimiters reconstructed and base7 packed using exact S01 helper definitions.",
                 "preserves": "Label equality, adjacent inequality, original83-label domain, body/glyph geometry and row delimiters. Both metric counts are optimized over the complete fixed source/case union.",
                 "same_global_exclusions": True, "seed": SEED, "trials": TRIALS,
                 "all_exceedances": all_exceed, "header_exceedances": header_exceed,
                 "all_menu_add_one_p": all_p, "header_menu_add_one_p": header_p,
                 "two_metric_corrected_all_p": all_corrected, "two_metric_corrected_header_p": header_corrected,
                 "new_all_hit_histogram": dict(sorted(Counter(r["new_all_unique_hits"] for r in null).items())),
                 "new_header_hit_histogram": dict(sorted(Counter(r["new_header_unique_hits"] for r in null).items())),
                 "all_eligible_target_range": [min(r["all_unique_eligible_targets"] for r in null), max(r["all_unique_eligible_targets"] for r in null)],
                 "header_eligible_target_range": [min(r["header_unique_eligible_targets"] for r in null), max(r["header_unique_eligible_targets"] for r in null)],
                 "halfword_occurrence_range": [min(r["halfword_occurrences"] for r in null), max(r["halfword_occurrences"] for r in null)],
                 "success_rule": "SIGNAL only if either complete fixed-menu add-one tail, Bonferroni x2 over all-body/header metrics, is<=.01; no source/group/case chosen by smaller p."},
        "qualifying_metrics": qualifying, "numerical_line": numerical_line,
        "implementation_checks": {"BZIP2_123456789": "fc891918", "lumikki_numeric": "7486f6ac", "lumikki_stored_swap": "acf68674",
                                  "complete_TOC_ordinals": "1..50 contiguous", "source_pin_and_preflight": True,
                                  "raw_identity_repack": "All150 low/high pairs match exact rawPHP", "S01_duplicate_hit_list": "13 observed target values excluded, plus byte-swap orbit and zero",
                                  "scope": "Local implementation checks only; no nested reviewer or Tier2 validation."},
        "limitations": ["Historical lumikki motivates the source set; all nine messages were already used. No independent validation or fairy-tale/author-intent inference follows from known lumikki recovery.",
                        "PG45046 was used in earlier source-text research. Full title strings are a different bounded fingerprint set; individual words may overlap S01 public dictionaries. Only distinct new target values count, and every S01 target hit is excluded.",
                        "One50-tale translation with old spellings is incomplete coverage of Grimm/Finnish naming. No translated equivalents, reversed spellings, partial names, alternate CRCs/encodings or fitted title assignment were tested.",
                        "Uniform coverage expectations ignore packed-word bias and are diagnostic; the common-label/repacking null handles the tested representation.",
                        "Two local metrics are corrected. Historical discovery, source selection and the overall research program are not fully corrected by these p-values.",
                        "Bulk book/candidate/null data are ignored generated files with receipts and exact regeneration; only this script and compact RESULT/INPUTS are intended for integration."],
        "elapsed_seconds": time.monotonic() - started,
    }
    dump(out / "RESULT.json", result)
    dump(out / "INPUTS.json", {"idea": "A14", "inputs": input_receipts,
        "owned_paths": [str(Path(__file__).resolve()), str(out)], "script": receipt(Path(__file__).resolve()),
        "generated": {p.name: receipt(p) for p in (generated / "pg45046.txt", generated / "FETCH.json", generated / "NULL.json", generated / "candidate_hashes.json")},
        "dependencies": "Python3 standard library only; public primary Gutenberg text fetched inertly with HTTPS; exact source snapshot SHA required.",
        "source": SOURCE, "seed": SEED,
        "regeneration_commands_powershell": [f"python '{Path(__file__).resolve()}' --fetch", f"python '{Path(__file__).resolve()}' --root-inputs '{args.root_inputs.resolve()}'"]})
    print(numerical_line)
    print(f"elapsed_seconds={result['elapsed_seconds']:.3f}")


if __name__ == "__main__":
    main()
