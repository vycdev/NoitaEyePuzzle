"""Bounded literal keyword Chaocipher-83 trials. Python stdlib only.

Original 26-letter convention: Moshe Rubin, Chaocipher Revealed: The Algorithm,
2 July 2010, updated 30 July 2010, printed pp. 3--6, official disclosure:
https://www.chaocipher.com/ActualChaocipher/Chaocipher-Revealed-Algorithm.pdf
No downloaded source is executed. The 83-symbol extension and keyword orders
are experimental choices, not a Noita-authored convention or a family proof.
"""
from __future__ import annotations

import argparse
import base64
from collections import Counter
import gzip
import hashlib
import itertools
import json
from pathlib import Path
import time
import unicodedata


ROOT = Path(r"C:\Users\Vycto\Documents\GitHub\NoitaEyePuzzle")
WORKTREE = Path(__file__).resolve().parents[1]
DEST = WORKTREE / "results/tier1_keyword_chaocipher_20261010"
PACKET = ROOT / "results/tier1_keyword_autokey_20261010/generated/KEYS.json"
CROSS_PACKET = Path(r"C:\Users\Vycto\.codex\worktrees\tier1-codebooks-oct10\NoitaEyePuzzle\results\tier1_keyword_autokey_20261010\generated\KEYS.json")
PACKET_SHA = "40e8bdd6b3aa404a1572742406e338d33f36b93cee3d68448582afd95568b835"
PACKET_SIZE = 765762
SOURCE_URL = "https://www.chaocipher.com/ActualChaocipher/Chaocipher-Revealed-Algorithm.pdf"
PLAINTEXT_ALPHABET = "ABCDEFGHIJKLMNOPQRSTUVWXYZ ÅÄÖ"
ANCHORS = ("lumikki", "Kolmisilmä")
METHODS = ("numericmix", "stablecolumnar")
MENU = tuple(itertools.product(METHODS, METHODS, (41, 42), ("full", "body16")))
READ_ALLOWLIST = (
    "AGENTS.md", "notes/SOLVE_GOAL.md", "notes/IDEAS.md", "notes/SOURCES.md",
    "data/research-map.json", "data/derived/messages.json",
    "results/tier1_keyword_autokey_20261010/generated/KEYS.json",
)
REGENERATE = f'python scripts/tier1_keyword_chaocipher.py --run --keys "{PACKET}"'


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def file_receipt(path: Path) -> dict:
    data = path.read_bytes()
    return {"path": str(path), "bytes": len(data), "sha256": digest(data)}


def norm_key(text: str) -> str:
    return unicodedata.normalize("NFC", " ".join(unicodedata.normalize("NFC", text).upper().split()))


def keyword_disc(normalized: str, method: str) -> tuple[int, ...]:
    """Literal source-key orders; no fitted alphabet or character selection."""
    if not normalized:
        raise ValueError("Empty keyword has no declared ordering")
    if method == "numericmix":
        front = list(dict.fromkeys(ord(ch) % 83 for ch in normalized))
        present = set(front)
        disc = front + [i for i in range(83) if i not in present]
    elif method == "stablecolumnar":
        disc = sorted(range(83), key=lambda i: (normalized[i % len(normalized)], i))
    else:
        raise ValueError(method)
    assert len(disc) == 83 and set(disc) == set(range(83))
    return tuple(disc)


def update_discs(left: list, right: list, index: int, nadir: int) -> tuple[list, list]:
    """Shared pre-update CT/PT index; stationary zero-based zenith.

    Bring CT to left zenith, move index 1 to nadir. Bring PT to right zenith,
    rotate one additional place left, move index 2 to nadir. The insertion
    indices are the final positions after extraction, as in the disclosure.
    """
    n = len(left)
    if len(right) != n or not 2 < nadir < n:
        raise ValueError("Invalid disc geometry")
    left = left[index:] + left[:index]
    left.insert(nadir, left.pop(1))
    k = (index + 1) % n
    right = right[k:] + right[:k]
    right.insert(nadir, right.pop(2))
    return left, right


