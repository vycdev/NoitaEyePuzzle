"""One-key cyclic-table isotope with a source-independent no-repeat palette.

Two fixed keyword alphabet constructions, no fitted permutations/offsets.
Body inspection follows16 full-state events; all invalid slots remain explicit.
"""
from __future__ import annotations

import argparse
import ast
from collections import Counter, deque
import csv
import hashlib
import json
import math
from pathlib import Path
import re
import time
import unicodedata

ROOT = Path(r"C:\Users\Vycto\Documents\GitHub\NoitaEyePuzzle")
WORK = Path(__file__).resolve().parents[1]
OUT = WORK / "results/tier1_keyword_isotope_autokey_20261010"
KEYS = ROOT / "results/tier1_keyword_autokey_20261010/generated/KEYS.json"
KEY_SHA = "40e8bdd6b3aa404a1572742406e338d33f36b93cee3d68448582afd95568b835"
ALPHABET_SCRIPT = ROOT / "scripts/tier1_keyword_autokey.py"
ALPHABET_SHA = "67d838c37ec81dbc1e86c01e87e97c9c311d3eaa3131d3b908954d20768e5817"
LANG_SCRIPT = ROOT / "scripts/tier1_game_autokey_language_inspection.py"
LANG_INPUTS = ROOT / "results/tier1_game_autokey_language_inspection_20261010/INPUTS.json"
LANG_RESULT = ROOT / "results/tier1_game_autokey_language_inspection_20261010/RESULT.json"
INVENTORIES = ("ABCDEFGHIJKLMNOPQRSTUVWXYZ ", "ABCDEFGHIJKLMNOPQRSTUVWXYZ ÅÄÖ")
FAMILY = "one-key two-coordinate cyclic-table isotope/autokey83"
UNKNOWN = "\ufffd"
READ_ROOT = ("AGENTS.md", "notes/SOLVE_GOAL.md", "notes/IDEAS.md", "data/research-map.json",
             "data/derived/messages.json", "scripts/tier1_keyword_autokey.py",
             "results/tier1_keyword_autokey_20261010/INPUTS.json",
             "results/tier1_keyword_autokey_20261010/RESULT.json",
             "scripts/tier1_game_autokey_language_inspection.py",
             "results/tier1_game_autokey_language_inspection_20261010/INPUTS.json",
             "results/tier1_game_autokey_language_inspection_20261010/RESULT.json",
             "data/reference_texts/kalevala_manifest.json",
             "data/reference_texts/kalevala_finnish_pg7000.txt",
             "data/reference_texts/kalevala_english_pg5186.txt",
             "results/tier1_keyword_autokey_20261010/generated/KEYS.json")
REGENERATE = ('python scripts/tier1_keyword_isotope_autokey.py --run; '
              'inspect generated/SELECTED_BODY_TRANSCRIPTS.json; '
              'python scripts/tier1_keyword_isotope_autokey.py --finalize --assessment NOTHING')


def sha(data):
    return hashlib.sha256(data).hexdigest()


def receipt(path):
    data = path.read_bytes()
    return {"path": str(path), "bytes": len(data), "sha256": sha(data),
            "normalized_utf8_lf_sha256": sha(data.replace(b"\r\n", b"\n"))}


def write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def write_csv(path, records):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, list(records[0]))
        writer.writeheader()
        writer.writerows(records)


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


def letter_order(keyword, inventory, kind):
    if kind == "base":
        return inventory
    assert kind == "keyword_mixed"
    front = "".join(dict.fromkeys(ch for ch in keyword if ch in inventory))
    return front + "".join(ch for ch in inventory if ch not in front)


def encode_offsets(offsets, sigma, rho):
    previous = sigma[0]
    cards = []
    for q in offsets:
        previous = sigma[(rho[previous] + q) % 83]
        cards.append(previous)
    return cards


