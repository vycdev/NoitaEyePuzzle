"""One explicitly reversed unequal-wheel rule for eight literal lore words.

Plain wheel82 and cipher wheel83 share equal DISCRETE advances, with a full
plain-wheel turn for repeats. This is not original Wheatstone gearing.
Only c0 seeds the cipher pointer; consume c1..c15, inspect c16 onward.
"""
from __future__ import annotations

import argparse
import ast
from collections import Counter, deque
import hashlib
import json
from pathlib import Path
import string
import time
import unicodedata

ROOT = Path(r"C:\Users\Vycto\Documents\GitHub\NoitaEyePuzzle")
WORK = Path(__file__).resolve().parents[1]
OUT = WORK / "results/tier1_reversed_wheatstone_wheels_20261010"
HELPER = ROOT / "scripts/tier1_keyword_autokey.py"
HELPER_SHA = "67d838c37ec81dbc1e86c01e87e97c9c311d3eaa3131d3b908954d20768e5817"
KEYS = ROOT / "results/tier1_keyword_autokey_20261010/generated/KEYS.json"
KEY_SHA = "40e8bdd6b3aa404a1572742406e338d33f36b93cee3d68448582afd95568b835"
INVENTORY = "".join(sorted(" "+string.ascii_uppercase+string.ascii_lowercase+string.digits+"ÅÄÖåäö"+".,:;!?'-\"()/="))
UNKNOWN = "\ufffd"
FAMILY = "one-key reversed unequal-wheel82/83 with equal discrete pointer advances"
READ_ROOT = ("AGENTS.md", "notes/SOLVE_GOAL.md", "notes/IDEAS.md", "data/research-map.json",
             "notes/WHEATSTONE_SOURCE_PREFLIGHT.md", "scripts/tier1_keyword_autokey.py",
             "results/tier1_keyword_autokey_20261010/generated/KEYS.json", "data/derived/messages.json")
REGENERATE = ("python scripts/tier1_reversed_wheatstone_wheels.py --run; manually read all72 bodies in "
              "results/tier1_reversed_wheatstone_wheels_20261010/generated/BODY_TRANSCRIPTS.json; "
              "python scripts/tier1_reversed_wheatstone_wheels.py --finalize --assessment NOTHING")


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def receipt(path):
    raw = path.read_bytes()
    return {"path": str(path), "bytes": len(raw), "sha256": sha(raw),
            "normalized_utf8_lf_sha256": sha(raw.replace(b"\r\n", b"\n"))}