def encipher(plaintext, left_start, right_start, nadir: int):
    left, right = list(left_start), list(right_start)
    output = []
    for p in plaintext:
        index = right.index(p)
        output.append(left[index])
        left, right = update_discs(left, right, index, nadir)
    return output


def decipher(ciphertext, left_start, right_start, nadir: int):
    left, right = list(left_start), list(right_start)
    output = []
    for c in ciphertext:
        index = left.index(c)
        output.append(right[index])
        # Even an unprintable/reserved plaintext ID participates normally.
        left, right = update_discs(left, right, index, nadir)
    return output


def direct_update_oracle(left, right, index, nadir):
    """Independent literal extraction/shift oracle for boundary fixtures."""
    n = len(left)
    l = [left[(i + index) % n] for i in range(n)]
    removed = l[1]
    for i in range(1, nadir):
        l[i] = l[i + 1]
    l[nadir] = removed
    r = [right[(i + index + 1) % n] for i in range(n)]
    removed = r[2]
    for i in range(2, nadir):
        r[i] = r[i + 1]
    r[nadir] = removed
    return l, r


def display_ids(plaintext: list[int]) -> tuple[str, dict]:
    shown = []
    invalid = letters = run = longest = 0
    for p in plaintext:
        if 1 <= p <= 30:
            ch = PLAINTEXT_ALPHABET[p - 1]
            shown.append(ch)
            letters += ch != " "
            run += 1
            longest = max(longest, run)
        else:
            shown.append("\uFFFD")
            invalid += 1
            run = 0
    return "".join(shown), {
        "slots": len(plaintext), "invalid_reserved_ids": invalid,
        "valid_letters": letters, "longest_valid_run_including_spaces": longest,
        "all_valid": invalid == 0,
    }


def fixtures() -> dict:
    # These initial alphabets, plaintext/ciphertext, and first updated state
    # were verified from the official disclosure, printed pp. 5--6.
    left = list("HXUCZVAMDSLKPEFJRIGTWOBNYQ")
    right = list("PTLNBQDEOYSFAVZKGJRIHWXUMC")
    plain = "WELLDONEISBETTERTHANWELLSAID"
    cipher = "OAHQHCNYNXTSZJRRHJBYHQKSOUJY"
    assert "".join(encipher(plain, left, right, 13)) == cipher
    assert "".join(decipher(cipher, left, right, 13)) == plain
    first = update_discs(left, right, left.index("O"), 13)
    assert "".join(first[0]) == "ONYQHXUCZVAMDBSLKPEFJRIGTW"
    assert "".join(first[1]) == "XUCPTLNBQDEOYMSFAVZKGJRIHW"
    oracle_checks = roundtrips = reset_checks = planted_keyword_text_checks = 0
    synthetic = [1, 27, 28, 29, 30, 26, 0, 31, 41, 42, 82] + list(range(83)) + [1, 1, 30, 27]
    for lm, rm, nadir in itertools.product(METHODS, METHODS, (41, 42)):
        l = keyword_disc(norm_key("Kolmisilmä"), lm)
        r = keyword_disc(norm_key("SYNTHETIC TEST ÅÄÖ"), rm)
        for index in range(83):
            a, b = update_discs(list(l), list(r), index, nadir)
            assert (a, b) == direct_update_oracle(l, r, index, nadir)
            assert set(a) == set(b) == set(range(83))
            oracle_checks += 1
        encrypted = encipher(synthetic, l, r, nadir)
        assert decipher(encrypted, l, r, nadir) == synthetic
        assert encipher(decipher(list(range(83)), l, r, nadir), l, r, nadir) == list(range(83))
        roundtrips += 2
        # Same fixed discs reset for each frame; empty frames do not advance.
        assert decipher([], l, r, nadir) == []
        assert encipher(synthetic, l, r, nadir) == encrypted
        assert decipher(encrypted, l, r, nadir) == decipher(encrypted, l, r, nadir)
        assert len(decipher(encrypted[16:], l, r, nadir)) == len(encrypted) - 16
        reset_checks += 1
    planted_text = "WELLDONE IS BETTER THAN WELL SAID ÅÄÖ"
    planted_ids = [PLAINTEXT_ALPHABET.index(ch) + 1 for ch in planted_text]
    for anchor, lm, rm, nadir in itertools.product(ANCHORS, METHODS, METHODS, (41, 42)):
        l = keyword_disc(norm_key(anchor), lm)
        r = keyword_disc(norm_key("SYNTHETIC TEST ÅÄÖ"), rm)
        encrypted = encipher(planted_ids, l, r, nadir)
        recovered = decipher(encrypted, l, r, nadir)
        assert recovered == planted_ids and display_ids(recovered)[0] == planted_text
        # Two equal frames are separately reset, never concatenated context.
        assert [decipher(encrypted, l, r, nadir) for _ in range(2)] == [planted_ids, planted_ids]
        planted_keyword_text_checks += 1
    shown, stats = display_ids([0, 1, 27, 28, 29, 30, 31, 82])
    assert shown == "\uFFFDA ÅÄÖ\uFFFD\uFFFD"
    assert stats == {"slots": 8, "invalid_reserved_ids": 3, "valid_letters": 4,
                     "longest_valid_run_including_spaces": 5, "all_valid": False}
    assert norm_key("  kolmisilma\u0308  ") == "KOLMISILMÄ"
    return {"passed_before_Eye_read": True, "official_26_vector_encipher_and_decipher": True,
            "official_first_updated_discs": True, "83_extraction_shift_oracle_checks": oracle_checks,
            "83_complete_inverse_roundtrips": roundtrips, "reset_empty_body_boundary_checks": reset_checks,
            "83_planted_keyword_text_reset_checks": planted_keyword_text_checks,
            "reserved_0_31_82_and_finnish_28_29_30_preserved": True,
            "fixture_is_implementation_check_not_unknown_key_recovery_or_fresh_validation": True}


