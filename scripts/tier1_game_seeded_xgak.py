"""Bounded one-key CRC/Park-Miller removal-sampled XGAK readouts; stdlib only.

All source helpers are guarded AST definitions, never module/main execution.
The source-game shuffle style does not authenticate these guessed Eye rules.
"""
from __future__ import annotations

import argparse
import ast
from collections import Counter, deque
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
OUT = WORK / "results/tier1_game_seeded_xgak_20261010"
PACKET = ROOT / "results/tier1_keyword_autokey_20261010/generated/KEYS.json"
PACKET_SHA = "40e8bdd6b3aa404a1572742406e338d33f36b93cee3d68448582afd95568b835"
PACKET_BYTES = 765762
XGAK = WORK / "scripts/tier1_keyword_xgak.py"
GAME = ROOT / "scripts/tier1_game_seeded_keyword_autokey.py"
LANG = ROOT / "scripts/tier1_game_autokey_language_inspection.py"
FAMILY = "one-key CRC/PM removal-sampled position-dependent XGAK"
MENU = tuple(itertools.product(range(4), ("spread30", "complete82"),
                               ("base", "keyword_mixed"), ("full", "body16")))
READ_ROOT = (
    "AGENTS.md", "notes/SOLVE_GOAL.md", "notes/IDEAS.md", "notes/GAME_MECHANISMS_LOCAL.md",
    "data/research-map.json", "data/derived/messages.json",
    "scripts/tier1_game_seeded_keyword_autokey.py",
    "results/tier1_game_seeded_keyword_autokey_20261010/INPUTS.json",
    "results/tier1_game_seeded_keyword_autokey_20261010/RESULT.json",
    "scripts/tier1_game_autokey_language_inspection.py",
    "results/tier1_game_autokey_language_inspection_20261010/INPUTS.json",
    "results/tier1_game_autokey_language_inspection_20261010/RESULT.json",
    "data/reference_texts/kalevala_manifest.json",
    "data/reference_texts/kalevala_finnish_pg7000.txt",
    "data/reference_texts/kalevala_english_pg5186.txt",
    "results/tier1_keyword_autokey_20261010/generated/KEYS.json",
)
READ_WORK = ("scripts/tier1_keyword_xgak.py", "results/tier1_keyword_xgak_20261010/INPUTS.json",
             "results/tier1_keyword_xgak_20261010/RESULT.json")
REGENERATE = (f'python scripts/tier1_game_seeded_xgak.py --run --keys "{PACKET}"; '
              'inspect generated/SELECTED_TRANSCRIPTS.json; '
              'python scripts/tier1_game_seeded_xgak.py --finalize --assessment NOTHING')


def sha(data):
    return hashlib.sha256(data).hexdigest()


def receipt(path):
    data = path.read_bytes()
    return {"path": str(path), "bytes": len(data), "sha256": sha(data),
            "normalized_utf8_lf_sha256": sha(data.replace(b"\r\n", b"\n"))}


def write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def guarded(path, functions, constants, namespace):
    nodes = []
    for node in ast.parse(path.read_text(encoding="utf-8")).body:
        if isinstance(node, ast.FunctionDef) and node.name in functions:
            nodes.append(node)
        elif isinstance(node, ast.Assign):
            names = {n.id for target in node.targets for n in ast.walk(target) if isinstance(n, ast.Name)}
            if names and names <= constants:
                nodes.append(node)
    assert {n.name for n in nodes if isinstance(n, ast.FunctionDef)} == functions
    ns = dict(namespace)
    exec(compile(ast.Module(body=nodes, type_ignores=[]), str(path), "exec"), ns)
    assert constants <= ns.keys()
    return ns


