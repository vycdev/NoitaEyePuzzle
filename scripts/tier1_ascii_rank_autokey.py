"""Eight literal keywords, fixed ord-minus32 additive autokey83 increments.

EN26/FI29 uppercase stripped-text inventories; no space/punctuation/case menu.
Full cipher state is consumed before displaying/scoring only suffix16.
The exact historical m1 witness precludes EN26 in retained body interiors;
those choices are skipped before literal decoding, not re-tested with keywords.
"""
from __future__ import annotations

import argparse
import ast
from collections import Counter
import hashlib
import itertools
import json
import math
from pathlib import Path
import re
import time
import unicodedata

ROOT = Path(r"C:\Users\Vycto\Documents\GitHub\NoitaEyePuzzle")
WORK = Path(__file__).resolve().parents[1]
OUT = WORK / "results/tier1_ascii_rank_autokey_20261010"
KEYS = ROOT / "results/tier1_keyword_autokey_20261010/generated/KEYS.json"
KEY_SHA = "40e8bdd6b3aa404a1572742406e338d33f36b93cee3d68448582afd95568b835"
ALPHABET_SCRIPT = ROOT / "scripts/tier1_keyword_autokey.py"
ALPHABET_SHA = "67d838c37ec81dbc1e86c01e87e97c9c311d3eaa3131d3b908954d20768e5817"
LANG_SCRIPT = ROOT / "scripts/tier1_game_autokey_language_inspection.py"
LANG_INPUTS = ROOT / "results/tier1_game_autokey_language_inspection_20261010/INPUTS.json"
LANG_RESULT = ROOT / "results/tier1_game_autokey_language_inspection_20261010/RESULT.json"
INVENTORIES = ("ABCDEFGHIJKLMNOPQRSTUVWXYZ", "ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ")
KINDS = ("numeric_mixed", "stable_columnar")
MENU = tuple(itertools.product(range(2), KINDS, (1, -1)))
FAMILY = "one-key ASCII/Finnish-codepoint-rank ciphertext-autokey83"
UNKNOWN = "\ufffd"
READ_ROOT = ("AGENTS.md", "notes/SOLVE_GOAL.md", "notes/IDEAS.md", "data/research-map.json",
             "notes/PLAINTEXT_DIFFERENCE_WHOLEWORD.md", "data/derived/messages.json",
             "notes/MODULAR_SHUFFLE_EDGES.md", "notes/MODULAR_SHUFFLE_M50_FULL_KEY.md",
             "results/modular_shuffle_edge_certificate.json",
             "scripts/tier1_keyword_autokey.py", "results/tier1_keyword_autokey_20261010/INPUTS.json",
             "results/tier1_keyword_autokey_20261010/RESULT.json",
             "scripts/tier1_game_autokey_language_inspection.py",
             "results/tier1_game_autokey_language_inspection_20261010/INPUTS.json",
             "results/tier1_game_autokey_language_inspection_20261010/RESULT.json",
             "data/reference_texts/kalevala_manifest.json", "data/reference_texts/kalevala_finnish_pg7000.txt",
             "data/reference_texts/kalevala_english_pg5186.txt",
             "results/tier1_keyword_autokey_20261010/generated/KEYS.json")
REGENERATE = ('python scripts/tier1_ascii_rank_autokey.py --run; '
              'inspect generated/SELECTED_BODY_TRANSCRIPTS.json; '
              'python scripts/tier1_ascii_rank_autokey.py --finalize --assessment NOTHING')


def sha(data):
    return hashlib.sha256(data).hexdigest()


def receipt(path):
    data = path.read_bytes()
    return {"path": str(path), "bytes": len(data), "sha256": sha(data),
            "normalized_utf8_lf_sha256": sha(data.replace(b"\r\n", b"\n"))}


