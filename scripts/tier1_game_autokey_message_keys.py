"""Per-message inspection selection from existing game-autokey language scores.

No new cipher, key, primer, language score or optimization. Only newly selected
individual messages are reconstructed; exact prior inspected pairs are skipped.
"""
from __future__ import annotations

import argparse
import ast
from collections import Counter, defaultdict
import gzip
import hashlib
import heapq
import itertools
import json
from pathlib import Path
import time
import unicodedata
import zlib

ROOT = Path(r"C:\Users\Vycto\Documents\GitHub\NoitaEyePuzzle")
WORK = Path(__file__).resolve().parents[1]
OUT = WORK / "results/tier1_game_autokey_message_keys_20261010"
ORIGINAL = WORK / "results/tier1_game_seeded_keyword_autokey_20261010"
LANGUAGE = WORK / "results/tier1_game_autokey_language_inspection_20261010"
ORIGINAL_SCRIPT = WORK / "scripts/tier1_game_seeded_keyword_autokey.py"
LANGUAGE_SCRIPT = WORK / "scripts/tier1_game_autokey_language_inspection.py"
PACKET = ROOT / "results/tier1_keyword_autokey_20261010/generated/KEYS.json"
PACKET_SHA = "40e8bdd6b3aa404a1572742406e338d33f36b93cee3d68448582afd95568b835"
NAMES = ("east1", "west1", "east2", "west2", "east3", "west3", "east4", "west4", "east5")
LANGUAGES = ("FI", "EN")
ROOT_READS = ("AGENTS.md", "notes/SOLVE_GOAL.md", "notes/IDEAS.md", "data/research-map.json", "data/derived/messages.json")
REGENERATE = f'python scripts/tier1_game_autokey_message_keys.py --run --keys "{PACKET}"'
METHOD = {
    "hypothesis": "A distinct supplied lore word for each message could produce readable individual messages hidden by a nine-message average.",
    "selection_declared_before_saved_score_access": "For each of9 messages and each fixed FI/EN model, select exactly top2 existing complete82 cases by saved per-message full-slot language score, tie by lower original case ID. Union exact(caseID,message) pairs at most36. Skip pairs present in either previous recorded manual inspection; log skips and do not backfill.",
    "language_probe": "Unchanged source-fixed FI/EN Kalevala add-one conditional bigram/trigram model, equal1/2 weights, retained UNKNOWN/nonletter floor penalties and exact boundary policy from the previous inspection. No rescore or per-slot language switching.",
    "cipher_menu": "Reuse only existing37632 complete82 cases:1176 literal keys x4 seed recipes x2 signs x2 full/body16 canonical-forward frames x2 base/keyword-mixed orders. Primer rank0/reset per message unchanged; no new message-specific primer values.",
    "reconstruction": "Use saved selected case settings, original fixed game-autokey helpers and the named public message; reconstruct only new selected readouts, preserve all case/punctuation/digit/UNKNOWN slots, and verify exact numerical re-encryption.",
    "row_unit": "Each family/literal-key/message row uses one independently supplied word for that message. Separate keys for allnine messages could cost nine words, not one globally shared keyword; this is not a new family/key trial count.",
    "success": "A sustained coherent single-message English/Finnish reading is a lead requiring immediate report; allnine messages ultimately need reproducible decoding. Isolated words, score and printable validity are not SIGNAL.",
    "scope": "New bounded manual inspection of previously computed candidates; no new crypto settings, key optimization, p-value/null, fresh validation, unknown-key recovery or key/family exclusion.",
}