def helpers():
    ns = {"itertools": itertools, "unicodedata": unicodedata, "zlib": zlib,
          "Counter": Counter, "re": re, "math": math, "hashlib": hashlib, "json": json}
    game = guarded(GAME, {"crc_bzip2", "seed_recipe", "draw", "literal_order", "inspect_probe"},
                   {"P", "A", "SCALE", "ALPHABET30", "INVENTORY82", "CANON82", "RECIPES",
                    "EN_WORDS", "FI_WORDS", "EN_BIGRAMS", "FI_BIGRAMS", "WORDS", "BIGRAMS", "WORD_RE"}, ns)
    lang = guarded(LANG, {"corpus_body", "train", "score_codes", "codes_from_text"},
                   {"ALPHABET", "V", "LANGUAGES", "CORPORA"}, ns)
    old = guarded(XGAK, {"verify_messages", "markdown_literal"}, {"ALPHABET", "RANKS"}, {"json": json})
    assert game["ALPHABET30"] == old["ALPHABET"] and len(old["RANKS"]) == 30
    assert len(game["CANON82"]) == len(set(game["CANON82"])) == 82
    assert game["crc_bzip2"](b"123456789") == 0xFC891918
    assert zlib.crc32(b"123456789") & 0xFFFFFFFF == 0xCBF43926
    return game, lang, old


def removal_shuffle(source, state, game):
    """Advance even for a final size-one pool. Pinned binary64 draw, zero-based."""
    pool, out = list(source), []
    for size in range(len(pool), 0, -1):
        state = (game["A"] * state) % game["P"]
        j = game["draw"](state, size)
        assert 0 <= j < size
        out.append(pool.pop(j))
    return tuple(out), state


def expand(seed, game):
    initial, state = removal_shuffle(range(83), seed, game)
    rows = []
    for r in range(83):
        tail, state = removal_shuffle((i for i in range(83) if i != r), state, game)
        rows.append((r,) + tail)
    assert sorted(initial) == list(range(83))
    assert all(sorted(q) == list(range(83)) and q[0] == r for r, q in enumerate(rows))
    assert state == seed * pow(game["A"], 6889, game["P"]) % game["P"]
    return initial, tuple(rows), state


def encrypt_positions(positions, initial, rows):
    deck, cards = list(initial), []
    for r in positions:
        cards.append(deck[r])
        deck = [deck[i] for i in rows[r]]
        assert deck[0] == cards[-1]
    return cards, deck


def decode_positions(cards, initial, rows):
    deck, positions = list(initial), []
    for card in cards:
        r = deck.index(card)
        positions.append(r)
        deck = [deck[i] for i in rows[r]]
        assert deck[0] == card
    return positions, deck


def orbit_access(rows, allowed):
    """Every initial card position that can reach an allowed read position.

    Edge old position j -> inverse(Q_r)[j]. Reverse BFS supplies a valid action
    word sending that card to an allowed position, followed by its emission.
    """
    predecessors = [[] for _ in range(83)]
    for r in allowed:
        inverse = [0] * 83
        for new, old in enumerate(rows[r]):
            inverse[old] = new
        for old, new in enumerate(inverse):
            predecessors[new].append((old, r))
    witnesses = {r: [] for r in allowed}
    queue = deque(allowed)
    while queue:
        new = queue.popleft()
        for old, r in predecessors[new]:
            if old not in witnesses:
                witnesses[old] = [r] + witnesses[new]
                queue.append(old)
    for pos, word in witnesses.items():
        tracked = pos
        for r in word:
            tracked = rows[r].index(tracked)
        assert tracked in allowed
    return {"accessible_initial_positions": len(witnesses),
            "unreachable_positions": sorted(set(range(83)) - witnesses.keys()),
            "maximum_actions_to_selectable_position": max(map(len, witnesses.values()))}