def write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def guarded(path, functions, constants=()):
    nodes = []
    for node in ast.parse(path.read_text(encoding="utf-8")).body:
        if isinstance(node, ast.FunctionDef) and node.name in functions:
            nodes.append(node)
        elif isinstance(node, ast.Assign):
            names = {n.id for target in node.targets for n in ast.walk(target) if isinstance(n, ast.Name)}
            if names and names <= set(constants):
                nodes.append(node)
    assert {n.name for n in nodes if isinstance(n, ast.FunctionDef)} == set(functions)
    ns = {"Counter": Counter, "math": math, "hashlib": hashlib, "json": json,
          "unicodedata": unicodedata, "re": re}
    exec(compile(ast.Module(body=nodes, type_ignores=[]), str(path), "exec"), ns)
    assert set(constants) <= ns.keys()
    return ns


def encode_codes(codes, sigma, sign, previous_rank=0):
    cards = []
    for q in codes:
        previous_rank = (previous_rank + sign * q) % 83
        cards.append(sigma[previous_rank])
    return cards


def decode_codes(cards, rank, sign, previous_rank=0):
    codes = []
    for card in cards:
        current_rank = rank[card]
        codes.append(sign * (current_rank - previous_rank) % 83)
        previous_rank = current_rank
    return codes


def codebook(inventory):
    codes = {ch: (ord(ch) - 32) % 83 for ch in inventory}
    assert len(codes) == len(set(codes.values())) == len(inventory)
    assert all(0 < q < 83 for q in codes.values())
    return codes


def old_witness_applicability(messages):
    """Only the already named m1 EMPTY_TRIANGLE, never a new witness search."""
    certificate = json.loads((ROOT / "results/modular_shuffle_edge_certificate.json").read_text(encoding="utf-8"))
    branch = next(x for x in certificate["branches"] if x["m"] == 1)
    assert branch["witness"] == {"kind": "EMPTY_TRIANGLE", "pair": [0, 19], "centers": [1, 37]}
    assert branch["first_rank_or_reset_equations_used"] is False
    required = ((0, 1), (0, 19), (0, 37), (1, 19), (19, 37))
    events = {pair: [] for pair in required}
    for name, message in messages.items():
        values = message["values"]
        # Both endpoints must lie inside suffix16; c15->c16 is excluded.
        for t in range(17, len(values)):
            u, v = values[t-1:t+1]
            pair = tuple(sorted((u, v)))
            if pair in events:
                events[pair].append({"message": name, "previous_index": t-1, "current_index": t,
                                     "previous_label": u, "current_label": v})
    def original(u, v, ranks):
        edge = events[tuple(sorted((u, v)))]
        assert edge
        domain = set(range(83))
        if any(e["previous_label"] == u and e["current_label"] == v for e in edge):
            domain &= ranks
        if any(e["previous_label"] == v and e["current_label"] == u for e in edge):
            domain &= {(-q) % 83 for q in ranks}
        return domain
    def project(ranks):
        if not all(events.values()):
            return {"applicable": False, "reason": "A required old-witness relation is absent from body interiors."}
        domain = original(0, 19, ranks)
        originals = {"0,19": sorted(domain)}
        projectors = {}
        for center in (1, 37):
            a, b = original(0, center, ranks), original(center, 19, ranks)
            originals[f"0,{center}"], originals[f"{center},19"] = sorted(a), sorted(b)
            sums = {(x+y) % 83 for x in a for y in b}
            projectors[str(center)] = sorted(sums)
            domain &= sums
        return {"applicable": True, "original_domains": originals, "triangle_sum_projectors": projectors,
                "intersection": sorted(domain), "intersection_size": len(domain), "precluded": not domain}
    results = [project(set(codebook(inventory).values())) for inventory in INVENTORIES]
    record = {"old_source": "results/modular_shuffle_edge_certificate.json:m=1",
              "witness": branch["witness"], "required_body_interior_occurrences_only":
              [{"pair": pair, "count": len(events[pair]), "events": events[pair]} for pair in required],
              "rank_books": dict(zip(("EN26", "FI29"), results)),
              "after_known_key_synthetic_checks_before_literal_Eye_decoding": True,
              "first_rank_or_reset_equations_used": False,
              "scope": "The existing m1 necessary edge constraints use x(current)-x(previous) in L. For either sign choose x(c)=s*R(c); every interior edge uses the same unknown coordinate map. Header state and first/reset ranks cannot remove this contradiction.",
              "limits": "Only two original-snapshot projectors of the exact historical witness were checked. No new witness, iterative closure, solver, old experiment, or new family exclusion."}
    write(OUT / "WITNESS_APPLICABILITY.json", record)
    return record, {i for i, result in enumerate(results) if result.get("precluded")}


