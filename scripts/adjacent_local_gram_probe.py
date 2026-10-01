"""Replay a frozen finite local-gram audit; optionally verify its local source.

Default: stdlib-only archived byte/hash/metadata and synthetic-control replay.
--verify-local: read the SAME installed English CSV/WAK, regenerate the two
fixed pools, and compare every saved aggregate/hash/ref. Never writes archives.
Neither mode is a key solver, plaintext claim, or source/policy extension.
"""
from __future__ import annotations

import argparse
import ast
import csv
from itertools import permutations, product
import hashlib
import io
import json
from pathlib import Path
import random
import re

ROOT = Path(__file__).resolve().parents[1]
ARCHIVE = ROOT / "results/adjacent_local_gram_attempt.json"
ARCHIVE_SHA256 = "ab10b81e3da358ec23eb2d90cab82db03810acd3fc55ed838b9afc19c1920407"
ORIGINAL_HASHES = {
    "source": "ca6aeebe01994e19e97e1014795d9a48110ca0621bedbda24e81ab25eb49dadf",
    "recipe": "2d4eeb067e3cc43a00907b9de4f4b68380ed95b477db6967292cd02c874d07d1",
    "assessment": "2e8799c8e11bdbdca10209618b14c75907f8e755fb903269b01e1ecdc2d5f473",
    "independent_audit_result": "66a6749f7624cb271851f783855434f3aa23e33b5c238e160caaef109045a310",
}
POLICIES = ("uppercase_ascii_letters_only", "uppercase_ascii_nonletter_runs_space")
TARGET = [0, 1, 2, 3, 4, 2, 5, 0, 4]


def sha(data):
    return hashlib.sha256(data).hexdigest()


def file_sha(path):
    state = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            state.update(block)
    return state.hexdigest()


def digest(value):
    return sha(json.dumps(value, sort_keys=True, separators=(",", ":")).encode("utf-8"))


def canonical(values):
    names = {}
    return [names.setdefault(c, len(names)) for c in values]


def literal_pattern(tail, size=83):
    deck, output = list(range(size)), []
    for p in [0] + list(tail):
        assert 0 <= p < size
        output.append(deck[p])
        deck = deck[p:] + deck[:p]
        deck[0], deck[1] = deck[1], deck[0]
    return canonical(output)


def absolute_pattern(tail, initial, first_rank):
    slots, pointer, output = list(initial), 0, []
    size = len(slots)
    for p in [first_rank] + list(tail):
        at = (pointer + p) % size
        output.append(slots[at])
        other = (at + 1) % size
        slots[at], slots[other] = slots[other], slots[at]
        pointer = at
    return canonical(output)


def normalize(text, policy):
    assert policy in POLICIES
    upper = text.replace("\\n", "\n").upper()
    if policy == POLICIES[0]:
        return re.sub("[^A-Z]", "", upper)
    return re.sub("[^A-Z]+", " ", upper).strip(" ")


def synthetic_controls():
    rng = random.Random(8306901)
    randomized = 0
    for _ in range(40):
        tail = [ord(rng.choice(" ABCDEFGHIJKLMNOPQRSTUVWXYZ")) - 32 for _ in range(8)]
        expected = literal_pattern(tail)
        for p0 in (0, 1, 33, 58, 82):
            key = list(range(83))
            rng.shuffle(key)
            assert absolute_pattern(tail, key, p0) == expected
            randomized += 1
    tiny = 0
    for size in (3, 4):
        for tail in product([p for p in range(size) if p != 1], repeat=3):
            expected = literal_pattern(tail, size)
            for initial in permutations(range(size)):
                for first_rank in range(size):
                    assert absolute_pattern(tail, initial, first_rank) == expected
                    tiny += 1
    assert randomized == 200 and tiny == 2736
    assert all(normalize("A\\nB--C  D", p) == normalize("A\nB--C  D", p) for p in POLICIES)
    assert normalize("A\\nB--C  D", POLICIES[0]) == "ABCD"
    assert normalize("A\\nB--C  D", POLICIES[1]) == "A B C D"
    return {"random_label_and_arbitrary_first_rank_controls": randomized,
            "exhaustive_tiny_entry_deck_and_first_rank_controls": tiny,
            "normalization_escape_and_nonletter_run_controls": True}