def fixture_checks(banks, game, old, keywords):
    checks = Counter()
    assert tuple(MENU) == tuple(itertools.product(range(4), ("spread30", "complete82"),
                                                  ("base", "keyword_mixed"), ("full", "body16")))
    for key_id, _, initial, rows, _ in banks:
        for inventory in ("spread30", "complete82"):
            allowed = old["RANKS"] if inventory == "spread30" else tuple(range(1, 83))
            orbit = orbit_access(rows, allowed)
            checks["orbit_access_checks"] += 1
            # No Eye data: a card at any accessible position has a valid finite
            # action word bringing it into the selectable register.
            checks["full83_orbit_access"] += int(orbit["accessible_initial_positions"] == 83)
            for positions in ([], list(allowed), [allowed[(17 * j + 3) % len(allowed)] for j in range(249)]):
                cards, final = encrypt_positions(positions, initial, rows)
                decoded, final2 = decode_positions(cards, initial, rows)
                assert decoded == positions and final == final2
                assert all(a != b for a, b in zip(cards, cards[1:]))
                assert encrypt_positions(positions, initial, rows)[0] == cards
                checks["numerical_roundtrips_and_reset"] += 1
                renamed = tuple((17 * c + 5) % 83 for c in initial)
                cards2, _ = encrypt_positions(positions, renamed, rows)
                assert cards2 == [(17 * c + 5) % 83 for c in cards]
                checks["common_action_label_isomorphism"] += 1
            for order_kind in ("base", "keyword_mixed"):
                # A literal known-key plaintext, not an unknown-key recovery.
                key = keywords[key_id]
                order = game["literal_order"](key, "signed30" if inventory == "spread30" else "complete82", order_kind)
                text = "NOITA JA SAMPO" if inventory == "spread30" else "Noita, SamPo 2026! ÅÄÖåäö"
                pos = [allowed[order.index(ch)] for ch in text]
                cards, _ = encrypt_positions(pos, initial, rows)
                got, _ = decode_positions(cards, initial, rows)
                assert "".join(order[allowed.index(r)] for r in got) == text
                checks["literal_known_key_roundtrips"] += 1
        # Reserved r0 stays the hold even when invalid, and still shuffles tail.
        cards, _ = encrypt_positions([0, 0, 1, 0], initial, rows)
        assert cards[0] == cards[1] == initial[0]
        assert decode_positions(cards, initial, rows)[0] == [0, 0, 1, 0]
        checks["reserved_Q0_controls"] += 1
    # Independent tiny removal oracle establishes advancement at size1.
    state = 1
    expected = []
    pool = [0, 1, 2]
    while pool:
        state = game["A"] * state % game["P"]
        j = int(len(pool) * (state * game["SCALE"]))
        expected.append(pool.pop(j))
    actual, end = removal_shuffle(range(3), 1, game)
    assert list(actual) == expected and end == state == pow(game["A"], 3, game["P"])
    assert removal_shuffle([42], 1, game) == ((42,), game["A"])
    assert removal_shuffle([], 1, game) == ((), 1)
    return {**checks, "permutation_bijections": True, "6889_steps_including_size1_draws": True,
            "no_adjacent_repeats_for_every_nonhold_action": "Emitted D[r] becomes new hold0; next permitted r is nonzero in a bijective deck.",
            "complete82_universal_reach": "Any nonhold card emits now; hold card moves nonhold after any permitted action and then emits.",
            "known_key_fixtures_not_recovery_benchmark": True, "performed_before_Eye_values": True}