def fixtures(keys, helper):
    counts, traces = Counter(), []
    for inventory in INVENTORIES:
        book = codebook(inventory)
        assert book["A"] == 33 and book["R"] == 50 and (book["A"] + book["R"]) % 83 == 0
    assert {ch: codebook(INVENTORIES[1])[ch] for ch in "ÅÄÖ"} == {"Å": 82, "Ä": 81, "Ö": 16}
    for key in keys:
        for kind in KINDS:
            sigma = helper["alphabet"](key["normalized"], kind)
            rank = helper["invert"](sigma)
            assert sorted(sigma) == sorted(rank) == list(range(83))
            for sign in (1, -1):
                for inventory_index, inventory in enumerate(INVENTORIES):
                    book = codebook(inventory)
                    text = "NOITAKALEVALASAMPO" if inventory_index == 0 else "VÄINÄMÖINENKOLMISILMÄÅÄÖ"
                    for plaintext in ("", text, "AAR", "NOITASAMPOABCDXYZ" + text):
                        codes = [book[ch] for ch in plaintext]
                        cards = encode_codes(codes, sigma, sign)
                        got = decode_codes(cards, rank, sign)
                        assert got == codes
                        assert "".join({q: ch for ch, q in book.items()}[q] for q in got) == plaintext
                        assert encode_codes(got, sigma, sign) == cards
                        assert all(a != b for a, b in zip([sigma[0]] + cards, cards))
                        assert encode_codes(codes, sigma, sign) == cards
                        counts["literal_known_key_roundtrips_empty_reset_noadjacent"] += 1
                        if len(cards) >= 16:
                            carried = decode_codes(cards[16:], rank, sign, rank[cards[15]])
                            assert carried == got[16:]
                            assert encode_codes(carried, sigma, sign, rank[cards[15]]) == cards[16:]
                            counts["carried_suffix16_roundtrips"] += 1
                    # Literal AAR emits an A-B-A equality pattern under every
                    # fixed label alphabet/sign. These are ciphertext labels,
                    # unrelated to the literal plaintext letters A/A/R.
                    abc = encode_codes([book[ch] for ch in "AAR"], sigma, sign)
                    assert abc[0] == abc[2] != abc[1]
                    counts["ABA_opposite_increment_controls"] += 1
                    if key["id"] == "K0001" and inventory_index == 0:
                        traces.append({"alphabet": kind, "sign": sign, "plaintext": "AAR", "codes": [33, 33, 50], "cipher_labels": abc})
                    # Every numeric residue, including0, is retained in the
                    # diagnostic inverse; illegal values never disappear.
                    numeric = list(range(83))
                    cards = encode_codes(numeric, sigma, sign)
                    assert decode_codes(cards, rank, sign) == numeric
                    counts["all83_numeric_residue_controls"] += 1
                prefix = encode_codes([33] * 12, sigma, sign)
                assert encode_codes([33] * 30, sigma, sign)[:12] == prefix
                counts["shared_reset_prefix_controls"] += 1
    return {**counts, "inventory_codes_distinct_nonzero": True,
            "FI_nonASCII_codes": {"Å": 82, "Ä": 81, "Ö": 16}, "known_ABA_traces": traces,
            "performed_before_Eye_values": True, "known_keys_not_unknown_solver_recovery": True,
            "no_repeat": "Every legal literal character has nonzero q;rank increment +/-q is nonzero,so next ciphercard differs from previous.",
            "initial_rank_limit": "Full numeric fixture uses virtualprevious rank0;after first observedcard,previousrank is observed. Body usesrank(c15),so no body primer menu.",
            "frequency_limit": "A fixedreset andnatural plaintext need not produce random/flat state;no frequency claim."}


