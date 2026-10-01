"""Finite local-game lore crib assessment; never launches or changes Noita.

Licensed text stays in memory.  Results contain only keys, offsets, hashes,
lengths and counts.  Excerpt matching is a declared relaxed source pool, not
guessed Eye plaintext.  No Eye key solver or language-ranking objective.
"""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import csv
import hashlib
import io
import json
from pathlib import Path
import random
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
POLICIES = ("uppercase_ascii_letters_space", "uppercase_ascii_letters_only", "uppercase_punctuation_preserving")
LETTERS = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"


def sha(data):
    return hashlib.sha256(data).hexdigest()


def digest(value):
    return sha(json.dumps(value, sort_keys=True, separators=(",", ":")).encode("utf-8"))


def selected_key(key):
    return key.startswith("bookdesc") or key.startswith("itemdesc_book_") or key == "itemdesc_weathercrystal_book"


def normalize(text, policy):
    text = text.replace("\\n", "\n").upper()
    if policy == "uppercase_ascii_letters_space":
        return " ".join("".join(c for c in text if c in LETTERS or c.isspace()).split())
    if policy == "uppercase_ascii_letters_only":
        return "".join(c for c in text if c in LETTERS)
    assert policy == "uppercase_punctuation_preserving"
    return " ".join(text.split())


def lcp(a, b):
    return next((i for i, (x, y) in enumerate(zip(a, b)) if x != y), min(len(a), len(b)))


def load_eye():
    path = ROOT / "data/derived/messages.json"
    bodies = {name: row["values"][1:] for name, row in json.loads(path.read_text(encoding="utf-8"))["messages"].items()}
    contexts = json.loads((ROOT / "results/nonlinear_feedback.json").read_text(encoding="utf-8"))["registered_contexts"]
    specs = []
    for family, rows in contexts.items():
        a = rows[0]
        for b in rows[1:]:
            assert bodies[a["message"]][a["start"]-1:a["start"]-1+len(a["values"])] == a["values"]
            assert bodies[b["message"]][b["start"]-1:b["start"]-1+len(b["values"])] == b["values"]
            specs.append({"map_index": len(specs), "family": family,
                          "reference": [a["message"], a["start"]-1],
                          "other": [b["message"], b["start"]-1], "length": len(a["values"]), "omitted_entry_columns": 2})
    prefix = [{"a": a, "b": b, "length": lcp(bodies[a], bodies[b])}
              for i, a in enumerate(bodies) for b in list(bodies)[i+1:]]
    assert len(specs) == 14 and sum(s["length"]-2 for s in specs) == 177
    assert len(prefix) == 36
    return bodies, specs, prefix, {"messages_sha256": sha(path.read_bytes()), "registered_contexts_canonical_sha256": digest(contexts)}