def protocol(game, old):
    return {
        "family": FAMILY, "independent_supplied_keywords": 1,
        "derived_transition_rows": 83, "nonhold_rows": 82, "reserved_Q0": "Q0[0]=0; diagnostic invalid extension, tail permuted normally",
        "keys": "Only packet first8 literal lore starters; no aliases or alternate spellings after outputs",
        "seed_recipes": game["RECIPES"], "seed": "1+(unsigned CRC mod2147483646); ISO-HDLC or BZIP2 on exact literal NFC UTF8 or unchanged normalized packet UTF8",
        "sampler": "Advance state=(16807*state)%2147483647 BEFORE every draw. j=-int(binary64(size)*(binary64(state)*-4.656612875e-10)); remove zero-based j from remaining ascending-source pool.",
        "stream": "Initial deck ascending0..82 removal shuffle including size1 (83 draws). Continue same state, rows r0..82: Qr=[r]+removal_shuffle(ascending all indices except r),82 draws inclsize1. Total6889 advances. No reseeding.",
        "update": "Emit D[r], then newD[j]=oldD[Qr[j]]. Decode observed card's current r; update every event, including UNKNOWN/r0.",
        "spread30": {"positions": old["RANKS"], "base_order": game["ALPHABET30"]},
        "complete82": {"positions": "1..82", "inventory": game["INVENTORY82"], "base_order": game["CANON82"]},
        "keyword_mixed": "Deduplicate normalized keyword characters present in selected inventory; append base remainder",
        "frames": "Canonical forward full or values[16:], each resets to same initial deck independently for each original message. No joins/reverse/clock/depth menus.",
        "menu": "recipe,inventory,letter_order,frame;4x2x2x2=32 framed cases/key,256 total",
        "UNKNOWN": "U+FFFD for every position outside permitted register; no omission; Qr update remains known. Literal punctuation/case retained.",
        "selection": "Top8 tiny common-word/bigram probe (lexicographic hits then lowcaseID), top8 fixed FI, top8 fixed EN, union atmost24; plus8 starter fixed ISO-literal/complete82/base/full cases, dedup bycaseID. All nine transcripts per selected case.",
        "scorer": "Unchanged guarded game-autokey FI/EN corpus bigram/trigram score,0.5 each, equal mean9. All nonmodel chars floor and context break; virtual start/terminal spaces. Selection diagnostic only.",
        "success": "Substantive coherent English/Finnish under one fixed shared rule and exact re-encryption. Allvalid/isolated words/probe/model scores are insufficient. No p-value or null.",
        "source_limits": "Removal style is source-observed for spells; keywordCRC linkage, ParkMiller October identity, positional transition expansion and inventories are unverified Eye adaptations.",
    }


