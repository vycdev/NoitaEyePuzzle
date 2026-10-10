"""A40: exploratory lumikki-fingerprint/header follow-up to S01.

The COAN/East3-low match was already seen in S01. This is not held-out evidence.
One combined menu only: CRC32/BZIP2, UTF8, byte-swapped, four case forms;
first packed low/high pair of allnine messages; historical orbit excluded.
No new data sources, all-body position search or alternate CRC/encoding scan.
"""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import hashlib
import importlib.util
import json
from pathlib import Path
import random
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
MAIN_ROOT = Path(r"C:\Users\Vycto\Documents\GitHub\NoitaEyePuzzle")
DEFAULT_WAK = MAIN_ROOT / "results/historical_first_release_v1/generated/payload-2326595580679356504/data/data.wak"
DEFAULT_TRANSLATIONS = Path(r"C:\Program Files (x86)\Steam\steamapps\common\Noita\data\translations\common.csv")


def write(path: Path, value: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")


def receipt(path: Path) -> dict:
    data = path.read_bytes()
    return {"path": str(path), "size_bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--helper", type=Path, default=MAIN_ROOT / "scripts/tier1_hash_dictionary.py")
    parser.add_argument("--prior-inputs", type=Path, default=MAIN_ROOT / "results/tier1_hash_dictionary_20261010/INPUTS.json")
    parser.add_argument("--prior-result", type=Path, default=MAIN_ROOT / "results/tier1_hash_dictionary_20261010/RESULT.json")
    parser.add_argument("--cache", type=Path, default=ROOT / "results/tier1_hash_dictionary_20261010/generated")
    parser.add_argument("--wak", type=Path, default=DEFAULT_WAK)
    parser.add_argument("--translations", type=Path, default=DEFAULT_TRANSLATIONS)
    parser.add_argument("--trials", type=int, default=999)
    parser.add_argument("--seed", type=int, default=202610100040)
    parser.add_argument("--output", type=Path, default=ROOT / "results/tier1_crc_headers_20261010")
    args = parser.parse_args()
    start = time.monotonic()
    args.output.mkdir(parents=True, exist_ok=True)
    gen = args.output / "generated"
    gen.mkdir(exist_ok=True)
    prior_inputs = json.loads(args.prior_inputs.read_text("utf-8"))
    prior = json.loads(args.prior_result.read_text("utf-8"))
    helper_sha = receipt(args.helper)
    assert helper_sha["sha256"] == prior_inputs["script"]["sha256"]
    # Project-owned helper definitions only; don't write bytecode or call main.
    sys.dont_write_bytecode = True
    spec = importlib.util.spec_from_file_location("s01_definitions", args.helper)
    helper = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(helper)
    helper.ROOT = ROOT
    # build_strings normally writes one member manifest. Redirect that write
    # into this task's owned output, leaving all S01 cached artifacts untouched.
    def owned_dump(path: Path, value: dict) -> None:
        assert path.name == "wak_text_members.json"
        write(gen / path.name, value)
    helper.dump = owned_dump
    static_paths = [ROOT / "data/raw/xkeeper_noita_eyes.php", ROOT / "data/derived/messages.json",
                    ROOT / "data/reference_texts/kalevala_finnish_pg7000.txt", ROOT / "data/reference_texts/kalevala_english_pg5186.txt",
                    args.wak, args.translations, args.cache / "fetch_manifest.json"]
    fetch = json.loads((args.cache / "fetch_manifest.json").read_text("utf-8"))
    static_paths.extend(args.cache / row["file"] for row in fetch["sources"])
    expected = {Path(row["path"]).name: row for row in prior_inputs["exact_input_files"]}
    static_inputs = []
    for path in static_paths:
        row = receipt(path)
        assert row["sha256"] == expected[path.name]["sha256"] and row["size_bytes"] == expected[path.name]["size_bytes"]
        static_inputs.append(row)
    ledger_path = MAIN_ROOT / "notes/IDEAS.md"
    ledger = ledger_path.read_text("utf-8")
    assert "A15" in ledger and "A16" in ledger
    map_path = ROOT / "data/research-map.json"
    json.loads(map_path.read_text("utf-8"))
    strings, coverage = helper.build_strings(args.cache, args.wak, args.translations)
    assert len(strings) == 739799
    assert json.loads(json.dumps(coverage)) == prior["source_coverage"]
    bzip = next(p for p in helper.PARAMS if p[0] == "BZIP2")
    assert helper.crc(b"123456789", bzip) == 0xFC891918
    assert helper.crc(b"lumikki", bzip) == 0x7486F6AC
    assert helper.swap(helper.crc(b"lumikki", bzip)) == 0xACF68674
    assert helper.swap(helper.crc(b"COAN", bzip)) == 0x3F7F2D6F
    messages = json.loads((ROOT / "data/derived/messages.json").read_text("utf-8"))["messages"]
    groups = helper.constants((ROOT / "data/raw/xkeeper_noita_eyes.php").read_text("utf-8"))
    targets = defaultdict(list)
    for name, m in messages.items():
        stream = helper.relabel(m, list(range(83)))
        assert stream == m["rendered_stream"] and helper.pack(stream) == groups[m["engine_id"]]
        for half, value in zip(("low", "high"), groups[m["engine_id"]][0]):
            targets[value].append({"message": name, "chunk": 0, "half": half})
    bitmap = bytearray(1 << 29)
    event_count = distinct_outputs = 0
    hits = []
    strings_hash = hashlib.sha256()
    for index, (text, source_flags) in enumerate(strings.items()):
        strings_hash.update(json.dumps([text, source_flags], ensure_ascii=False).encode() + b"\n")
        forms = {"original": text, "lower": text.lower(), "upper": text.upper(), "title": text.title()}
        seen = set()
        for case, form in forms.items():
            data = form.encode("utf-8")
            if data in seen:
                continue
            seen.add(data)
            event_count += 1
            raw = helper.crc(data, bzip)
            value = helper.swap(raw)
            ix, bit = value >> 3, 1 << (value & 7)
            if not bitmap[ix] & bit:
                bitmap[ix] |= bit
                distinct_outputs += 1
            if value in targets:
                hits.append({"string": text, "case": case, "input_bytes_hex": data.hex(), "source_flags": source_flags,
                             "raw_crc_hex": f"{raw:08x}", "stored_hex": f"{value:08x}", "positions": targets[value],
                             "historical_lumikki_orbit": value in helper.KNOWN,
                             "already_seen_in_S01": any(h["input_bytes_hex"] == data.hex() and h["variant"] == "CRC-32/BZIP2" and h["order"] == "byte-swapped" for h in prior["hits"])})
        if (index + 1) % 200000 == 0:
            print(f"Focused UTF8/BZIP2 coverage {index + 1}/{len(strings)}", flush=True)
    real_targets = set(targets)
    new_real_hits = sorted(v for v in real_targets if helper.novel(bitmap, v))
    observed = len(new_real_hits)
    rng = random.Random(args.seed)
    null_scores = []
    null_unique_headers = []
    for _ in range(args.trials):
        perm = list(range(83))
        rng.shuffle(perm)
        headers = {v for m in messages.values() for v in helper.pack(helper.relabel(m, perm))[0]}
        null_scores.append(sum(helper.novel(bitmap, v) for v in headers))
        null_unique_headers.append(len(headers - {0} - helper.KNOWN))
    exceedances = sum(v >= observed for v in null_scores)
    p = (1 + exceedances) / (args.trials + 1)
    status = "SIGNAL" if observed > 0 and p <= .01 else "NOTHING"
    novel_candidate_count = distinct_outputs - int(helper.contains(bitmap, 0)) - sum(helper.contains(bitmap, v) for v in helper.KNOWN)
    eligible_targets = real_targets - {0} - helper.KNOWN
    uniform_expectation = len(eligible_targets) * novel_candidate_count / ((1 << 32) - 3)
    write(gen / "NULL.json", {"header_match_counts": null_scores, "unique_eligible_header_targets": null_unique_headers})
    source_hash = strings_hash.hexdigest()
    result = {"idea": "A40", "parent_ideas": ["A15", "A16"], "tier": 1, "status": status,
              "prominent_selection_caveat": "COAN/East3-first-low was already observed in S01's expanded scan. This focused follow-up is exploratory, not held-out replication or a new match discovery. The historical lumikki convention predates S01, but four case forms/header follow-up were examined after seeing COAN.",
              "hypothesis": "Following historical lumikki's UTF8/BZIP2/byte-swapped convention gives additional first-packed-word matches beyond shared-label/repacking controls.",
              "menu": {"CRC": "CRC-32/BZIP2", "check_123456789": "fc891918", "encoding": "UTF-8", "storage_order": "byte-swapped numericCRC",
                       "case_forms": ["original", "lower", "upper", "title"], "position_scope": "Only first packed low/high pair in each of nine messages",
                       "excluded_historical_orbit": [f"{v:08x}" for v in sorted(helper.KNOWN)], "case_forms_combined_in_one_candidate_union": True,
                       "all_body_or_alternate_fingerprint_tests": False},
              "source_coverage": coverage | {"reconstructed_S01_string_order_sha256": source_hash, "distinct_case_form_events_within_strings": event_count,
                                            "globally_distinct_fingerprint_outputs": distinct_outputs, "novel_nonzero_candidate_outputs": novel_candidate_count},
              "targets": {"header_occurrences": sum(map(len, targets.values())), "distinct_header_values": len(targets),
                          "eligible_distinct_header_values": len(eligible_targets), "new_distinct_header_hits": observed,
                          "new_header_hit_hex": [f"{v:08x}" for v in new_real_hits], "annotated_hits": hits,
                          "identity_repacking_all_nine_matches_PHP": True},
              "null": {"trials": args.trials, "seed": args.seed, "rule": "One common uniform permutation of labels0..82 across all nine messages; reconstruct exact glyph coordinates/rows/delimiters and greedy base7 packing; score only unique first-low/high values.",
                       "exceedances": exceedances, "add_one_tail": p, "histogram": dict(sorted(Counter(null_scores).items())),
                       "mean": sum(null_scores) / args.trials, "max": max(null_scores),
                       "unique_eligible_header_count_histogram": dict(sorted(Counter(null_unique_headers).items())),
                       "uniform_target_expected_hits_diagnostic_only": uniform_expectation,
                       "promotion_rule": "At least1new distinct header hit and shared-label/repacking add-one tail<=.01, as exploratory lead only."},
              "numerical_line": f"A40 {status}: {observed}new header target; {distinct_outputs}distinct fingerprint outputs; nullmean={sum(null_scores)/args.trials:.6f}, {exceedances}/{args.trials}exceedances, p={p:.3f}; COAN already seen inS01.",
              "limitations": ["Selection after S01's COAN annotation means this is not fresh validation and does not correct the entire historical idea-search process.",
                              "A lead under this focused null would require Tier2 protocol/prediction work before any decoder or author-intent claim.",
                              "Known lumikki orbit excluded by value everywhere. The real corpus has17eligible header targets after exclusion; controls usually have18. The known position itself is not deleted from controls.",
                              "Only fourcase UTF8 BZIP2 byte-swapped headers; no alternate variants, encodings, body positions or fairy-tale/language inference.",
                              "All nine Eye messages already exposed; no reserved raw-input access or blinded holdout.",
                              "S01 source chronology/license/coverage gaps remain; no new sources or downloads."],
              "elapsed_seconds": time.monotonic() - start}
    write(args.output / "RESULT.json", result)
    prior_paths = [args.helper, args.prior_inputs, args.prior_result, ledger_path, map_path]
    write(args.output / "INPUTS.json", {"owned_paths": ["scripts/tier1_crc_headers.py", "results/tier1_crc_headers_20261010/**"],
                                       "exact_input_allowlist": static_inputs + [receipt(path) for path in prior_paths],
                                       "script": receipt(Path(__file__).resolve()), "generated": [receipt(gen / "NULL.json"), receipt(gen / "wak_text_members.json")],
                                       "regeneration": f'python scripts/tier1_crc_headers.py --helper "{args.helper}" --prior-inputs "{args.prior_inputs}" --prior-result "{args.prior_result}" --cache "{args.cache}" --wak "{args.wak}" --translations "{args.translations}" --trials {args.trials} --seed {args.seed}',
                                       "dependencies": "Python3.12 stdlib; exact S01 helper/cache and separately entitled local WAK/current translationCSV. No data fetch.",
                                       "prior_cached_inputs_verified": True, "S01_artifacts_written": False,
                                       "implementation_checks": "BZIP2 standardcheck, lumikki/COAN byte convention, allnine identity packing, exact S01 input hashes and739799-string coverage.",
                                       "third_party_or_game_code_executed": False, "private_or_reserved_inputs_accessed": False,
                                       "freeze_review_or_research_map_edits": False})
    print(result["numerical_line"], flush=True)


if __name__ == "__main__":
    main()