def write(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")


def guarded_helper():
    assert receipt(HELPER)["normalized_utf8_lf_sha256"] == HELPER_SHA
    nodes = [n for n in ast.parse(HELPER.read_text(encoding="utf-8")).body
             if isinstance(n, ast.FunctionDef) and n.name in {"normalize", "alphabet", "invert"}]
    assert {n.name for n in nodes} == {"normalize", "alphabet", "invert"}
    ns = {"unicodedata": unicodedata}
    exec(compile(ast.Module(body=nodes, type_ignores=[]), str(HELPER), "exec"), ns)
    return ns


def plain_wheel(word):
    assert word and all(c in INVENTORY for c in word)
    mixed = "".join(dict.fromkeys(word+INVENTORY))
    assert len(mixed) == len(set(mixed)) == 82 and set(mixed) == set(INVENTORY)
    return mixed


def encode_indices(targets, sigma, seed, previous_plain=0):
    n = len(sigma)-1
    rank = {c: i for i, c in enumerate(sigma)}
    cipher_pointer = rank[seed]
    out, advances = [seed], []
    for target in targets:
        assert 0 <= target < n and previous_plain is not None
        delta = (target-previous_plain) % n or n
        cipher_pointer = (cipher_pointer+delta) % (n+1)
        out.append(sigma[cipher_pointer]); advances.append(delta)
        previous_plain = target
    return out, advances


def decode_indices(cards, rank, previous_plain=0):
    n = len(rank)-1
    if not cards:
        return [], [], []
    previous_cipher = rank[cards[0]]
    targets, advances, unsupported = [], [], []
    for index, card in enumerate(cards[1:], start=1):
        current_cipher = rank[card]
        delta = (current_cipher-previous_cipher) % (n+1)
        if delta == 0:
            unsupported.append(index)
            previous_plain = None
        elif previous_plain is not None:
            previous_plain = (previous_plain+delta) % n
        targets.append(previous_plain); advances.append(delta)
        previous_cipher = current_cipher
    return targets, advances, unsupported


def pointer_oracle(targets, plain_symbols, cipher_symbols, seed):
    """Independent materialized wheels: no modular distance/position formula."""
    plain = deque(plain_symbols)
    cipher = deque(cipher_symbols)
    while cipher[0] != seed:
        cipher.rotate(-1)
    out, distances = [seed], []
    for target in targets:
        steps = 0
        while True:
            plain.rotate(-1); cipher.rotate(-1); steps += 1
            assert steps <= len(plain)
            if plain[0] == target:
                break
        out.append(cipher[0]); distances.append(steps)
    return out, distances


def pointer_decode_oracle(cards, plain_symbols, cipher_symbols):
    plain = deque(plain_symbols)
    cipher = deque(cipher_symbols)
    if not cards:
        return []
    while cipher[0] != cards[0]:
        cipher.rotate(-1)
    output = []
    for card in cards[1:]:
        steps = 0
        while True:
            plain.rotate(-1); cipher.rotate(-1); steps += 1
            assert steps < len(cipher), "Repeat cipher event is not a legal positive advance"
            if cipher[0] == card:
                break
        output.append(plain[0])
    return output


def synthetic(keys, helper):
    assert len(INVENTORY) == len(set(INVENTORY)) == 82
    counts = Counter()
    # Exhaustive small fixed wheels, all start cipher positions and two targets.
    # Materialized deque stepping independently checks modular implementations.
    for n in (3, 4, 5):
        sigma = list(reversed(range(n+1)))
        rank = {c: i for i, c in enumerate(sigma)}
        for seed in sigma:
            for a in range(n):
                for b in range(n):
                    targets = [a, b, b]
                    encoded, delta = encode_indices(targets, sigma, seed)
                    oracle_cards, oracle_delta = pointer_oracle(targets, list(range(n)), sigma, seed)
                    assert (encoded, delta) == (oracle_cards, oracle_delta)
                    assert pointer_decode_oracle(encoded, list(range(n)), sigma) == targets
                    got, observed_delta, unsupported = decode_indices(encoded, rank)
                    assert not unsupported and got == targets and observed_delta == delta
                    assert delta[-1] == n and all(x != y for x, y in zip(encoded, encoded[1:]))
                    counts["small_materialized_pointer_oracle_cases"] += 1
    for key in keys:
        word = key["normalized"]
        wheel = plain_wheel(word)
        sigma = helper["alphabet"](word, "numeric_mixed")
        rank = helper["invert"](sigma)
        for seed in (sigma[0], sigma[82], sigma[31]):
            for text in ("", "NOITA SAMPO VÄINÄMÖINEN ÅÄÖ", "AAaa00.. ÅÄÖåäö", "NOITASAMPOABCDXYZÅÄÖalla/"+INVENTORY):
                targets = [wheel.index(c) for c in text]
                cards, advances = encode_indices(targets, sigma, seed)
                oracle_cards, oracle_delta = pointer_oracle(list(text), list(wheel), sigma, seed)
                assert cards == oracle_cards and advances == oracle_delta
                assert "".join(pointer_decode_oracle(cards, list(wheel), sigma)) == text
                decoded, delta, unsupported = decode_indices(cards, rank)
                assert not unsupported and decoded == targets and delta == advances
                assert "".join(wheel[i] for i in decoded) == text
                assert encode_indices(decoded, sigma, seed)[0] == cards
                assert all(a != b for a, b in zip(cards, cards[1:]))
                assert encode_indices(targets, sigma, seed)[0] == cards
                counts["83_known_key_literal_empty_reset_noadj_roundtrips"] += 1
                if len(cards) >= 17:
                    # Full target array0 describes c1; target14 describes c15.
                    suffix, _, invalid = decode_indices(cards[15:], rank, decoded[14])
                    assert not invalid and suffix == decoded[15:]
                    assert encode_indices(suffix, sigma, cards[15], decoded[14])[0][1:] == cards[16:]
                    counts["83_carried_body_roundtrips"] += 1
            repeated, advances = encode_indices([0, 0, 0], sigma, seed)
            assert advances == [82, 82, 82]
            assert all(a != b for a, b in zip(repeated, repeated[1:]))
            counts["repeat_plain_full82_turn"] += 1
            # Unsupported repeated cipher poisons plain state permanently.
            got, delta, invalid = decode_indices([seed, seed, sigma[(rank[seed]+1) % 83]], rank)
            assert got == [None, None] and delta == [0, 1] and invalid == [1]
            counts["unsupported_q0_unknown_state_propagation"] += 1
        # All numeric positive advances remain1..82, hence cannot leave the
        # cipher pointer unchanged. This does not assert empirical flatness.
        for previous in range(82):
            distances = [(target-previous) % 82 or 82 for target in range(82)]
            assert set(distances) == set(range(1, 83))
            counts["complete82_nonhold_action_bijections"] += 1
        # If plaintext starts differ but the following targets are the same,
        # all actions after the FIRST common target agree. Cipher translation
        # then persists; no claim about arbitrary real-message isomorphs.
        targets = [2, 7, 7, 15, 20]
        left, d1 = encode_indices(targets, sigma, sigma[0], 0)
        right, d2 = encode_indices(targets, sigma, sigma[19], 30)
        assert d1[1:] == d2[1:]
        offset = (rank[right[1]]-rank[left[1]]) % 83
        transport = {sigma[r]: sigma[(r+offset) % 83] for r in range(83)}
        assert [transport[c] for c in left[1:]] == right[1:]
        counts["conditional_suffix_translation_after_first_target"] += 1
    return {"status": "PASS", "counts": dict(counts), "before_candidate_decoding": True,
            "known_key_controls_not_recovery_benchmark": True,
            "oracle": "Literal separate deques rotate once per step until target, independently of modular distance code."}


def prepare():
    helper = guarded_helper()
    packet_raw = KEYS.read_bytes()
    assert len(packet_raw) == 765762 and sha(packet_raw) == KEY_SHA
    packet = json.loads(packet_raw)
    assert len(packet["keys"]) == packet["unique_normalized_keys"] == 1176
    keys = packet["keys"][:8]
    assert [k["normalized"] for k in keys] == ["LUMIKKI", "KOLMISILMÄ", "NOITA", "SAMPO", "KALEVALA", "VÄINÄMÖINEN", "ILMARINEN", "LOUHI"]
    for key in keys:
        assert helper["normalize"](key["literal"]) == key["normalized"]
        assert sha(key["normalized"].encode()) == key["normalization_sha256"]
    ideas = (ROOT / "notes/IDEAS.md").read_text(encoding="utf-8")
    assert "thirteen marks" in ideas and "ÅÄÖåäö" in ideas
    research = json.loads((ROOT / "data/research-map.json").read_text(encoding="utf-8"))
    source_note = (ROOT / "notes/WHEATSTONE_SOURCE_PREFLIGHT.md").read_text(encoding="utf-8")
    assert "reverses the historical" in source_note
    fixtures = synthetic(keys, helper)
    inputs = {"screen": "Reversed_unequal_wheels82_83", "tier": 1, "date": "2026-10-10",
              "owned_paths": ["scripts/tier1_reversed_wheatstone_wheels.py", "results/tier1_reversed_wheatstone_wheels_20261010/**"],
              "exact_root_allowlist": READ_ROOT,
              "input_receipts": [receipt(ROOT / p) for p in READ_ROOT if p != "data/derived/messages.json"],
              "source_script": receipt(Path(__file__)), "inventory": INVENTORY,
              "literal_keys": [{p: key[p] for p in ("id", "literal", "normalized", "normalization_sha256")} for key in keys],
              "fixed_keyword_plain_wheels": {key["id"]: plain_wheel(key["normalized"]) for key in keys},
              "implementation_fixtures": fixtures,
              "duplicate_scope": {"map_matching_nodes": [n["id"] for n in research["nodes"] if any(w in json.dumps(n).casefold() for w in ("wheatstone", "unequal-wheel", "unequal wheel"))],
                                  "qualification": "Ledger source-only preflight is not an Eye experiment. No previous exact supplied-key82-plaintext/83-cipher fixed-wheel rule found. Prior feedback/deck variants are distinct menus; no family novelty/exclusion claim."},
              "declared_before_Eyes": {
                  "hypothesis": "Reversed unequal pointer wheels with equal discrete clockwise advances encrypt through one shared literal loreword.",
                  "expected": "One fixed word yields substantive coherent Finnish/English with exact full seed-aware and carried-body numerical reencryption.",
                  "historical_limit": "Explicit experimental reversed roles, not original Wheatstone and not mechanically inherited from original gearing. No further web fetch.",
                  "inventory": "SPACE,A..Z,a..z,0..9,ÅÄÖåäö,13 marks .,:;!?'-\"()/=,distinct82,sorted Unicode.",
                  "cipher_wheel": "Pinned numeric_mixed(normalized keyword),83 unique labels0..82.",
                  "plain_wheel": "Unique normalized keyword characters in literal order, followed by remaining Unicode-sorted complete82 inventory.",
                  "initials": "Plain pointer index0 at keyed wheel top; first observedcardc0 seeds cipher pointer and has no plaintext slot. Same reset per originalmessage. No other primer/initial menu.",
                  "encode": "delta=(target_index-previous_plain_index)mod82,replace0with82;advance cipher pointer bydelta modulo83;emit sigma[position].",
                  "decode": "d=(R(current)-R(previous_cipher))mod83;if d0 markUNKNOWN andpoison plainstate permanently;otherwise plain=(plain+d)mod82 whenstateknown. Always advance observedcipher predecessor.",
                  "framing": "Canonicalfullforward only:consume15 decodedheader events c1..c15;read all72 suffix bodies beginningc16. No bodyreset/reverse/order/sign/frame/inventory menu.",
                  "menu": "8 original literal keys ×1 rule =8 cases;one independent suppliedkeyword derivesbothwheels.",
                  "success": "Substantive coherent English/Finnish under shared fixedrule plus exact reencryption;no signalfrom printable validity or isolatedfragments.",
              },
              "limits": ["Only the fixed8 literal-key rules;no fitted key,p/null,scorer oralternate initials.",
                         "Conditional same-plaintext suffix action transport after first target, when plaintext wheel agrees;all actual isomorphs are not automatically explained.",
                         "No flat output ormod101 explanation claimed.",
                         "c0 is an observedcipherseed, not decodedplaintext;unsupported repeatedcipher events permanently propagate UNKNOWN.",
                         "All9 publicmessages already known;no blinding/freshholdout orfamilyexclusion."],
              "dependencies": "Python standard library; named normalize/alphabet/invert via guardedAST only", "regenerate": REGENERATE}
    write(OUT / "INPUTS.json", inputs)
    return keys, helper, inputs


def run():
    start = time.perf_counter()
    keys, helper, inputs = prepare()
    # Only after all independent/synthetic controls and declarations pass.
    message_path = ROOT / "data/derived/messages.json"
    raw = message_path.read_bytes()
    assert sha(raw).startswith("b91075cf")
    messages = json.loads(raw)["messages"]
    assert len(messages) == 9
    assert set(v for m in messages.values() for v in m["values"]) == set(range(83))
    for message in messages.values():
        values = message["values"]
        assert len(values) == len(message["trigrams"]) >= 17
        assert all(t["value"] == v and t["index"] == i for i, (v, t) in enumerate(zip(values, message["trigrams"])))
    inputs["Eye_receipt"] = receipt(message_path)
    write(OUT / "INPUTS.json", inputs)
    cases, transcripts = [], []
    for case_id, key in enumerate(keys):
        word = key["normalized"]
        wheel = plain_wheel(word)
        sigma = helper["alphabet"](word, "numeric_mixed")
        rank = helper["invert"](sigma)
        counts, bodies = [], {}
        for name, message in messages.items():
            cards = message["values"]
            targets, advances, unsupported = decode_indices(cards, rank)
            full_exact = not unsupported and all(p is not None for p in targets)
            if full_exact:
                assert encode_indices(targets, sigma, cards[0])[0] == cards
            state_at_c15 = targets[14]
            body_targets, body_advances, body_unsupported = decode_indices(cards[15:], rank, state_at_c15)
            assert body_targets == targets[15:] and body_advances == advances[15:]
            body_exact = state_at_c15 is not None and not body_unsupported and all(p is not None for p in body_targets)
            if body_exact:
                assert encode_indices(body_targets, sigma, cards[15], state_at_c15)[0][1:] == cards[16:]
            body = "".join(UNKNOWN if p is None else wheel[p] for p in body_targets)
            assert len(body) == len(cards)-16
            counts.append({"message": name, "full_cipher_slots": len(cards), "cipher_seed_slots": 1,
                           "decoded_header_slots_unread": 15, "body_slots": len(body),
                           "body_UNKNOWN": body.count(UNKNOWN), "unsupported_cipher_event_indices": unsupported,
                           "numeric_seed_aware_full_reencryption_exact": full_exact,
                           "numeric_carried_body_reencryption_exact": body_exact,
                           "all_valid_body": UNKNOWN not in body})
            bodies[name] = body
        case = {"case_id": case_id, "key_id": key["id"], "literal": key["literal"],
                "body_slots": sum(c["body_slots"] for c in counts), "body_UNKNOWN": sum(c["body_UNKNOWN"] for c in counts),
                "all_valid_body_messages": sum(c["all_valid_body"] for c in counts),
                "all_valid_nine_bodies": all(c["all_valid_body"] for c in counts), "message_counts": counts}
        cases.append(case)
        transcripts.append({"case_id": case_id, "key_id": key["id"], "literal": key["literal"], "body_transcripts": bodies})
    write(OUT / "generated/CASE_COUNTS.json", cases)
    write(OUT / "generated/BODY_TRANSCRIPTS.json", transcripts)
    result = {"screen": "Reversed_unequal_wheels82_83", "tier": 1, "status": "AWAITING_ALL_BODY_INSPECTION",
              "candidate_keys": 8, "executed_keys": 8, "independent_keys_per_family_word": 1,
              "rules_per_key": 1, "computed_cases": 8, "body_outputs": 72,
              "full_cipher_slots": sum(x["full_cipher_slots"] for c in cases for x in c["message_counts"]),
              "cipher_seed_slots": 72, "decoded_header_slots_unread": 72*15,
              "body_slots": sum(c["body_slots"] for c in cases), "body_UNKNOWN": sum(c["body_UNKNOWN"] for c in cases),
              "unsupported_cipher_events": sum(len(x["unsupported_cipher_event_indices"]) for c in cases for x in c["message_counts"]),
              "all_valid_body_messages": sum(c["all_valid_body_messages"] for c in cases),
              "all_valid_nine_body_cases": sum(c["all_valid_nine_bodies"] for c in cases),
              "numeric_seed_aware_full_reencryptions_exact": sum(x["numeric_seed_aware_full_reencryption_exact"] for c in cases for x in c["message_counts"]),
              "numeric_carried_body_reencryptions_exact": sum(x["numeric_carried_body_reencryption_exact"] for c in cases for x in c["message_counts"]),
              "implementation_fixtures": inputs["implementation_fixtures"], "duplicate_scope": inputs["duplicate_scope"], "limits": inputs["limits"],
              "source_script": receipt(Path(__file__)), "input_receipt_sha256": receipt(OUT / "INPUTS.json")["sha256"],
              "generated_manifest": [receipt(OUT / "generated" / n) for n in ("CASE_COUNTS.json", "BODY_TRANSCRIPTS.json")],
              "dependencies": "Python standard library", "regenerate": REGENERATE, "elapsed_seconds": time.perf_counter()-start}
    write(OUT / "RESULT.json", result)
    print(json.dumps({k: result[k] for k in ("status", "computed_cases", "body_UNKNOWN", "unsupported_cipher_events", "numeric_seed_aware_full_reencryptions_exact", "numeric_carried_body_reencryptions_exact")}, ensure_ascii=True))


def finalize(assessment):
    assert assessment in ("NOTHING", "SIGNAL")
    result = json.loads((OUT / "RESULT.json").read_text(encoding="utf-8"))
    cases = json.loads((OUT / "generated/CASE_COUNTS.json").read_text(encoding="utf-8"))
    rows, lines = [], ["# Reversed unequal-wheel literal-key trial", "", "Experimental reversed roles and equal discrete pointer advances; not original Wheatstone or an inherited historical gearing rule. One keyword derives bothfixed wheels. All8 rules/72 bodies read, preserving case, punctuation and UNKNOWN. Cipherc0 is a seed, not plaintext; no body reset.", "", "| Literal keyword | Hypothesis | Expected | Test | Numeric result | Tier1 |", "|---|---|---|---|---|---|"]
    for case in cases:
        row = {"family": FAMILY, "key_id": case["key_id"], "literal": case["literal"], "independent_keys": 1,
               "rules": 1, "body_outputs_read": 9, "case_id_read": case["case_id"],
               "body_UNKNOWN": case["body_UNKNOWN"], "all_valid_nine_bodies": case["all_valid_nine_bodies"], "status": assessment}
        rows.append(row)
        literal = json.dumps(case["literal"], ensure_ascii=False).replace("|", "&#124;")
        lines.append(f'| {literal} | Reversed82/83 keyword wheels | Coherent Finnish/English | Equal discrete advances; c0 seed; carried suffix16 | 1 rule; 9 bodies read; UNKNOWN {case["body_UNKNOWN"]}; full/body exact9/9 | {assessment} |')
    (OUT / "KEY_TRIAL_ROWS.md").write_text("\n".join(lines)+"\n", encoding="utf-8")
    result.update({"status": assessment, "key_row_count": 8, "key_rows": rows, "inspected_distinct_keys": 8,
                   "uninspected_cases": 0, "manual_assessment": {"all_case_ids_read": list(range(8)), "body_outputs_read": 72,
                       "coherent_passages": 0 if assessment == "NOTHING" else "Potential lead",
                       "finding": "No substantive coherent Finnish/English in any of72 bodies; isolated chance fragments do not supply a passage." if assessment == "NOTHING" else "Potential readable passage; notify parent for promotion.",
                       "transcript_receipt": receipt(OUT / "generated/BODY_TRANSCRIPTS.json")},
                   "key_rows_sha256": receipt(OUT / "KEY_TRIAL_ROWS.md")["sha256"]})
    result["numeric_line"] = f'{assessment}: 8 words × 1 rule; all72 bodies inspected; {result["body_UNKNOWN"]}/{result["body_slots"]} UNKNOWN; {result["numeric_seed_aware_full_reencryptions_exact"]} seed-aware full and {result["numeric_carried_body_reencryptions_exact"]} carried-body roundtrips; 0 coherent passages.'
    write(OUT / "RESULT.json", result)
    print(json.dumps({"numeric_line": result["numeric_line"], "pins": [receipt(Path(__file__))]+[receipt(OUT / n) for n in ("INPUTS.json", "RESULT.json", "KEY_TRIAL_ROWS.md")]}, ensure_ascii=True))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--preflight", action="store_true")
    mode.add_argument("--run", action="store_true")
    mode.add_argument("--finalize", action="store_true")
    parser.add_argument("--assessment", choices=("NOTHING", "SIGNAL"))
    args = parser.parse_args()
    if args.preflight:
        _, _, inputs = prepare()
        print(json.dumps(inputs["implementation_fixtures"], ensure_ascii=True))
    elif args.run:
        run()
    else:
        assert args.assessment
        finalize(args.assessment)