def prepare():
    helper = guarded(ALPHABET_SCRIPT, {"alphabet", "invert"})
    assert receipt(ALPHABET_SCRIPT)["normalized_utf8_lf_sha256"] == ALPHABET_SHA
    lang = guarded(LANG_SCRIPT, {"corpus_body", "train", "score_codes", "codes_from_text"},
                   {"ALPHABET", "V", "LANGUAGES", "CORPORA"})
    raw = KEYS.read_bytes()
    assert len(raw) == 765762 and sha(raw) == KEY_SHA
    packet = json.loads(raw)
    assert len(packet["keys"]) == packet["unique_normalized_keys"] == 1176
    keys = packet["keys"][:8]
    assert [key["normalized"] for key in keys] == ["LUMIKKI", "KOLMISILMÄ", "NOITA", "SAMPO", "KALEVALA", "VÄINÄMÖINEN", "ILMARINEN", "LOUHI"]
    for key in keys:
        assert sha(key["normalized"].encode()) == key["normalization_sha256"]
    checked = fixtures(keys, helper)
    source_inputs = json.loads(LANG_INPUTS.read_text(encoding="utf-8"))
    source_result = json.loads(LANG_RESULT.read_text(encoding="utf-8"))
    manifest = json.loads((ROOT / "data/reference_texts/kalevala_manifest.json").read_text(encoding="utf-8"))
    models, corpus_pins = [], []
    for language in lang["LANGUAGES"]:
        filename, size, digest, _ = lang["CORPORA"][language]
        record = next(record for record in manifest if record["path"] == filename)
        assert (record["size_bytes"], record["sha256"]) == (size, digest)
        raw = (ROOT / filename).read_bytes()
        assert len(raw) == size and sha(raw) == digest
        model = lang["train"](lang["corpus_body"](raw.decode("utf-8-sig")))
        assert model["summary"] == source_inputs["model_summaries"][language] == source_result["model_summaries"][language]
        models.append(model); corpus_pins.append(receipt(ROOT / filename))
    assert lang["codes_from_text"](UNKNOWN) == [-1]
    assert lang["score_codes"]([], models)[0] == [model["floor"] for model in models]
    ideas = (ROOT / "notes/IDEAS.md").read_text(encoding="utf-8")
    research = json.loads((ROOT / "data/research-map.json").read_text(encoding="utf-8"))
    note = (ROOT / "notes/PLAINTEXT_DIFFERENCE_WHOLEWORD.md").read_text(encoding="utf-8")
    assert "conjugat" in ideas.lower() and "UNKNOWN_LIMIT" in note
    modular_node = next(node for node in research["nodes"] if node["id"] == "modular-shuffle")
    files = [ROOT / name for name in READ_ROOT if name not in
             ("data/derived/messages.json", "data/reference_texts/kalevala_finnish_pg7000.txt", "data/reference_texts/kalevala_english_pg5186.txt")]
    inputs = {"screen": "ASCII_Finnish_rank_ciphertext_autokey", "tier": 1, "date": "2026-10-10",
              "owned_paths": ["scripts/tier1_ascii_rank_autokey.py", "results/tier1_ascii_rank_autokey_20261010/**"],
              "exact_root_input_allowlist": READ_ROOT, "source_receipts": [receipt(path) for path in files],
              "source_script": receipt(Path(__file__)), "corpora": corpus_pins, "keyword_packet": receipt(KEYS),
              "literal_keys": [{k: key[k] for k in ("id", "literal", "normalized", "normalization_sha256")} for key in keys],
              "method_declared_before_Eyes": {
                  "hypothesis": "Plaintext increments use literal ASCII/Finnish codepoints rather than inventory positions1..30.",
                  "expected": "A shared literal loreword/rule decodes coherent uppercase stripped English/Finnish bodies and re-encrypts exactly.",
                  "rank_books": [{"inventory": inventory, "codes": codebook(inventory)} for inventory in INVENTORIES],
                  "alphabets": "Pinned helper numeric_mixed orstable_columnar of unchangednormalized first8keywords. No plaintext order mixing.",
                  "decode": "q=s*(R(current)-R(previous))mod83,s=+1or-1. Full virtualpreviousrank0;updateprevious=current unconditionally,including UNKNOWN.",
                  "encode": "newrank=(previousrank+s*q)mod83;card=sigma[newrank]. Every numericq retained for exact diagnostic re-encryption.",
                  "body": "Full canonicalforward decode andcarry state;read/score only exactsuffix[16:]. Direct suffix starts with observedrank(c15). No othertrim/reset/primer menu.",
                  "menu": "64 proposed rules:8literalkeys x2inventories EN26/FI29 x2labelalphabets x2signs. Skip any inventory precluded by the exact historical m1 witness before literal decoding. No spaces/punctuation/case/offset menus.",
                  "selection": "Top8 unchangedFI andtop8 unchangedEN model scores across eligible rules,tieslowercaseID;union plus8starter default FI29/numeric_mixed/+1 when eligible. Atmost24nine-bodysets,no backfill/tuning.",
                  "score": "Existing source-fixedFI/EN conditional bigram/trigram score,halfweights,equal9-message mean,floor UNKNOWN/contextbreaks. Poems include spaces;diagnostic power for strippedtext is limited andunmeasured.",
                  "success": "Manually substantive coherent FI/EN under one fixedword/sharedrule andexact full/carried-body reencryption. No signal from score/validity/isolatedwords;no p/null.",
              }, "implementation_fixtures": checked, "model_summaries": [model["summary"] for model in models],
              "duplicate_scope": {
                  "old_positive_slice": "Old1..30increment menu cannot realize A-B-A without oppositeincrements;EN26 here has33+50=83 andothers. Literalfirst8codepoint decoder wasnotfound inledger.",
                  "wholeword_note": "Historical UNKNOWN_LIMIT model c_i=f(q_i-q_(i-1)),q_i in{0,33..58},fit unknowncommonf/wordranks underseparatefirstseeds. Currentfixed supplied-keyciphertext-autokey incrementrule isdifferent;no solver restart orhistoricalexclusionupdate.",
                  "modular_shuffle_overlap": {"id": modular_node["id"], "rule": modular_node["rule"], "observed": modular_node["observed"], "limits": modular_node["limits"],
                                               "qualification": "Its m1 additive necessary interior-edge proof directly applies to EN26 regardless initial state or carried header. The exact old witness is checked before literal trials and applicable inventories are skipped. FI29 adds residues16,81,82; only the same witness is checked, with no new proof search."},
              }, "limits": ["Experimentalrank convention,not anauthored Noita clue.",
                         "Exactly8 literal words/up to64proposed rules;proof-precluded inventories skipped;unselected outputs remainunread.",
                         "FixedEN/FI language models include spaces;poor scores do notexclude strippedtext orotherlanguages.",
                         "All9messages previouslyexposed;no freshholdout/blinding/unknownkeyrecovery claim.",
                         "No p/null,key fitting,newkeyworddata,sourceexecution,source/score tuning orfamilyexclusion."],
              "dependencies": "Pythonstandardlibrary;named pureguardedASThelpers only", "regenerate": REGENERATE}
    write(OUT / "INPUTS.json", inputs)
    return keys, helper, lang, models, inputs


