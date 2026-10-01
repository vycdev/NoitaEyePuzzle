"""Finite whole-archive Finnish source test; exports offsets/hashes only.

Four normalizations and every contiguous body-length source offset are frozen.
The first-trio prefix premise and one-entry-trim character equalities remain
conditional. No source identification, arbitrary GAK exclusion or Eye key.
"""
from __future__ import annotations

from bisect import bisect_left
from collections import Counter, defaultdict
from itertools import product
from pathlib import Path
import argparse
import hashlib
import json
import random

import adjacent_rotation_bv as registry

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "data/raw/gutenberg_45046_finnish.txt"
SOURCE_SHA = "b386d3d4aefce523a7e35f6401dce9441b0c4825234516b0d1bbeb3b2ab6bab2"
POLICIES = ("finnish_letters", "finnish_spaces", "folded_ascii_letters", "folded_ascii_spaces")
FINNISH = tuple(map(chr, (197, 196, 214)))
FOLD = dict(zip(FINNISH, "AAO"))
NAMES = ("east1", "west1", "east2")
LENGTHS = dict(zip(NAMES, (98, 102, 117)))
INPUTS = ("data/derived/messages.json", "results/nonlinear_feedback.json",
          "scripts/adjacent_rotation_bv.py", "scripts/adjacent_rotation_search.py",
          "scripts/affine_action_probe.py")


def sha(value):
    if isinstance(value, str):
        value = value.encode("utf-8")
    return hashlib.sha256(value).hexdigest()


def normalize(text, policy):
    assert policy in POLICIES
    upper = text.upper()
    folded, spaces = policy.startswith("folded"), policy.endswith("spaces")
    if folded:
        upper = upper.translate(str.maketrans(FOLD))
    allowed = set("ABCDEFGHIJKLMNOPQRSTUVWXYZ") | (set() if folded else set(FINNISH))
    if not spaces:
        return "".join(c for c in upper if c in allowed)
    chunks = []
    for c in upper:
        if c in allowed:
            chunks.append(c)
        elif chunks and chunks[-1] != " ":
            chunks.append(" ")
    if chunks and chunks[-1] == " ":
        chunks.pop()
    return "".join(chunks)


def normalize_origins(text, policy):
    """Map each normalized unit to its original decoded character offset."""
    folded, spaces = policy.startswith("folded"), policy.endswith("spaces")
    allowed = set("ABCDEFGHIJKLMNOPQRSTUVWXYZ") | (set() if folded else set(FINNISH))
    chars, origins = [], []
    for at, original in enumerate(text):
        for c in original.upper():
            c = FOLD.get(c, c) if folded else c
            if c in allowed:
                chars.append(c)
                origins.append(at)
            elif spaces and chars and chars[-1] != " ":
                chars.append(" ")
                origins.append(at)
    if spaces and chars and chars[-1] == " ":
        chars.pop()
        origins.pop()
    normalized = "".join(chars)
    assert normalized == normalize(text, policy)
    return normalized, origins


def marker_bounds(book):
    start, end, at = [], [], 0
    for line in book.splitlines(keepends=True):
        plain = line.rstrip("\r\n")
        if plain.startswith("*** START OF ") and plain.endswith(" ***"):
            start.append((at, at+len(line)))
        if plain.startswith("*** END OF ") and plain.endswith(" ***"):
            end.append((at, at+len(line)))
        at += len(line)
    assert at == len(book) and len(start) == len(end) == 1
    assert start[0][1] < end[0][0]
    return {"START": list(start[0]), "END": list(end[0]), "body": [start[0][1], end[0][0]]}