def decode_offsets(cards, inverse_sigma, rho, initial):
    previous, offsets = initial, []
    for card in cards:
        offsets.append((inverse_sigma[card] - rho[previous]) % 83)
        previous = card
    return offsets


def reachable(sigma, rho, offsets):
    visited = {sigma[0]}
    queue = deque(visited)
    while queue:
        previous = queue.popleft()
        for q in offsets:
            card = sigma[(rho[previous] + q) % 83]
            if card not in visited:
                visited.add(card)
                queue.append(card)
    return len(visited)


def preflight_keys(keys, helper):
    models, records, counters = {}, [], Counter()
    for key in keys:
        n = helper["alphabet"](key["normalized"], "numeric_mixed")
        k = helper["alphabet"](key["normalized"], "stable_columnar")
        assert sorted(n) == sorted(k) == list(range(83))
        for orientation, (sigma, rho) in enumerate(((n, helper["invert"](k)), (k, helper["invert"](n)))):
            inverse_sigma = helper["invert"](sigma)
            forbidden = {(inverse_sigma[c] - rho[c]) % 83 for c in range(83)}
            available = tuple(q for q in range(83) if q not in forbidden)
            assert len(available) + len(forbidden) == 83
            counters["orientation_permutation_checks"] += 1
            # Check every allowed action against every previous label, not just
            # the literal known texts. Every action is bijective and a derangement.
            for q in available:
                outputs = [sigma[(rho[c] + q) % 83] for c in range(83)]
                assert sorted(outputs) == list(range(83))
                assert all(c != output for c, output in enumerate(outputs))
                counters["allowed_action_uniform_state_bijections_and_derangements"] += 1
            for inventory_index, inventory in enumerate(INVENTORIES):
                capacity_ok = len(available) >= len(inventory)
                offsets = available[:len(inventory)] if capacity_ok else ()
                access = reachable(sigma, rho, offsets) if capacity_ok else 0
                if capacity_ok:
                    assert access == 83
                    counters["eligible_inventory_full83_BFS_checks"] += 1
                models[key["id"], orientation, inventory_index] = (sigma, rho, inverse_sigma, offsets)
                record = {"key_id": key["id"], "orientation": orientation,
                          "inventory_size": len(inventory), "capacity": len(available),
                          "forbidden_count": len(forbidden), "capacity_eligible": int(capacity_ok),
                          "reachable_labels": access, "cases_eligible": 2 if capacity_ok else 0,
                          "sigma_sha256": sha(bytes(sigma)), "rho_sha256": sha(bytes(rho)),
                          "selected_offset_sha256": sha(bytes(offsets)) if capacity_ok else ""}
                records.append(record)
                if not capacity_ok:
                    counters["capacity_skipped_cases"] += 2
                    continue
                for kind in ("base", "keyword_mixed"):
                    order = letter_order(key["normalized"], inventory, kind)
                    plaintext = "NOITA SAMPO ABCDKALEVALA AND NOITA" if inventory_index == 0 else "NOITA SAMPO ABCDKALEVALA JA NOITA ÅÄÖ"
                    assert plaintext[:16] == "NOITA SAMPO ABCD"
                    qtext = [offsets[order.index(ch)] for ch in plaintext]
                    cards = encode_offsets(qtext, sigma, rho)
                    got = decode_offsets(cards, inverse_sigma, rho, sigma[0])
                    assert got == qtext and "".join(order[offsets.index(q)] for q in got) == plaintext
                    assert encode_offsets(got, sigma, rho) == cards
                    assert all(a != b for a, b in zip([sigma[0]] + cards, cards))
                    assert encode_offsets(qtext, sigma, rho) == cards
                    assert encode_offsets(qtext[:19], sigma, rho) == cards[:19]
                    # Empty/all-residue numerical diagnostics keep every offset,
                    # including forbidden values which are not legal plaintext.
                    for qvalues in ([], list(range(83))):
                        numerical = encode_offsets(qvalues, sigma, rho)
                        assert decode_offsets(numerical, inverse_sigma, rho, sigma[0]) == qvalues
                    counters["literal_known_key_roundtrips_reset_shared_prefix"] += 1
                    counters["all_residue_and_empty_numerical_controls"] += 2
    return models, records, dict(counters)


