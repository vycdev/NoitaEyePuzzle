"""Fixed Kalevala-probe reinspection of previously computed game-autokey cases.

This selects bounded transcripts for human reading, not keys or cipher settings.
No null, p-value, fitted key, external source or claimed family exclusion.
"""
from __future__ import annotations

import argparse
import ast
from collections import Counter
import gzip
import hashlib
import itertools
import json
import math
from pathlib import Path
import re
import time
import unicodedata
import zlib

ROOT = Path(r"C:\Users\Vycto\Documents\GitHub\NoitaEyePuzzle")
WORK = Path(__file__).resolve().parents[1]
OUT = WORK / "results/tier1_game_autokey_language_inspection_20261010"
OLD = WORK / "results/tier1_game_seeded_keyword_autokey_20261010"
OLD_SCRIPT = WORK / "scripts/tier1_game_seeded_keyword_autokey.py"
PACKET = ROOT / "results/tier1_keyword_autokey_20261010/generated/KEYS.json"
PACKET_SHA = "40e8bdd6b3aa404a1572742406e338d33f36b93cee3d68448582afd95568b835"
ALPHABET = " abcdefghijklmnopqrstuvwxyzåäö"
V = len(ALPHABET)
LANGUAGES = ("FI", "EN")
CORPORA = {
    "FI": ("data/reference_texts/kalevala_finnish_pg7000.txt", 658382,
           "23e57fdc123b738f49e31a68ceef2b74b77a83baa0359ffd820f682905283631", "Mieleni minun tekevi,"),
    "EN": ("data/reference_texts/kalevala_english_pg5186.txt", 870311,
           "e98322160b0161120f0d0ceda251ca7f12a38915d33db6d9517734f4489d6017", "In primeval times, a maiden,"),
}
READ_ROOT = ("AGENTS.md", "notes/SOLVE_GOAL.md", "notes/IDEAS.md", "data/research-map.json",
             "data/derived/messages.json", "data/reference_texts/kalevala_manifest.json")
REGENERATE = f'python scripts/tier1_game_autokey_language_inspection.py --run --keys "{PACKET}"'
METHOD = {
    "source_models": "Separate FI/EN pinned Kalevala bodies strictly between Gutenberg START/END markers; internal prefaces/contents remain.",
    "training_normalization": "NFC casefold; a-z/åäö retained; all other characters, punctuation and whitespace become space; consecutive spaces collapsed; no word dictionary.",
    "alphabet": ALPHABET,
    "score": "Add-one conditional bigram and trigram log probabilities over the same 30-character alphabet, weights exactly 1/2 and 1/2. Average over every original slot plus one terminal space; equal mean across nine messages under one fixed language.",
    "candidate_boundaries": "Two virtual starting spaces, one scored terminal space. Literal space and letters are scored after NFC casefold. All other original characters, including digits/punctuation/UNKNOWN, retain one floor-penalized slot and reset both context characters to space. Empty message has floor score.",
    "floor": "For each language, -log(number of training prediction slots+30), the worst possible smoothed conditional probability; no invalid-slot omission or joining across them.",
    "menu": "Only the 37632 complete82 cases already computed: 1176 keys x4 seed recipes x2 signs x2 full/body16 canonical forward frames x2 base/keyword-mixed inventories. Original case IDs/settings/reset/primer0 retained. No signed30 rescan or cipher changes.",
    "selection": "Top12 per language by shared nine-message mean, ties by lower original case ID; union at most24 complete nine-message transcript sets. No per-message language choice.",
    "sanity": "First12 consecutive nonempty opening verse lines in each corpus; join whitespace and convert source curly apostrophe to ASCII only for inventory compatibility. Encrypt with K0001 lumikki, ISO literal, sign+1, full, complete82 base order. Decode correct key and fixed K0002..K0008 literal-key decoys under that same rule. Correct readout must rank first in its own language or stop UNCLEAR without tuning.",
    "success": "Manually inspected substantive coherent English/Finnish under one supplied shared rule with exact re-encryption. Score/validity/isolated words do not constitute SIGNAL.",
    "scope": "New bounded inspection of already computed candidates. Not a fresh validation, statistical test, solver gate, held-out recovery or exclusion of an uninspected key.",
}