def prepare(key_path):
    started = time.perf_counter()
    assert key_path.resolve() == PACKET.resolve()
    sources = [receipt(ROOT / name) for name in READ_ROOT if name not in
               ("data/derived/messages.json", "data/reference_texts/kalevala_finnish_pg7000.txt", "data/reference_texts/kalevala_english_pg5186.txt")]
    sources += [receipt(WORK / name) for name in READ_WORK]
    ideas = (ROOT / "notes/IDEAS.md").read_text(encoding="utf-8")
    research = json.loads((ROOT / "data/research-map.json").read_text(encoding="utf-8"))
    assert "XGAK" in ideas or "xgak" in ideas.lower()
    game, lang, old = helpers()
    data = key_path.read_bytes()
    assert len(data) == PACKET_BYTES and sha(data) == PACKET_SHA
    packet = json.loads(data)
    assert packet["unique_normalized_keys"] == len(packet["keys"]) == 1176
    keys = packet["keys"][:8]
    assert [key["normalized"] for key in keys] == ["LUMIKKI", "KOLMISILMÄ", "NOITA", "SAMPO", "KALEVALA", "VÄINÄMÖINEN", "ILMARINEN", "LOUHI"]
    banks = []
    records = []
    for key in keys:
        assert sha(key["normalized"].encode()) == key["normalization_sha256"]
        for recipe in range(4):
            seed = game["seed_recipe"](key, recipe)
            initial, rows, end = expand(seed["seed"], game)
            banks.append((key["id"], recipe, initial, rows, end))
            records.append({"key_id": key["id"], **seed, "final_state": end,
                            "initial_deck_sha256": sha(bytes(initial)),
                            "transition_rows_sha256": sha(bytes(i for row in rows for i in row)),
                            "spread30_access": orbit_access(rows, old["RANKS"]),
                            "complete82_access": orbit_access(rows, tuple(range(1, 83)))})
    fixtures = fixture_checks(banks, game, old, {key["id"]: key["normalized"] for key in keys})
    declared = protocol(game, old)
    manifest = json.loads((ROOT / "data/reference_texts/kalevala_manifest.json").read_text(encoding="utf-8"))
    corpus_records = {record["path"]: record for record in manifest}
    models = []
    for language in lang["LANGUAGES"]:
        name, size, digest, _ = lang["CORPORA"][language]
        raw = (ROOT / name).read_bytes()
        assert (len(raw), sha(raw)) == (size, digest)
        assert (corpus_records[name]["size_bytes"], corpus_records[name]["sha256"]) == (size, digest)
        models.append(lang["train"](lang["corpus_body"](raw.decode("utf-8-sig"))))
        sources.append(receipt(ROOT / name))
    # Pure scorer cases: UNKNOWN not punctuation deletion, casefold unchanged.
    assert lang["codes_from_text"]("ÅÄÖåäö!")[-1] == -1
    assert lang["codes_from_text"]("A") == lang["codes_from_text"]("a")
    assert lang["score_codes"]([-1], models)[1] == 1
    inputs = {"screen": "game_seeded_XGAK", "tier": 1, "date": "2026-10-10",
              "owned_paths": ["scripts/tier1_game_seeded_xgak.py", "results/tier1_game_seeded_xgak_20261010/**"],
              "exact_root_input_allowlist": READ_ROOT, "exact_worktree_input_allowlist": READ_WORK,
              "sources": sources, "source_script": receipt(Path(__file__)),
              "keyword_packet": receipt(key_path), "literal_keys": [{k: key[k] for k in ("id", "literal", "normalized", "normalization_sha256", "origins")} for key in keys],
              "protocol_declared_before_Eyes": declared, "implementation_fixtures": fixtures,
              "seed_expansions": records, "model_summaries": [model["summary"] for model in models],
              "duplicate_scope": "Existing common-shuffle deck and keyword hash/unicode XGAK differ in their transition construction; game CRC Fisher-Yates autokey differs in state/update. This exact continuously removal-sampled Qr expansion was not found in ledger/map. No novelty/family-exclusion claim.",
              "sampler_prior_pin": json.loads((ROOT / "results/tier1_game_seeded_keyword_autokey_20261010/INPUTS.json").read_text(encoding="utf-8"))["sampler_source_pin_from_existing_receipts"],
              "limits": ["Public allnine already exposed; no hidden holdout.", "Guarded AST constants/functions only; no imported source/main, native assets or game execution.", "Only32 cases/key, scores select atmost32 transcripts; unselected settings remain unread.", "No p/null, language optimizer, rule tuning or authored Eye instruction."],
              "dependencies": "Python standard library", "regenerate": REGENERATE,
              "preflight_seconds": time.perf_counter() - started}
    write(OUT / "INPUTS.json", inputs)
    return keys, banks, game, lang, old, models, inputs


def render(cards, initial, rows, allowed, order):
    positions, final = decode_positions(cards, initial, rows)
    mapping = dict(zip(allowed, order))
    text = "".join(mapping.get(r, "\ufffd") for r in positions)
    reencryption, final2 = encrypt_positions(positions, initial, rows)
    assert reencryption == cards and final == final2
    invalid = sum(r not in mapping for r in positions)
    if not invalid:
        literal = [allowed[order.index(ch)] for ch in text]
        assert encrypt_positions(literal, initial, rows)[0] == cards
    longest = current = 0
    for r in positions:
        current = current + 1 if r in mapping else 0
        longest = max(longest, current)
    return text, {"slots": len(cards), "UNKNOWN": invalid, "rank0": positions.count(0),
                  "longest_valid_run": longest, "all_valid": invalid == 0,
                  "numerical_reencryption_exact": True, "literal_reencryption_exact": not invalid}


