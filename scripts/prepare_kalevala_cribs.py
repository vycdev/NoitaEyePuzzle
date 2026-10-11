"""Source-only preparation of the 100 previously selected Kalevala openings.
No Eye input, cipher, key recovery, old module execution or source download.
"""
import argparse
import hashlib
import json
import sys
import unicodedata as ud
from collections import Counter
from pathlib import Path

OUT = "results/kalevala_opening_cribs_20261011"
SCRIPT = "scripts/prepare_kalevala_cribs.py"
REG = "results/plaintext_alphabets_20261011/ALPHABETS.json"
SOC = "results/sourced_opening_cribs_20261011/COMPACT_PREFIXES.json"
POOL = "results/tier1_kalevala_opening_keys_20261010/generated/KEYS.json"
BOOKS = {
    "finnish_pg7000": ("data/reference_texts/kalevala_finnish_pg7000.txt", 658382,
                      "23e57fdc123b738f49e31a68ceef2b74b77a83baa0359ffd820f682905283631"),
    "english_pg5186": ("data/reference_texts/kalevala_english_pg5186.txt", 870311,
                       "e98322160b0161120f0d0ceda251ca7f12a38915d33db6d9517734f4489d6017"),
}
INPUTS = ["AGENTS.md", "notes/SOLVE_GOAL.md", "notes/IDEAS.md", "data/research-map.json",
          "notes/CRIB_ATTACK_PLAN.md", "notes/DECRYPTION_ASSUMPTIONS.md",
          "notes/PLAINTEXT_ALPHABETS.md", "notes/SOURCED_OPENING_CRIBS.md", REG, SOC,
          "results/sourced_opening_cribs_20261011/SOURCE_INSTANCES.json",
          "results/sourced_opening_cribs_20261011/INPUTS.json",
          "results/sourced_opening_cribs_20261011/RESULT.json",
          "data/reference_texts/kalevala_manifest.json", POOL] + [b[0] for b in BOOKS.values()]
PINNED = {REG: (78202, "1d3e180b00852c056a314abb6431c407e4e3c6ff82cda9723c124fa0538e80f0"),
          POOL: (294340, "fe5fd552a2f4598adac0d55f72d9f4951c13c004460541d3d0f3b2ed6c96162d")}
GROUPS = [("G24", "A", 24), ("G20", "B", 20)]
CASES = ["ORIGINAL_NFC_QUOTE", "NFC_UPPERCASE_NFC_HYPOTHESIS"]


def sha(b):
    return hashlib.sha256(b).hexdigest()


def pin(b, path):
    return {"path": path, "bytes": len(b), "sha256": sha(b),
            "canonical_LF_sha256": sha(b.replace(b"\r\n", b"\n"))}


def save(p, obj, compact=False):
    s = json.dumps(obj, ensure_ascii=False, indent=None if compact else 2,
                   separators=(",", ":") if compact else None) + "\n"
    p.write_bytes(s.encode("utf-8"))


def spelling(raw, case):
    # Only outer ASCII space/tab layout is removed; interior bytes are retained.
    s = ud.normalize("NFC", raw.strip(" \t"))
    return s if case == CASES[0] else ud.normalize("NFC", s.upper())


def prefix(raw, case, capacity):
    return spelling(raw, case)[:capacity]


def controls():
    fixtures = [
        (" \t ", CASES[0], 24, ""),
        ("\t  Aa  bb, ! \t", CASES[0], 24, "Aa  bb, !"),
        ("\t  Aa  bb, ! \t", CASES[1], 24, "AA  BB, !"),
        (" A\u0308a\u0308, ", CASES[0], 2, "\u00c4\u00e4"),
        (" \u00dfab ", CASES[1], 2, "SS"),
        ("\u00a0x\u00a0", CASES[0], 24, "\u00a0x\u00a0"),
        ("x" * 25, CASES[0], 24, "x" * 24),
        ("x" * 21, CASES[0], 20, "x" * 20),
        ("x" * 20, CASES[0], 20, "x" * 20),
    ]
    for raw, case, capacity, expected in fixtures:
        assert prefix(raw, case, capacity) == expected
        assert len(prefix(raw, case, capacity)) == min(capacity, len(spelling(raw, case)))
    assert sha("\u00c4".encode("utf-8")) != sha("A\u0308".encode("utf-8"))
    return {"status": "PASS", "fixtures": [{"raw": r, "case": c, "capacity": n,
            "expected": e} for r, c, n, e in fixtures], "case_before_prefix": True,
            "empty_supported_by_helper_but_no_actual_empty_opening": True,
            "interior_space_punctuation_preserved": True, "cipher_controls": 0}