def offline_target(recipe):
    """Read only the repository's public Eye transcription, never game text."""
    target = recipe["target_provenance"]
    raw_path = ROOT / target["raw_numeric_corpus_path"]
    raw = raw_path.read_bytes()
    assert sha(raw) == target["raw_numeric_corpus_sha256"]
    rows = list(csv.reader(io.StringIO(raw.decode("utf-8-sig"), newline="")))[1:]
    row = next(row for row in rows if int(row[0]) == target["raw_engine_id"])
    values = [int(v) for v in row[2:] if v]
    start, stop = target["full_indices_zero_based_half_open"]
    assert (start, stop) == (40, 49)
    assert target["message"] == "east1"
    assert target["body_indices_after_omitting_one_marker"] == [39, 48]
    assert canonical(values[start:stop]) == TARGET
    derived_path = ROOT / "data/derived/messages.json"
    derived = derived_path.read_bytes()
    assert sha(derived) == target["crosschecked_derived_corpus_sha256"]
    assert json.loads(derived)["messages"]["east1"]["values"][start:stop] == values[start:stop]


def replay():
    data = ARCHIVE.read_bytes()
    assert b"\r" not in data and sha(data) == ARCHIVE_SHA256
    archive = json.loads(data)
    assert archive["schema"] == "adjacent_local_gram_optional_archive_v1"
    decoded = {}
    for name, expected_sha in ORIGINAL_HASHES.items():
        artifact = archive["frozen_artifacts"][name]
        raw = artifact["utf8_lf_contents"].encode("utf-8")
        assert b"\r" not in raw and raw.endswith(b"\n")
        assert len(raw) == artifact["byte_length"]
        assert sha(raw) == artifact["sha256"] == expected_sha
        decoded[name] = raw if name == "source" else json.loads(raw)
    ast.parse(decoded["source"].decode("utf-8"))  # Parse only; never execute the archived extractor.
    recipe, result, independent = decoded["recipe"], decoded["assessment"], decoded["independent_audit_result"]
    assert recipe["assessment_source_sha256"] == ORIGINAL_HASHES["source"]
    assert result["frozen_recipe_sha256"] == ORIGINAL_HASHES["recipe"]
    assert result["recipe"] == recipe
    assert recipe["normalizations"] == list(POLICIES)
    assert recipe["rank_map"] == {"space": 0, "A": 33, "Z": 58, "rule": "ord(character)-32"}
    assert recipe["deck_size"] == 83 and recipe["virtual_first_rank"] == 0
    assert recipe["target_canonical_cipher_pattern"] == TARGET
    assert recipe["window_length"] == 8 and recipe["all_offsets"]
    assert recipe["source_binding"]["english_cells_evaluated"] == 3706
    assert not any(recipe[k] for k in ("aggregate_per_column_ranks_exported",
                                      "english_selected_or_decoder_claimed", "engine_or_key_search",
                                      "game_launch_or_extraction_or_refresh", "tracked_files_modified"))
    assert not any(result[k] for k in ("key_or_engine_search", "source_text_exported", "rankwords_exported", "eye_decoding_attempted"))
    expected_counts = [(86088, 3116, 61511, 39775), (100034, 3153, 75432, 41675)]
    assert len(result["policies"]) == 2
    for policy, row, counts in zip(POLICIES, result["policies"], expected_counts):
        assert row["normalization"] == policy and row["english_records"] == 3706
        assert tuple(row[k] for k in ("normalized_characters", "eligible_record_count",
                                      "all_eight_character_offset_occurrences", "distinct_exact_eight_grams")) == counts
        assert row["distinct_exact_eight_grams"] <= row["all_eight_character_offset_occurrences"] <= row["normalized_characters"]
        assert all(row[k] == 0 for k in ("target_matching_distinct_grams", "target_matching_offset_occurrences", "matching_source_record_count"))
        assert row["all_matching_gram_hashes_and_offset_metadata"] == []
        assert row["no_gram_text_or_rankwords_exported"]
    assert independent["source_sha256"] == ORIGINAL_HASHES["source"]
    assert independent["recipe_sha256"] == ORIGINAL_HASHES["recipe"]
    assert independent["owner_result_sha256"] == ORIGINAL_HASHES["assessment"]
    assert independent["all_source_policy_count_hash_and_provenance_fields_match"]
    assert independent["policies"] == result["policies"]
    assert independent["no_source_text_exported"] and independent["no_key_search"]
    assert all(review["explicit_pre_count_pass"] for review in archive["pre_count_peer_reviews"])
    assert archive["final_independent_count_review"]["passed"]
    offline_target(recipe)
    controls = synthetic_controls()
    return recipe, result, {"archive_sha256": sha(data), "archived_original_bytes_and_metadata_verified": True,
                            "synthetic_controls": controls,
                            "local_game_read_or_scanned": False,
                            "zero_match_counts_regenerated": False,
                            "scope": "Checks archived counts/hashes and public Eye target; does NOT regenerate zero over English CSV"}