def run(key_path):
    started = time.perf_counter()
    keys, banks, game, lang, old, models, inputs = prepare(key_path)
    # First Eye values accessed only after frozen menu and deterministic fixtures.
    raw = (ROOT / "data/derived/messages.json").read_bytes()
    packet = json.loads(raw)
    old["verify_messages"](packet)
    messages = packet["messages"]
    inputs["Eye_receipt"] = receipt(ROOT / "data/derived/messages.json")
    write(OUT / "INPUTS.json", inputs)
    bank_index = {(key, recipe): (initial, rows) for key, recipe, initial, rows, _ in banks}
    access = {(r["key_id"], r["recipe_index"], inv): r[inv + "_access"]["accessible_initial_positions"]
              for r in inputs["seed_expansions"] for inv in ("spread30", "complete82")}
    cases, outputs = [], {}
    for key_index, key in enumerate(keys):
        for setting_index, (recipe, inventory, order_kind, frame) in enumerate(MENU):
            case_id = key_index * 32 + setting_index
            base = {"case_id": case_id, "key_id": key["id"], "literal": key["literal"],
                    "recipe_index": recipe, "inventory": inventory, "letter_order": order_kind, "frame": frame}
            if access[key["id"], recipe, inventory] < 83:
                cases.append({**base, "status": "SKIPPED_STRUCTURALLY_PRECLUDED_ORBIT", "message_counts": []})
                continue
            initial, rows = bank_index[key["id"], recipe]
            allowed = old["RANKS"] if inventory == "spread30" else tuple(range(1, 83))
            order = game["literal_order"](key["normalized"], "signed30" if inventory == "spread30" else "complete82", order_kind)
            transcripts, counts, scores = {}, [], []
            probes = Counter()
            for name, message in messages.items():
                cards = message["values"][16:] if frame == "body16" else message["values"]
                text, count = render(cards, initial, rows, allowed, order)
                transcripts[name] = text
                score, bad = lang["score_codes"](lang["codes_from_text"](text), models)
                scores.append(score)
                probe = game["inspect_probe"](text)
                probes["words"] += probe["whole_common_word_hits"]
                probes["bigrams"] += probe["adjacent_bigram_hits"]
                counts.append({"message": name, **count, "scorer_floor_slots": bad})
            cases.append({**base, "status": "COMPUTED", "slots": sum(c["slots"] for c in counts),
                          "UNKNOWN": sum(c["UNKNOWN"] for c in counts), "rank0": sum(c["rank0"] for c in counts),
                          "all_valid_messages": sum(c["all_valid"] for c in counts),
                          "all_valid_nine": all(c["all_valid"] for c in counts),
                          "longest_valid_run": max(c["longest_valid_run"] for c in counts),
                          "tiny_probe": dict(probes), "FI_EN_scores": [sum(s[i] for s in scores) / 9 for i in range(2)],
                          "message_counts": counts})
            outputs[case_id] = transcripts
    computed = [case for case in cases if case["status"] == "COMPUTED"]
    tiny = sorted(computed, key=lambda c: (-c["tiny_probe"]["words"], -c["tiny_probe"]["bigrams"], c["case_id"]))[:8]
    top = [sorted(computed, key=lambda c: (-c["FI_EN_scores"][i], c["case_id"]))[:8] for i in range(2)]
    selected = sorted({c["case_id"] for c in tiny + top[0] + top[1]})
    fixed_setting = MENU.index((0, "complete82", "base", "full"))
    fixed = [i * 32 + fixed_setting for i in range(8) if i * 32 + fixed_setting in outputs]
    selected = sorted(set(selected + fixed))
    assert len(selected) <= 32
    generated = OUT / "generated"
    write(generated / "CASE_COUNTS.json", cases)
    selected_records = [{"case": cases[i], "selection": {"top_tiny": i in {c["case_id"] for c in tiny},
                        "top_FI": i in {c["case_id"] for c in top[0]}, "top_EN": i in {c["case_id"] for c in top[1]},
                        "starter_fixed": i in fixed}, "transcripts": outputs[i]} for i in selected]
    write(generated / "SELECTED_TRANSCRIPTS.json", selected_records)
    result = {"screen": "game_seeded_XGAK", "tier": 1, "status": "AWAITING_BOUNDED_MANUAL_INSPECTION",
              "literal_keys": 8, "independent_keywords_per_trial": 1, "derived_transition_rows_per_recipe": 83,
              "seed_recipes": 4, "settings_per_key": 32, "settings_total": 256,
              "computed_cases": len(computed), "skipped_structurally_precluded_cases": 256 - len(computed),
              "message_executions": len(computed) * 9, "events": sum(c["slots"] for c in computed),
              "UNKNOWN_events": sum(c["UNKNOWN"] for c in computed), "reserved_rank0_events": sum(c["rank0"] for c in computed),
              "all_valid_message_executions": sum(c["all_valid_messages"] for c in computed),
              "all_valid_nine_cases": sum(c["all_valid_nine"] for c in computed),
              "inventory_counts": {inv: {"cases": sum(c["inventory"] == inv for c in computed),
                                        "UNKNOWN": sum(c["UNKNOWN"] for c in computed if c["inventory"] == inv),
                                        "all_valid_nine": sum(c["all_valid_nine"] for c in computed if c["inventory"] == inv)} for inv in ("spread30", "complete82")},
              "numerical_message_reencryptions_exact": len(computed) * 9,
              "literal_reencryptions_exact_allvalid_messages": sum(c["all_valid_messages"] for c in computed),
              "selected_case_ids": selected, "selected_transcript_sets": len(selected),
              "selected_message_outputs": len(selected) * 9, "selection_cap": "atmost24 combinedtop8 tiny/FI/EN plus8fixed starters",
              "top8_tiny_case_ids": [c["case_id"] for c in tiny], "top8_FI_case_ids": [c["case_id"] for c in top[0]],
              "top8_EN_case_ids": [c["case_id"] for c in top[1]], "starter_fixed_case_ids": fixed,
              "best_FI_EN_scores_diagnostic_only": [top[i][0]["FI_EN_scores"][i] for i in range(2)],
              "implementation_fixtures": inputs["implementation_fixtures"], "protocol": inputs["protocol_declared_before_Eyes"],
              "model_summaries": inputs["model_summaries"], "limits": inputs["limits"],
              "source_script": receipt(Path(__file__)), "input_receipt_sha256": receipt(OUT / "INPUTS.json")["sha256"],
              "generated_manifest": [receipt(generated / name) for name in ("CASE_COUNTS.json", "SELECTED_TRANSCRIPTS.json")],
              "regenerate": REGENERATE, "dependencies": "Python standard library", "elapsed_seconds": time.perf_counter() - started}
    write(OUT / "RESULT.json", result)
    print(json.dumps({k: result[k] for k in ("status", "settings_total", "events", "UNKNOWN_events", "all_valid_message_executions", "all_valid_nine_cases", "selected_transcript_sets")}, ensure_ascii=True))