def receipt(path: Path) -> dict:
    data = path.read_bytes()
    return {"path": str(path), "bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}


def write(path: Path, obj) -> None:
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")


def helpers() -> dict:
    """Compile only named original constants/functions; never its run/main."""
    definitions = {"crc_bzip2", "seed_recipe", "draw", "shuffled_alphabet", "invert", "decrypt", "encrypt", "literal_order", "display_table"}
    constants = {"P", "A", "SCALE", "ALPHABET30", "PALETTE30", "INVENTORY82", "CANON82", "RECIPES"}
    nodes = []
    for node in ast.parse(OLD_SCRIPT.read_text(encoding="utf-8")).body:
        if isinstance(node, ast.FunctionDef) and node.name in definitions:
            nodes.append(node)
        elif isinstance(node, ast.Assign):
            names = {n.id for target in node.targets for n in ast.walk(target) if isinstance(n, ast.Name)}
            if names and names <= constants:
                nodes.append(node)
    assert {n.name for n in nodes if isinstance(n, ast.FunctionDef)} == definitions
    ns = {"itertools": itertools, "unicodedata": unicodedata, "zlib": zlib}
    exec(compile(ast.Module(body=nodes, type_ignores=[]), str(OLD_SCRIPT), "exec"), ns)
    assert constants <= ns.keys()
    return ns


def corpus_body(text: str) -> str:
    lines = text.splitlines()
    starts = [i for i, line in enumerate(lines) if line.startswith("*** START OF THE PROJECT GUTENBERG EBOOK")]
    ends = [i for i, line in enumerate(lines) if line.startswith("*** END OF THE PROJECT GUTENBERG EBOOK")]
    assert len(starts) == len(ends) == 1 and starts[0] < ends[0]
    return "\n".join(lines[starts[0] + 1:ends[0]])


def train(body: str) -> dict:
    folded = unicodedata.normalize("NFC", body).casefold()
    normalized = re.sub(" +", " ", "".join(ch if ch in ALPHABET else " " for ch in folded)).strip()
    ids = [ALPHABET.index(ch) for ch in normalized] + [0]
    pairs, triples, contexts2, contexts3 = Counter(), Counter(), Counter(), Counter()
    p = q = 0
    for c in ids:
        pairs[q * V + c] += 1
        triples[(p * V + q) * V + c] += 1
        contexts2[q] += 1
        contexts3[p * V + q] += 1
        p, q = q, c
    bigram = [math.log((pairs[q * V + c] + 1) / (contexts2[q] + V)) for q in range(V) for c in range(V)]
    trigram = [math.log((triples[(p * V + q) * V + c] + 1) / (contexts3[p * V + q] + V))
               for p in range(V) for q in range(V) for c in range(V)]
    model = {"bigram": bigram, "trigram": trigram, "floor": -math.log(len(ids) + V),
             "pairs": pairs, "triples": triples, "contexts2": contexts2, "contexts3": contexts3}
    model["summary"] = {"training_prediction_slots": len(ids), "unique_bigrams": len(pairs), "unique_trigrams": len(triples),
                        "floor": model["floor"], "normalized_training_sha256": hashlib.sha256(normalized.encode("utf-8")).hexdigest(),
                        "probability_table_sha256": hashlib.sha256(json.dumps([bigram, trigram], separators=(",", ":")).encode()).hexdigest()}
    return model


def score_codes(codes, models) -> tuple[list[float], int]:
    if not codes:
        return [model["floor"] for model in models], 0
    a, b = models
    b1, t1, f1 = a["bigram"], a["trigram"], a["floor"]
    b2, t2, f2 = b["bigram"], b["trigram"], b["floor"]
    s1 = s2 = 0.0
    p = q = bad = 0
    for c in codes:
        if c < 0:
            s1 += f1; s2 += f2; bad += 1
            p = q = 0
        else:
            i = q * V + c
            j = (p * V + q) * V + c
            s1 += 0.5 * (b1[i] + t1[j])
            s2 += 0.5 * (b2[i] + t2[j])
            p, q = q, c
    i = q * V
    j = (p * V + q) * V
    s1 += 0.5 * (b1[i] + t1[j])
    s2 += 0.5 * (b2[i] + t2[j])
    return [s1 / (len(codes) + 1), s2 / (len(codes) + 1)], bad


def codes_from_text(text: str) -> list[int]:
    # Complete82 characters have one-character NFC/casefold images. Nonletters
    # are UNKNOWN here, including punctuation that was valid in the inventory.
    folded = unicodedata.normalize("NFC", text).casefold()
    return [ALPHABET.index(ch) if ch in ALPHABET else -1 for ch in folded]


def literal_oracle(text: str, model: dict) -> float:
    codes = codes_from_text(text)
    if not codes:
        return model["floor"]
    score = 0.0
    p = q = 0
    for c in codes + [0]:
        if c < 0:
            score += model["floor"]
            p = q = 0
        else:
            score += 0.5 * (math.log((model["pairs"][q * V + c] + 1) / (model["contexts2"][q] + V))
                            + math.log((model["triples"][(p * V + q) * V + c] + 1) / (model["contexts3"][p * V + q] + V)))
            p, q = q, c
    return score / (len(codes) + 1)


def sanity(packet: dict, bodies: dict, models: list, h: dict) -> tuple[dict, dict]:
    oracle_checks = 0
    for text in ("", "a", "ABC ÅÖ", "a, åö?\uFFFD a  ", "ab\uFFFDcd", "   "):
        scores, _ = score_codes(codes_from_text(text), models)
        for score, model in zip(scores, models):
            assert abs(score - literal_oracle(text, model)) < 1e-12
            oracle_checks += 1
    assert score_codes(codes_from_text("ABC ÅÖ"), models) == score_codes(codes_from_text("abc åö"), models)
    assert score_codes(codes_from_text("ab\uFFFDcd"), models)[1] == 1
    assert score_codes(codes_from_text("1,!?"), models)[1] == 4
    assert h["seed_recipe"](packet["keys"][0], 0)["seed"] >= 1
    records = []
    ranks_pass = True
    for language_index, language in enumerate(LANGUAGES):
        lines = bodies[language].splitlines()
        start = next(i for i, line in enumerate(lines) if line.strip() == CORPORA[language][3])
        selected = [line.strip() for line in lines[start:] if line.strip()][:12]
        assert len(selected) == 12
        plaintext = unicodedata.normalize("NFC", " ".join(selected)).replace("’", "'")
        table = h["display_table"](packet["keys"][0]["normalized"], "complete82", "base")
        lookup = {ch: i for i, ch in enumerate(table) if i > 0}
        assert all(ch in lookup for ch in plaintext)
        numeric = [lookup[ch] for ch in plaintext]
        spec = h["seed_recipe"](packet["keys"][0], 0)
        sigma = h["shuffled_alphabet"](spec["seed"])
        cipher = h["encrypt"](numeric, sigma, 1)
        assert h["decrypt"](cipher, h["invert"](sigma), 1) == numeric
        controls = []
        for entry in packet["keys"][:8]:
            ds = h["shuffled_alphabet"](h["seed_recipe"](entry, 0)["seed"])
            plain = h["decrypt"](cipher, h["invert"](ds), 1)
            assert h["encrypt"](plain, ds, 1) == cipher
            displayed = "".join(table[value] for value in plain)
            scores, bad = score_codes(codes_from_text(displayed), models)
            controls.append({"key_id": entry["id"], "literal": entry["literal"], "scores": dict(zip(LANGUAGES, scores)),
                             "language_penalized_slots": bad, "text_UNKNOWN_UFFFD": displayed, "exact_reencryption": True})
        assert controls[0]["text_UNKNOWN_UFFFD"] == plaintext
        ordering = sorted(controls, key=lambda rec: (-rec["scores"][language], rec["key_id"]))
        rank = next(i for i, rec in enumerate(ordering, 1) if rec["key_id"] == "K0001")
        ranks_pass &= rank == 1
        records.append({"language": language, "source_opening_lines": 12, "slots": len(plaintext), "correct_key_rank": rank,
                        "decoy_count": 7, "controls": controls, "known_plaintext": plaintext,
                        "source_start_anchor": CORPORA[language][3], "not_blind_or_solver_gate": True})
    summary = {"status": "PASS" if ranks_pass else "UNCLEAR", "literal_score_oracle_checks": oracle_checks,
               "casefold_invalid_slot_context_reset_checks": True, "known_source_opening_fixture_exact_recovery": True,
               "correct_key_ranks": {rec["language"]: rec["correct_key_rank"] for rec in records},
               "wrong_literal_key_decoys_per_language": 7, "performed_before_Eye_read": True,
               "controls_in_training_corpora_not_held_out": True, "no_tuning_on_controls": True}
    return summary, {"method": METHOD["sanity"], "records": records}


def duplicate_check() -> dict:
    terms = ("game_autokey_language_inspection", "corpus-probe reinspection", "autokey language inspection")
    matches = {}
    for relative in ("notes/IDEAS.md", "data/research-map.json"):
        matches[relative] = [{"line": i, "text": line[:1200]} for i, line in enumerate((ROOT / relative).read_text(encoding="utf-8").splitlines(), 1)
                             if any(term in line.lower() for term in terms)]
    return {"matches": matches, "conclusion": "New source-fixed bounded plaintext reinspection of existing cases; prior tiny word/bigram probe did not read every key/case. No new cipher/key menu."}


def keep(top: list, rec: dict, language: str) -> None:
    top.append(rec)
    top.sort(key=lambda item: (-item["scores"][language], item["case_id"]))
    del top[12:]


def coverage(packet: dict, old_manual: dict, new_manual: dict | None = None) -> dict:
    prior = {f"K{case_id // 64 + 1:04d}" for case_id in old_manual["case_ids"]}
    new = {f"K{case_id // 64 + 1:04d}" for case_id in (new_manual or {}).get("case_ids", [])}
    return {"literal_keys": len(packet["keys"]), "previous_probe_inspected_keys": len(prior),
            "new_corpus_probe_inspected_keys": len(new), "newly_inspected_distinct_keys": len(new - prior),
            "cumulative_inspected_distinct_keys": len(prior | new), "uninspected_distinct_keys": len(packet["keys"]) - len(prior | new),
            "previous_probe_key_ids": sorted(prior), "new_corpus_probe_key_ids": sorted(new),
            "cumulative_key_ids": sorted(prior | new), "no_key_exclusion_or_exhaustive_case_inspection": True}


def row_table(packet: dict, key_best: dict, selected: dict, old_manual: dict, new_manual: dict | None) -> str:
    cov = coverage(packet, old_manual, new_manual)
    prior, new = set(cov["previous_probe_key_ids"]), set(cov["new_corpus_probe_key_ids"])
    lines = ["# Game-autokey fixed corpus-probe inspection rows\n\n",
             f"Inspection coverage: {cov['new_corpus_probe_inspected_keys']} keys inspected in this new corpus selection; "
             f"{cov['newly_inspected_distinct_keys']} newly covered; {cov['cumulative_inspected_distinct_keys']} cumulative inspected "
             f"and {cov['uninspected_distinct_keys']} uninspected of1176. Prior tiny-probe inspection covers19 keys. "
             "NOTHING means bounded transcript inspection only; no key's settings were read exhaustively and no uninspected key is excluded.\n\n",
             "The cipher/keyword settings and old numerical receipts are unchanged. Shared nine-message FI/EN means select at most24 transcript sets; individual messages never choose their language. Scores are selection aids, not decryption evidence. Full text stays in ignored generated/TRANSCRIPTS.json.\n\n",
             "| FAMILY | literal KEY (ID) | complete82 cases | best FI score; case | best EN score; case | selected corpus cases | inspection result |\n",
             "|---|---|---:|---|---|---|---|\n"]
    if new_manual:
        lines.insert(1, "Recorded new manual assessment: **" + new_manual["status"] + "**. " + new_manual["summary"] + "\n\n")
    for entry in packet["keys"]:
        key_id = entry["id"]
        literal = json.dumps(entry["literal"], ensure_ascii=False).replace("|", "&#124;").replace("`", "&#96;")
        best = key_best[key_id]
        ids = sorted(rec["case_id"] for rec in selected.values() if rec["key_id"] == key_id)
        if key_id in new:
            result = "NOTHING (corpus-probe bounded inspection)"
        elif key_id in prior:
            result = "NOTHING (prior tiny-probe inspection only)"
        else:
            result = "UNCLEAR: computed, not selected for full inspection"
        lines.append(f"| GAME-FY-CRC-AUTOKEY83 | {literal} ({key_id}) | 32 | {best['FI']['score']:.8f}; {best['FI']['case_id']} | "
                     f"{best['EN']['score']:.8f}; {best['EN']['case_id']} | {','.join(map(str, ids)) or 'none'} | {result} |\n")
    return "".join(lines)


def run(packet_path: Path) -> None:
    start = time.perf_counter()
    OUT.mkdir(parents=True, exist_ok=True)
    gen = OUT / "generated"; gen.mkdir(exist_ok=True)
    previous_manual = None
    if (OUT / "RESULT.json").exists():
        previous_manual = json.loads((OUT / "RESULT.json").read_bytes()).get("manual_inspection")
    packet_bytes = packet_path.read_bytes()
    assert len(packet_bytes) == 765762 and hashlib.sha256(packet_bytes).hexdigest() == PACKET_SHA
    packet = json.loads(packet_bytes)
    assert len(packet["keys"]) == 1176
    old_result = json.loads((OLD / "RESULT.json").read_bytes())
    assert old_result["status"] == "NOTHING"
    # Only allowlisted original files; hash validation changes none of them.
    original_generated_receipts = []
    allowed_generated = {"KEYS.json", "SEEDS_AND_COLLISIONS.json", "CASES.jsonl.gz", "TRANSCRIPTS.json"}
    for rec in old_result["artifacts"]["generated"]:
        name = Path(rec["path"]).name
        assert name in allowed_generated
        current = receipt(OLD / "generated" / name)
        assert (current["bytes"], current["sha256"]) == (rec["bytes"], rec["sha256"])
        original_generated_receipts.append(current)
    assert {Path(rec["path"]).name for rec in original_generated_receipts} == allowed_generated
    seeds = json.loads((OLD / "generated/SEEDS_AND_COLLISIONS.json").read_bytes())["seed_rows"]
    bodies, models, corpus_receipts = {}, [], []
    for language in LANGUAGES:
        relative, size, expected, _ = CORPORA[language]
        path = ROOT / relative
        rec = receipt(path)
        assert rec["bytes"] == size and rec["sha256"] == expected
        corpus_receipts.append({"language": language, **rec})
        bodies[language] = corpus_body(path.read_text(encoding="utf-8-sig"))
        models.append(train(bodies[language]))
    h = helpers()
    checks, controls = sanity(packet, bodies, models, h)
    write(gen / "SANITY_CONTROLS.json", controls)
    inputs = {"date": "2026-10-10", "schema": "Eye_game_autokey_language_inspection_inputs_v1",
              "owned_paths": ["scripts/tier1_game_autokey_language_inspection.py", "results/tier1_game_autokey_language_inspection_20261010/**"],
              "read_allowlist": [str(ROOT / relative) for relative in READ_ROOT] + [str(ROOT / c[0]) for c in CORPORA.values()]
                  + [str(OLD_SCRIPT), str(OLD / "INPUTS.json"), str(OLD / "RESULT.json"), str(OLD / "KEY_TRIAL_ROWS.md")]
                  + [rec["path"] for rec in original_generated_receipts] + [str(packet_path)],
              "root_source_receipts": [receipt(ROOT / relative) for relative in READ_ROOT if relative != "data/derived/messages.json"],
              "keyword_packet": receipt(packet_path), "corpora": corpus_receipts,
              "original_trial_script": receipt(OLD_SCRIPT), "original_INPUTS": receipt(OLD / "INPUTS.json"),
              "original_RESULT": receipt(OLD / "RESULT.json"), "original_key_rows": receipt(OLD / "KEY_TRIAL_ROWS.md"),
              "original_generated_manifests": original_generated_receipts,
              "duplicate_check": duplicate_check(), "method_declared_before_Eyes": METHOD,
              "model_summaries": {language: model["summary"] for language, model in zip(LANGUAGES, models)},
              "implementation_and_probe_checks": checks, "regenerate": REGENERATE, "dependencies": "Python3 standard library only", "random_seeds": []}
    write(OUT / "INPUTS.json", inputs)
    if checks["status"] != "PASS":
        write(OUT / "RESULT.json", {"status": "UNCLEAR", "reason": "Known source readout did not rank first against fixed decoys; no Eye reinspection and no tuning.",
                                      "checks": checks, "Eyecases": 0, "regenerate": REGENERATE,
                                      "artifacts": {"script": receipt(Path(__file__)), "inputs": receipt(OUT / "INPUTS.json"), "generated": [receipt(gen / "SANITY_CONTROLS.json")]}})
        print(json.dumps(checks)); return
    # First actual Eye-value access of this new inspection, after fixed checks.
    eye_path = ROOT / "data/derived/messages.json"
    eye = json.loads(eye_path.read_bytes())["messages"]
    names = list(eye)
    full = [msg["values"] for msg in eye.values()]
    assert names == ["east1", "west1", "east2", "west2", "east3", "west3", "east4", "west4", "east5"]
    frames = {"full": full, "body16": [seq[16:] for seq in full]}
    inputs["Eye_receipt"] = receipt(eye_path)
    write(OUT / "INPUTS.json", inputs)
    top = {language: [] for language in LANGUAGES}
    key_best = {entry["id"]: {} for entry in packet["keys"]}
    scores_path = gen / "LANGUAGE_SCORES.jsonl.gz"
    old_counts = Counter()
    cases = msgcases = reencryptions = 0
    cached_key = None
    with gzip.open(OLD / "generated/CASES.jsonl.gz", "rt", encoding="utf-8") as original_stream, scores_path.open("wb") as raw:
        with gzip.GzipFile(filename="", mode="wb", fileobj=raw, mtime=0, compresslevel=6) as stream:
            for line in original_stream:
                original = json.loads(line)
                if original["inventory"] != "complete82":
                    continue
                key_index = original["case_id"] // 64
                entry = packet["keys"][key_index]
                key_id = entry["id"]
                assert original["key_id"] == key_id
                if cached_key != key_id:
                    cached_key = key_id
                    plain_cache = {}
                    for recipe_index in range(4):
                        spec = seeds[key_index]["recipes"][recipe_index]
                        assert h["seed_recipe"](entry, recipe_index) == spec
                        sigma = h["shuffled_alphabet"](spec["seed"])
                        ranks = h["invert"](sigma)
                        for sign in (1, -1):
                            for frame in ("full", "body16"):
                                plains = [h["decrypt"](cipher, ranks, sign) for cipher in frames[frame]]
                                for cipher, plain in zip(frames[frame], plains):
                                    assert h["encrypt"](plain, sigma, sign) == cipher
                                    reencryptions += 1
                                plain_cache[recipe_index, sign, frame] = plains
                    tables = {order: h["display_table"](entry["normalized"], "complete82", order) for order in ("base", "keyword_mixed")}
                    code_tables = {order: [codes_from_text(ch)[0] for ch in table] for order, table in tables.items()}
                recipe, sign, frame, order = (original[key] for key in ("recipe_index", "sign", "frame", "letter_order"))
                assert original["seed"] == seeds[key_index]["recipes"][recipe]["seed"]
                plains = plain_cache[recipe, sign, frame]
                table, code_table = tables[order], code_tables[order]
                msgrecords = []
                scores = [0.0, 0.0]
                slots = invalid = valid_messages = 0
                for name, plain, saved in zip(names, plains, original["messages"]):
                    codes = [code_table[value] for value in plain]
                    message_scores, penalized = score_codes(codes, models)
                    bad = plain.count(0)
                    assert saved["message"] == name and saved["slots"] == len(plain) and saved["invalid_UNKNOWN"] == bad
                    assert saved["all_valid"] == (bad == 0)
                    scores = [a + b / 9 for a, b in zip(scores, message_scores)]
                    slots += len(plain); invalid += bad; valid_messages += bad == 0
                    msgrecords.append({"message": name, "slots": len(plain), "cipher_UNKNOWN_slots": bad,
                                       "language_penalized_slots": penalized, "scores": dict(zip(LANGUAGES, message_scores)), "exact_reencryption": True})
                assert slots == original["slots"] and invalid == original["invalid_UNKNOWN"]
                assert valid_messages == original["all_valid_messages"] and (valid_messages == 9) == original["all_valid_nine"]
                old_counts.update({"cases": 1, "message_cases": 9, "slots": slots, "invalid_UNKNOWN": invalid,
                                   "all_valid_message_cases": valid_messages, "all_valid_nine_cases": valid_messages == 9})
                rec = {"case_id": original["case_id"], "key_id": key_id, "setting_index": original["setting_index"],
                       "recipe_index": recipe, "seed": original["seed"], "sign": sign, "frame": frame, "inventory": "complete82", "letter_order": order,
                       "scores": dict(zip(LANGUAGES, scores)), "slots": slots, "cipher_UNKNOWN_slots": invalid,
                       "all_valid_messages": valid_messages, "messages": msgrecords}
                stream.write((json.dumps(rec, ensure_ascii=False, separators=(",", ":")) + "\n").encode("utf-8"))
                selection = {**rec, "literal": entry["literal"], "normalized": entry["normalized"],
                             "messages": [{**record, "text_UNKNOWN_UFFFD": "".join(table[value] for value in plain)} for record, plain in zip(msgrecords, plains)]}
                for language in LANGUAGES:
                    keep(top[language], selection, language)
                    best = key_best[key_id].get(language)
                    if best is None or (scores[LANGUAGES.index(language)], -rec["case_id"]) > (best["score"], -best["case_id"]):
                        key_best[key_id][language] = {"score": scores[LANGUAGES.index(language)], "case_id": rec["case_id"]}
                cases += 1; msgcases += 9
                if cases % 9408 == 0:
                    print(json.dumps({"completed_complete82_cases": cases, "elapsed_seconds": time.perf_counter() - start}), flush=True)
    assert cases == 37632 and msgcases == 338688 and reencryptions == 169344
    for key, value in old_counts.items():
        assert old_result["inventory_totals"]["complete82"][key] == value
    selected = {rec["case_id"]: rec for language in LANGUAGES for rec in top[language]}
    assert len(selected) <= 24
    transcript_obj = {"method": METHOD, "selection_only_not_decryption_evidence": True,
                      "top12_case_ids_by_language": {language: [rec["case_id"] for rec in top[language]] for language in LANGUAGES},
                      "cases": sorted(selected.values(), key=lambda rec: rec["case_id"])}
    write(gen / "TRANSCRIPTS.json", transcript_obj)
    retained = None
    if previous_manual and previous_manual.get("status") == "NOTHING":
        if previous_manual.get("transcript_sha256") == receipt(gen / "TRANSCRIPTS.json")["sha256"] and previous_manual.get("score_counts_sha256") == receipt(scores_path)["sha256"]:
            retained = previous_manual
    rows_path = OUT / "KEY_TRIAL_ROWS.md"
    rows_path.write_text(row_table(packet, key_best, selected, old_result["manual_inspection"], retained), encoding="utf-8", newline="\n")
    result = {"date": "2026-10-10", "schema": "Eye_game_autokey_language_inspection_result_v1",
              "status": "NOTHING" if retained else "UNCLEAR_PENDING_MANUAL_TRANSCRIPT_INSPECTION",
              "numeric_line": f"37632 unchanged complete82 cases/338688 message cases; source-fixed FI/EN top12 union {len(selected)} transcript sets/{9*len(selected)} full messages; known-source rank FI={checks['correct_key_ranks']['FI']}/8, EN={checks['correct_key_ranks']['EN']}/8.",
              "existing_complete82_counts_verified": dict(old_counts), "numerical_frame_reencryptions": reencryptions,
              "probe_checks": checks, "model_summaries": inputs["model_summaries"],
              "top12_by_language": {language: [{"case_id": rec["case_id"], "key_id": rec["key_id"], "score": rec["scores"][language]} for rec in top[language]] for language in LANGUAGES},
              "selected_case_ids": sorted(selected), "selected_transcript_sets": len(selected), "selected_message_outputs": len(selected)*9,
              "inspection_coverage": coverage(packet, old_result["manual_inspection"], retained),
              "key_best_scores": key_best, "previous_manual_assessment_unchanged": old_result["manual_inspection"],
              "limitations": [METHOD["scope"], "Kalevala is an available language proxy; poem style, spelling, proper names or other plaintext languages may rank poorly.",
                              "Known opening-verse controls occur in model training and are sanity checks only.",
                              "Casefold only affects the selection score; full displayed case, punctuation, digit and UNKNOWN positions are retained for reading.",
                              "At most24 transcripts are read; per-key NOTHING does not mean all32 complete82 or all64 original settings were inspected.",
                              "Previously unselected transcripts remain uninspected; score alone or a short language-like fragment is not a solution.",
                              "No new cipher/key settings, p-value, null, key optimization, independent validation or source authorship inference."],
              "regenerate": REGENERATE, "dependencies": "Python3 stdlib only; exact input/source pins in INPUTS.json", "random_seeds": [],
              "elapsed_seconds": time.perf_counter() - start,
              "artifacts": {"script": receipt(Path(__file__)), "inputs": receipt(OUT / "INPUTS.json"), "key_trial_rows": receipt(rows_path),
                            "generated": [receipt(path) for path in (gen / "SANITY_CONTROLS.json", scores_path, gen / "TRANSCRIPTS.json")]}}
    if retained:
        result["manual_inspection"] = retained
    write(OUT / "RESULT.json", result)
    print(json.dumps({"status": result["status"], "numeric_line": result["numeric_line"], "elapsed_seconds": result["elapsed_seconds"],
                      "RESULT": receipt(OUT / "RESULT.json")}), flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--keys", type=Path, default=PACKET)
    parser.add_argument("--run", action="store_true")
    arguments = parser.parse_args()
    if arguments.run:
        run(arguments.keys)
    else:
        print(json.dumps(METHOD, ensure_ascii=False, indent=2))