def prepare():
    started = time.perf_counter()
    helper = guarded(ALPHABET_SCRIPT, {"alphabet", "invert"})
    assert receipt(ALPHABET_SCRIPT)["normalized_utf8_lf_sha256"] == ALPHABET_SHA
    lang = guarded(LANG_SCRIPT, {"corpus_body", "train", "score_codes", "codes_from_text"},
                   {"ALPHABET", "V", "LANGUAGES", "CORPORA"})
    raw = KEYS.read_bytes()
    assert len(raw) == 765762 and sha(raw) == KEY_SHA
    packet = json.loads(raw)
    keys = packet["keys"]
    assert len(keys) == packet["unique_normalized_keys"] == 1176
    assert len({key["normalized"] for key in keys}) == 1176
    for key in keys:
        assert sha(key["normalized"].encode()) == key["normalization_sha256"]
    assert [key["normalized"] for key in keys[:8]] == ["LUMIKKI", "KOLMISILMÄ", "NOITA", "SAMPO", "KALEVALA", "VÄINÄMÖINEN", "ILMARINEN", "LOUHI"]
    models, prechecks, checks = preflight_keys(keys, helper)
    write_csv(OUT / "generated/PRE_EYE_CAPACITY.csv", prechecks)
    corpus_manifest = json.loads((ROOT / "data/reference_texts/kalevala_manifest.json").read_text(encoding="utf-8"))
    source_inputs = json.loads(LANG_INPUTS.read_text(encoding="utf-8"))
    source_result = json.loads(LANG_RESULT.read_text(encoding="utf-8"))
    language_models, corpora = [], []
    for language in lang["LANGUAGES"]:
        filename, size, digest, _ = lang["CORPORA"][language]
        manifest_record = next(record for record in corpus_manifest if record["path"] == filename)
        assert (manifest_record["size_bytes"], manifest_record["sha256"]) == (size, digest)
        raw = (ROOT / filename).read_bytes()
        assert len(raw) == size and sha(raw) == digest
        model = lang["train"](lang["corpus_body"](raw.decode("utf-8-sig")))
        assert model["summary"] == source_inputs["model_summaries"][language] == source_result["model_summaries"][language]
        language_models.append(model)
        corpora.append(receipt(ROOT / filename))
    assert lang["score_codes"]([], language_models)[0] == [model["floor"] for model in language_models]
    assert lang["codes_from_text"]("?" + UNKNOWN) == [-1, -1]
    ideas = (ROOT / "notes/IDEAS.md").read_text(encoding="utf-8")
    research = json.loads((ROOT / "data/research-map.json").read_text(encoding="utf-8"))
    assert "conjugat" in ideas.lower()
    scope = next(node for node in research["nodes"] if node["id"] == "stateful")["limits"]
    files = [ROOT / name for name in READ_ROOT if name not in
             ("data/derived/messages.json", "data/reference_texts/kalevala_finnish_pg7000.txt", "data/reference_texts/kalevala_english_pg5186.txt")]
    capacity_distribution = Counter(record["capacity"] for record in prechecks if record["inventory_size"] == 27)
    eligible = sum(record["cases_eligible"] for record in prechecks)
    inputs = {"screen": "keyword_two_coordinate_isotope_autokey", "tier": 1, "date": "2026-10-10",
              "owned_paths": ["scripts/tier1_keyword_isotope_autokey.py", "results/tier1_keyword_isotope_autokey_20261010/**"],
              "exact_root_input_allowlist": READ_ROOT, "source_receipts": [receipt(path) for path in files],
              "source_script": receipt(Path(__file__)), "keyword_packet": receipt(KEYS), "corpora": corpora,
              "method_declared_before_Eyes": {
                  "family": FAMILY, "independent_supplied_keywords": 1,
                  "alphabets": "Pinned N=alphabet(normalized keyword,numeric_mixed);K=alphabet(normalized keyword,stable_columnar). Orient0 sigma=N,rho=inverse(K);orient1 sigma=K,rho=inverse(N).",
                  "encode": "c=sigma[(rho(previous_label)+q_plain)%83];virtual initial previous=sigma[0],shared reset per original message.",
                  "decode": "q=(inverse(sigma)[current]-rho(previous))%83;update previous=current unconditionally,including UNKNOWN.",
                  "no_repeat_palette": "F={(inverse(sigma)[c]-rho[c])%83:all83labels};Q=ascending residues not inF. If capacity insufficient skip before Eyes;else use first27 orfirst30 Q entries,inorder.",
                  "inventories": list(INVENTORIES), "orders": "base or dedup normalized keyword characters present,append base remainder. Same supplied word derives both alphabets and displayorder.",
                  "menu": "1176keys x2orientations x2inventories x2orders=maximum9408cases;capacity skips fixed beforeEyeaccess. No sign/offset/seed/reversal/key-fitting menu.",
                  "framing": "One canonical full forward stream;consume all symbols then score/read only suffix[16:]. No body state reset/other trim. UNKNOWN U+FFFD retained in-place.",
                  "score": "Unchanged FI/EN cached Kalevala models:0.5 bigram+0.5 trigram,per-slot floors/context breaks,virtual start and terminal spaces,equal9-message mean. Score diagnostic selects reading only.",
                  "selection": "Top8 FI andtop8 EN across all capacity-eligible cases,tieslowercaseID;union plus first8 starter defaultorient0/Finnish30/base onlywheneligible,without substitutions/backfill. Atmost24 nine-bodysets.",
                  "success": "Substantive coherent English/Finnish under one fixed supplied word/shared rule and exact full numerical reencryption. Validity, score and isolated words are insufficient;no p/null.",
              }, "pre_Eye_capacity": {"maximum_cases": 9408, "eligible_cases": eligible, "skipped_cases": 9408 - eligible,
                                        "capacity_distribution_orientation_count": dict(sorted(capacity_distribution.items())),
                                        "detailed_manifest": receipt(OUT / "generated/PRE_EYE_CAPACITY.csv")},
              "implementation_fixtures": {**checks, "performed_before_Eye_values": True,
                                          "known_keys_not_unknown_solver_recovery": True,
                                          "uniform_state_preservation": "Each fixed allowed q is a permutation of83labels;therefore an independent uniform previous-state distribution remainsuniform. Fixed reset/natural plaintext need not produce uniform empirical frequencies.",
                                          "no_repeat_proof": "Equality output=previous is equivalent to q=inverse(sigma)[previous]-rho(previous),which is excluded fromQ for every previouslabel."},
              "model_summaries": [model["summary"] for model in language_models],
              "duplicate_scope": "Old additive conjugacy used same rank map for current andprevious labels;this rule uses two fixed differently-derived coordinates. No exact supplied-key isotope menu found;not an unknown-permutation fitting or family exclusion.",
              "map_isomorphism_scope": {"node": "stateful", "limits": scope},
              "limits": ["This is an experimental cyclic-table isotope,not an authored Noita instruction.",
                         "Not a universal all-word/all-initial-state perfect-isomorphism model. Observed isomorphs do not establish shared plaintext orthatstrongpremise.",
                         "Only fixed actionbijections preserve uniformstate;this doesnotexplain actual flatfrequencies,mod101 orspecificheader design.",
                         "Public all9 previouslyexposed;no blindholdout. Known-key synthetic controls are implementationchecks.",
                         "Only selected bodysets inspected;other eligible outputs remainunread. No source/score/rule tuning,statisticalnull oroptimizer."],
              "dependencies": "Python standard library;guarded alphabet/invert andsourcefixedlanguage functions only",
              "regenerate": REGENERATE, "preflight_seconds": time.perf_counter() - started}
    write(OUT / "INPUTS.json", inputs)
    return keys, models, prechecks, lang, language_models, inputs