def prior_hypotheses(raw):
    soc = json.loads(raw[SOC])["cribs"]
    assert len(soc) == 38
    generated = []
    for line in raw["notes/CRIB_ATTACK_PLAN.md"].decode("utf-8").splitlines():
        fields = [q.strip() for q in line.split("|")]
        if len(fields) == 7 and fields[1] in ["G%02d" % i for i in range(1, 9)]:
            assert len(fields[3]) == int(fields[4]) and fields[5] == "GENERATED GUESS"
            generated.append({"id": fields[1], "text": fields[3]})
    assert [q["id"] for q in generated] == ["G%02d" % i for i in range(1, 9)]
    prior = {}
    for provenance, records in [("SOURCE", soc), ("GENERATED_GUESS", generated)]:
        for record in records:
            for group, _, capacity in GROUPS:
                prior.setdefault((group, record["text"]), []).append(
                    {"crib_id": record["id"], "provenance": provenance,
                     "over_shared_capacity": len(record["text"]) > capacity})
    return prior


def line_table(data):
    lines = data.splitlines(keepends=True)
    offsets, cursor = [], 0
    for line in lines:
        offsets.append(cursor)
        cursor += len(line)
    assert cursor == len(data)
    return lines, offsets


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--root", default=".")
    ap.add_argument("--input-root", default=".")
    ap.add_argument("--out", default=OUT)
    args = ap.parse_args()
    root, source_root = Path(args.root).resolve(), Path(args.input_root).resolve()
    out = (root / args.out).resolve()
    assert out.is_relative_to(root / "results") and not out.exists(), "fresh destination required"
    executed = (root / SCRIPT).read_bytes()
    raw = {name: (source_root / name).read_bytes() for name in INPUTS}
    for name, (size, digest) in PINNED.items():
        assert len(raw[name]) == size and sha(raw[name]) == digest
    assert sha(raw[SOC]) == "ae204ee096a17b2f1dd6d189760c31eae837aacc689a95c27aa9c2d198692298"
    check = controls()
    manifest = json.loads(raw["data/reference_texts/kalevala_manifest.json"])
    book_meta = {b["path"]: b for b in manifest}
    pool = json.loads(raw[POOL])
    openings = pool["openings"]
    assert len(openings) == 100
    tables = {}
    for edition, (name, size, digest) in BOOKS.items():
        assert len(raw[name]) == size and sha(raw[name]) == digest
        assert book_meta[name]["sha256"] == digest and book_meta[name]["size_bytes"] == size
        assert pool["books"][edition]["source"]["sha256"] == digest
        subset = [o for o in openings if o["edition"] == edition]
        assert [o["runo"] for o in subset] == list(range(1, 51))
        tables[edition] = line_table(raw[name])
    assert openings[0]["literal"] == "Mieleni minun tekevi,"
    registry = json.loads(raw[REG])
    alphabets = registry["alphabets"]
    assert len(alphabets) == 29 and registry["distinct_membership_count"] == 13
    memberships = {}
    for i, a in enumerate(alphabets, 1):
        assert a["id"] == "P83-%03d" % i
        assert len(a["characters"]) == len(set(a["characters"])) == 83
        assert sha(a["characters"].encode("utf-8")) == a["UTF8_sha256"]
        assert ["U+%04X" % ord(c) for c in a["characters"]] == a["codepoints"]
        members = set(a["characters"])
        if a["membership_id"] in memberships:
            assert memberships[a["membership_id"]] == members
        memberships[a["membership_id"]] = members
    prior = prior_hypotheses(raw)
    instances, hypotheses, by_pair = [], [], {}
    counts = Counter()
    for opening in openings:
        edition = opening["edition"]
        book_path = BOOKS[edition][0]
        lines, offsets = tables[edition]
        h, v = opening["heading_line"] - 1, opening["verse_line"] - 1
        assert 0 <= h < v < len(lines)
        assert offsets[h] == opening["heading_byte_offset"]
        assert offsets[v] == opening["verse_byte_offset"]
        raw_heading = lines[h].decode("utf-8").rstrip("\r\n")
        raw_verse = lines[v].decode("utf-8").rstrip("\r\n")
        assert raw_heading.strip(" \t") == opening["heading"]
        assert raw_verse == opening["raw_verse_line"]
        assert raw_verse.strip(" \t") == opening["literal"]
        assert pool["books"][edition]["start_envelope_line"] < h + 1 < v + 1 < pool["books"][edition]["end_envelope_line"]
        between = [{"line": t + 1, "byte_offset": offsets[t],
                    "raw_line": lines[t].decode("utf-8").rstrip("\r\n")}
                   for t in range(h + 1, v)]
        title_lines = [q["raw_line"].strip(" \t") for q in between if q["raw_line"].strip(" \t")]
        assert title_lines == ([] if opening["title"] is None else [opening["title"]])
        counts["validated_openings"] += 1
        counts["validated_heading_origins"] += 1
        counts["validated_verse_origins"] += 1
        counts["opening_edition_" + edition] += 1
        for case in CASES:
            text = spelling(raw_verse, case)
            assert text
            iid = "KOI%03d" % (len(instances) + 1)
            source = book_meta[book_path]
            instance = {"id": iid, **opening, "historical_key_id_is_locator_only": True,
                        "case": case, "provenance": "ORIGINAL_SOURCE_QUOTE_NFC" if case == CASES[0]
                        else "CAPITALIZATION_PLAINTEXT_HYPOTHESIS",
                        "full_spelling": text, "full_length_codepoints": len(text),
                        "full_UTF8_sha256": sha(text.encode("utf-8")),
                        "raw_heading_line": raw_heading,
                        "heading_byte_range_including_linebreak": [offsets[h], offsets[h] + len(lines[h])],
                        "verse_byte_range_including_linebreak": [offsets[v], offsets[v] + len(lines[v])],
                        "verse_line_bytes_sha256": sha(lines[v]),
                        "raw_verse_UTF8_sha256": sha(raw_verse.encode("utf-8")),
                        "intervening_source_lines": between, "edition_source": source,
                        "author_selected_source_established": False, "prefixes": []}
            for group, name, capacity in GROUPS:
                head = text[:capacity]
                identity = (group, head)
                if identity not in by_pair:
                    pid = "KOC%03d" % (len(hypotheses) + 1)
                    missing = {mid: sorted({c for c in head if c not in members}, key=ord)
                               for mid, members in memberships.items()}
                    hypothesis = {"id": pid, "group": group, "group_name": name,
                                  "capacity": capacity, "text": head,
                                  "length_codepoints": len(head),
                                  "codepoints": ["U+%04X" % ord(c) for c in head],
                                  "UTF8_sha256": sha(head.encode("utf-8")),
                                  "source_instance_ids": [], "case_aliases": [],
                                  "prior_exact_group_text_aliases": prior.get(identity, []),
                                  "duplicate_prior_hypothesis": identity in prior,
                                  "eligible_alphabet_ids": [a["id"] for a in alphabets
                                                            if not missing[a["membership_id"]]],
                                  "unsupported_by_membership": {m: cs for m, cs in missing.items() if cs}}
                    by_pair[identity] = hypothesis
                    hypotheses.append(hypothesis)
                hypothesis = by_pair[identity]
                hypothesis["source_instance_ids"].append(iid)
                if case not in hypothesis["case_aliases"]:
                    hypothesis["case_aliases"].append(case)
                shortened = len(text) > capacity
                instance["prefixes"].append({"group": group, "crib_id": hypothesis["id"],
                                             "length_codepoints": len(head), "shortened": shortened})
                counts["source_group_instances"] += 1
                counts[group + "_source_instances"] += 1
                counts[group + ("_shortened_instances" if shortened else "_full_line_instances")] += 1
                counts[case + "_source_group_instances"] += 1
            instances.append(instance)
    diagnostics, coverage = [], []
    for a in alphabets:
        order = {ch: t for t, ch in enumerate(a["characters"])}
        covered = Counter()
        for h in hypotheses:
            missing = [{"index": t, "character": c, "codepoint": "U+%04X" % ord(c)}
                       for t, c in enumerate(h["text"]) if c not in order]
            eligible = not missing
            assert eligible == (a["id"] in h["eligible_alphabet_ids"])
            diagnostics.append({"alphabet_id": a["id"], "crib_id": h["id"],
                                "eligible": eligible, "missing_positions": missing,
                                "plaintext_indices_in_fixed_order": [order[c] for c in h["text"]] if eligible else None})
            covered["eligible_hypotheses"] += eligible
            covered[h["group"] + "_eligible_hypotheses"] += eligible
            covered["eligible_source_group_instances"] += len(h["source_instance_ids"]) if eligible else 0
        coverage.append({"alphabet_id": a["id"], "membership_id": a["membership_id"],
                         "ordering": a["ordering"], "inventory_UTF8_sha256": a["UTF8_sha256"], **covered})
    counts.update({"case_source_instances": len(instances), "distinct_group_text_hypotheses": len(hypotheses),
                   "exact_group_text_alias_instances": 400 - len(hypotheses),
                   "prior_exact_duplicate_hypotheses": sum(h["duplicate_prior_hypothesis"] for h in hypotheses),
                   "ordered_alphabets": 29, "memberships": 13,
                   "alphabet_hypothesis_checks": len(diagnostics),
                   "eligible_alphabet_hypothesis_pairs": sum(d["eligible"] for d in diagnostics),
                   "Eye_inputs": 0, "cipher_trials": 0, "key_derivations": 0,
                   "plaintext_decodings": 0, "new_supplied_word_pairs": 0, "SIGNAL": 0})
    for group, _, _ in GROUPS:
        counts[group + "_distinct_hypotheses"] = sum(h["group"] == group for h in hypotheses)
    protocol = {"selection": "all100 unchanged prior openings,50 Finnish+50 English,runos1..50",
                "original": "remove only outer ASCII SPACE/TAB layout, then NFC; retain interior spaces/punctuation",
                "uppercase": "separate NFC(original.upper()) hypothesis; case transform before prefix",
                "prefix": "first min(full spelling length,24) codepoints for G24/A;20 for G20/B",
                "dedup": "exact(group,text), retaining every source and capitalization alias",
                "prior_duplicate_check": "exact group/text versus38SOC+8existingGEN, no cipher calculation",
                "source_choice": "neither edition/opening authenticated as developer choice; authorship unknown",
                "contents": "reuse pinned original100-opening selection; English50 contents entries previously excluded",
                "support": "29fixed orders unchanged; no space/punctuation repair or alphabet tuning",
                "diagnostics": "compact unsupported characters per13 memberships; exact per29order position/rank diagnostics in generated",
                "execution": "source-only; zeroEye/cipher/key/decryption/scorer/null/review/freeze/map/newfetch"}
    out.mkdir(parents=True)
    g = out / "generated"
    g.mkdir()
    (out / ".gitignore").write_bytes(b"generated/\n")
    source_pins = []
    for index, name in enumerate(INPUTS):
        relative = "generated/INPUT_%02d_%s" % (index, Path(name).name)
        (out / relative).write_bytes(raw[name])
        source_pins.append({"input_path": name, "snapshot": relative, "pin": pin(raw[name], name)})
    (g / "EXECUTED_SOURCE.py").write_bytes(executed)
    save(g / "ALPHABET_DIAGNOSTICS.json", diagnostics, True)
    save(out / "CONTROLS.json", check)
    save(out / "COMPACT_PREFIXES.json", {"schema": "kalevala_opening_crib_packet_v1",
         "status": "READY_SOURCE_PACKET_NOT_SIGNAL", "assumptions": protocol,
         "alphabet_registry_pin": pin(raw[REG], REG), "counts": dict(counts),
         "membership_to_ordered_ids": {m: [a["id"] for a in alphabets if a["membership_id"] == m] for m in memberships},
         "alphabet_coverage": coverage, "cribs": hypotheses}, True)
    save(out / "SOURCE_INSTANCES.json", {"schema": "kalevala_opening_crib_origins_v1",
         "assumptions": protocol, "book_sources": manifest, "source_instances": instances}, True)
    command = "python %s --root . --input-root . --out results/kalevala_opening_cribs_FRESH_REGEN" % SCRIPT
    save(out / "INPUTS.json", {"schema": "kalevala_opening_crib_inputs_v1", "assumptions": protocol,
         "input_allowlist_and_pins": source_pins, "executed_source": pin(executed, SCRIPT),
         "dependencies": {"Python": sys.version, "Unicode": ud.unidata_version, "modules": "standard library only"},
         "seeds": [], "Eye_access": False, "regeneration": command,
         "restoration": "Restore exact pinned inputs at listed paths; all snapshots retained; no network/oldscript execution.",
         "owned_paths": [SCRIPT, out.relative_to(root).as_posix() + "/"]})
    generated_manifest = [pin(p.read_bytes(), p.relative_to(out).as_posix()) for p in sorted(g.iterdir())]
    compact_names = ["COMPACT_PREFIXES.json", "SOURCE_INSTANCES.json", "CONTROLS.json", "INPUTS.json"]
    assert all((out / n).stat().st_size < 1048576 for n in compact_names)
    save(out / "RESULT.json", {"schema": "kalevala_opening_crib_result_v1", "status": "READY_SOURCE_PACKET_NOT_SIGNAL",
         "is_SIGNAL": False, "counts": dict(counts), "controls": "PASS", "origin_checks": "100/100 byte/line/heading/verse/title",
         "executed_source": pin(executed, SCRIPT), "regeneration": command,
         "compact_pins": [pin((out / n).read_bytes(), n) for n in compact_names], "generated_manifest": generated_manifest,
         "limits": protocol, "editing": "complete; source-only handoff; no later cipher execution authorized here"})
    assert (root / SCRIPT).read_bytes() == executed
    print(json.dumps({"status": "READY_SOURCE_PACKET_NOT_SIGNAL", "counts": dict(counts),
                      "source": pin(executed, SCRIPT)}, ensure_ascii=False))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