def load_local(game_root):
    from game_assets import wak_index
    path = game_root / "data/translations/common.csv"
    raw = path.read_bytes()
    rows = list(csv.reader(io.StringIO(raw.decode("utf-8-sig"), newline="")))
    header, en = rows[0], rows[0].index("en")
    records, duplicate = [], defaultdict(list)
    for ordinal, row in enumerate(rows[1:], 2):
        if row and selected_key(row[0]):
            assert len(row) > en
            record = {"source_id": f"{row[0]}@csv_record{ordinal}", "key": row[0],
                      "csv_record": ordinal, "text": row[en], "raw_text_sha256": sha(row[en].encode("utf-8"))}
            duplicate[row[0]].append(record["source_id"])
            records.append(record)
    wak = (game_root / "data/data.wak").read_bytes()
    index = wak_index(wak)
    references = []
    for name in sorted(index):
        if name.startswith("data/entities/items/books/") and name.endswith(".xml"):
            off, size = index[name]
            raw_xml = wak[off:off+size]
            entity = ET.fromstring(raw_xml)
            keys = sorted({v[1:] for node in entity.iter() for v in node.attrib.values()
                           if v.startswith("$") and selected_key(v[1:])})
            references.append({"asset": name, "asset_sha256": sha(raw_xml), "description_keys": keys})
    referenced = {key for row in references for key in row["description_keys"]}
    for record in records:
        record["literal_book_xml_reference"] = record["key"] in referenced
    source = {"installation": str(game_root), "version_hash": (game_root / "_version_hash.txt").read_text().strip(),
              "translation_relative_path": "data/translations/common.csv", "translation_sha256": sha(raw),
              "translation_bytes": len(raw), "csv_records_including_header": len(rows),
              "language_columns": [x for x in header if x in ("en", "fi", "ru", "pt-br", "es-es", "de", "fr-fr", "it", "pl", "zh-cn", "jp", "ko")],
              "finnish_column_available": "fi" in header, "evaluated_language": "en",
              "selection": "Literal key starts bookdesc or itemdesc_book_, or equals itemdesc_weathercrystal_book; descriptions only, no title concatenation.",
              "duplicate_literal_keys": {key: values for key, values in duplicate.items() if len(values) > 1},
              "duplicate_policy": "Keep every source CSV record as a separate candidate; no assumption about runtime first/last duplicate lookup.",
              "wak_relative_path": "data/data.wak", "wak_sha256": sha(wak),
              "physical_book_description_references": references,
              "installed_source_scope": "Local optional game files; no launch, GUI, historical-build inference or new stock-signature claim."}
    return records, source


def make_pool(records, lengths, policy):
    normalized = [{**record, "normalized": normalize(record["text"], policy)} for record in records]
    pool, counts = {}, {}
    for name, length in lengths.items():
        unique, total = {}, 0
        for record in normalized:
            text = record["normalized"]
            for offset in range(len(text)-length+1):
                clip = text[offset:offset+length]
                if clip not in unique:
                    unique[clip] = {"source_id": record["source_id"], "normalized_offset": offset,
                                    "normalized_end_exclusive": offset+length, "clip_sha256": sha(clip.encode("utf-8"))}
                total += 1
        pool[name] = unique
        counts[name] = {"required_body_length": length, "all_source_offset_candidates": total,
                        "distinct_normalized_excerpts": len(unique),
                        "canonical_distinct_candidate_refs_sha256": digest(sorted(unique.values(), key=lambda x: (x["source_id"], x["normalized_offset"]))) }
    metadata = [{key: value for key, value in record.items() if key not in ("text", "normalized")} |
                {"raw_text_length": len(record["text"]), "normalized_length": len(record["normalized"]),
                 "normalized_sha256": sha(record["normalized"].encode("utf-8")),
                 "escaped_display_newlines": record["text"].count("\\n")}
                for record in normalized]
    return normalized, pool, counts, metadata


def prefix_groups(clips, length):
    groups = defaultdict(Counter)
    for clip in clips:
        assert length < len(clip)
        groups[clip[:length]][clip[length]] += 1
    return groups


def prefix_compatibility(pool, constraints):
    rows, cache = [], {}
    for constraint in constraints:
        a, b, length = constraint["a"], constraint["b"], constraint["length"]
        for name in (a, b):
            cache.setdefault((name, length), prefix_groups(pool[name], length))
        aa, bb = cache[(a, length)], cache[(b, length)]
        common = sorted(set(aa) & set(bb))
        pairs = sum(sum(aa[p].values()) * sum(bb[p].values()) - sum(count * bb[p][char] for char, count in aa[p].items()) for p in common)
        rows.append({**constraint, "distinct_excerpt_pairs_with_exact_prefix_length": pairs,
                     "shared_prefix_groups": len(common),
                     "maximum_distinct_next_characters_in_a_shared_group": max((len(set(aa[p]) | set(bb[p])) for p in common), default=0),
                     "shared_prefix_group_audit_sha256": digest([[p, sorted(aa[p].items()), sorted(bb[p].items())] for p in common]),
                     "support_empty": pairs == 0})
    return rows