def receipt(path: Path) -> dict:
    data = path.read_bytes()
    return {"path": str(path), "bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}


def write(path: Path, obj) -> None:
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")


def guarded_helpers() -> dict:
    names = {"crc_bzip2", "seed_recipe", "draw", "shuffled_alphabet", "invert", "decrypt", "encrypt", "literal_order", "display_table"}
    constants = {"P", "A", "SCALE", "ALPHABET30", "PALETTE30", "INVENTORY82", "CANON82", "RECIPES"}
    nodes = []
    for node in ast.parse(ORIGINAL_SCRIPT.read_text(encoding="utf-8")).body:
        if isinstance(node, ast.FunctionDef) and node.name in names:
            nodes.append(node)
        elif isinstance(node, ast.Assign):
            declared = {n.id for target in node.targets for n in ast.walk(target) if isinstance(n, ast.Name)}
            if declared and declared <= constants:
                nodes.append(node)
    assert {n.name for n in nodes if isinstance(n, ast.FunctionDef)} == names
    ns = {"itertools": itertools, "unicodedata": unicodedata, "zlib": zlib}
    exec(compile(ast.Module(body=nodes, type_ignores=[]), str(ORIGINAL_SCRIPT), "exec"), ns)
    return ns


def duplicate_check() -> dict:
    terms = ("game_autokey_message_keys", "per-message autokey inspection", "message-specific lore primers")
    matches = {}
    for relative in ("notes/IDEAS.md", "data/research-map.json"):
        matches[relative] = [{"line": i, "text": line[:1200]} for i, line in enumerate((ROOT / relative).read_text(encoding="utf-8").splitlines(), 1)
                             if any(term in line.lower() for term in terms)]
    return {"matches": matches, "conclusion": "Per-message bounded reading selection differs from the prior shared nine-message language mean; cipher/key settings are reused rather than new trials."}


def push(heap: list, score: float, case_id: int, record: dict) -> None:
    item = (score, -case_id, record)
    if len(heap) < 2:
        heapq.heappush(heap, item)
    elif item[:2] > heap[0][:2]:
        heapq.heapreplace(heap, item)


def selection_fixture() -> dict:
    heap = []
    for score, case_id in ((-3.0, 7), (-2.0, 9), (-2.0, 2), (-2.0, 8), (-4.0, 1)):
        push(heap, score, case_id, {"id": case_id})
    assert [rec[2]["id"] for rec in sorted(heap, reverse=True)] == [2, 8]
    selected = {(2, "east1"), (8, "east1"), (2, "west1")}
    prior = {(2, "east1")}
    assert selected - prior == {(8, "east1"), (2, "west1")}
    assert selected & prior == {(2, "east1")}
    return {"status": "PASS", "ties_prefer_lower_original_case_ID": True,
            "exact_case_message_union_and_skip_no_backfill": True, "performed_before_saved_scores": True}


def row_table(packet: dict, audit: dict, manual: dict | None) -> str:
    by_id = {entry["id"]: entry for entry in packet["keys"]}
    groups = defaultdict(list)
    read = {(item["case_id"], item["message"]) for item in (manual or {}).get("outputs", [])}
    for item in audit["selected_pairs"]:
        groups[item["key_id"], item["message"]].append(item)
    lines = ["# Existing game-autokey per-message keyword inspection\n\n",
             f"36 message/language/rank slots yield {audit['selected_distinct_pairs']} distinct case/message pairs; "
             f"{audit['skipped_previously_inspected_pairs']} prior inspected pairs skipped without backfill; "
             f"{len(read)} newly read of {audit['new_pairs']} new selected outputs. "
             f"{audit['unselected_existing_complete82_pairs']} existing case/message pairs were not selected.\n\n",
             "One supplied literal key per row's message. A decoder with distinct keys for allnine could require nine independent words. "
             "These are inspection rows of already computed cases, not new family/key trials; NOTHING does not exclude the key or any uninspected output. "
             "Full new text remains in ignored generated/SELECTED_MESSAGES.json.\n\n",
             "| FAMILY | literal KEY (ID) | message | independent words for this message | selected case IDs | selection lanes | inspection result |\n",
             "|---|---|---|---:|---|---|---|\n"]
    if manual:
        lines.insert(1, "Recorded new manual assessment: **" + manual["status"] + "**. " + manual["summary"] + "\n\n")
    for (key_id, message), items in sorted(groups.items(), key=lambda pair: (NAMES.index(pair[0][1]), pair[0][0])):
        literal = json.dumps(by_id[key_id]["literal"], ensure_ascii=False).replace("|", "&#124;").replace("`", "&#96;")
        lanes = "; ".join(f"{item['case_id']}:" + ",".join(f"{lane['language']}#{lane['rank']}" for lane in item["lanes"]) for item in items)
        new = [item for item in items if not item["previously_inspected"]]
        if all((item["case_id"], message) in read for item in new):
            status = "NOTHING (new bounded inspection)" if new else "NOTHING (prior inspection; skipped)"
        else:
            status = "UNCLEAR: selected, pending inspection"
        lines.append(f"| GAME-FY-CRC-AUTOKEY83 | {literal} ({key_id}) | {message} | 1 | "
                     f"{','.join(str(item['case_id']) for item in items)} | {lanes} | {status} |\n")
    return "".join(lines)


def run(packet_path: Path) -> None:
    start = time.perf_counter()
    OUT.mkdir(parents=True, exist_ok=True)
    gen = OUT / "generated"; gen.mkdir(exist_ok=True)
    retained_manual = None
    if (OUT / "RESULT.json").exists():
        retained_manual = json.loads((OUT / "RESULT.json").read_bytes()).get("manual_inspection")
    duplicate = duplicate_check()
    checks = selection_fixture()
    packet_bytes = packet_path.read_bytes()
    assert len(packet_bytes) == 765762 and hashlib.sha256(packet_bytes).hexdigest() == PACKET_SHA
    packet = json.loads(packet_bytes)
    assert len(packet["keys"]) == 1176
    original_result = json.loads((ORIGINAL / "RESULT.json").read_bytes())
    language_result = json.loads((LANGUAGE / "RESULT.json").read_bytes())
    assert original_result["status"] == language_result["status"] == "NOTHING"
    prior_receipts = []
    for directory, result, script in ((ORIGINAL, original_result, ORIGINAL_SCRIPT), (LANGUAGE, language_result, LANGUAGE_SCRIPT)):
        for name in ("INPUTS.json", "RESULT.json", "KEY_TRIAL_ROWS.md"):
            prior_receipts.append(receipt(directory / name))
        prior_receipts.append(receipt(script))
        for manifest in result["artifacts"]["generated"]:
            path = directory / "generated" / Path(manifest["path"]).name
            current = receipt(path)
            assert (current["bytes"], current["sha256"]) == (manifest["bytes"], manifest["sha256"])
            prior_receipts.append(current)
    previous = defaultdict(list)
    for label, result in (("tiny_probe", original_result), ("shared_mean_corpus_probe", language_result)):
        for case_id in result["manual_inspection"]["case_ids"]:
            for message in NAMES:
                previous[case_id, message].append(label)
    h = guarded_helpers()
    inputs = {"date": "2026-10-10", "schema": "Eye_game_autokey_message_keys_inputs_v1",
              "owned_paths": ["scripts/tier1_game_autokey_message_keys.py", "results/tier1_game_autokey_message_keys_20261010/**"],
              "read_allowlist": [str(ROOT / relative) for relative in ROOT_READS] + [str(packet_path)] + [rec["path"] for rec in prior_receipts],
              "root_source_receipts": [receipt(ROOT / relative) for relative in ROOT_READS if relative != "data/derived/messages.json"],
              "keyword_packet": receipt(packet_path), "previous_trial_receipts": prior_receipts,
              "unchanged_language_method": json.loads((LANGUAGE / "INPUTS.json").read_bytes())["method_declared_before_Eyes"],
              "model_summaries_not_retrained": language_result["model_summaries"], "duplicate_check": duplicate,
              "method_declared_before_saved_scores": METHOD, "selection_checks": checks,
              "regenerate": REGENERATE, "dependencies": "Python3 stdlib; previously generated pinned language-score vectors", "random_seeds": []}
    write(OUT / "INPUTS.json", inputs)
    # First saved Eye score access in this task, after declaration/fixture.
    heaps = {(message, language): [] for message in NAMES for language in LANGUAGES}
    complete_case_ids = set()
    with gzip.open(LANGUAGE / "generated/LANGUAGE_SCORES.jsonl.gz", "rt", encoding="utf-8") as stream:
        for line in stream:
            record = json.loads(line)
            assert record["inventory"] == "complete82" and record["case_id"] not in complete_case_ids
            complete_case_ids.add(record["case_id"])
            assert tuple(item["message"] for item in record["messages"]) == NAMES
            for item in record["messages"]:
                for language in LANGUAGES:
                    push(heaps[item["message"], language], item["scores"][language], record["case_id"], record)
    assert len(complete_case_ids) == 37632
    lanes = []; chosen = {}
    for message in NAMES:
        for language in LANGUAGES:
            for rank, (score, negative_id, record) in enumerate(sorted(heaps[message, language], reverse=True), 1):
                case_id = -negative_id
                lane = {"message": message, "language": language, "rank": rank, "case_id": case_id, "score": score}
                lanes.append(lane)
                item = chosen.setdefault((case_id, message), {"case_id": case_id, "message": message, "key_id": record["key_id"],
                                        "settings": {key: record[key] for key in ("setting_index", "recipe_index", "seed", "sign", "frame", "inventory", "letter_order")},
                                        "saved_message_statistics": next(m for m in record["messages"] if m["message"] == message), "lanes": [],
                                        "previously_inspected": (case_id, message) in previous,
                                        "previous_inspection_sources": previous.get((case_id, message), [])})
                item["lanes"].append({"language": language, "rank": rank, "score": score})
    items = sorted(chosen.values(), key=lambda item: (NAMES.index(item["message"]), item["case_id"]))
    skipped = [item for item in items if item["previously_inspected"]]
    new = [item for item in items if not item["previously_inspected"]]
    prior_complete_pairs = {(case_id, message) for case_id, message in previous if case_id in complete_case_ids}
    audit = {"method": METHOD, "rank_slots": len(lanes), "ranked_lanes": lanes, "selected_pairs": items,
             "existing_complete82_cases": 37632, "existing_complete82_case_message_pairs": 338688,
             "selected_distinct_pairs": len(items), "skipped_previously_inspected_pairs": len(skipped), "new_pairs": len(new),
             "unselected_existing_complete82_pairs": 338688 - len(items),
             "previous_inspected_complete82_pairs": len(prior_complete_pairs),
             "skips": skipped, "no_backfill": True, "no_cipher_or_score_settings_changed": True}
    assert len(lanes) == 36 and len(items) <= 36
    write(gen / "SELECTION_AUDIT.json", audit)
    # Only selected new readouts are decoded; no menu-wide candidate rerun.
    eye_path = ROOT / "data/derived/messages.json"
    eye = json.loads(eye_path.read_bytes())["messages"]
    assert tuple(eye) == NAMES
    inputs["Eye_receipt"] = receipt(eye_path)
    write(OUT / "INPUTS.json", inputs)
    outputs = []
    for item in new:
        entry = packet["keys"][item["case_id"] // 64]
        assert entry["id"] == item["key_id"]
        settings = item["settings"]
        spec = h["seed_recipe"](entry, settings["recipe_index"])
        assert spec["seed"] == settings["seed"]
        sigma = h["shuffled_alphabet"](spec["seed"])
        full = eye[item["message"]]["values"]
        cipher = full if settings["frame"] == "full" else full[16:]
        plain = h["decrypt"](cipher, h["invert"](sigma), settings["sign"])
        assert h["encrypt"](plain, sigma, settings["sign"]) == cipher
        table = h["display_table"](entry["normalized"], "complete82", settings["letter_order"])
        text = "".join(table[value] for value in plain)
        saved = item["saved_message_statistics"]
        assert len(text) == saved["slots"] and text.count("\uFFFD") == saved["cipher_UNKNOWN_slots"]
        outputs.append({**item, "literal_key": entry["literal"], "text_UNKNOWN_UFFFD": text, "exact_numerical_reencryption": True})
    text_path = gen / "SELECTED_MESSAGES.json"
    write(text_path, {"method": METHOD, "new_outputs_only": True, "outputs": outputs})
    manual = None
    if retained_manual and retained_manual.get("status") == "NOTHING":
        if retained_manual.get("selected_messages_sha256") == receipt(text_path)["sha256"] and retained_manual.get("selection_audit_sha256") == receipt(gen / "SELECTION_AUDIT.json")["sha256"]:
            manual = retained_manual
    rows_path = OUT / "KEY_TRIAL_ROWS.md"
    rows_path.write_text(row_table(packet, audit, manual), encoding="utf-8", newline="\n")
    result = {"date": "2026-10-10", "schema": "Eye_game_autokey_message_keys_result_v1",
              "status": "NOTHING" if manual else "UNCLEAR_PENDING_MANUAL_MESSAGE_INSPECTION",
              "numeric_line": f"36 fixed message/language rank slots select {len(items)} distinct case/message readouts; {len(skipped)} previously inspected skips; {len(new)} new full messages; {338688-len(items)} existing readouts unselected; no new crypto/key settings.",
              "counts": {key: audit[key] for key in ("rank_slots", "existing_complete82_cases", "existing_complete82_case_message_pairs", "selected_distinct_pairs", "skipped_previously_inspected_pairs", "new_pairs", "unselected_existing_complete82_pairs", "previous_inspected_complete82_pairs")},
              "selected_pairs": [{"case_id": item["case_id"], "key_id": item["key_id"], "message": item["message"], "skipped": item["previously_inspected"]} for item in items],
              "new_selected_distinct_keys": len({item["key_id"] for item in new}),
              "new_selected_key_message_rows": len({(item["key_id"], item["message"]) for item in new}),
              "new_cipher_key_trial_cases": 0, "unchanged_original_family_literal_key_pairs": 1176,
              "selected_family_literal_key_message_rows": len({(item["key_id"], item["message"]) for item in items}),
              "inspection_coverage": {"previous_inspected_complete82_pairs": len(prior_complete_pairs),
                                      "new_inspected_pairs": len((manual or {}).get("outputs", [])),
                                      "cumulative_inspected_complete82_pairs": len(prior_complete_pairs) + len((manual or {}).get("outputs", [])),
                                      "never_inspected_existing_complete82_pairs": 338688 - len(prior_complete_pairs) - len((manual or {}).get("outputs", [])),
                                      "unselected_this_pass_includes_some_prior_readouts": True,
                                      "per_message_rows_are_not_globally_shared_key_evidence": True},
              "exact_numerical_reencryptions": len(outputs), "implementation_checks": checks,
              "prior_receipts_and_counts_unchanged": True, "no_score_recomputation": True,
              "limitations": [METHOD["scope"], METHOD["row_unit"], "Only top2 per fixed message/language lane are considered; skipping prior readouts does not backfill lower ranks.",
                              "Unselected cases and other candidate keys/primers remain uninspected; no key or family exclusion.",
                              "The fixed poem-trained score may rank other genres, proper names, spelling or languages poorly.",
                              "No optimized nine-key assembly or requirement relaxation is performed; independent message keys are only an inspection hypothesis."],
              "regenerate": REGENERATE, "dependencies": "Python3 stdlib and exact prior input/artifact pins in INPUTS.json", "random_seeds": [],
              "elapsed_seconds": time.perf_counter() - start,
              "artifacts": {"script": receipt(Path(__file__)), "inputs": receipt(OUT / "INPUTS.json"), "key_trial_rows": receipt(rows_path),
                            "generated": [receipt(gen / "SELECTION_AUDIT.json"), receipt(text_path)]}}
    if manual:
        result["manual_inspection"] = manual
    write(OUT / "RESULT.json", result)
    print(json.dumps({"status": result["status"], "numeric_line": result["numeric_line"], "elapsed_seconds": result["elapsed_seconds"],
                      "RESULT": receipt(OUT / "RESULT.json")}), flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--keys", type=Path, default=PACKET)
    parser.add_argument("--run", action="store_true")
    args = parser.parse_args()
    if args.run:
        run(args.keys)
    else:
        print(json.dumps(METHOD, ensure_ascii=False, indent=2))