def preflight(packet_path: Path = PACKET) -> tuple[dict, bytes, dict]:
    allowed_packets = (PACKET, CROSS_PACKET, DEST / "generated/KEYS.json")
    if str(packet_path.resolve()).casefold() not in {str(p.resolve()).casefold() for p in allowed_packets}:
        raise ValueError("Keyword packet must be an exact authorized root, original source, or owned cached path")
    packet_bytes = packet_path.read_bytes()
    assert len(packet_bytes) == PACKET_SIZE and digest(packet_bytes) == PACKET_SHA
    packet = json.loads(packet_bytes)
    assert packet["unique_normalized_keys"] == 1176 and len(packet["keys"]) == 1176
    for key in packet["keys"]:
        assert key["normalized"] == norm_key(key["literal"])
        assert key["ordinal_mod83"] == [ord(c) % 83 for c in key["normalized"]]
        assert key["normalization_sha256"] == digest(key["normalized"].encode("utf-8"))
    assert [packet["keys"][i]["literal"] for i in (0, 1)] == list(ANCHORS)
    duplicate_hits = {}
    for rel in ("notes/IDEAS.md", "notes/SOURCES.md", "data/research-map.json"):
        # Exact named files only; current running row is the sole Chaocipher hit.
        text = (ROOT / rel).read_text(encoding="utf-8")
        duplicate_hits[rel] = [
            {"line": i, "text": line[:1600]}
            for i, line in enumerate(text.splitlines(), 1)
            if "chaocipher" in line.lower()
        ]
    return packet, packet_bytes, {
        "named_files_checked_before_Eyes": list(duplicate_hits), "matches": duplicate_hits,
        "conclusion": "No previous exact keyword Chaocipher-83 trial identified. Running ledger row and next-task summary are this task.",
        "distinction": "Keyword ciphertext-autokey, list/deck transforms and historical feedback/conjugacy models do not use this two-disc update.",
    }


def json_bytes(value) -> bytes:
    return (json.dumps(value, ensure_ascii=False, indent=2) + "\n").encode("utf-8")