def load_eye_specs():
    case = registry.load_case("eye", "suffix")
    specs = [{**s, "map_index": i} for i, s in enumerate(case["specs"])
             if s["reference"][0] in NAMES and s["other"][0] in NAMES]
    assert len(specs) == 5 and [s["map_index"] for s in specs] == list(range(5))
    assert sum(s["length"] for s in specs) == 40
    assert {n: len(case["ciphertext"][n]) for n in NAMES} == LENGTHS
    expected = [("east1", 68), ("west1", 40), ("west1", 70), ("east2", 45), ("east2", 80)]
    assert all(s["reference"] == ["east1", 40] and s["other"] == list(other) and
               s["length"] == 8 for s, other in zip(specs, expected))
    bodies = case["ciphertext"]
    for a, b in (("east1", "west1"), ("east1", "east2"), ("west1", "east2")):
        assert bodies[a][:24] == bodies[b][:24] and bodies[a][24] != bodies[b][24]
    return specs


def initial_pool(text, lengths=(98, 102, 117), prefix=24, at=46, gap=35, width=7):
    """Offset multiplicities are retained, including identical source clips."""
    aa, bb, cc = lengths
    qualifying = [(start, text[start:start+prefix], text[start+prefix])
                  for start in range(max(0, len(text)-cc+1))
                  if text[start+at:start+at+width] == text[start+at+gap:start+at+gap+width]]
    prefixes = {p for _, p, _ in qualifying}
    pools = []
    for length in (aa, bb):
        found = defaultdict(lambda: defaultdict(list))
        for start in range(max(0, len(text)-length+1)):
            p = text[start:start+prefix]
            if p in prefixes:
                found[p][text[start+prefix]].append(start)
        pools.append(found)
    left, right = pools
    support = []
    total = 0
    for start, p, c in qualifying:
        a, b = {k: len(v) for k, v in left[p].items()}, {k: len(v) for k, v in right[p].items()}
        count = ((sum(a.values())-a.get(c, 0))*(sum(b.values())-b.get(c, 0)) -
                 sum(n*b.get(k, 0) for k, n in a.items() if k != c))
        assert count >= 0
        if count:
            support.append((start, p, c, count))
        total += count
    return qualifying, pools, support, total


def clip_ref(text, start, length, origins=None, body=None, next_char=None):
    out = {"normalized_source_offset": start, "normalized_end_exclusive": start+length,
           "clip_sha256": sha(text[start:start+length])}
    if next_char is not None:
        out["next_character_sha256"] = sha(next_char)
    if origins is not None:
        lo, hi = origins[start], origins[start+length-1]+1
        if hi <= body[0]:
            region = "paratext_before_START"
        elif lo >= body[1]:
            region = "paratext_after_END"
        elif body[0] <= lo and hi <= body[1]:
            region = "inside_START_END_body"
        else:
            region = "crosses_body_marker_boundary"
        out.update(original_decoded_character_start=lo, original_decoded_character_end_exclusive=hi,
                   source_region=region)
    return out


def suffix_tests(clips, specs):
    tests = []
    for s in specs:
        (a, aa), (b, bb) = s["reference"], s["other"]
        matches = [clips[a][aa+j] == clips[b][bb+j] for j in range(s["length"])]
        mismatch = next((j for j, equal in enumerate(matches) if not equal), None)
        tests.append({"map_index": s["map_index"], "matched_columns": sum(matches),
                      "passes": all(matches), "first_mismatch_relative_to_trimmed_window": mismatch,
                      "first_mismatch_char_hashes": None if mismatch is None else [
                          sha(clips[a][aa+mismatch]), sha(clips[b][bb+mismatch])]})
    return tests