def motif_support(pool, specs):
    """Necessary arc consistency for the separately conditional 177 columns."""
    domains = {name: set(clips) for name, clips in pool.items()}
    initial = {name: len(clips) for name, clips in domains.items()}
    rounds = 0
    while True:
        changed = False
        rounds += 1
        for spec in specs:
            (a, ai), (b, bi), length = spec["reference"], spec["other"], spec["length"]
            ai, bi, length = ai+2, bi+2, length-2
            if a == b:
                kept = {t for t in domains[a] if t[ai:ai+length] == t[bi:bi+length]}
                changed |= kept != domains[a]
                domains[a] = kept
            else:
                supported_b = {t[bi:bi+length] for t in domains[b]}
                kept_a = {t for t in domains[a] if t[ai:ai+length] in supported_b}
                supported_a = {t[ai:ai+length] for t in kept_a}
                kept_b = {t for t in domains[b] if t[bi:bi+length] in supported_a}
                changed |= kept_a != domains[a] or kept_b != domains[b]
                domains[a], domains[b] = kept_a, kept_b
        if not changed:
            break
    return {"assumption": "Separately conditional equality of normalized plaintext characters at registered relative columns2..L-1.",
            "initial_counts": initial, "fixed_point_counts": {n: len(v) for n, v in domains.items()},
            "complete_arc_rounds": rounds, "empty_domains": [n for n, v in domains.items() if not v],
            "status": "UNSAT NECESSARY SUPPORT CERTIFICATE" if any(not v for v in domains.values()) else "NECESSARY SUPPORTS PASS; JOINT ASSIGNMENT NOT ESTABLISHED",
            "common_reset_or_prefix_assumption_used": False,
            "scope": "Empty support excludes this finite crib pool under the 177 character equalities; nonempty arc support is not a full decoder or proof of joint feasibility."}


def normalization_controls():
    sample = "  Ab-C,\\n de!  "
    expected = {POLICIES[0]: "ABC DE", POLICIES[1]: "ABCDE", POLICIES[2]: "AB-C, DE!"}
    for policy in POLICIES:
        assert normalize(sample, policy) == expected[policy]
    # Independent finite Cartesian counts calibrate the efficient grouped
    # exact-prefix calculation, including rejection of too-long prefixes.
    rng = random.Random(8313101)
    checked = 0
    for _ in range(120):
        aa = {"".join(rng.choice("ABCD") for _ in range(8)) for _ in range(18)}
        bb = {"".join(rng.choice("ABCD") for _ in range(9)) for _ in range(19)}
        for length in range(7):
            direct = sum(lcp(a, b) == length for a in aa for b in bb)
            result = prefix_compatibility({"a": aa, "b": bb}, [{"a": "a", "b": "b", "length": length}])[0]
            assert result["distinct_excerpt_pairs_with_exact_prefix_length"] == direct
            checked += 1
    return {"literal_normalization_expected_values": expected,
            "independent_cartesian_exact_prefix_cases": checked, "all_passed": True}