def escaped_literal(value: str) -> str:
    return json.dumps(value, ensure_ascii=False).replace("|", "&#124;").replace("`", "&#96;")


def compressed_jsonl(path: Path):
    # Fixed gzip metadata makes payload regeneration deterministic.
    return gzip.GzipFile(filename="", mode="wb", fileobj=path.open("wb"), compresslevel=6, mtime=0)


def run(packet_path: Path = PACKET) -> None:
    started = time.perf_counter()
    packet, packet_bytes, duplicate_check = preflight(packet_path)
    checks = fixtures()   # Deliberately before reading data/derived/messages.json.
    DEST.mkdir(parents=True, exist_ok=True)
    generated = DEST / "generated"
    generated.mkdir(exist_ok=True)
    (generated / "KEYS.json").write_bytes(packet_bytes)
    inputs = {
        "schema": "Eye_keyword_chaocipher_inputs_v1", "date": "2026-10-10",
        "owned_paths": ["scripts/tier1_keyword_chaocipher.py", "results/tier1_keyword_chaocipher_20261010/INPUTS.json",
                        "results/tier1_keyword_chaocipher_20261010/RESULT.json", "results/tier1_keyword_chaocipher_20261010/KEY_TRIAL_ROWS.md",
                        "results/tier1_keyword_chaocipher_20261010/generated/**"],
        "root_read_allowlist": [str(ROOT / rel) for rel in READ_ALLOWLIST],
        "cross_worktree_read_allowlist": [str(CROSS_PACKET)], "keyword_packet": file_receipt(packet_path),
        "keyword_packet_copy": "generated/KEYS.json", "keyword_normalization": packet["normalization"],
        "packet_source_scope": packet["source_scope"], "packet_source_archive_provenance_only_not_read": packet["source_archive"],
        "packet_source_members_provenance_only_not_read": packet["source_members"],
        "primary_source": {"url": SOURCE_URL, "author": "Moshe Rubin", "title": "Chaocipher Revealed: The Algorithm",
                           "date": "2010-07-02", "updated": "2010-07-30", "printed_pages": [3, 4, 5, 6],
                           "access": "Official original disclosure read as public text on 2026-10-10; no source code executed.",
                           "verified": "Left/right permutation, zenith index 0, nadir index 13, worked 26-letter encryption and first updated disc states."},
        "duplicate_check": duplicate_check,
        "declared_method_before_Eyes": {
            "family": "CHAO83", "left_cipher_inventory": "Literal IDs 0..82",
            "right_plaintext_inventory": {"1_to_30_in_order": PLAINTEXT_ALPHABET, "reserved_UNKNOWN": [0, "31..82"]},
            "left_literal_keywords": list(ANCHORS), "right_literal_keywords": "All 1,176 keys in verified source-complete packet; no new sources.",
            "disc_derivations": {"numericmix": "Unique uppercase-NFC Unicode ord(character) modulo83 in first-occurrence order, then missing numeric IDs ascending.",
                                 "stablecolumnar": "Sort IDs0..82 by repeated uppercase-NFC keyword character at index i modulo key length, with original index i as stable tie breaker."},
            "nadir_zero_based": [41, 42], "zenith_zero_based": 0,
            "framing": "Canonical forward labels; full message or remove first16 numerical labels; reset both discs per message.",
            "menu_settings_per_literal_pair": 16, "literal_pairs": 2352, "cases": 37632,
            "all_same_rule_across_nine": True, "invalid_policy": "One ID and output slot retained per label; UNKNOWN U+FFFD only for display. Reserved IDs still update both discs normally.",
            "success": "Substantive readable English/Finnish under one fixed rule across messages, with exact re-encryption. Isolated chance words do not qualify.",
            "no_statistical_screen": True, "no_language_scorer_or_fit": True,
            "diagnostics": "All-valid message/corpus counts, invalid counts and longest contiguous valid run. Longest-run selection is display-only, not a success test.",
        },
        "implementation_checks": checks, "dependencies": "Python3 standard library only", "seeds": [],
        "regenerate": REGENERATE,
        "source_receipts": [file_receipt(ROOT / rel) for rel in READ_ALLOWLIST if rel != "data/derived/messages.json"],
    }
    (DEST / "INPUTS.json").write_bytes(json_bytes(inputs))
    # Actual Eye access starts here, after primary source and synthetic checks.
    eye_path = ROOT / "data/derived/messages.json"
    eye_data = eye_path.read_bytes()
    eye = json.loads(eye_data)
    message_map = eye["messages"]
    assert isinstance(message_map, dict) and len(message_map) == 9
    # Only the derived canonical labels are used, with no raw assets or truth.
    ids = list(message_map)
    assert ids == ["east1", "west1", "east2", "west2", "east3", "west3", "east4", "west4", "east5"]
    full = [msg["values"] for msg in message_map.values()]
    assert all(isinstance(v, int) and 0 <= v <= 82 for seq in full for v in seq)
    frames = {"full": full, "body16": [seq[16:] for seq in full]}
    assert all(len(seq) >= 16 for seq in full)
    key_discs = {key["id"]: {method: keyword_disc(key["normalized"], method) for method in METHODS} for key in packet["keys"]}
    cases = message_cases = all_valid_message_cases = all_valid_nine_cases = 0
    invalid_total = slots_total = roundtrips = 0
    best = []
    invalid_histogram = Counter()
    max_longest = 0
    by_setting = [{"index": i, "left_method": v[0], "right_method": v[1], "nadir": v[2], "frame": v[3],
                   "cases": 0, "all_valid_message_cases": 0, "all_valid_nine_cases": 0,
                   "invalid_ids": 0, "slots": 0, "max_longest_valid_run": 0} for i, v in enumerate(MENU)]
    rows = ["# Literal keyword Chaocipher-83 Tier 1 trials\n\n",
            "Each row is one literal FAMILY/LEFTKEY/RIGHTKEY pair. All 16 fixed settings and nine outputs per setting are retained in ignored [CANDIDATES.jsonl.gz](generated/CANDIDATES.jsonl.gz); key origins/aliases are in [KEYS.json](generated/KEYS.json). Case identifiers are zero-based. Invalid counts are totals across all nine messages per case. The displayed best-run case uses longest valid run only as a diagnostic; it is not scored for language or promoted for short words. Equal normalized left/right words supply one independent word, otherwise two.\n\n",
            "Settings: each case follows the Cartesian order left numericmix/stablecolumnar × right numericmix/stablecolumnar × nadir41/42 × full/body16, in that order. Reset per message, forward only. All invalid positions remain.\n\n",
            "| FAMILY | LEFTKEY literal | RIGHTKEY literal (packet ID) | independent words | case IDs | all-valid message cases /144 | all-valid nine-message cases /16 | invalid IDs per case min–max | diagnostic longest valid run; case | result |\n",
            "|---|---|---|---:|---|---:|---:|---|---|---|\n"]
    payload_path = generated / "CANDIDATES.jsonl.gz"
    with compressed_jsonl(payload_path) as out:
        for anchor_index, anchor in enumerate(ANCHORS):
            left_key = packet["keys"][anchor_index]
            for key in packet["keys"]:
                pair_start = cases
                pair_valid_messages = pair_valid_nine = 0
                pair_invalid = []
                pair_longest = -1
                pair_best_id = None
                for setting_index, (lm, rm, nadir, frame) in enumerate(MENU):
                    left = key_discs[left_key["id"]][lm]
                    right = key_discs[key["id"]][rm]
                    decoded = []
                    case_invalid = case_slots = case_longest = case_valid_messages = 0
                    for name, ciphertext in zip(ids, frames[frame]):
                        plaintext = decipher(ciphertext, left, right, nadir)
                        # Independent restarted encoding of every decoded ID,
                        # including reserved IDs, must reproduce the full frame.
                        assert encipher(plaintext, left, right, nadir) == ciphertext
                        roundtrips += 1
                        display, stats = display_ids(plaintext)
                        decoded.append({"message": name, "plaintext_ids_base64": base64.b64encode(bytes(plaintext)).decode("ascii"),
                                        "display_UNKNOWN_UFFFD": display, **stats, "exact_reencryption": True})
                        case_invalid += stats["invalid_reserved_ids"]
                        case_slots += stats["slots"]
                        case_longest = max(case_longest, stats["longest_valid_run_including_spaces"])
                        case_valid_messages += stats["all_valid"]
                        invalid_histogram[stats["invalid_reserved_ids"]] += 1
                    record = {"case_id": cases, "family": "CHAO83", "left_key_id": left_key["id"], "right_key_id": key["id"],
                              "setting_index": setting_index, "left_method": lm, "right_method": rm, "nadir": nadir, "frame": frame,
                              "messages": decoded, "all_valid_message_count": case_valid_messages,
                              "invalid_ids": case_invalid, "slots": case_slots, "max_longest_valid_run": case_longest}
                    out.write((json.dumps(record, ensure_ascii=False, separators=(",", ":")) + "\n").encode("utf-8"))
                    cases += 1
                    message_cases += 9
                    all_valid_message_cases += case_valid_messages
                    all_valid_nine_cases += case_valid_messages == 9
                    pair_valid_messages += case_valid_messages
                    pair_valid_nine += case_valid_messages == 9
                    invalid_total += case_invalid
                    slots_total += case_slots
                    pair_invalid.append(case_invalid)
                    max_longest = max(max_longest, case_longest)
                    setting = by_setting[setting_index]
                    setting["cases"] += 1
                    setting["all_valid_message_cases"] += case_valid_messages
                    setting["all_valid_nine_cases"] += case_valid_messages == 9
                    setting["invalid_ids"] += case_invalid
                    setting["slots"] += case_slots
                    setting["max_longest_valid_run"] = max(setting["max_longest_valid_run"], case_longest)
                    if case_longest > pair_longest:
                        pair_longest, pair_best_id = case_longest, record["case_id"]
                    # Keep a small, deterministic diagnostic contact set only.
                    best.append((case_longest, -record["case_id"], record))
                    best.sort(key=lambda item: (item[0], item[1]), reverse=True)
                    del best[12:]
                independent = 1 if left_key["normalized"] == key["normalized"] else 2
                status = "CANDIDATE_REQUIRES_READABILITY_CHECK" if pair_valid_nine else "NOTHING (reserved IDs remain)"
                rows.append(f"| CHAO83 | {escaped_literal(anchor)} | {escaped_literal(key['literal'])} ({key['id']}) | {independent} | {pair_start}–{cases-1} | {pair_valid_messages}/144 | {pair_valid_nine}/16 | {min(pair_invalid)}–{max(pair_invalid)} | {pair_longest}; {pair_best_id} | {status} |\n")
            print(json.dumps({"completed_left_anchor": anchor, "cases": cases, "all_valid_message_cases": all_valid_message_cases,
                              "all_valid_nine_cases": all_valid_nine_cases, "elapsed_seconds": round(time.perf_counter() - started, 3)}, ensure_ascii=True), flush=True)
    assert cases == 37632 and message_cases == roundtrips == 338688
    (DEST / "KEY_TRIAL_ROWS.md").write_text("".join(rows), encoding="utf-8", newline="\n")
    diagnostics = [item[2] for item in best]
    for rec in diagnostics:
        rec["left_literal"] = packet["keys"][int(rec["left_key_id"][1:]) - 1]["literal"]
        rec["right_literal"] = packet["keys"][int(rec["right_key_id"][1:]) - 1]["literal"]
    (generated / "DIAGNOSTIC_LONGEST_RUN_CASES.json").write_bytes(json_bytes(diagnostics))
    inputs["Eye_receipt"] = {"path": str(eye_path), "bytes": len(eye_data), "sha256": digest(eye_data),
                             "message_ids": ids, "full_lengths": list(map(len, full)), "body16_lengths": list(map(len, frames["body16"]))}
    (DEST / "INPUTS.json").write_bytes(json_bytes(inputs))
    generated_manifest = [file_receipt(path) for path in (generated / "KEYS.json", payload_path, generated / "DIAGNOSTIC_LONGEST_RUN_CASES.json")]
    result = {
        "schema": "Eye_keyword_chaocipher_result_v1", "date": "2026-10-10",
        "status": "NOTHING" if all_valid_nine_cases == 0 else "UNCLEAR_READABILITY_REVIEW_REQUIRED",
        "numeric_line": f"2352 literal pairs ×16 settings = {cases} cases/{message_cases} message cases; {all_valid_message_cases} all-valid message cases, {all_valid_nine_cases} all-valid nine-message cases; {roundtrips} exact re-encryptions; longest valid run {max_longest}. No null/p-value/scorer.",
        "primary_source_verified": inputs["primary_source"], "implementation_checks": checks,
        "settings": by_setting, "literal_key_pairs": 2352, "independent_word_count": {"one_word_pairs": 2, "two_word_pairs": 2350},
        "cases": cases, "message_cases": message_cases, "all_valid_message_cases": all_valid_message_cases,
        "all_valid_nine_cases": all_valid_nine_cases, "exact_reencryption_message_cases": roundtrips,
        "plaintext_slots_total": slots_total, "invalid_reserved_ids_total": invalid_total,
        "invalid_fraction": invalid_total / slots_total, "max_contiguous_valid_run": max_longest,
        "message_invalid_count_histogram": dict(sorted(invalid_histogram.items())),
        "diagnostic_case_ids": [rec["case_id"] for rec in diagnostics],
        "readability": "No setting maps all nine frames to the declared literal plaintext inventory. Diagnostic longest-run cases retain their entire nine outputs, including UNKNOWN, for human inspection; small chance words are not SIGNAL.",
        "selection": "Diagnostics sorted by longest valid run, then case ID. This is not a language score, success criterion, tuned key or statistic.",
        "limitations": ["This tests only the declared 83-item Chaocipher extension and literal keyed orders, not Chaocipher as a family or unknown alphabets/keys.",
                        "83-item inventory and nadir41/42 are experimental adaptations; neither has a Noita author constraint.",
                        "PlaintextIDs1..30 correspond to uppercase Latin/Finnish letters plus one literal space; punctuation and alternative inventories are untested.",
                        "Two independent keyword inputs except equal normalized word pairs; source-complete packet scope is inherited, not an exhaustive lore/key inventory.",
                        "All nine Eye messages were already public/exposed. Fixtures check implementation, not fresh blinded key recovery.",
                        "Exact re-encryption establishes a reversible implementation, not plaintext correctness or universal no-adjacent-repeat/isomorphism compatibility."],
        "artifacts": {"key_trial_rows": file_receipt(DEST / "KEY_TRIAL_ROWS.md"), "generated": generated_manifest,
                      "script": file_receipt(Path(__file__)), "inputs": file_receipt(DEST / "INPUTS.json")},
        "regenerate": REGENERATE, "dependencies": "Python3 standard library only", "seeds": [],
        "elapsed_seconds": time.perf_counter() - started,
    }
    (DEST / "RESULT.json").write_bytes(json_bytes(result))
    print(json.dumps({"status": result["status"], "numeric_line": result["numeric_line"], "elapsed_seconds": result["elapsed_seconds"],
                      "owned_receipts": [file_receipt(DEST / name) for name in ("INPUTS.json", "RESULT.json", "KEY_TRIAL_ROWS.md")],
                      "script": file_receipt(Path(__file__))}, ensure_ascii=True), flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run", action="store_true", help="Run the fixed complete keyword menu after pre-Eye fixtures")
    parser.add_argument("--fixtures-only", action="store_true", help="Synthetic implementation checks without Eye access")
    parser.add_argument("--keys", type=Path, default=PACKET, help="Pinned keyword packet; default is the root-integrated autokey packet")
    args = parser.parse_args()
    if args.fixtures_only:
        print(json.dumps(fixtures(), ensure_ascii=True))
    elif args.run:
        run(args.keys)
    else:
        parser.error("Choose --fixtures-only or --run")
