"""Inspect completed game-XGAK readouts after consuming16 header state events.

No new seed, crypto, alphabet or key setting. Existing full-case IDs are kept.
"""
from __future__ import annotations

import argparse
import ast
from collections import Counter
import hashlib
import json
import math
from pathlib import Path
import re
import time
import unicodedata

ROOT = Path(r"C:\Users\Vycto\Documents\GitHub\NoitaEyePuzzle")
WORK = Path(__file__).resolve().parents[1]
OUT = WORK / "results/tier1_xgak_header_state_body_20261010"
OLD = WORK / "results/tier1_game_seeded_xgak_20261010"
OLD_SCRIPT = WORK / "scripts/tier1_game_seeded_xgak.py"
LANG_SCRIPT = ROOT / "scripts/tier1_game_autokey_language_inspection.py"
LANG_INPUTS = ROOT / "results/tier1_game_autokey_language_inspection_20261010/INPUTS.json"
LANG_RESULT = ROOT / "results/tier1_game_autokey_language_inspection_20261010/RESULT.json"
KEYS = ROOT / "results/tier1_keyword_autokey_20261010/generated/KEYS.json"
KEY_SHA = "40e8bdd6b3aa404a1572742406e338d33f36b93cee3d68448582afd95568b835"
OLD_SOURCE_LF_SHA = "9e0b18b590c768a91fd4d5059ca145e8ba4f76d83d949e82792ace85d7244b33"
FAMILY = "one-key CRC/PM removal-sampled position-dependent XGAK"
UNKNOWN = "\ufffd"
REGENERATE = ('python scripts/tier1_xgak_header_state_body.py --run; '
              'inspect generated/SELECTED_BODY_TRANSCRIPTS.json; '
              'python scripts/tier1_xgak_header_state_body.py --finalize --assessment NOTHING')
READ_ROOT = ("AGENTS.md", "notes/SOLVE_GOAL.md", "notes/IDEAS.md", "data/research-map.json",
             "data/derived/messages.json", "scripts/tier1_game_autokey_language_inspection.py",
             "results/tier1_game_autokey_language_inspection_20261010/INPUTS.json",
             "results/tier1_game_autokey_language_inspection_20261010/RESULT.json",
             "data/reference_texts/kalevala_finnish_pg7000.txt",
             "data/reference_texts/kalevala_english_pg5186.txt",
             "results/tier1_keyword_autokey_20261010/generated/KEYS.json")
READ_WORK = ("scripts/tier1_game_seeded_xgak.py", "results/tier1_game_seeded_xgak_20261010/INPUTS.json",
             "results/tier1_game_seeded_xgak_20261010/RESULT.json",
             "results/tier1_game_seeded_xgak_20261010/KEY_TRIAL_ROWS.md",
             "results/tier1_game_seeded_xgak_20261010/generated/CASE_COUNTS.json",
             "results/tier1_game_seeded_xgak_20261010/generated/SELECTED_TRANSCRIPTS.json")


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


def fixed_draw(state, bins):
    # Literal original protocol; expanded banks must match original SHA pins.
    return -int(float(bins) * (float(state) * -4.656612875e-10))


def letter_order(key, base, kind):
    if kind == "base":
        return base
    assert kind == "keyword_mixed"
    front = "".join(dict.fromkeys(ch for ch in key if ch in base))
    return front + "".join(ch for ch in base if ch not in front)


