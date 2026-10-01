"""Optional finite source screen over every installed English translation cell.

Imports the frozen book-lore normalization, excerpt and support mathematics.
No old artifact changes, game launch, text export, guessed phrase or Eye solver.
"""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import csv
import io
from itertools import combinations, product
import json
from pathlib import Path
import random

import lore_crib_probe as old

ROOT = Path(__file__).resolve().parents[1]
TRIPLES = [(('east1', 'west1', 'east2'), 24), (('east4', 'west4', 'east5'), 20)]


def load_all_cells(game_root):
    path = game_root / "data/translations/common.csv"
    raw = path.read_bytes()
    rows = list(csv.reader(io.StringIO(raw.decode("utf-8-sig"), newline="")))
    en = rows[0].index("en")
    records, duplicates = [], defaultdict(list)
    for ordinal, row in enumerate(rows[1:], 2):
        if len(row) <= en:
            continue
        record = {"source_id": f"{row[0]}@csv_record{ordinal}", "key": row[0], "csv_record": ordinal,
                  "text": row[en], "raw_text_sha256": old.sha(row[en].encode("utf-8")),
                  "literal_book_xml_reference": None}
        records.append(record)
        duplicates[row[0]].append(record["source_id"])
    source = {"installation": str(game_root), "version_hash": (game_root / "_version_hash.txt").read_text().strip(),
              "translation_relative_path": "data/translations/common.csv", "translation_sha256": old.sha(raw),
              "translation_bytes": len(raw), "data_csv_records": len(rows)-1,
              "english_cells_evaluated": len(records), "nonempty_english_cells": sum(bool(r["text"]) for r in records),
              "raw_english_characters": sum(len(r["text"]) for r in records),
              "finnish_column_available": "fi" in rows[0], "evaluated_language": "en",
              "selection": "Every CSV data record having the English en field; include empty cells and every duplicate record. No semantic key filtering.",
              "all_selected_record_identity_digest": old.digest([[r["source_id"], r["raw_text_sha256"]] for r in records]),
              "duplicate_literal_keys": {k: v for k, v in duplicates.items() if len(v) > 1},
              "duplicate_policy": "Retain every source record; equal normalized clips may be deduplicated with one canonical exact provenance reference.",
              "local_source_scope": "Optional local file dependency; no game launch, WAK extraction, writes to installation or new provenance/signature claim."}
    return records, source


def triple_support(pool, names, length):
    groups = [old.prefix_groups(pool[name], length) for name in names]
    common = sorted(set(groups[0]) & set(groups[1]) & set(groups[2]))
    total, union_max, branching, group_audit = 0, 0, [], []
    for prefix in common:
        counters = [g[prefix] for g in groups]
        union = set().union(*(set(c) for c in counters))
        union_max = max(union_max, len(union))
        assignments = sum(counters[0][a] * counters[1][b] * counters[2][c]
                          for a, b, c in product(*(counter for counter in counters)) if len({a, b, c}) == 3)
        total += assignments
        group_audit.append([prefix, [sorted(c.items()) for c in counters], assignments])
        if len(union) > 1:
            per_message_refs = {}
            for name in names:
                per_message_refs[name] = sorted([ref for clip, ref in pool[name].items() if clip.startswith(prefix)],
                                                key=lambda ref: (ref["source_id"], ref["normalized_offset"]))
            branching.append({"prefix_sha256": old.sha(prefix.encode("utf-8")),
                              "next_character_union_count": len(union),
                              "per_message_next_character_counts": {name: len(counter) for name, counter in zip(names, counters)},
                              "distinct_next_character_triple_assignments": assignments,
                              "all_candidate_refs_in_branching_group": per_message_refs})
    return {"messages": list(names), "exact_pairwise_prefix_length": length,
            "shared_prefix_groups": len(common), "maximum_next_character_union_count": union_max,
            "distinct_next_characters_required": 3,
            "exact_supported_excerpt_triples": total, "support_empty": total == 0,
            "complete_group_audit_sha256": old.digest(group_audit),
            "partial_branching_groups": branching,
            "proof": "All three clips must share the same prefix and differ pairwise at the next character. Sum the products of per-character clip counts only over three distinct next characters. A group with at most two choices has zero support."}