def run():
    started = time.perf_counter()
    keys, helper, lang, models, inputs = prepare()
    raw = (ROOT / "data/derived/messages.json").read_bytes()
    messages = json.loads(raw)["messages"]
    assert len(messages) == 9
    for message in messages.values():
        assert len(message["values"]) == len(message["trigrams"]) >= 16
        assert all(t["value"] == v and t["index"] == i for i, (v, t) in enumerate(zip(message["values"], message["trigrams"])))
        assert all(a != b for a, b in zip(message["values"], message["values"][1:]))
    inputs["Eye_receipt"] = receipt(ROOT / "data/derived/messages.json")
    applicability, skipped_inventories = old_witness_applicability(messages)
    inputs["historical_witness_applicability"] = applicability
    inputs["historical_witness_receipt"] = receipt(OUT / "WITNESS_APPLICABILITY.json")
    inputs["pre_decode_capacity"] = {"proposed_cases": 64, "skipped_inventory_indices": sorted(skipped_inventories),
                                    "skipped_cases": len(skipped_inventories)*32,
                                    "eligible_cases": 64-len(skipped_inventories)*32}
    write(OUT / "INPUTS.json", inputs)
    cases, outputs = [], {}
    for key_index, key in enumerate(keys):
        for setting_index, (inventory_index, kind, sign) in enumerate(MENU):
            if inventory_index in skipped_inventories:
                continue
            inventory = INVENTORIES[inventory_index]
            book = codebook(inventory); lookup = {q: ch for ch, q in book.items()}
            sigma = helper["alphabet"](key["normalized"], kind); rank = helper["invert"](sigma)
            transcripts, counts, scores = {}, [], []
            for name, message in messages.items():
                cards = message["values"]
                qvalues = decode_codes(cards, rank, sign)
                assert encode_codes(qvalues, sigma, sign) == cards
                carried = decode_codes(cards[16:], rank, sign, rank[cards[15]])
                assert carried == qvalues[16:]
                assert encode_codes(carried, sigma, sign, rank[cards[15]]) == cards[16:]
                text = "".join(lookup.get(q, UNKNOWN) for q in qvalues)
                body = text[16:]
                assert len(body) == len(cards) - 16
                literal_body_valid = UNKNOWN not in body
                if literal_body_valid:
                    assert encode_codes([book[ch] for ch in body], sigma, sign, rank[cards[15]]) == cards[16:]
                score, floors = lang["score_codes"](lang["codes_from_text"](body), models)
                scores.append(score); transcripts[name] = body
                counts.append({"message": name, "full_slots": len(cards), "header_slots_unscored": 16,
                               "body_slots": len(body), "body_UNKNOWN": body.count(UNKNOWN),
                               "body_all_valid": literal_body_valid, "model_floor_slots": floors,
                               "full_numeric_reencryption_exact": True, "carried_body_numeric_reencryption_exact": True})
            case_id = key_index * 8 + setting_index
            case = {"case_id": case_id, "key_id": key["id"], "literal": key["literal"],
                    "inventory_size": len(inventory), "alphabet": kind, "sign": sign,
                    "full_slots": sum(x["full_slots"] for x in counts), "body_slots": sum(x["body_slots"] for x in counts),
                    "body_UNKNOWN": sum(x["body_UNKNOWN"] for x in counts),
                    "all_valid_body_messages": sum(x["body_all_valid"] for x in counts),
                    "all_valid_nine_bodies": all(x["body_all_valid"] for x in counts),
                    "FI_EN_scores": [sum(s[i] for s in scores) / 9 for i in range(2)], "message_counts": counts}
            cases.append(case); outputs[case_id] = transcripts
    assert len(cases) == inputs["pre_decode_capacity"]["eligible_cases"]
    assert cases, "All requested inventories precluded; stop rather than decode."
    top = [sorted(cases, key=lambda c: (-c["FI_EN_scores"][i], c["case_id"]))[:8] for i in range(2)]
    fixed_setting = MENU.index((1, "numeric_mixed", 1))
    by_id = {c["case_id"]: c for c in cases}
    fixed = [i * 8 + fixed_setting for i in range(8) if i * 8 + fixed_setting in by_id]
    selected_ids = sorted(set(fixed) | {c["case_id"] for c in top[0] + top[1]})
    assert len(selected_ids) <= 24
    selected = [{"case": by_id[i], "selection": {"top8_FI": i in {c["case_id"] for c in top[0]},
                   "top8_EN": i in {c["case_id"] for c in top[1]}, "starter_default": i in fixed},
                 "body_transcripts": outputs[i]} for i in selected_ids]
    write(OUT / "generated/CASE_COUNTS.json", cases)
    write(OUT / "generated/SELECTED_BODY_TRANSCRIPTS.json", selected)
    result = {"screen": "ASCII_Finnish_rank_ciphertext_autokey", "tier": 1, "status": "AWAITING_BOUNDED_MANUAL_INSPECTION",
              "literal_keys": 8, "independent_keys_per_family_word": 1, "proposed_rules_per_key": 8,
              "executed_rules_per_key": len(cases)//8, "computed_cases": len(cases),
              "pre_decode_capacity": inputs["pre_decode_capacity"], "historical_witness_receipt": inputs["historical_witness_receipt"],
              "message_executions": len(cases)*9, "full_slots_updated": sum(c["full_slots"] for c in cases),
              "header_slots_unscored": len(cases)*9*16, "body_slots": sum(c["body_slots"] for c in cases),
              "body_UNKNOWN": sum(c["body_UNKNOWN"] for c in cases),
              "all_valid_body_messages": sum(c["all_valid_body_messages"] for c in cases),
              "all_valid_nine_body_cases": sum(c["all_valid_nine_bodies"] for c in cases),
              "full_numeric_reencryptions_exact": len(cases)*9, "carried_body_numeric_reencryptions_exact": len(cases)*9,
              "top8_FI_case_ids": [c["case_id"] for c in top[0]], "top8_EN_case_ids": [c["case_id"] for c in top[1]],
              "starter_default_case_ids": fixed, "selected_case_ids": selected_ids,
              "selected_body_sets": len(selected), "selected_body_outputs": len(selected) * 9,
              "best_FI_EN_scores_diagnostic_only": [top[i][0]["FI_EN_scores"][i] for i in range(2)],
              "implementation_fixtures": inputs["implementation_fixtures"], "model_summaries": inputs["model_summaries"],
              "source_script": receipt(Path(__file__)), "input_receipt_sha256": receipt(OUT / "INPUTS.json")["sha256"],
              "duplicate_scope": inputs["duplicate_scope"], "limits": inputs["limits"],
              "generated_manifest": [receipt(OUT / "generated" / name) for name in ("CASE_COUNTS.json", "SELECTED_BODY_TRANSCRIPTS.json")],
              "regenerate": REGENERATE, "dependencies": "Pythonstandardlibrary", "elapsed_seconds": time.perf_counter() - started}
    write(OUT / "RESULT.json", result)
    print(json.dumps({k: result[k] for k in ("status", "computed_cases", "body_UNKNOWN", "all_valid_body_messages", "all_valid_nine_body_cases", "selected_body_sets")}, ensure_ascii=True))