def fixtures(old, banks, keys, protocol):
    counts = Counter()
    for (key_id, _), (initial, rows) in banks.items():
        key = keys[key_id]
        for inventory in ("spread30", "complete82"):
            allowed = tuple(protocol["spread30"]["positions"]) if inventory == "spread30" else tuple(range(1, 83))
            base = protocol[inventory]["base_order"]
            for kind in ("base", "keyword_mixed"):
                order = letter_order(key["normalized"], base, kind)
                header, body = "NOITA SAMPO ABCD", "KALEVALA JA SAMPO"
                assert len(header) == 16
                positions = [allowed[order.index(ch)] for ch in header + body]
                cards, final = old["encrypt_positions"](positions, initial, rows)
                full, final2 = old["decode_positions"](cards, initial, rows)
                _, header_state = old["decode_positions"](cards[:16], initial, rows)
                carried, final3 = old["decode_positions"](cards[16:], header_state, rows)
                reset, _ = old["decode_positions"](cards[16:], initial, rows)
                assert full == positions and final == final2 == final3
                assert carried == full[16:] and len(carried) == len(cards) - 16
                assert reset != carried
                assert old["encrypt_positions"](carried, header_state, rows)[0] == cards[16:]
                counts["synthetic_full_roundtrips"] += 1
                counts["carried_decode_equals_full_suffix16"] += 1
                counts["body_reset_differs_from_carried_decode"] += 1
                counts["carried_suffix_exact_reencryptions"] += 1
    # Exact trim accounting: headers shorter than16 yield empty suffix,
    # and empty body has the unchanged model's floor rather than a score0 win.
    initial, rows = next(iter(banks.values()))
    for n in (0, 1, 15, 16, 17):
        cards, _ = old["encrypt_positions"]([1] * n, initial, rows)
        full, _ = old["decode_positions"](cards, initial, rows)
        assert len(full[16:]) == max(0, n - 16)
        counts["trim_length_edge_cases"] += 1
    return {**counts, "performed_before_current_Eye_values": True,
            "known_key_checks_not_unknown_key_recovery": True,
            "unchanged_full_state_no_header_reset": True}