def finalize(assessment):
    assert assessment in ("NOTHING", "SIGNAL")
    result = json.loads((OUT / "RESULT.json").read_text(encoding="utf-8"))
    selected = json.loads((OUT / "generated/SELECTED_TRANSCRIPTS.json").read_text(encoding="utf-8"))
    cases = json.loads((OUT / "generated/CASE_COUNTS.json").read_text(encoding="utf-8"))
    keys = json.loads((OUT / "INPUTS.json").read_text(encoding="utf-8"))["literal_keys"]
    inspected_keys = {item["case"]["key_id"] for item in selected}
    key_rows = []
    lines = ["# Tier1 literal keyword trial rows", "", "Bounded direct readouts; one independently supplied keyword,83 derived transition rows per recipe. Complete82 validity is expected and does not establish language.", "", "| Family | Literal keyword | Independent keys | Computed /32 | Allvalid messages | Nine-message candidates | Full transcripts inspected | Tier1 |", "|---|---|---:|---:|---:|---:|---:|---|"]
    for key in keys:
        owned = [c for c in cases if c["key_id"] == key["id"] and c["status"] == "COMPUTED"]
        inspected = [item for item in selected if item["case"]["key_id"] == key["id"]]
        status = assessment if inspected else ("NOTHING" if owned and all(c["UNKNOWN"] == c["slots"] for c in owned) else "UNCLEAR")
        row = {"family": FAMILY, "literal_key": key["literal"], "key_id": key["id"], "independent_keys": 1,
               "computed_cases": len(owned), "all_valid_message_cases": sum(c["all_valid_messages"] for c in owned),
               "nine_message_candidates": sum(c["all_valid_nine"] for c in owned), "inspected_cases": [item["case"]["case_id"] for item in inspected],
               "status": status, "scope": "Selected transcripts read; other computed settings not selected for full inspection" if inspected else "Computed; unselected full readability remains unexamined"}
        key_rows.append(row)
        literal = json.dumps(key["literal"], ensure_ascii=False).replace("|", "&#124;")
        lines.append(f'| {FAMILY} | {literal} |1|{len(owned)}|{row["all_valid_message_cases"]}|{row["nine_message_candidates"]}|{len(inspected)}|{status}|')
    (OUT / "KEY_TRIAL_ROWS.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    result.update({"status": assessment, "key_rows": key_rows, "key_row_count": 8,
                   "inspected_distinct_keys": len(inspected_keys), "uninspected_distinct_keys": 8 - len(inspected_keys),
                   "manual_inspection": {"all_selected_case_ids_read": result["selected_case_ids"],
                                         "all_selected_message_outputs_read": len(selected) * 9,
                                         "assessment": "No substantive coherent Finnish/English passages; isolated words and bigrams are chance diagnostics." if assessment == "NOTHING" else "Potential coherent passage requires parent Tier2 scope.",
                                         "coverage": "Every selected nine-message set, including each starter fixed case, inspected. Unselected settings not claimed read.",
                                         "transcript_artifact": receipt(OUT / "generated/SELECTED_TRANSCRIPTS.json")},
                   "key_rows_sha256": receipt(OUT / "KEY_TRIAL_ROWS.md")["sha256"]})
    result["numeric_line"] = (f'{assessment}:8 keys;256 framed cases;{result["message_executions"]} message executions;'
                              f'{result["all_valid_nine_cases"]} allvalid-nine;{len(selected)} inspected nine-message sets/{len(selected)*9} outputs;'
                              f'{len(inspected_keys)} keys inspected;0 coherent passages.' if assessment == "NOTHING" else "Potential readable lead")
    write(OUT / "RESULT.json", result)
    print(json.dumps({"status": assessment, "numeric_line": result["numeric_line"], "source_script": result["source_script"],
                      "INPUTS": receipt(OUT / "INPUTS.json"), "RESULT": receipt(OUT / "RESULT.json"), "KEY_TRIAL_ROWS": receipt(OUT / "KEY_TRIAL_ROWS.md")}, ensure_ascii=True))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--preflight", action="store_true")
    mode.add_argument("--run", action="store_true")
    mode.add_argument("--finalize", action="store_true")
    parser.add_argument("--assessment", choices=("NOTHING", "SIGNAL"))
    parser.add_argument("--keys", type=Path, default=PACKET)
    args = parser.parse_args()
    if args.preflight:
        _, _, _, _, _, _, inputs = prepare(args.keys)
        print(json.dumps({"status": "PREPARED", "cases": 256, "fixtures": inputs["implementation_fixtures"], "seed_states": len(inputs["seed_expansions"])}, ensure_ascii=True))
    elif args.run:
        run(args.keys)
    else:
        assert args.assessment
        finalize(args.assessment)