def assess_policy(book, policy, specs, body):
    text, origins = normalize_origins(book, policy)
    qualifying, pools, support, initial_total = initial_pool(text)
    grouped = defaultdict(list)
    for row in support:
        grouped[row[1]].append(row)
    groups = []
    matched = Counter()
    sequential = [0]*(len(specs)+1)
    map0_certificates = {}
    for prefix in sorted(grouped):
        c_rows = grouped[prefix]
        c_chars = {r[2] for r in c_rows}
        left, right = pools[0][prefix], pools[1][prefix]
        participating_a = {k: v for k, v in left.items() if any(
            k != c and any(q not in (k, c) for q in right) for c in c_chars)}
        participating_b = {k: v for k, v in right.items() if any(
            k != c and any(q not in (k, c) for q in left) for c in c_chars)}
        refs = {
            "east1": [clip_ref(text, start, 98, origins, body, char)
                      for char in sorted(participating_a) for start in participating_a[char]],
            "west1": [clip_ref(text, start, 102, origins, body, char)
                      for char in sorted(participating_b) for start in participating_b[char]],
            "east2": [{**clip_ref(text, r[0], 117, origins, body, r[2]),
                       "supported_east1_west1_offset_pairs": r[3]} for r in c_rows]}
        triples = []
        for ci, c_ref in enumerate(refs["east2"]):
            for ai, a_ref in enumerate(refs["east1"]):
                for bi, b_ref in enumerate(refs["west1"]):
                    selected = dict(zip(NAMES, (a_ref, b_ref, c_ref)))
                    clips = {n: text[r["normalized_source_offset"]:r["normalized_end_exclusive"]]
                             for n, r in selected.items()}
                    if not (len({v[:24] for v in clips.values()}) == 1 and
                            len({v[24] for v in clips.values()}) == 3):
                        continue
                    assert clips["east2"][46:53] == clips["east2"][81:88]
                    tests = suffix_tests(clips, specs)
                    sequential[0] += 1
                    still = True
                    for i, t in enumerate(tests):
                        matched[i] += t["passes"]
                        still &= t["passes"]
                        sequential[i+1] += still
                    triples.append({"east1_ref_index": ai, "west1_ref_index": bi, "east2_ref_index": ci,
                                    "suffix_tests": tests, "passes_all_suffix_specs": still})
                    if not tests[0]["passes"]:
                        map0_certificates[a_ref["normalized_source_offset"]] = {
                            "east1_clip_ref": a_ref, "test": tests[0]}
        count = sum(r[3] for r in c_rows)
        assert len(triples) == count
        groups.append({"prefix24_sha256": sha(prefix), "initial_supported_ordered_offset_triples": count,
                       "source_clip_refs": refs, "all_ordered_offset_triple_certificates": triples})
    assert sequential[0] == initial_total
    e2_refs = [clip_ref(text, start, 117, origins, body) for start, _, _ in qualifying]
    return {"policy": policy, "normalized_length": len(text), "normalized_sha256": sha(text),
            "all_excerpt_offset_pool_counts": {n: max(0, len(text)-length+1) for n, length in LENGTHS.items()},
            "east2_seven_character_repeat_count": len(qualifying),
            "east2_distinct_qualifying_prefix24_count": len({p for _, p, _ in qualifying}),
            "all_east2_qualifying_source_refs": e2_refs,
            "east2_qualifier_source_region_counts": dict(sorted(Counter(r["source_region"] for r in e2_refs).items())),
            "normalized_body_origin_interval": [bisect_left(origins, body[0]), bisect_left(origins, body[1])],
            "normalized_raw_marker_prefix_lengths": [len(normalize(book[:b], policy)) for b in body],
            "initial_prefix_supported_east2_offset_count": len(support), "initial_supported_prefix24_count": len(groups),
            "initial_supported_ordered_offset_triples": initial_total,
            "per_spec_matched_triples": {str(i): matched[i] for i in range(len(specs))},
            "per_spec_eliminated_triples": {str(i): initial_total-matched[i] for i in range(len(specs))},
            "sequential_remaining_triples_by_spec": sequential,
            "final_all_suffix_supported_offset_triples": sequential[-1],
            "minimal_map0_east1_rejection_certificates": [map0_certificates[k] for k in sorted(map0_certificates)],
            "all_initial_prefix_support_groups_and_suffix_certificates": groups,
            "status": "EMPTY NECESSARY FIRST-TRIO SUPPORT" if not sequential[-1] else "NECESSARY SUPPORT PASSES"}