def pair_partial_refs(pool, a, b, length):
    aa, bb = defaultdict(lambda: defaultdict(list)), defaultdict(lambda: defaultdict(list))
    for name, out in ((a, aa), (b, bb)):
        for clip, ref in pool[name].items():
            out[clip[:length]][clip[length]].append(ref)
    pairs = []
    for prefix in sorted(set(aa) & set(bb)):
        for x in sorted(aa[prefix]):
            for y in sorted(bb[prefix]):
                if x == y:
                    continue
                for left, right in product(aa[prefix][x], bb[prefix][y]):
                    pairs.append({"a_ref": left, "b_ref": right,
                                  "shared_prefix_sha256": old.sha(prefix.encode("utf-8"))})
    pairs.sort(key=lambda row: (row["a_ref"]["source_id"], row["a_ref"]["normalized_offset"],
                                row["b_ref"]["source_id"], row["b_ref"]["normalized_offset"]))
    return {"a": a, "b": b, "exact_prefix_length": length,
            "supported_excerpt_pair_count": len(pairs), "all_supported_pair_refs": pairs,
            "scope": "Exact binary support only; these references do not identify a joint three/nine-message plaintext or a decoder."}


def triple_controls():
    rng = random.Random(8313401)
    checked = 0
    for _ in range(80):
        pool = {name: {"".join(rng.choice("ABCD") for _ in range(n)): {} for _ in range(13)}
                for name, n in (('a', 5), ('b', 6), ('c', 7))}
        for name, clips in pool.items():
            for i, clip in enumerate(clips):
                clips[clip] = {"source_id": f"synthetic_random_{name}_{i}", "normalized_offset": 0,
                               "normalized_end_exclusive": len(clip), "clip_sha256": old.sha(clip.encode())}
        for length in range(3):
            actual = sum(old.lcp(a, b) == old.lcp(a, c) == old.lcp(b, c) == length
                         for a, b, c in product(pool['a'], pool['b'], pool['c']))
            result = triple_support(pool, ('a', 'b', 'c'), length)
            assert result["exact_supported_excerpt_triples"] == actual
            checked += 1
    two = {n: {"XA": {}, "XB": {}} for n in ('a', 'b', 'c')}
    three = {n: {"XA": {}, "XB": {}, "XC": {}} for n in ('a', 'b', 'c')}
    # Synthetic provenance calibrates the complete branching-reference path.
    for pool in (two, three):
        for name, clips in pool.items():
            for i, clip in enumerate(clips):
                clips[clip] = {"source_id": f"synthetic_{name}_{i}", "normalized_offset": 0,
                               "normalized_end_exclusive": len(clip), "clip_sha256": old.sha(clip.encode())}
    pairs = old.prefix_compatibility(two, [{"a": 'a', "b": 'b', "length": 1},
                                         {"a": 'a', "b": 'c', "length": 1},
                                         {"a": 'b', "b": 'c', "length": 1}])
    assert all(row["distinct_excerpt_pairs_with_exact_prefix_length"] == 2 for row in pairs)
    assert triple_support(two, ('a', 'b', 'c'), 1)["exact_supported_excerpt_triples"] == 0
    assert triple_support(three, ('a', 'b', 'c'), 1)["exact_supported_excerpt_triples"] == 6
    return {"seed": 8313401, "independent_cartesian_triple_cases": checked,
            "two_next_characters_all_three_binary_pairs_pass_but_triple_fails": True,
            "three_next_characters_positive_supported_triples": 6, "all_passed": True}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--game-root", type=Path)
    args = parser.parse_args()
    game_root = args.game_root or Path(json.loads((ROOT / "results/game_assets.json").read_text(encoding="utf-8"))["source"]["installation"])
    records, source = load_all_cells(game_root)
    bodies, specs, prefix, inputs = old.load_eye()
    lengths = {name: len(seq) for name, seq in bodies.items()}
    for names, length in TRIPLES:
        assert all(old.lcp(bodies[a], bodies[b]) == length for a, b in combinations(names, 2))
    policies = []
    for policy in old.POLICIES:
        normalized, pool, counts, metadata = old.make_pool(records, lengths, policy)
        prefix_rows = old.prefix_compatibility(pool, prefix)
        triples = [triple_support(pool, names, length) for names, length in TRIPLES]
        assert all(t["support_empty"] and t["maximum_next_character_union_count"] <= 2 for t in triples)
        partial = [pair_partial_refs(pool, a, b, length) for names, length in TRIPLES for a, b in combinations(names, 2)]
        for row in partial:
            expected = next(r for r in prefix_rows if r["a"] == row["a"] and r["b"] == row["b"])
            assert row["supported_excerpt_pair_count"] == expected["distinct_excerpt_pairs_with_exact_prefix_length"]
        whole = {name: [{"source_id": r["source_id"], "normalized_sha256": old.sha(r["normalized"].encode("utf-8"))}
                        for r in normalized if len(r["normalized"]) == length] for name, length in lengths.items()}
        policies.append({"normalization": policy,
                         "total_normalized_characters": sum(len(r["normalized"]) for r in normalized),
                         "eligible_source_records_for_any_body": [r for r in metadata if r["normalized_length"] >= min(lengths.values())],
                         "eligible_source_record_count": sum(r["normalized_length"] >= min(lengths.values()) for r in metadata),
                         "all_source_normalized_metadata_sha256": old.digest(metadata),
                         "whole_cell_exact_length_matches": whole,
                         "whole_cell_all9_length_feasible": all(whole.values()),
                         "all_body_length_excerpt_pool_counts": counts,
                         "all36_exact_prefix_pair_supports": prefix_rows,
                         "zero_binary_prefix_pairs": sum(r["support_empty"] for r in prefix_rows),
                         "two_exact_three_message_branch_certificates": triples,
                         "all_partial_binary_support_refs_on_triple_edges": partial,
                         "prefix_only_status": "UNSAT FINITE ALL-ENGLISH-CELL EXCERPT POOL UNDER DECLARED PREFIX PREMISE; EXACT TRIPLE SUPPORT ZERO",
                         "separate177_character_equality_supports": old.motif_support(pool, specs)})
    result = {"status": "BROADER ALL-ENGLISH-CELL CRIB POOL CONDITIONALLY FAILS; NO EYE PLAINTEXT OR DECODER",
              "source": source, "eye_inputs": inputs,
              "imported_frozen_helper": {"path": "scripts/lore_crib_probe.py", "sha256": old.sha((ROOT / "scripts/lore_crib_probe.py").read_bytes())},
              "body_lengths": lengths, "marker_policy": "Leading marker separate; zero-based body indices",
              "normalizations": list(old.POLICIES),
              "selection": "Every exact-body-length contiguous excerpt of each individually normalized English cell; unanchored source offsets, no concatenation, padding, rewriting, title/body joins or placeholder expansion.",
              "prefix_premise": "Selected-rank emission c=D[p], one fixed injective character-to-rank map, common initial full deck/reset state, deterministic state/action updates. Exact plaintext and ciphertext prefix lengths then agree; this is not automatic for arbitrary GAK actions.",
              "policies": policies,
              "controls": {"imported_normalization_and_binary_count_controls": old.normalization_controls(),
                           "new_exact_three_way_controls": triple_controls(),
                           "imported_full9_materialized_source_positive": old.planted_controls(lengths, specs, prefix)},
              "copyright_policy": "No installed full text, snippets, source prefixes or guessed plaintext are exported. Only source IDs, normalized offsets, hashes, lengths and finite counts are saved. Synthetic controls are explicitly labelled.",
              "optional_local_dependency": True,
              "video_attribution": "Broad local-text inspection motivated by background context; no spoken video content was accessed or new hint attributed to FuryForged.",
              "limits": ["English only; local CSV has no Finnish fi column. Text elsewhere is not excluded.",
                         "Whole-cell length matches and supported binary clip pairs are not plaintext identification or evidence of intended lore use.",
                         "Full prefix failure is conditional on selected-rank emission, injective fixed character coding, common reset and deterministic updates.",
                         "The 177 character equalities are tested separately as a conditional plaintext interpretation; ciphertext isomorphs do not establish that premise.",
                         "Homophones, variable units, block encoding, compression, other states/reset/header/framing policies and other sources remain outside scope.",
                         "No old lore artifacts, raw source manifests, shared pipeline, game installation, external application or Eye key solver are changed."]}
    path = ROOT / "results/lore_all_text_probe.json"
    path.write_text(json.dumps(result, indent=2)+"\n", encoding="utf-8", newline="\n")
    print(json.dumps({"english_cells": source["english_cells_evaluated"],
                      "policies": [{"normalization": row["normalization"], "zero_binary_pairs": row["zero_binary_prefix_pairs"],
                                    "maximum_next_characters_in_triples": [t["maximum_next_character_union_count"] for t in row["two_exact_three_message_branch_certificates"]],
                                    "exact_supported_triples": [t["exact_supported_excerpt_triples"] for t in row["two_exact_three_message_branch_certificates"]],
                                    "motif_empty_domains": row["separate177_character_equality_supports"]["empty_domains"]} for row in policies],
                      "sha256": old.sha(path.read_bytes())}, indent=2))


if __name__ == "__main__":
    main()