def prepare():
    old_inputs = json.loads((OLD / "INPUTS.json").read_text(encoding="utf-8"))
    old_result = json.loads((OLD / "RESULT.json").read_text(encoding="utf-8"))
    assert receipt(OLD_SCRIPT)["normalized_utf8_lf_sha256"] == OLD_SOURCE_LF_SHA
    assert old_result["source_script"]["normalized_utf8_lf_sha256"] == OLD_SOURCE_LF_SHA
    # Pin both exact generated inputs by original receipt, no directory scan.
    for record in old_result["generated_manifest"]:
        path = Path(record["path"])
        assert path in (OLD / "generated/CASE_COUNTS.json", OLD / "generated/SELECTED_TRANSCRIPTS.json")
        assert receipt(path)["sha256"] == record["sha256"]
    old_cases = json.loads((OLD / "generated/CASE_COUNTS.json").read_text(encoding="utf-8"))
    old_selected = json.loads((OLD / "generated/SELECTED_TRANSCRIPTS.json").read_text(encoding="utf-8"))
    assert len(old_cases) == 256
    raw_keys = KEYS.read_bytes()
    assert len(raw_keys) == 765762 and sha(raw_keys) == KEY_SHA
    keys = json.loads(raw_keys)["keys"][:8]
    assert [{k: entry[k] for k in ("id", "literal", "normalized", "normalization_sha256", "origins")} for entry in keys] == old_inputs["literal_keys"]
    key_index = {key["id"]: key for key in keys}
    old = guarded(OLD_SCRIPT, {"removal_shuffle", "expand", "encrypt_positions", "decode_positions"})
    lang = guarded(LANG_SCRIPT, {"corpus_body", "train", "score_codes", "codes_from_text"},
                   {"ALPHABET", "V", "LANGUAGES", "CORPORA"})
    original_protocol = old_inputs["protocol_declared_before_Eyes"]
    banks = {}
    for record in old_inputs["seed_expansions"]:
        initial, rows, final_state = old["expand"](record["seed"], {"A": 16807, "P": 2147483647, "draw": fixed_draw})
        assert final_state == record["final_state"]
        assert sha(bytes(initial)) == record["initial_deck_sha256"]
        assert sha(bytes(i for row in rows for i in row)) == record["transition_rows_sha256"]
        banks[record["key_id"], record["recipe_index"]] = (initial, rows)
    assert len(banks) == 32
    checked = fixtures(old, banks, key_index, original_protocol)
    source_language_inputs = json.loads(LANG_INPUTS.read_text(encoding="utf-8"))
    source_language_result = json.loads(LANG_RESULT.read_text(encoding="utf-8"))
    models, corpus_pins = [], []
    for i, language in enumerate(lang["LANGUAGES"]):
        record = next(x for x in source_language_inputs["corpora"] if x["language"] == language)
        path = Path(record["path"])
        assert path == ROOT / lang["CORPORA"][language][0]
        raw = path.read_bytes()
        assert len(raw) == record["bytes"] and sha(raw) == record["sha256"]
        model = lang["train"](lang["corpus_body"](raw.decode("utf-8-sig")))
        assert model["summary"] == old_inputs["model_summaries"][i] == source_language_inputs["model_summaries"][language] == source_language_result["model_summaries"][language]
        models.append(model)
        corpus_pins.append(receipt(path))
    assert lang["score_codes"]([], models)[0] == [model["floor"] for model in models]
    # Exact duplicate preflight reads only the ledger and map.
    ideas = (ROOT / "notes/IDEAS.md").read_text(encoding="utf-8")
    research = (ROOT / "data/research-map.json").read_text(encoding="utf-8")
    assert "XGAK" in ideas and "deck-shuffles" in research
    files = [ROOT / name for name in READ_ROOT if name not in
             ("data/derived/messages.json", "data/reference_texts/kalevala_finnish_pg7000.txt", "data/reference_texts/kalevala_english_pg5186.txt")]
    files += [WORK / name for name in READ_WORK]
    inputs = {"screen": "XGAK_header_state_body_only", "tier": 1, "date": "2026-10-10",
              "owned_paths": ["scripts/tier1_xgak_header_state_body.py", "results/tier1_xgak_header_state_body_20261010/**"],
              "exact_root_input_allowlist": READ_ROOT, "exact_worktree_input_allowlist": READ_WORK,
              "source_receipts": [receipt(path) for path in files], "corpora": corpus_pins,
              "source_script": receipt(Path(__file__)), "original_source_script": receipt(OLD_SCRIPT),
              "original_result": receipt(OLD / "RESULT.json"), "keyword_packet": receipt(KEYS),
              "original_rule_settings_reused": 128, "complete82_full_selection_candidates": 64,
              "new_family_literal_key_pairs": 0, "existing_family_literal_key_rows": 8,
              "method_declared_before_current_Eyes": {
                  "hypothesis": "The first16 ciphertext symbols advance the shared state but need not be readable plaintext.",
                  "decoder": "Unchanged original game-XGAK initial/Q hashes and seed/inventory/order/key settings. Canonical full forward reset per message. Decode every card, update every event; only then discard exactly16 decoded slots for body reading/scoring.",
                  "candidate_cases": "Existing full case IDs only:8keys x4recipes x2inventories x2orders=128; no reset-body or other new cryptographic cases.",
                  "body": "Full-decode suffix[16:], preserve each original remaining punctuation/case/UNKNOWN. No more trimming, word-boundary fit, context joining or inferred text header.",
                  "scores": "Unchanged fixed FI and EN source models, equal nine-message mean, full floor/context treatment. Two virtual initial spaces and scored terminal space belong to the body language model; cipher state carries.",
                  "selection": "Among64 existing complete82/full cases:top8 FI andtop8 EN,tieslower original caseID;union plus original8 fixed ISO-literal/complete82/base/full starter caseIDs. Atmost24 sets,no backfill/probe/tuning.",
                  "success": "Manually readable substantive coherent Finnish/English under one fixed supplied key/shared rule and exact numerical full/suffix re-encryption. Validity, score and isolated words do not constitute SIGNAL.",
              }, "implementation_fixtures": checked,
              "model_summaries": [model["summary"] for model in models],
              "duplicate_scope": "New display/scoring suffix after unchanged full-state decoding; original trial scored full or reset-body frames. Existing common-shuffle and autokey nodes do not supply this exact body inspection. No new key-pair count/novelty/exclusion claim.",
              "limits": ["Previous complete readouts already exposed; this is a framing/inspection followup, not fresh validation or holdout.",
                         "All original cipher/key/source assumptions remain unverified; no new source claim.",
                         "Only chosen body transcripts read; other completed settings remain uninspected.",
                         "No p/null, dictionary fit, optimizer, new rule, corpus or source dependency."],
              "dependencies": "Python standard library; guarded named source definitions only", "regenerate": REGENERATE}
    write(OUT / "INPUTS.json", inputs)
    return old, lang, models, keys, banks, old_cases, old_selected, original_protocol, inputs


