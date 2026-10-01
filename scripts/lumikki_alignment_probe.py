"""Finite corrected-entry Lumikki source test over frozen public-domain text.

No catalog scan, source ranking, Cessation walk, Eye key search or old-file edit.
Source boundaries and normalization policies are literal constants, not fitted.
"""
from __future__ import annotations

import argparse
from collections import defaultdict
from itertools import product
import json
from pathlib import Path
import random
import re

import lore_crib_probe as old

ROOT = Path(__file__).resolve().parents[1]
PIN = "0ba8ca9ed4660d74f68abafa3e4743935222e885"
SOURCE_URL = "https://www.gutenberg.org/cache/epub/45046/pg45046.txt"
SOURCE_SHA256 = "b386d3d4aefce523a7e35f6401dce9441b0c4825234516b0d1bbeb3b2ab6bab2"
POLICIES = ("finnish_letters", "finnish_spaces", "folded_ascii_letters", "folded_ascii_spaces")
TITLE_BOUNDARIES = ("title_included", "title_excluded")
START_RE = r"(?m)^Lumikki\.\s*$"
END_RE = r"(?m)^28\.\s*$"
# Retrieved and hashed in the preparatory read-only source audit. These files
# describe the old proof; no code from them is executed by the new source test.
PRIOR_DIGESTS = {
    "scripts/search_lumikki_source.py": "984771d0dc1165f27ed7e6990e9d9ddcaccd9b3f354f8fa74af959db74086583",
    "src/eye_mystery/source_fingerprints.py": "4caef82fb3083bdb019f15063a55ecba8970a0ab73a839a8e76bfef42f45b1b5",
    "src/eye_mystery/source_message_tree.py": "dfbf6df9bca8719e1359f4e25e29046635fd5bff8f5357739d692da6e0c6bde6",
    "docs/research-log.md": "478b62fe48af851064c3430c920a42ad3c195e28181d5cd4c1325f118bb523e5",
}


def boundaries(book):
    heading = re.search(START_RE, book)
    if heading is None:
        raise ValueError("literal Lumikki heading missing")
    following = re.search(END_RE, book[heading.end():])
    if following is None:
        raise ValueError("literal next story 28 heading missing")
    end = heading.end() + following.start()
    return {"title_included": (heading.start(), end), "title_excluded": (heading.end(), end)}


def normalize(text, policy):
    assert policy in POLICIES
    text = text.upper()
    if policy.startswith("folded"):
        text = text.translate(str.maketrans({"Å": "A", "Ä": "A", "Ö": "O"}))
        letters = "A-Z"
    else:
        letters = "A-ZÅÄÖ"
    if policy.endswith("letters"):
        return "".join(re.findall(f"[{letters}]", text))
    return " ".join(re.sub(f"[^{letters}]+", " ", text).split())


def retained_first_family(bodies, specs, omitted):
    rows = [s for s in specs if s["family"] == "first_group_core"]
    assert [s["map_index"] for s in rows] == [0, 1, 2, 3, 4]
    assert all(s["length"] == 9 for s in rows)
    equations = []
    for s in rows:
        (a, aa), (b, bb) = s["reference"], s["other"]
        equations.extend(((a, aa+j), (b, bb+j)) for j in range(omitted, s["length"]))
    # Derive the required self-repeats from the equality graph, not from the old
    # 18/30,18/35,nested9 source-fingerprint script.
    parent = {}
    def find(x):
        parent.setdefault(x, x)
        if parent[x] != x:
            parent[x] = find(parent[x])
        return parent[x]
    for a, b in equations:
        parent[find(b)] = find(a)
    names = ("east1", "west1", "east2")
    width = 9-omitted
    grouped = defaultdict(list)
    for event in parent:
        grouped[find(event)].append(event)
    components = sorted([sorted(c) for c in grouped.values()])
    assert len(components) == width and all(len(c) == 6 for c in components)
    requirements = {}
    for name in names:
        starts = sorted(t for n, t in components[0] if n == name)
        assert len(starts) == 2
        for j in range(width):
            assert find((name, starts[0]+j)) == find((names[0], rows[0]["reference"][1]+omitted+j))
            assert find((name, starts[1]+j)) == find((name, starts[0]+j))
        requirements[name] = {"body_length": len(bodies[name]), "first_body_offset": starts[0],
                              "second_body_offset": starts[1], "gap": starts[1]-starts[0], "repeat_length": width}
    return requirements, {"source_map_indices": [s["map_index"] for s in rows],
                          "retained_relative_columns": list(range(omitted, 9)),
                          "literal_character_equalities": [[list(a), list(b)] for a, b in equations],
                          "equivalence_components": components,
                          "remaining_full_policy_equalities_used": 0}