def local_records(binding):
    game = Path(binding["installation"])
    csv_path = game / binding["translation_relative_path"]
    raw = csv_path.read_bytes()
    assert sha(raw) == binding["translation_sha256"] and len(raw) == binding["translation_bytes"]
    assert file_sha(game / binding["wak_relative_path"]) == binding["wak_sha256"]
    assert (game / "_version_hash.txt").read_text().strip() == binding["version_hash"]
    rows = list(csv.reader(io.StringIO(raw.decode("utf-8-sig"), newline="")))
    en = rows[0].index("en")
    records = [{"source_id": f"{row[0]}@csv_record{ordinal}", "csv_record": ordinal,
                "text": row[en], "raw_text_sha256": sha(row[en].encode("utf-8"))}
               for ordinal, row in enumerate(rows[1:], 2) if len(row) > en]
    assert len(records) == binding["english_cells_evaluated"]
    assert sum(len(r["text"]) for r in records) == binding["raw_english_characters"]
    assert digest([[r["source_id"], r["raw_text_sha256"]] for r in records]) == binding["all_selected_record_identity_digest"]
    return records


def local_policy(records, policy, bound):
    grams, metadata = {}, []
    pool_digest = hashlib.sha256()
    total = units = eligible = 0
    for record in records:
        text = normalize(record["text"], policy)
        record_sha = sha(text.encode("utf-8"))
        units += len(text)
        eligible += len(text) >= 8
        metadata.append([record["source_id"], len(text), record_sha])
        for offset in range(max(0, len(text) - 7)):
            gram = text[offset:offset + 8]
            ref = {"source_id": record["source_id"], "csv_record": record["csv_record"],
                   "normalized_offset": offset, "normalized_end_exclusive": offset + 8,
                   "raw_text_sha256": record["raw_text_sha256"], "normalized_record_sha256": record_sha}
            grams.setdefault(gram, []).append(ref)
            pool_digest.update(json.dumps([record["source_id"], offset, sha(gram.encode("utf-8"))], separators=(",", ":")).encode("utf-8"))
            pool_digest.update(b"\n")
            total += 1
    assert total <= units <= bound
    matches = []
    for gram, refs in grams.items():
        if literal_pattern([ord(c) - 32 for c in gram]) == TARGET:
            matches.append({"gram_sha256": sha(gram.encode("utf-8")), "offset_occurrences": len(refs), "all_source_offset_refs": refs})
    matches.sort(key=lambda row: row["gram_sha256"])
    return {"normalization": policy, "english_records": len(records),
            "normalized_characters": units, "eligible_record_count": eligible,
            "all_eight_character_offset_occurrences": total, "distinct_exact_eight_grams": len(grams),
            "all_normalized_record_metadata_sha256": digest(metadata), "ordered_offset_pool_sha256": pool_digest.hexdigest(),
            "target_matching_distinct_grams": len(matches),
            "target_matching_offset_occurrences": sum(row["offset_occurrences"] for row in matches),
            "matching_source_record_count": len({ref["source_id"] for row in matches for ref in row["all_source_offset_refs"]}),
            "all_matching_gram_hashes_and_offset_metadata": matches, "no_gram_text_or_rankwords_exported": True}


def verify_local(recipe, result):
    before = ARCHIVE.read_bytes()
    records = local_records(recipe["source_binding"])
    rows = [local_policy(records, p, recipe["pre_count_offset_upper_bounds_from_existing_audit"][p]) for p in POLICIES]
    assert rows == result["policies"]
    assert ARCHIVE.read_bytes() == before
    return {"same_frozen_installed_source_and_two_pools_verified": True,
            "all_counts_hashes_and_refs_regenerated_and_equal": True,
            "zero_match_counts_regenerated": True, "archive_modified": False,
            "no_source_text_rankwords_or_keys_exported": True}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--verify-local", action="store_true", help="Read only the frozen installed source and regenerate the same two pools")
    args = parser.parse_args()
    recipe, result, status = replay()
    if args.verify_local:
        status["optional_local_verification"] = verify_local(recipe, result)
        status["default_component_zero_match_counts_regenerated"] = False
        status["local_game_read_or_scanned"] = True
        status["zero_match_counts_regenerated"] = True
        status["scope"] = "Default archive replay plus read-only local regeneration of exactly the two frozen pools; no key/decoder claim"
    print(json.dumps(status, indent=2))


if __name__ == "__main__":
    main()