def run():
    started = time.perf_counter()
    old, lang, models, keys, banks, original_cases, old_selected, protocol, inputs = prepare()
    raw = (ROOT / "data/derived/messages.json").read_bytes()
    messages = json.loads(raw)["messages"]
    assert len(messages) == 9
    for msg in messages.values():
        assert len(msg["values"]) == len(msg["trigrams"]) >= 16
        assert all(t["value"] == v and t["index"] == i for i, (v, t) in enumerate(zip(msg["values"], msg["trigrams"])))
        assert all(a != b for a, b in zip(msg["values"], msg["values"][1:]))
    inputs["Eye_receipt"] = receipt(ROOT / "data/derived/messages.json")
    write(OUT / "INPUTS.json", inputs)
    key_index = {key["id"]: key for key in keys}
    full_original = {x["case"]["case_id"]: x["transcripts"] for x in old_selected if x["case"]["frame"] == "full"}
    cases, body_outputs = [], {}
    matched_original_selected = 0
    for original in original_cases:
        if original["frame"] != "full":
            continue
        assert original["status"] == "COMPUTED"
        case_id = original["case_id"]
        key, inventory = key_index[original["key_id"]], original["inventory"]
        initial, rows = banks[key["id"], original["recipe_index"]]
        allowed = tuple(protocol["spread30"]["positions"]) if inventory == "spread30" else tuple(range(1, 83))
        order = letter_order(key["normalized"], protocol[inventory]["base_order"], original["letter_order"])
        mapping = dict(zip(allowed, order))
        counts, outputs, scores = [], {}, []
        for name, message in messages.items():
            cards = message["values"]
            positions, final = old["decode_positions"](cards, initial, rows)
            assert old["encrypt_positions"](positions, initial, rows) == (cards, final)
            _, header_state = old["decode_positions"](cards[:16], initial, rows)
            carried, final2 = old["decode_positions"](cards[16:], header_state, rows)
            assert positions[16:] == carried and final == final2
            assert old["encrypt_positions"](carried, header_state, rows)[0] == cards[16:]
            text = "".join(mapping.get(r, UNKNOWN) for r in positions)
            body = text[16:]
            assert len(body) == len(cards) - 16
            prior_count = next(x for x in original["message_counts"] if x["message"] == name)
            assert len(text) == prior_count["slots"] and text.count(UNKNOWN) == prior_count["UNKNOWN"]
            if case_id in full_original:
                assert full_original[case_id][name] == text
                matched_original_selected += 1
            output_score, floors = lang["score_codes"](lang["codes_from_text"](body), models)
            scores.append(output_score)
            outputs[name] = body
            counts.append({"message": name, "full_slots": len(cards), "header_slots_consumed": 16,
                           "body_slots": len(body), "body_UNKNOWN": body.count(UNKNOWN),
                           "body_model_floor_slots": floors, "body_all_valid": UNKNOWN not in body,
                           "numerical_full_reencryption_exact": True, "carried_suffix_reencryption_exact": True})
        cases.append({"original_case_id": case_id, "key_id": key["id"], "literal": key["literal"],
                      "recipe_index": original["recipe_index"], "inventory": inventory,
                      "letter_order": original["letter_order"], "source_frame": "full", "inspection_frame": "full_state_suffix16",
                      "FI_EN_body_scores": [sum(s[i] for s in scores) / 9 for i in range(2)],
                      "body_slots": sum(c["body_slots"] for c in counts),
                      "body_UNKNOWN": sum(c["body_UNKNOWN"] for c in counts),
                      "body_all_valid_messages": sum(c["body_all_valid"] for c in counts),
                      "body_all_valid_nine": all(c["body_all_valid"] for c in counts), "message_counts": counts})
        body_outputs[case_id] = outputs
    assert len(cases) == 128
    eligible = [case for case in cases if case["inventory"] == "complete82"]
    assert len(eligible) == 64
    top = [sorted(eligible, key=lambda c: (-c["FI_EN_body_scores"][i], c["original_case_id"]))[:8] for i in range(2)]
    fixed = inputs_fixed = json.loads((OLD / "RESULT.json").read_text(encoding="utf-8"))["starter_fixed_case_ids"]
    assert len(fixed) == 8 and all(i in body_outputs for i in fixed)
    selected_ids = sorted(set(fixed) | {c["original_case_id"] for c in top[0] + top[1]})
    assert len(selected_ids) <= 24
    by_id = {case["original_case_id"]: case for case in cases}
    selected = [{"case": by_id[i], "selection": {"top8_FI": i in {c["original_case_id"] for c in top[0]},
                   "top8_EN": i in {c["original_case_id"] for c in top[1]}, "starter_fixed": i in fixed},
                 "body_transcripts": body_outputs[i]} for i in selected_ids]
    write(OUT / "generated/BODY_CASE_COUNTS.json", cases)
    write(OUT / "generated/SELECTED_BODY_TRANSCRIPTS.json", selected)
    result = {"screen": "XGAK_header_state_body_only", "tier": 1, "status": "AWAITING_BOUNDED_MANUAL_INSPECTION",
              "existing_literal_keys": 8, "new_family_literal_key_pairs": 0, "existing_family_literal_key_rows": 8,
              "existing_full_rules_inspected_numerically": 128, "complete82_full_selection_candidates": 64,
              "message_executions": 1152, "full_slots_updated": sum(c["full_slots"] for x in cases for c in x["message_counts"]),
              "header_slots_not_scored": 1152 * 16, "body_slots": sum(x["body_slots"] for x in cases),
              "body_UNKNOWN": sum(x["body_UNKNOWN"] for x in cases),
              "inventory_body_counts": {inv: {"cases": sum(x["inventory"] == inv for x in cases),
                                              "UNKNOWN": sum(x["body_UNKNOWN"] for x in cases if x["inventory"] == inv),
                                              "all_valid_nine": sum(x["body_all_valid_nine"] for x in cases if x["inventory"] == inv)} for inv in ("spread30", "complete82")},
              "numerical_full_reencryptions_exact": 1152, "carried_suffix_reencryptions_exact": 1152,
              "original_selected_full_message_outputs_matched": matched_original_selected,
              "top8_FI_original_case_ids": [c["original_case_id"] for c in top[0]],
              "top8_EN_original_case_ids": [c["original_case_id"] for c in top[1]],
              "starter_fixed_original_case_ids": fixed, "selected_original_case_ids": selected_ids,
              "selected_body_sets": len(selected), "selected_body_message_outputs": len(selected) * 9,
              "best_FI_EN_body_scores_diagnostic_only": [top[i][0]["FI_EN_body_scores"][i] for i in range(2)],
              "implementation_fixtures": inputs["implementation_fixtures"], "model_summaries": inputs["model_summaries"],
              "source_script": receipt(Path(__file__)), "original_source_script": receipt(OLD_SCRIPT),
              "input_receipt_sha256": receipt(OUT / "INPUTS.json")["sha256"],
              "limits": inputs["limits"], "generated_manifest": [receipt(OUT / "generated" / name) for name in ("BODY_CASE_COUNTS.json", "SELECTED_BODY_TRANSCRIPTS.json")],
              "regenerate": REGENERATE, "elapsed_seconds": time.perf_counter() - started}
    write(OUT / "RESULT.json", result)
    print(json.dumps({k: result[k] for k in ("status", "existing_full_rules_inspected_numerically", "body_UNKNOWN", "inventory_body_counts", "selected_body_sets", "selected_body_message_outputs")}, ensure_ascii=True))