def source_support(text, requirements):
    per_message = {}
    for name, row in requirements.items():
        length, at, gap, width = (row[k] for k in ("body_length", "first_body_offset", "gap", "repeat_length"))
        found = defaultdict(list)
        for clip_start in range(max(0, len(text)-length+1)):
            p = clip_start+at
            block = text[p:p+width]
            if block == text[p+gap:p+gap+width]:
                found[block].append(clip_start)
        per_message[name] = found
    shared = sorted(set.intersection(*(set(x) for x in per_message.values())))
    joint_count = sum(product_count([len(per_message[n][block]) for n in requirements]) for block in shared)
    return per_message, shared, joint_count


def product_count(values):
    out = 1
    for value in values:
        out *= value
    return out


def public_support(text, requirements):
    by_name, shared, count = source_support(text, requirements)
    groups = [{"shared_repeat_sha256": old.sha(block.encode("utf-8")),
               "per_message_clip_offsets": {n: by_name[n][block] for n in requirements},
               "supported_triples": product_count([len(by_name[n][block]) for n in requirements])} for block in shared]
    # All individually surviving offsets remain replayable even if no shared
    # block survives. Public output never prints a story phrase.
    return {"requirements": requirements,
            "individual_valid_body_clip_counts": {n: sum(map(len, d.values())) for n, d in by_name.items()},
            "individual_distinct_repeat_blocks": {n: len(d) for n, d in by_name.items()},
            "individual_all_survivor_refs": {n: [{"normalized_clip_offset": pos,
                                                     "normalized_end_exclusive": pos+requirements[n]["body_length"],
                                                     "clip_sha256": old.sha(text[pos:pos+requirements[n]["body_length"]].encode("utf-8")),
                                                     "shared_repeat_sha256": old.sha(block.encode("utf-8"))}
                                                   for block in sorted(d) for pos in d[block]] for n, d in by_name.items()},
            "shared_repeat_block_count": len(shared), "exact_supported_first_trio_clip_assignments": count,
            "all_shared_repeat_groups": groups,
            "status": "EMPTY NECESSARY FIRST-TRIO SUPPORT" if count == 0 else "NECESSARY SUPPORT PASSES; NO SOURCE IDENTIFICATION OR DECODER"}