def finalize(assessment):
    assert assessment in ("NOTHING", "SIGNAL")
    result = json.loads((OUT / "RESULT.json").read_text(encoding="utf-8"))
    selected = json.loads((OUT / "generated/SELECTED_BODY_TRANSCRIPTS.json").read_text(encoding="utf-8"))
    cases = json.loads((OUT / "generated/CASE_COUNTS.json").read_text(encoding="utf-8"))
    keys = json.loads((OUT / "INPUTS.json").read_text(encoding="utf-8"))["literal_keys"]
    lines = ["# ASCII/Finnish rank autokey literal-word trial rows", "", "One independently supplied lore word. Each fixed8-rule proposed menu skips4 EN26 rules using the existing m1 witness;4 FI29 rules execute. Selected bodies only were read; other cases remain unread. This is not a new family exclusion or proof of stripped-text model power.", "", "| Literal keyword | Hypothesis | Expected | Test | Numeric result | Tier1 |", "|---|---|---|---|---|---|"]
    rows = []
    for key in keys:
        own = [case for case in cases if case["key_id"] == key["id"]]
        chosen = [x["case"]["case_id"] for x in selected if x["case"]["key_id"] == key["id"]]
        status = assessment if chosen else "UNCLEAR"
        row = {"family": FAMILY, "literal": key["literal"], "key_id": key["id"], "independent_keys": 1,
               "proposed_rules": 8, "rules": len(own), "precluded_EN26_rules": 8-len(own), "body_UNKNOWN": sum(x["body_UNKNOWN"] for x in own),
               "all_valid_nine_body_cases": sum(x["all_valid_nine_bodies"] for x in own),
               "inspected_case_ids": chosen, "status": status, "unread_case_ids": [x["case_id"] for x in own if x["case_id"] not in chosen]}
        rows.append(row)
        literal = json.dumps(key["literal"], ensure_ascii=False).replace("|", "&#124;")
        numeric = f'{len(own)} executed; {8-len(own)} EN precluded; {row["all_valid_nine_body_cases"]} valid-nine; {len(chosen)} inspected sets; UNKNOWN {row["body_UNKNOWN"]}'
        lines.append(f'| {literal} | Literal ord-minus32 increments | Coherent stripped FI/EN | FI29 × 2 alphabets × 2 signs, carried body16 | {numeric} | {status}: bounded inspection |')
    (OUT / "KEY_TRIAL_ROWS.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    inspected_keys = {x["case"]["key_id"] for x in selected}
    result.update({"status": assessment, "key_rows": rows, "key_row_count": 8,
                   "inspected_distinct_keys": len(inspected_keys), "uninspected_distinct_keys": 8 - len(inspected_keys),
                   "manual_assessment": {"all_selected_case_ids_read": result["selected_case_ids"],
                                         "body_outputs_read": len(selected) * 9,
                                         "finding": "No coherent substantive English/Finnish even as stripped uppercase text;isolatedfragments insufficient." if assessment == "NOTHING" else "Potential coherent passage requires parentTier2scope.",
                                         "unselected_readability": "Unexamined,no negative inference from score alone.",
                                         "transcript_artifact": receipt(OUT / "generated/SELECTED_BODY_TRANSCRIPTS.json")},
                   "key_rows_sha256": receipt(OUT / "KEY_TRIAL_ROWS.md")["sha256"]})
    result["numeric_line"] = f'{assessment}: 8 literal keys × {result["executed_rules_per_key"]} FI rules = {len(cases)} cases; {result["pre_decode_capacity"]["skipped_cases"]} EN precluded; {len(cases)*9} full/body reencryption checks; {len(selected)} sets/{len(selected)*9} body outputs inspected; {len(inspected_keys)} keys; 0 coherent passages.'
    inputs = json.loads((OUT / "INPUTS.json").read_text(encoding="utf-8"))
    inputs["source_script"] = receipt(Path(__file__))
    write(OUT / "INPUTS.json", inputs)
    result["source_script"] = receipt(Path(__file__))
    result["input_receipt_sha256"] = receipt(OUT / "INPUTS.json")["sha256"]
    write(OUT / "RESULT.json", result)
    print(json.dumps({"numeric_line": result["numeric_line"], "script": receipt(Path(__file__)),
                      "INPUTS": receipt(OUT / "INPUTS.json"), "RESULT": receipt(OUT / "RESULT.json"),
                      "KEY_TRIAL_ROWS": receipt(OUT / "KEY_TRIAL_ROWS.md")}, ensure_ascii=True))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--preflight", action="store_true")
    mode.add_argument("--run", action="store_true")
    mode.add_argument("--finalize", action="store_true")
    parser.add_argument("--assessment", choices=("NOTHING", "SIGNAL"))
    args = parser.parse_args()
    if args.preflight:
        _, _, _, _, inputs = prepare()
        print(json.dumps({"status": "PREPARED", "rules": 64, "fixtures": inputs["implementation_fixtures"]}, ensure_ascii=True))
    elif args.run:
        run()
    else:
        assert args.assessment
        finalize(args.assessment)