def run():
    started = time.perf_counter()
    keys, models, prechecks, lang, language_models, inputs = prepare()
    raw = (ROOT / "data/derived/messages.json").read_bytes()
    messages = json.loads(raw)["messages"]
    assert len(messages) == 9
    for message in messages.values():
        assert len(message["values"]) == len(message["trigrams"]) >= 16
        assert all(t["value"] == v and t["index"] == i for i, (v, t) in enumerate(zip(message["values"], message["trigrams"])))
        assert all(a != b for a, b in zip(message["values"], message["values"][1:]))
    inputs["Eye_receipt"] = receipt(ROOT / "data/derived/messages.json")
    write(OUT / "INPUTS.json", inputs)
    pre_index = {(r["key_id"], r["orientation"], r["inventory_size"]): r for r in prechecks}
    cases, outputs = [], {}
    for key_index, key in enumerate(keys):
        for orientation in range(2):
            for inventory_index, inventory in enumerate(INVENTORIES):
                sigma, rho, inverse_sigma, offsets = models[key["id"], orientation, inventory_index]
                pre = pre_index[key["id"], orientation, len(inventory)]
                for order_index, kind in enumerate(("base", "keyword_mixed")):
                    case_id = key_index * 8 + orientation * 4 + inventory_index * 2 + order_index
                    if not pre["capacity_eligible"]:
                        cases.append({"case_id": case_id, "key_id": key["id"], "orientation": orientation,
                                      "inventory_size": len(inventory), "letter_order": kind, "status": "SKIPPED_CAPACITY",
                                      "capacity": pre["capacity"], "full_slots": 0, "body_slots": 0, "body_UNKNOWN": 0,
                                      "all_valid_bodies": 0, "all_valid_nine": 0, "FI": "", "EN": ""})
                        continue
                    order = letter_order(key["normalized"], inventory, kind)
                    lookup = dict(zip(offsets, order))
                    transcripts, scores, full_slots, body_slots, unknown, valid = {}, [], 0, 0, 0, 0
                    for name, message in messages.items():
                        cards = message["values"]
                        qvalues = decode_offsets(cards, inverse_sigma, rho, sigma[0])
                        assert encode_offsets(qvalues, sigma, rho) == cards
                        full = "".join(lookup.get(q, UNKNOWN) for q in qvalues)
                        body = full[16:]
                        assert len(body) == len(cards) - 16
                        transcripts[name] = body
                        score, _ = lang["score_codes"](lang["codes_from_text"](body), language_models)
                        scores.append(score)
                        full_slots += len(cards); body_slots += len(body)
                        unknown += body.count(UNKNOWN); valid += int(UNKNOWN not in body)
                        if UNKNOWN not in full:
                            assert encode_offsets([offsets[order.index(ch)] for ch in full], sigma, rho) == cards
                    case = {"case_id": case_id, "key_id": key["id"], "orientation": orientation,
                            "inventory_size": len(inventory), "letter_order": kind, "status": "COMPUTED",
                            "capacity": pre["capacity"], "full_slots": full_slots, "body_slots": body_slots,
                            "body_UNKNOWN": unknown, "all_valid_bodies": valid, "all_valid_nine": int(valid == 9),
                            "FI": sum(s[0] for s in scores) / 9, "EN": sum(s[1] for s in scores) / 9}
                    cases.append(case); outputs[case_id] = transcripts
    assert len(cases) == 9408
    eligible = [case for case in cases if case["status"] == "COMPUTED"]
    assert len(eligible) == inputs["pre_Eye_capacity"]["eligible_cases"]
    top = [sorted(eligible, key=lambda c: (-c[language], c["case_id"]))[:8] for language in ("FI", "EN")]
    fixed = [i * 8 + 2 for i in range(8) if i * 8 + 2 in outputs]
    fixed_skips = [keys[i]["id"] for i in range(8) if i * 8 + 2 not in outputs]
    selected_ids = sorted(set(fixed) | {c["case_id"] for c in top[0] + top[1]})
    assert len(selected_ids) <= 24
    selected = [{"case": cases[i], "literal": keys[i // 8]["literal"], "normalized_key": keys[i // 8]["normalized"],
                 "selection": {"top8_FI": i in {c["case_id"] for c in top[0]}, "top8_EN": i in {c["case_id"] for c in top[1]},
                               "starter_default": i in fixed}, "body_transcripts": outputs[i]} for i in selected_ids]
    write_csv(OUT / "generated/CASE_COUNTS.csv", cases)
    write(OUT / "generated/SELECTED_BODY_TRANSCRIPTS.json", selected)
    result = {"screen": "keyword_two_coordinate_isotope_autokey", "tier": 1, "status": "AWAITING_BOUNDED_MANUAL_INSPECTION",
              "literal_keys": 1176, "independent_keywords_per_family_key_trial": 1,
              "maximum_cases": 9408, "capacity_skipped_cases": 9408 - len(eligible), "computed_cases": len(eligible),
              "message_executions": len(eligible) * 9, "full_slots": sum(c["full_slots"] for c in eligible),
              "header_slots_unscored": len(eligible) * 9 * 16, "body_slots": sum(c["body_slots"] for c in eligible),
              "body_UNKNOWN": sum(c["body_UNKNOWN"] for c in eligible),
              "all_valid_body_messages": sum(c["all_valid_bodies"] for c in eligible),
              "all_valid_nine_body_cases": sum(c["all_valid_nine"] for c in eligible),
              "numerical_full_reencryptions_exact": len(eligible) * 9,
              "top8_FI_case_ids": [c["case_id"] for c in top[0]], "top8_EN_case_ids": [c["case_id"] for c in top[1]],
              "starter_default_case_ids": fixed, "starter_defaults_skipped_capacity": fixed_skips,
              "selected_case_ids": selected_ids, "selected_body_sets": len(selected), "selected_body_outputs": len(selected) * 9,
              "best_FI_EN_scores_diagnostic_only": [top[i][0][language] for i, language in enumerate(("FI", "EN"))],
              "pre_Eye_capacity": inputs["pre_Eye_capacity"], "implementation_fixtures": inputs["implementation_fixtures"],
              "model_summaries": inputs["model_summaries"], "limits": inputs["limits"],
              "source_script": receipt(Path(__file__)), "input_receipt_sha256": receipt(OUT / "INPUTS.json")["sha256"],
              "generated_manifest": [receipt(OUT / "generated" / name) for name in ("PRE_EYE_CAPACITY.csv", "CASE_COUNTS.csv", "SELECTED_BODY_TRANSCRIPTS.json")],
              "dependencies": "Python standard library", "regenerate": REGENERATE, "elapsed_seconds": time.perf_counter() - started}
    write(OUT / "RESULT.json", result)
    print(json.dumps({k: result[k] for k in ("status", "capacity_skipped_cases", "computed_cases", "message_executions", "body_UNKNOWN", "all_valid_nine_body_cases", "selected_body_sets", "starter_defaults_skipped_capacity")}, ensure_ascii=True))


def finalize(assessment):
    assert assessment in ("NOTHING", "SIGNAL")
    result = json.loads((OUT / "RESULT.json").read_text(encoding="utf-8"))
    selected = json.loads((OUT / "generated/SELECTED_BODY_TRANSCRIPTS.json").read_text(encoding="utf-8"))
    with (OUT / "generated/CASE_COUNTS.csv").open(encoding="utf-8", newline="") as handle:
        cases = list(csv.DictReader(handle))
    with (OUT / "generated/PRE_EYE_CAPACITY.csv").open(encoding="utf-8", newline="") as handle:
        prechecks = list(csv.DictReader(handle))
    keys = json.loads(KEYS.read_text(encoding="utf-8"))["keys"]
    selected_by_key = {}
    for item in selected:
        selected_by_key.setdefault(item["case"]["key_id"], []).append(item["case"]["case_id"])
    cases_by_key, pre_by_key = {}, {}
    for case in cases:
        cases_by_key.setdefault(case["key_id"], []).append(case)
    for pre in prechecks:
        pre_by_key.setdefault(pre["key_id"], {})[int(pre["orientation"])] = int(pre["capacity"])
    lines = ["# Literal keyword isotope/autokey trial rows", "", "One independently supplied word derives both fixed coordinates. Capacity skips precede Eyes. NOTHING means bounded selected bodies were inspected; UNCLEAR means computed but not selected, or insufficient preflight capacity. No universal isomorphism or family exclusion claim.", "", "| Family | Literal keyword | Independent keys | Q capacity orientations0/1 | Computed /8 | Capacity skips | Allvalid-nine bodies | Inspected caseIDs | Tier1 |", "|---|---|---:|---|---:|---:|---:|---|---|"]
    status_counts, inspected_key_rows = Counter(), []
    for key in keys:
        owned = [case for case in cases_by_key[key["id"]] if case["status"] == "COMPUTED"]
        chosen = selected_by_key.get(key["id"], [])
        status = assessment if chosen else "UNCLEAR"
        note = status if chosen else ("UNCLEAR: computed, not selected" if owned else "UNCLEAR: capacity insufficient")
        capacities = pre_by_key[key["id"]]
        literal = json.dumps(key["literal"], ensure_ascii=False).replace("|", "&#124;")
        valid = sum(int(case["all_valid_nine"]) for case in owned)
        lines.append(f'| {FAMILY} | {literal} |1|{capacities[0]}/{capacities[1]}|{len(owned)}|{8-len(owned)}|{valid}|{",".join(map(str,chosen)) if chosen else "—"}|{note}|')
        status_counts[status] += 1
        if chosen:
            inspected_key_rows.append({"key_id": key["id"], "literal": key["literal"], "capacity": capacities,
                                       "computed_cases": len(owned), "selected_inspected_case_ids": chosen, "status": status})
    (OUT / "KEY_TRIAL_ROWS.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    result.update({"status": assessment, "literal_key_rows": 1176, "status_counts": dict(status_counts),
                   "inspected_distinct_keys": len(selected_by_key), "uninspected_distinct_keys": 1176 - len(selected_by_key),
                   "inspected_key_rows": inspected_key_rows,
                   "manual_assessment": {"all_selected_case_ids_read": result["selected_case_ids"],
                                         "body_outputs_read": len(selected) * 9,
                                         "finding": "No substantive coherent English/Finnish; UNKNOWNs dominate and isolated words do not supply a decryption." if assessment == "NOTHING" else "Potential readable lead requires parent Tier2 scope.",
                                         "artifact": receipt(OUT / "generated/SELECTED_BODY_TRANSCRIPTS.json")},
                   "key_rows_sha256": receipt(OUT / "KEY_TRIAL_ROWS.md")["sha256"]})
    result["numeric_line"] = (f'{assessment}:{result["computed_cases"]} eligible/{result["maximum_cases"]} maximumcases;'
                              f'{result["capacity_skipped_cases"]} pre-Eye skips;{len(selected)} bodysets/{len(selected)*9} outputs inspected;'
                              f'{len(selected_by_key)} keys inspected;{1176-len(selected_by_key)} readability unexamined;0 coherent passages.')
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
        _, _, _, _, _, inputs = prepare()
        print(json.dumps({"status": "PREPARED", "capacity": inputs["pre_Eye_capacity"], "fixtures": inputs["implementation_fixtures"]}, ensure_ascii=True))
    elif args.run:
        run()
    else:
        assert args.assessment
        finalize(args.assessment)