def controls(requirements):
    rng = random.Random(83145046)
    checked = 0
    for _ in range(120):
        text = "".join(rng.choice("ABC") for _ in range(21))
        req = {n: {"body_length": length, "first_body_offset": 1, "second_body_offset": 1+gap,
                   "gap": gap, "repeat_length": 2} for n, length, gap in (("a", 7, 2), ("b", 8, 3), ("c", 9, 4))}
        domains = {n: [(p, text[p:p+r["body_length"]]) for p in range(len(text)-r["body_length"]+1)] for n, r in req.items()}
        brute = 0
        for (pa, a), (pb, b), (pc, c) in product(domains["a"], domains["b"], domains["c"]):
            blocks = [clip[1:3] for clip in (a, b, c)]
            if len(set(blocks)) != 1:
                continue
            if all(clip[1:3] == clip[1+r["gap"]:3+r["gap"]] for clip, r in zip((a, b, c), req.values())):
                brute += 1
        assert source_support(text, req)[2] == brute
        checked += 1
    fragments, offsets = [], {}
    block = "ABCDEFGH"[:next(iter(requirements.values()))["repeat_length"]]
    for name, row in requirements.items():
        text = [rng.choice("IJKLMNOPQRSTUVWXYZ") for _ in range(row["body_length"])]
        for at in (row["first_body_offset"], row["second_body_offset"]):
            text[at:at+len(block)] = block
        offsets[name] = sum(map(len, fragments))
        fragments.append("".join(text))
    text = "".join(fragments)
    found, shared, total = source_support(text, requirements)
    assert block in shared and all(offsets[n] in found[n][block] for n in requirements) and total >= 1
    literal = " ÅÄÖ A-a! \n B "
    assert [normalize(literal, p) for p in POLICIES] == ["ÅÄÖAAB", "ÅÄÖ A A B", "AAOAAB", "AAO A A B"]
    return {"seed": 83145046, "independent_cartesian_clip_triple_cases": checked,
            "actual_body_lengths_offsets_positive": True,
            "planted_known_source_offsets": offsets, "known_positive_assignments_recovered": True,
            "literal_normalizations_passed": True, "all_passed": True}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=ROOT / "data/raw/gutenberg_45046_finnish.txt")
    args = parser.parse_args()
    raw = args.source.read_bytes()
    if old.sha(raw) != SOURCE_SHA256:
        raise ValueError("source bytes differ from the frozen Gutenberg edition SHA256")
    book = raw.decode("utf-8-sig")
    spans = boundaries(book)
    bodies, specs, prefix, inputs = old.load_eye()
    requirements, graph = retained_first_family(bodies, specs, 2)
    requirements191, graph191 = retained_first_family(bodies, specs, 1)
    control = controls(requirements)
    policies = []
    for boundary in TITLE_BOUNDARIES:
        start, end = spans[boundary]
        story = book[start:end]
        for policy in POLICIES:
            text = normalize(story, policy)
            support = public_support(text, requirements)
            e2_count = support["individual_valid_body_clip_counts"]["east2"]
            policies.append({"title_boundary": boundary, "normalization": policy,
                             "normalized_characters": len(text), "normalized_sha256": old.sha(text.encode("utf-8")),
                             "retained177_first_family_support": support,
                             "minimal_east2_certificate": {
                                 "all_valid_length117_clip_offsets_inclusive": [0, len(text)-117],
                                 "all_valid_length117_clips_examined": max(0, len(text)-117+1),
                                 "clips_satisfying_body46_52_equals_body81_87": e2_count,
                                 "support_empty": e2_count == 0,
                                 "conclusion": "This single derived self-equality has no candidate, so the full177 character premise has none." if e2_count == 0 else "Minimal self-equality has necessary support; no full assignment claimed."},
                             "separate191_first_family_support": public_support(text, requirements191)})
    prior = [{"url": f"https://raw.githubusercontent.com/mvelzel/eye-vibe/{PIN}/{name}", "sha256": value}
             for name, value in PRIOR_DIGESTS.items()]
    result = {"status": "FINITE CORRECTED-ENTRY SOURCE SUPPORT ASSESSMENT; NO EYE PLAINTEXT OR KEY",
              "primary_source": {"url": SOURCE_URL, "ebook_metadata_url": "https://www.gutenberg.org/ebooks/45046",
                                 "archived_relative_path": args.source.relative_to(ROOT).as_posix() if args.source.is_relative_to(ROOT) else str(args.source),
                                 "bytes": len(raw), "sha256": old.sha(raw), "title": "Koti-satuja Lapsille ja Nuorisolle",
                                 "authors": ["Jacob Grimm", "Wilhelm Grimm"], "Finnish_translator": "J. A. Hahnsson",
                                 "translation_publication_year": 1876, "Gutenberg_release_date": "2014-03-01",
                                 "Gutenberg_last_update_date": "2024-10-24", "Gutenberg_copyright_status": "Public domain in the USA",
                                 "provenance_limit": "Current downloaded public edition, not a certified 2014 byte snapshot or evidence of Eye author's use."},
              "prior_primary_audit_files": prior,
              "prior_audit_metadata_scope": "Preparatory HTTP GET/read/hash audit of four explicitly named pinned files; not executed or a dependency of new count regeneration.",
              "prior_proof_audit": {"full_entry_fingerprint": "Full 18-character repeats at gaps30/35 and nested9 at gap28 include unsupported entry columns relative to the retained177 policy; their zero count does not by itself exclude the weaker7-character premise.",
                                    "tree_only_proof": "Exact lengths and source fragment prefix tree use no motif entry columns and remain intact under selected-rank/injective-character-map/common-reset/deterministic-update premise. Old candidate pool is lines, punctuation-ended sentences, and blank-line paragraphs normalized to length90..145; not all excerpts.",
                                    "exact_supporting_report": f"https://github.com/mvelzel/eye-vibe/blob/{PIN}/docs/research-log.md#the-lumikki-storage-word-lead"},
              "frozen_boundaries": {"heading_regex": START_RE, "next_story_regex": END_RE,
                                    "decoded_book_character_spans": {n: list(v) for n, v in spans.items()},
                                    "rule": "Exactly the old heading-to-before28 extraction, with separate title-included and title-excluded variants; chapter27 heading excluded, no adjacent tale/title concatenation."},
              "frozen_normalization_rules": {"finnish_letters": "Unicode uppercase; retain A-Z Å Ä Ö only",
                                              "finnish_spaces": "Unicode uppercase; each nonletter run becomes one space; collapse/strip; preserve Å Ä Ö",
                                              "folded_ascii_letters": "Unicode uppercase; Å→A Ä→A Ö→O; retain A-Z only",
                                              "folded_ascii_spaces": "Unicode uppercase; Å→A Ä→A Ö→O; each non-A-Z run becomes one space; collapse/strip"},
              "selection": "Every exact-body-length contiguous excerpt of one normalized frozen story stream, at every valid offset; no phrase ranking, rewriting, padding or key fitting.",
              "eye_inputs": inputs, "retained177_graph_derivation": graph,
              "imported_tracked_helper": {"path": "scripts/lore_crib_probe.py", "sha256": old.sha((ROOT / "scripts/lore_crib_probe.py").read_bytes()),
                                          "scope": "Tracked canonical Eye context loading/hash helpers only; no installed game or historical research helper is read or executed."},
              "minimal_east2_equality_derivation": {
                  "body_length": 117, "first_body_offsets": [46, 52], "second_body_offsets": [81, 87],
                  "seven_transitive_paths": [{"left": ["east2", 46+j], "via": ["east1", 41+j],
                                              "right": ["east2", 81+j],
                                              "registered_map_column_edges": [[3, 2+j], [4, 2+j]]} for j in range(7)],
                  "registered_character_equalities_required": 14,
                  "prefix_or_initial_state_equalities_required": 0,
                  "scope": "Necessary consequence of map3/map4 relative columns2..8 only, not an independent factual plaintext identification."},
              "separate191_graph_derivation": graph191,
              "policy177_premise": "Only normalized-character equality at first_group_core retained relative columns2..8, a subset of the177 conditional character equalities. Ciphertext isomorphs alone do not establish plaintext equality; no deck, codebook, initial/reset state, or copied-prefix assumption used.",
              "policy191_premise": "Separate stronger interpretation using relative columns1..8, a subset of191 conditional character equalities; model-specific one-anchor timing is not asserted for all ciphers.",
              "policies": policies, "controls": control,
              "limits": ["Source/support failure concerns only the frozen public Finnish edition and specified normalizations/framing.",
                         "Nonempty necessary first-family support is not a joint all177/all191 assignment, source identification or decryption.",
                         "The Lumikki CRC-32/BZIP2 halfword association is retrospective, not an independently specified source/key selector.",
                         "No prefix assumption is used in the new source counts; the archived fragment prefix-tree rejection is described separately.",
                         "No Cessation walks, corpus refresh, broad catalog scan, source manifest/shared pipeline edits or Eye key solver."],
              "public_output_policy": "Frozen primary text is archived with public-domain provenance; clips remain in memory. Export only source metadata, exact offsets, hashes, counts and synthetic controls.",
              "offline_regeneration": "Default archived source SHA256 required; tracked canonical Eye messages/context registry are inputs. No network, ignored cache, installed game or prior Lumikki-output dependency."}
    path = ROOT / "results/lumikki_alignment_probe.json"
    path.write_text(json.dumps(result, indent=2)+"\n", encoding="utf-8", newline="\n")
    print(json.dumps({"source_sha256": old.sha(raw),
                      "policies": [{"boundary": p["title_boundary"], "normalization": p["normalization"], "n": p["normalized_characters"],
                                    "support177": p["retained177_first_family_support"]["exact_supported_first_trio_clip_assignments"],
                                    "support191": p["separate191_first_family_support"]["exact_supported_first_trio_clip_assignments"]} for p in policies],
                      "result_sha256": old.sha(path.read_bytes())}, indent=2))


if __name__ == "__main__":
    main()