def finalize(assessment):
    assert assessment in ("NOTHING", "SIGNAL")
    result = json.loads((OUT / "RESULT.json").read_text(encoding="utf-8"))
    selected = json.loads((OUT / "generated/SELECTED_BODY_TRANSCRIPTS.json").read_text(encoding="utf-8"))
    cases = json.loads((OUT / "generated/BODY_CASE_COUNTS.json").read_text(encoding="utf-8"))
    keys = json.loads((OLD / "INPUTS.json").read_text(encoding="utf-8"))["literal_keys"]
    lines = ["# Existing family/keyword body-inspection rows", "", "No new cipher/key pairs. First16 decoded events consume state and are omitted from reading/scoring only. Each selected set contains all9 original bodies; unselected settings remain unread.", "", "| Existing family | Literal keyword | Existing full rules | Complete82 selection candidates | Body sets inspected | Tier1 |", "|---|---|---:|---:|---:|---|"]
    rows = []
    for key in keys:
        owned = [case for case in cases if case["key_id"] == key["id"]]
        chosen = [item["case"]["original_case_id"] for item in selected if item["case"]["key_id"] == key["id"]]
        status = assessment if chosen else "UNCLEAR"
        rows.append({"family": FAMILY, "literal": key["literal"], "key_id": key["id"], "independent_keywords": 1,
                     "existing_full_rule_count": len(owned), "new_pair_count": 0,
                     "selected_inspected_original_case_ids": chosen, "status": status,
                     "coverage": "Bounded selected bodies read; remaining settings unexamined"})
        literal = json.dumps(key["literal"], ensure_ascii=False).replace("|", "&#124;")
        lines.append(f'| {FAMILY} | {literal} |{len(owned)}|8|{len(chosen)}|{status}|')
    (OUT / "KEY_TRIAL_ROWS.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    inspected = {item["case"]["key_id"] for item in selected}
    result.update({"status": assessment, "existing_key_rows": rows, "key_row_count": 8,
                   "inspected_distinct_keys": len(inspected), "uninspected_distinct_keys": 8 - len(inspected),
                   "manual_assessment": {"all_selected_original_case_ids_read": result["selected_original_case_ids"],
                                         "body_message_outputs_read": len(selected) * 9,
                                         "finding": "No coherent substantive Finnish/English; isolated short words/bigrams insufficient." if assessment == "NOTHING" else "Potential readable passage requires parent Tier2 scope.",
                                         "transcript_artifact": receipt(OUT / "generated/SELECTED_BODY_TRANSCRIPTS.json")},
                   "key_rows_sha256": receipt(OUT / "KEY_TRIAL_ROWS.md")["sha256"]})
    result["numeric_line"] = f'{assessment}:128 unchanged full rules;64 complete82 selection candidates;{len(selected)} body sets/{len(selected)*9} outputs inspected;{len(inspected)} keys;0 new pairs;0 coherent passages.'
    write(OUT / "RESULT.json", result)
    print(json.dumps({"numeric_line": result["numeric_line"], "source_script": receipt(Path(__file__)),
                      "INPUTS": receipt(OUT / "INPUTS.json"), "RESULT": receipt(OUT / "RESULT.json"),
                      "KEY_TRIAL_ROWS": receipt(OUT / "KEY_TRIAL_ROWS.md")}, ensure_ascii=True))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--run", action="store_true")
    mode.add_argument("--finalize", action="store_true")
    parser.add_argument("--assessment", choices=("NOTHING", "SIGNAL"))
    args = parser.parse_args()
    if args.run:
        run()
    else:
        assert args.assessment
        finalize(args.assessment)