def planted_controls(lengths, specs, prefix):
    rng = random.Random(8313201)
    parent = {(n, i): (n, i) for n, length in lengths.items() for i in range(length)}
    def find(e):
        if parent[e] != e:
            parent[e] = find(parent[e])
        return parent[e]
    def join(a, b):
        a, b = find(a), find(b)
        if a != b:
            parent[max(a, b)] = min(a, b)
    for row in prefix:
        for i in range(row["length"]):
            join((row["a"], i), (row["b"], i))
    for spec in specs:
        (a, ai), (b, bi) = spec["reference"], spec["other"]
        for i in range(2, spec["length"]):
            join((a, ai+i), (b, bi+i))
    roots = {e: find(e) for e in parent}
    neq = defaultdict(set)
    for row in prefix:
        a, b = roots[(row["a"], row["length"])], roots[(row["b"], row["length"])]
        assert a != b
        neq[a].add(b)
        neq[b].add(a)
    assigned = {}
    for root in sorted(set(roots.values()), key=lambda r: (-len(neq[r]), r)):
        forbidden = {assigned[x] for x in neq[root] if x in assigned}
        assigned[root] = rng.choice([c for c in LETTERS if c not in forbidden])
    texts = {n: "".join(assigned[roots[(n, i)]] for i in range(length)) for n, length in lengths.items()}
    assert all(lcp(texts[r["a"]], texts[r["b"]]) == r["length"] for r in prefix)
    assert all(texts[a][ai+2:ai+s["length"]] == texts[b][bi+2:bi+s["length"]]
               for s in specs for (a, ai), (b, bi) in [(s["reference"], s["other"])])
    # A literal selected-rank deck cipher proves that these prefix relations
    # are realizable with a common initial deck and invertible emission.
    initial = rng.sample(range(83), 83)
    cipher = {}
    for name, text in texts.items():
        deck, output = list(initial), []
        for char in text:
            p = LETTERS.index(char)
            output.append(deck[p])
            changed = list(reversed(deck[:p+1]))+deck[p+1:]
            deck = changed[1:]+changed[:1]
        cipher[name] = output
        deck, recovered = list(initial), []
        for c in output:
            p = deck.index(c)
            recovered.append(LETTERS[p])
            changed = list(reversed(deck[:p+1]))+deck[p+1:]
            deck = changed[1:]+changed[:1]
        assert "".join(recovered) == text
    assert all(lcp(cipher[r["a"]], cipher[r["b"]]) == r["length"] for r in prefix)
    records = [{"source_id": "synthetic_"+n, "key": "synthetic_"+n, "csv_record": i,
                "text": t, "raw_text_sha256": sha(t.encode("utf-8")), "literal_book_xml_reference": False}
               for i, (n, t) in enumerate(texts.items())]
    rows = []
    for policy in POLICIES:
        _, pool, _, _ = make_pool(records, lengths, policy)
        checked = prefix_compatibility(pool, prefix)
        assert all(not row["support_empty"] for row in checked)
        for name, text in texts.items():
            assert text in pool[name]
        motif = motif_support(pool, specs)
        assert not motif["empty_domains"]
        rows.append({"normalization": policy, "all36_exact_prefix_pairs_have_support": True,
                     "known_joint_full9_source_assignment_passes": True,
                     "all177_character_equalities_have_support": True})
    return {"seed": 8313201, "synthetic_source_records": len(records), "events": sum(lengths.values()),
            "source_lengths_and_sha256": [{"source_id": r["source_id"], "length": len(r["text"]), "sha256": r["raw_text_sha256"]} for r in records],
            "common83_card_literal_deck_emission_replay": True, "all36_cipher_prefix_lengths_equal_plaintext_prefix_lengths": True,
            "all_plaintext_inverse_replays_passed": True, "rows": rows,
            "scope": "Machine-generated positive anthology, not claimed Eye plaintext; no full game text or fitted Eye guess is exported."}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--game-root", type=Path)
    args = parser.parse_args()
    game_root = args.game_root or Path(json.loads((ROOT / "results/game_assets.json").read_text(encoding="utf-8"))["source"]["installation"])
    records, source = load_local(game_root)
    bodies, specs, prefix, inputs = load_eye()
    lengths = {name: len(seq) for name, seq in bodies.items()}
    policies = []
    for policy in POLICIES:
        normalized, pool, counts, metadata = make_pool(records, lengths, policy)
        whole = {name: [{"source_id": r["source_id"], "normalized_sha256": sha(r["normalized"].encode("utf-8"))}
                        for r in normalized if len(r["normalized"]) == length] for name, length in lengths.items()}
        compatibility = prefix_compatibility(pool, prefix)
        zeros = [row for row in compatibility if row["support_empty"]]
        assert zeros
        minimal = next(row for row in zeros if row["a"] == "east1" and row["b"] == "west1")
        assert minimal["length"] == 24 and minimal["maximum_distinct_next_characters_in_a_shared_group"] == 1
        policies.append({"normalization": policy, "source_records": metadata,
                         "whole_description_exact_length_matches": whole,
                         "whole_description_all9_length_feasible": all(whole.values()),
                         "relaxed_exact_body_length_excerpt_pool": counts,
                         "all36_exact_common_reset_prefix_supports": compatibility,
                         "prefix_only_status": "UNSAT FINITE SOURCE POOL UNDER COMMON-RESET INVERTIBLE-EMISSION PREFIX PREMISE",
                         "minimal_prefix_support_certificate": minimal,
                         "separate177_character_equality_supports": motif_support(pool, specs)})
    result = {"status": "FROZEN LOCAL ENGLISH LORE CRIB POOLS FAIL; NO EYE PLAINTEXT OR DECODER CLAIM",
              "source": source, "eye_inputs": inputs, "body_lengths": lengths,
              "normalization_rules": {POLICIES[0]: "Replace literal \\n with newline; Unicode uppercase; retain ASCII A-Z and existing whitespace; delete other characters; collapse whitespace and strip.",
                                      POLICIES[1]: "Replace literal \\n with newline; Unicode uppercase; retain ASCII A-Z only.",
                                      POLICIES[2]: "Replace literal \\n with newline; Unicode uppercase; preserve punctuation and other characters; collapse whitespace and strip."},
              "excerpt_selection": "For each selected normalized description and target message length L, enumerate every offset0..len(description)-L; no added/deleted/rewritten words. Deduplicate equal excerpts, retaining one exact source-key/record/offset/hash reference.",
              "prefix_premise": "Selected-rank emission c=D[p], one fixed injective character-to-rank map, the same initial full deck/reset state for every message, and a deterministic update from state and action. Identical characters retain identical states; the first different characters select distinct ranks/cards, so ciphertext and plaintext pairwise common-prefix lengths are equal. This conditional premise is not automatic for arbitrary fixed-slot GAK actions.",
              "prefix_matrix": prefix, "policies": policies,
              "normalization_and_finite_count_controls": normalization_controls(),
              "full9_materialized_synthetic_source_controls": planted_controls(lengths, specs, prefix),
              "copyright_policy": "All installed full text and all clipped game text stay in process memory. Saved results contain no game excerpts, only keys, offsets, hashes, lengths and counts; normalization examples and positive controls are synthetic.",
              "optional_local_dependency": True,
              "video_attribution": "No spoken video claims were accessed or inferred; no new clue is attributed to FuryForged.",
              "limits": ["The installed CSV has no Finnish fi column; this assessment does not exclude Finnish texts from other sources.",
                         "Whole-description length failure assumes one plaintext character per body symbol and this exact framing.",
                         "Excerpt-prefix failure uses fixed injective character-to-rank coding, selected-rank emission, common reset and deterministic updates, without motif equalities.",
                         "The 177 repeated-character constraints are a separate conditional interpretation of registered isomorphs; ciphertext patterns alone do not establish them.",
                         "Other title/body combinations, source documents, homophones, block/noncharacter units, encodings, compression, framing, headers or per-message initial states remain outside scope.",
                         "No source-refresh manifest, game files, arbitrary guessed plaintext, external post or Eye key solver is changed or created."]}
    path = ROOT / "results/lore_crib_probe.json"
    path.write_text(json.dumps(result, indent=2)+"\n", encoding="utf-8", newline="\n")
    print(json.dumps({"status": result["status"], "selected_source_records": len(records),
                      "finnish_column_available": source["finnish_column_available"],
                      "minimal_prefix_pair": [policies[0]["minimal_prefix_support_certificate"][x] for x in ("a", "b", "length")],
                      "all_three_excerpt_pools_have_zero_exact24_prefix_branch_support": True,
                      "sha256": sha(path.read_bytes())}, indent=2))


if __name__ == "__main__":
    main()