def controls(specs):
    literal = " "+"".join(FINNISH)+" A-a! \r\n B "
    assert [normalize(literal, p) for p in POLICIES] == [
        "".join(FINNISH)+"AAB", "".join(FINNISH)+" A A B", "AAOAAB", "AAO A A B"]
    for p in POLICIES:
        assert normalize_origins(literal, p)[0] == normalize(literal, p)
    rng = random.Random(831045046)
    tiny = 0
    toy_specs = [{"map_index": i, "reference": ["east1", 3], "other": list(other), "length": 1}
                 for i, other in enumerate((("east1", 4), ("west1", 3), ("west1", 5),
                                            ("east2", 3), ("east2", 5)))]
    for _ in range(120):
        text = "".join(rng.choice("ABC") for _ in range(13))
        domains = [[(i, text[i:i+n]) for i in range(len(text)-n+1)] for n in (5, 6, 7)]
        brute_initial = brute_filtered = 0
        for (_, a), (_, b), (_, c) in product(*domains):
            if c[3] != c[5] or not (a[:2] == b[:2] == c[:2] and len({a[2], b[2], c[2]}) == 3):
                continue
            brute_initial += 1
            direct = (a[3] == a[4] == b[3] == b[5] == c[3] == c[5])
            clips = dict(zip(NAMES, (a, b, c)))
            assert all(t["passes"] for t in suffix_tests(clips, toy_specs)) == direct
            brute_filtered += direct
        assert initial_pool(text, (5, 6, 7), 2, 3, 2, 1)[3] == brute_initial
        tiny += 1
    # Actual lengths/prefix/retained columns are calibrated on a synthetic
    # source. This is not guessed Eye plaintext. Entry actions are distinct.
    alphabet = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
    common = "".join(rng.choice(alphabet[:14]) for _ in range(24))
    words = {n: [rng.choice(alphabet[:14]) for _ in range(length)] for n, length in LENGTHS.items()}
    for n, branch in zip(NAMES, "XYZ"):
        words[n][:24] = common
        words[n][24] = branch
    block = "ABCDEFGH"
    entries = {"east1": [(39, "I"), (67, "J")], "west1": [(39, "K"), (69, "L")],
               "east2": [(44, "M"), (79, "N")]}
    for n, rows in entries.items():
        for entry, char in rows:
            words[n][entry] = char
            words[n][entry+1:entry+9] = block
    words = {n: "".join(word) for n, word in words.items()}
    assert all(t["passes"] for t in suffix_tests(words, specs))
    assert len({words[n][at] for n, rows in entries.items() for at, _ in rows}) == 6
    source = "".join(words[n] for n in NAMES)
    starts = dict(zip(NAMES, (0, 98, 200)))
    _, _, support, initial_count = initial_pool(source)
    assert any(start == starts["east2"] for start, _, _, _ in support)
    positive_counts = {}
    for policy in POLICIES:
        probe = assess_policy(source, policy, specs, [0, len(source)])
        positive_counts[policy] = probe["final_all_suffix_supported_offset_triples"]
        known_recovered = False
        for group in probe["all_initial_prefix_support_groups_and_suffix_certificates"]:
            refs = group["source_clip_refs"]
            for row in group["all_ordered_offset_triple_certificates"]:
                offsets = {n: refs[n][row[n+"_ref_index"]]["normalized_source_offset"] for n in NAMES}
                known_recovered |= row["passes_all_suffix_specs"] and offsets == starts
        assert known_recovered
    # Literal selected-rank cipher validates the exact common-prefix premise.
    rank_codes = dict(zip(" "+alphabet, [0]+list(range(33, 59))))
    deck = list(range(83)); rng.shuffle(deck)
    cipher = {}
    for n in NAMES:
        current = deck.copy(); cipher[n] = []
        for letter in words[n]:
            p = rank_codes[letter]
            cipher[n].append(current[p])
            current = current[p:]+current[:p]
            current[0], current[1] = current[1], current[0]
    assert all(cipher[a][:24] == cipher[b][:24] and cipher[a][24] != cipher[b][24]
               for a, b in (("east1", "west1"), ("east1", "east2"), ("west1", "east2")))
    return {"literal_unicode_and_origin_controls": True, "independent_cartesian_source_cases": tiny,
            "actual_three_body_lengths_offsets_positive": True, "planted_source_offsets": starts,
            "known_positive_initial_source_triples": initial_count, "all_40_retained_character_equalities_pass": True,
            "full_pipeline_known_source_assignment_recovered_under_all_four_policies": True,
            "full_pipeline_positive_final_counts": positive_counts,
            "six_omitted_entry_characters_are_distinct": True, "literal_injective_selected_rank_emissions": sum(LENGTHS.values()),
            "literal_common_reset_prefix24_then_three_way_branch_verified": True,
            "eye_plaintext_or_key_used": False, "all_passed": True}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / "results/whole_finnish_source_probe.json")
    args = parser.parse_args()
    raw = SOURCE.read_bytes()
    assert sha(raw) == SOURCE_SHA
    book = raw.decode("utf-8")
    bounds = marker_bounds(book)
    specs = load_eye_specs()
    checks = controls(specs)
    result = {
        "source": {"relative_path": SOURCE.relative_to(ROOT).as_posix(), "sha256": sha(raw), "bytes": len(raw),
                   "decoded_characters_with_original_newlines": len(book), "whole_archive_including_paratext": True,
                   "primary_text_url": "https://www.gutenberg.org/cache/epub/45046/pg45046.txt",
                   "primary_metadata_url": "https://www.gutenberg.org/ebooks/45046",
                   "provenance_limit": "Frozen archived edition; not a certified pre-Eye-era byte snapshot or author-selected key source"},
        "input_sha256": {p: sha((ROOT/p).read_bytes()) for p in INPUTS},
        "producer_sha256": sha(Path(__file__).read_bytes()),
        "frozen_normalizations": {"policies": list(POLICIES), "uppercasing": "Python Unicode uppercase",
                                  "retained_extra_codepoints": [197, 196, 214], "one_character_folds": ["A", "A", "O"],
                                  "spaces": "Every nonletter run becomes one space; leading/trailing runs omitted",
                                  "additional_unicode_normalization": None, "AE_OE_expansion": False},
        "requirements": {"body_lengths": LENGTHS, "east2_minimal_equal_slices": [[46, 53], [81, 88]],
                         "prefix_length": 24, "three_distinct_next_characters_at_index": 24,
                         "marker_separate": True, "indices": "Zero-based BODY character units"},
        "first_trio_suffix_specs": specs, "omitted_entry_columns": 1, "paired_character_columns": 40,
        "source_marker_decoded_character_bounds": bounds,
        "classification_scope": "Only metadata; body/paratext classification does not exclude source offsets",
        "normalized_origin_convention": "Each unit originates at a raw decoded character; collapsed space uses first nonletter of run",
        "controls": checks,
        "policies": [assess_policy(book, p, specs, bounds["body"]) for p in POLICIES],
        "premises": ["Every plaintext unit is one normalized character with one shared fixed injective rank map",
                     "Selected-rank emission with deterministic updates and a common body reset gives exact ciphertext/plaintext LCP equality",
                     "Registered one-entry-trim action equalities are interpreted as normalized character equalities"],
        "limits": ["Conditional finite source-pool rejection; no original source or cipher selection is proved",
                   "No full-entry equality or two-entry tail-specific policy is used",
                   "Other sources, framing, rewriting, translations, units, homophones or reset policies remain outside",
                   "No byte-equivalence, arbitrary GAK exclusion, Eye plaintext, key or reencryption claim"],
        "source_text_or_plaintext_exported": False,
    }
    assert all(p["final_all_suffix_supported_offset_triples"] == 0 for p in result["policies"])
    args.output.write_text(json.dumps(result, indent=2)+"\n", encoding="utf-8", newline="\n")
    print(json.dumps({"policies": [{k: p[k] for k in ("policy", "normalized_length", "east2_seven_character_repeat_count",
                                                   "initial_supported_ordered_offset_triples", "final_all_suffix_supported_offset_triples")}
                                    for p in result["policies"]], "all_zero_under_declared_premise": True}))


if __name__ == "__main__":
    main()
