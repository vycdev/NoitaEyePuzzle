"""Fixed Solitaire83 generator plus experimental cyclic nonrepeat layer.

Official 54-card examples are checked before the public Eye packet is read.
Only eight pinned literal lore keys, identity/numeric-mixed label alphabets,
and one carried-header suffix16 framing are used. No language model/search.
"""
from __future__ import annotations

import argparse
import ast
from collections import Counter
import hashlib
import json
from pathlib import Path
import time

ROOT = Path(r"C:\Users\Vycto\Documents\GitHub\NoitaEyePuzzle")
WORK = Path(__file__).resolve().parents[1]
OUT = WORK / "results/tier1_solitaire83_cyclic_20261010"
KEYS = ROOT / "results/tier1_keyword_autokey_20261010/generated/KEYS.json"
KEY_SHA = "40e8bdd6b3aa404a1572742406e338d33f36b93cee3d68448582afd95568b835"
ALPHABET_SCRIPT = ROOT / "scripts/tier1_keyword_autokey.py"
ALPHABET_SHA = "67d838c37ec81dbc1e86c01e87e97c9c311d3eaa3131d3b908954d20768e5817"
INVENTORY = "ABCDEFGHIJKLMNOPQRSTUVWXYZ ÅÄÖ"
KEY_ALPHABET = "ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ"
LABEL_ORDERS = ("identity", "numeric_mixed")
PRIMARY_URL = "https://www.schneier.com/academic/solitaire/"
ROUND_CAP = 1000
UNKNOWN = "\ufffd"
READ_ROOT = ("AGENTS.md", "notes/SOLVE_GOAL.md", "notes/IDEAS.md", "data/research-map.json",
             "data/derived/messages.json", "scripts/tier1_keyword_autokey.py",
             "results/tier1_keyword_autokey_20261010/INPUTS.json",
             "results/tier1_keyword_autokey_20261010/RESULT.json",
             "results/tier1_keyword_autokey_20261010/generated/KEYS.json")
REGENERATE = ("python scripts/tier1_solitaire83_cyclic.py --run; manually read every body in "
              "results/tier1_solitaire83_cyclic_20261010/generated/BODY_TRANSCRIPTS.json; "
              "python scripts/tier1_solitaire83_cyclic.py --finalize --assessment NOTHING")


def sha(data):
    return hashlib.sha256(data).hexdigest()


def receipt(path):
    raw = path.read_bytes()
    return {"path": str(path), "bytes": len(raw), "sha256": sha(raw),
            "normalized_utf8_lf_sha256": sha(raw.replace(b"\r\n", b"\n"))}


def write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def alphabet_helper():
    assert receipt(ALPHABET_SCRIPT)["normalized_utf8_lf_sha256"] == ALPHABET_SHA
    nodes = [n for n in ast.parse(ALPHABET_SCRIPT.read_text(encoding="utf-8")).body
             if isinstance(n, ast.FunctionDef) and n.name in {"alphabet", "invert"}]
    assert {n.name for n in nodes} == {"alphabet", "invert"}
    namespace = {}
    exec(compile(ast.Module(body=nodes, type_ignores=[]), str(ALPHABET_SCRIPT), "exec"), namespace)
    return namespace


class GeneratorCap(Exception):
    pass


class Solitaire:
    def __init__(self, size=83, deck=None):
        assert size >= 4
        self.size = size
        self.deck = list(range(1, size+1)) if deck is None else list(deck)
        assert sorted(self.deck) == list(range(1, size+1))
        self.rounds = self.outputs = self.rejections = self.maximum_output_rounds = 0

    def move_joker(self, card, distance):
        for _ in range(distance):
            index = self.deck.index(card)
            self.deck.pop(index)
            self.deck.insert(1 if index == self.size-1 else index+1, card)

    def count_cut(self, count):
        assert 0 <= count < self.size
        bottom = self.deck[-1]
        self.deck = self.deck[count:-1] + self.deck[:count] + [bottom]

    def round(self):
        self.move_joker(self.size-1, 1)
        self.move_joker(self.size, 2)
        first, last = sorted((self.deck.index(self.size-1), self.deck.index(self.size)))
        self.deck = self.deck[last+1:] + self.deck[first:last+1] + self.deck[:first]
        self.count_cut(min(self.deck[-1], self.size-1))
        self.rounds += 1

    def raw_output(self):
        self.round()
        # Published raw-output vectors use the common joker count, not the
        # distinct physical B-joker identifier. Either joker is rejected.
        return min(self.deck[min(self.deck[0], self.size-1)], self.size-1)

    def output(self, cap=ROUND_CAP):
        for used in range(1, cap+1):
            raw = self.raw_output()
            if raw <= self.size-2:
                self.outputs += 1
                self.maximum_output_rounds = max(self.maximum_output_rounds, used)
                return raw
            self.rejections += 1
        raise GeneratorCap(f"No non-joker output in {cap} rounds")

    def key(self, word):
        for char in word:
            # No optional final joker placement, skipped characters or extra key.
            count = KEY_ALPHABET.index(char) + 1
            self.round()
            self.count_cut(count)
        assert sorted(self.deck) == list(range(1, self.size+1))
        return self


def stream(word, length, size=83):
    generator = Solitaire(size).key(word)
    values = [generator.output() for _ in range(length)]
    return values, {"keying_rounds": len(word), "generator_rounds": generator.rounds-len(word),
                    "outputs": generator.outputs, "joker_rejections": generator.rejections,
                    "maximum_rounds_per_output": generator.maximum_output_rounds,
                    "initial_keyed_deck_sha256": sha(json.dumps(Solitaire(size).key(word).deck, separators=(",", ":")).encode())}


def encode_numeric(plain, keystream, sigma, previous_rank=0):
    assert len(plain) == len(keystream)
    out = []
    for p, k in zip(plain, keystream):
        assert 0 <= p < 82 and 1 <= k <= 81
        previous_rank = (previous_rank + 1 + (p+k) % 82) % 83
        out.append(sigma[previous_rank])
    return out


def decode_numeric(cards, keystream, rank, previous_rank=0):
    assert len(cards) == len(keystream)
    out, invalid = [], []
    for t, (card, k) in enumerate(zip(cards, keystream)):
        current = rank[card]
        q = (current-previous_rank) % 83
        out.append(None if q == 0 else (q-1-k) % 82)
        if q == 0:
            invalid.append(t)
        previous_rank = current
    return out, invalid


def synthetic(keys, helper):
    official = {}
    generator = Solitaire(54)
    raw = [generator.raw_output() for _ in range(11)]
    assert raw == [4, 49, 10, 53, 24, 8, 51, 44, 6, 4, 33]
    official["unkeyed_first11_raw_with_rejection"] = raw
    generator = Solitaire(54).key("FOO")
    raw = [generator.raw_output() for _ in range(17)]
    assert raw == [8, 19, 7, 25, 20, 53, 9, 8, 22, 32, 43, 5, 26, 17, 53, 38, 48]
    official["FOO_first17_raw_with_rejections"] = raw
    generator = Solitaire(54).key("CRYPTONOMICON")
    raw = [generator.output() for _ in range(10)]
    ciphertext = "".join(chr(65 + ((ord(p)-64 + (k-1) % 26+1)-1) % 26)
                         for p, k in zip("SOLITAIREX", raw))
    assert ciphertext == "KIRAKSFJAN"
    official["CRYPTONOMICON_SOLITAIREX_ciphertext"] = ciphertext
    # Rejection/cap control hits the known fourth unkeyed raw joker.
    generator = Solitaire(54)
    assert [generator.output() for _ in range(3)] == [4, 49, 10]
    try:
        generator.output(cap=1)
        raise AssertionError("Known joker did not trigger cap")
    except GeneratorCap:
        pass
    assert generator.rejections == 1
    counts = Counter()
    for size in (54, 83):
        # The joker wrap excludes the top slot, following the official rule.
        a, b = size-1, size
        for card, distance, start, expected in ((a, 1, size-1, 1), (b, 2, size-1, 2),
                                               (b, 2, size-2, 1), (a, 1, 0, 1)):
            deck = [x for x in range(1, size+1) if x != card]
            deck.insert(start, card)
            generator = Solitaire(size, deck)
            generator.move_joker(card, distance)
            assert generator.deck.index(card) == expected
            assert sorted(generator.deck) == list(range(1, size+1))
            counts["joker_boundary_moves"] += 1
        generator = Solitaire(size)
        original = generator.deck[:]
        generator.count_cut(size-1)
        assert generator.deck == original
        counts["joker_count_cut_noop"] += 1
    assert len(INVENTORY) == len(set(INVENTORY)) == 30
    assert len(KEY_ALPHABET) == 29
    for key in keys:
        word = key["normalized"]
        assert all(ch in KEY_ALPHABET for ch in word)
        assert stream(word, 0)[0] == []
        counts["empty_stream"] += 1
        numeric = list(range(82))*2
        values, _ = stream(word, len(numeric))
        assert stream(word, len(numeric))[0] == values
        for order in LABEL_ORDERS:
            sigma = list(range(83)) if order == "identity" else helper["alphabet"](word, "numeric_mixed")
            rank = helper["invert"](sigma)
            cards = encode_numeric(numeric, values, sigma)
            decoded, invalid = decode_numeric(cards, values, rank)
            assert not invalid and decoded == numeric
            assert all(a != b for a, b in zip([sigma[0]]+cards, cards))
            assert encode_numeric(decoded, values, sigma) == cards
            suffix, invalid = decode_numeric(cards[16:], values[16:], rank, rank[cards[15]])
            assert not invalid and suffix == numeric[16:]
            assert encode_numeric(suffix, values[16:], sigma, rank[cards[15]]) == cards[16:]
            counts["83_full_numeric_and_carried_body_roundtrips"] += 1
            for text in ("", "NOITA SAMPO VÄINÄMÖINEN ÅÄÖ", "NOITASAMPOABCDXYZVÄINÄMÖINEN"):
                plain = [INVENTORY.index(c) for c in text]
                ks, _ = stream(word, len(plain))
                cards = encode_numeric(plain, ks, sigma)
                got, invalid = decode_numeric(cards, ks, rank)
                assert not invalid and got == plain
                assert "".join(INVENTORY[p] for p in got) == text
                counts["83_literal_empty_known_key_roundtrips"] += 1
            # Same increment stream transports by a fixed rank translation,
            # ONLY at matching keystream phases. No general isomorph claim.
            first = encode_numeric(numeric, values, sigma, 0)
            second = encode_numeric(numeric, values, sigma, 23)
            translation = {sigma[r]: sigma[(r+23) % 83] for r in range(83)}
            assert [translation[c] for c in first] == second
            counts["matching_phase_fixed_rank_translation"] += 1
            assert decode_numeric([sigma[0]], [1], rank) == ([None], [0])
            counts["unsupported_first_hold_explicit"] += 1
    # Universal per-step nonrepeat and all83 rank reach with all82 numeric
    # values: current rank plus a distance1..82. Not a FI30 orbit claim.
    for previous in range(83):
        for k in range(1, 82):
            next_ranks = {(previous+1+(p+k) % 82) % 83 for p in range(82)}
            assert next_ranks == set(range(83))-{previous}
            counts["all82_numeric_nonhold_transition_bijections"] += 1
    return {"status": "PASS", "official54": official, "counts": dict(counts),
            "round_cap_known_rejection_control": "PASS",
            "pre_Eye_fixture_correction": "The first preflight exposed physical B-joker54 instead of its official common count53 in a rejected raw slot. Normalize both output jokers to the common count before comparison; no keystream/menu/Eye output changed.",
            "before_Eye_values": True, "known_key_controls_not_recovery_benchmark": True}


def prepare():
    helper = alphabet_helper()
    packet_raw = KEYS.read_bytes()
    assert len(packet_raw) == 765762 and sha(packet_raw) == KEY_SHA
    packet = json.loads(packet_raw)
    assert len(packet["keys"]) == packet["unique_normalized_keys"] == 1176
    keys = packet["keys"][:8]
    assert [k["normalized"] for k in keys] == ["LUMIKKI", "KOLMISILMÄ", "NOITA", "SAMPO", "KALEVALA", "VÄINÄMÖINEN", "ILMARINEN", "LOUHI"]
    for key in keys:
        assert sha(key["normalized"].encode()) == key["normalization_sha256"]
    ideas = (ROOT / "notes/IDEAS.md").read_text(encoding="utf-8")
    research = json.loads((ROOT / "data/research-map.json").read_text(encoding="utf-8"))
    dupe = {"IDEAS_solitaire_count": ideas.casefold().count("solitaire"),
            "IDEAS_pontifex_count": ideas.casefold().count("pontifex"),
            "map_matching_nodes": [n["id"] for n in research["nodes"] if any(w in json.dumps(n).lower() for w in ("solitaire", "pontifex"))],
            "observed": "No earlier exact Solitaire83 cyclic literal-key screen found before coding; this is a new bounded adaptation, not a family novelty claim."}
    checked = synthetic(keys, helper)
    source = {"url": PRIMARY_URL, "title": "The Solitaire Encryption Algorithm", "author": "Bruce Schneier",
              "version": "1.2", "date": "1999-05-26", "verified_via": "Read only the named primary page; no links, downloaded code, or source execution.",
              "official54_vectors": checked["official54"],
              "adaptation": "83 numbered cards: ordinary1..81, jokers82/83, both joker counts82. Original method3 passphrase rounds, with Finnish Å/Ä/Ö key cuts27/28/29. The cyclic83 wire layer is independently experimental.",
              "snapshot_limit": "No full HTML/text saved. The pinned transcription is the numerical fixtures, not a dynamic source-HTML hash."}
    source["normalized_fixture_transcription_sha256"] = sha(json.dumps(source["official54_vectors"], sort_keys=True, separators=(",", ":")).encode())
    write(OUT / "SOURCE_AND_FIXTURES.json", source)
    inputs = {"screen": "Solitaire83_cyclic_literal_keywords", "tier": 1, "date": "2026-10-10",
              "owned_paths": ["scripts/tier1_solitaire83_cyclic.py", "results/tier1_solitaire83_cyclic_20261010/**"],
              "exact_root_allowlist": READ_ROOT, "public_source_allowlist": [PRIMARY_URL],
              "input_receipts": [receipt(ROOT / p) for p in READ_ROOT if p != "data/derived/messages.json"],
              "source_script": receipt(Path(__file__)), "source_and_fixture_receipt": receipt(OUT / "SOURCE_AND_FIXTURES.json"),
              "literal_keys": [{p: k[p] for p in ("id", "literal", "normalized", "normalization_sha256")} for k in keys],
              "duplicate_scope": dupe, "implementation_fixtures": checked,
              "declared_before_Eyes": {
                  "hypothesis": "A loreword keys a generalized hand-cipher generator; a cyclic rank increment prevents repeats.",
                  "expected": "One fixed key and label rule yields sustained Finnish/English bodies with exact carried-body numerical reencryption.",
                  "generator": "Start ordered1..83; A joker82 moves1,B joker83 moves2;triple cut;bottom count cut counting both jokers82;look up card after top count;reject82/83. No output modifies deck. Max1000 rounds per emitted output, cap gives UNCLEAR.",
                  "passphrase": "Method3: one standard round excluding output, then extra bottom-preserving count cut per normalized character,A1..Z26,Å27,Ä28,Ö29. No optional final joker placement.",
                  "reset": "One identical keyed generator reset for each original message. Consume one accepted output for every full-stream symbol including all16 header slots and UNKNOWN plaintext values; state carries into suffix16.",
                  "label_orders": "Identity ranks or pinned numeric_mixed of the SAME normalized keyword.",
                  "inventory": INVENTORY, "plaintext_index": "FI30 indices0..29; allother decoded numericvalues30..81 remain explicit UNKNOWN.",
                  "encode": "R(c_t)=(R(c_prev)+1+(p_t+raw_keystream_card)%82)mod83.",
                  "decode": "q=(R(current)-R(previous))mod83;p=(q-1-keystream)mod82 if q!=0. Always advance previous to current. q0 unsupported.",
                  "first_header": "Virtualpreviousrank0 used only for diagnostics. If first q0, retain UNKNOWN and record unsupported first header. No full plaintext/header explanation claimed. Body predecessor is observedR(c15).",
                  "menu": "8 original literal words ×2 label orders =16 rules; canonicalfullforward state, exactsuffix16 readout only. All144 bodies inspected, no ranking/scorer/p/null.",
                  "success": "Substantive coherent Finnish/English under a shared fixed rule plus body wire roundtrip; any lead still needs a header protocol explanation and parent Tier2 scope.",
              },
              "limits": ["Experimental83-card and cyclic adaptations, not an authored Noita clue.",
                         "Fixed-key generator phase must match for fixed-substitution passage transport; actual isomorphs are not automatically explained.",
                         "No claim that allFI30 paths reach83 or produce flat output; all82 numeric controls have full nonhold reach.",
                         "Initial header q0 unsupported; no complete plaintext/header decode claim.",
                         "All9 public messages previously known; no fresh holdout/blinding or unknown-key recovery.",
                         "No corpus, language ranking, optimization, key fitting, p/null, downloaded-code execution, or family exclusion."],
              "dependencies": "Python standard library; named pure guardedAST alphabet/invert only", "regenerate": REGENERATE}
    write(OUT / "INPUTS.json", inputs)
    return keys, helper, inputs


def run():
    started = time.perf_counter()
    keys, helper, inputs = prepare()
    # No public Eye values were opened until official and synthetic fixtures pass.
    messages = json.loads((ROOT / "data/derived/messages.json").read_text(encoding="utf-8"))["messages"]
    assert len(messages) == 9
    for message in messages.values():
        values = message["values"]
        assert len(values) == len(message["trigrams"]) >= 16
        assert all(t["value"] == v and t["index"] == i for i, (v, t) in enumerate(zip(values, message["trigrams"])))
        assert all(a != b for a, b in zip(values, values[1:]))
    inputs["Eye_receipt"] = receipt(ROOT / "data/derived/messages.json")
    write(OUT / "INPUTS.json", inputs)
    cases = []
    transcripts = []
    for key_index, key in enumerate(keys):
        word = key["normalized"]
        for order_index, order in enumerate(LABEL_ORDERS):
            sigma = list(range(83)) if order == "identity" else helper["alphabet"](word, "numeric_mixed")
            rank = helper["invert"](sigma)
            counts, texts = [], {}
            for name, message in messages.items():
                cards = message["values"]
                try:
                    keystream, generator_counts = stream(word, len(cards))
                except GeneratorCap as exc:
                    write(OUT / "RESULT.json", {"status": "UNCLEAR", "reason": str(exc), "key_id": key["id"], "message": name, "no_menu_expansion": True})
                    print("UNCLEAR: generator cap; stopped")
                    return
                numeric, invalid = decode_numeric(cards, keystream, rank)
                assert all(t == 0 for t in invalid), "Internal q0 contradicts no adjacent Eye repeats"
                body_numeric, body_invalid = decode_numeric(cards[16:], keystream[16:], rank, rank[cards[15]])
                assert not body_invalid and body_numeric == numeric[16:]
                assert encode_numeric(body_numeric, keystream[16:], sigma, rank[cards[15]]) == cards[16:]
                body = "".join(INVENTORY[p] if p is not None and p < 30 else UNKNOWN for p in body_numeric)
                assert len(body) == len(cards)-16
                counts.append({"message": name, "full_slots_updated": len(cards), "body_slots": len(body),
                               "body_UNKNOWN": body.count(UNKNOWN), "header_UNKNOWN": sum(p is None or p >= 30 for p in numeric[:16]),
                               "unsupported_first_header_q0": bool(invalid), "body_q0_count": 0,
                               "body_all_valid": UNKNOWN not in body, "numeric_body_reencryption_exact": True,
                               "generator": generator_counts})
                texts[name] = body
            case = {"case_id": key_index*2+order_index, "key_id": key["id"], "literal": key["literal"], "label_order": order,
                    "body_slots": sum(x["body_slots"] for x in counts), "body_UNKNOWN": sum(x["body_UNKNOWN"] for x in counts),
                    "body_all_valid_messages": sum(x["body_all_valid"] for x in counts),
                    "all_valid_nine_bodies": all(x["body_all_valid"] for x in counts),
                    "unsupported_first_header_q0_messages": sum(x["unsupported_first_header_q0"] for x in counts),
                    "message_counts": counts}
            cases.append(case)
            transcripts.append({"case_id": case["case_id"], "key_id": key["id"], "literal": key["literal"],
                                "label_order": order, "body_transcripts": texts})
    assert len(cases) == len(transcripts) == 16
    write(OUT / "generated/CASE_COUNTS.json", cases)
    write(OUT / "generated/BODY_TRANSCRIPTS.json", transcripts)
    result = {"screen": "Solitaire83_cyclic_literal_keywords", "tier": 1, "status": "AWAITING_ALL_BODY_INSPECTION",
              "candidate_keys": 8, "executed_keys": 8, "independent_keys_per_family_word": 1,
              "rules_per_key": 2, "computed_cases": 16, "body_outputs": 144,
              "full_slots_updated": sum(x["full_slots_updated"] for c in cases for x in c["message_counts"]),
              "header_slots_unscored": 144*16, "body_slots": sum(c["body_slots"] for c in cases),
              "body_UNKNOWN": sum(c["body_UNKNOWN"] for c in cases),
              "all_valid_body_messages": sum(c["body_all_valid_messages"] for c in cases),
              "all_valid_nine_body_cases": sum(c["all_valid_nine_bodies"] for c in cases),
              "unsupported_first_header_q0_messages": sum(c["unsupported_first_header_q0_messages"] for c in cases),
              "exact_numeric_body_reencryptions": 144, "body_q0_count": 0, "generator_cap_events": 0,
              "maximum_rounds_per_output": max(x["generator"]["maximum_rounds_per_output"] for c in cases for x in c["message_counts"]),
              "implementation_fixtures": inputs["implementation_fixtures"], "duplicate_scope": inputs["duplicate_scope"],
              "limits": inputs["limits"], "primary_source": PRIMARY_URL,
              "generated_manifest": [receipt(OUT / "generated" / n) for n in ("CASE_COUNTS.json", "BODY_TRANSCRIPTS.json")],
              "source_script": receipt(Path(__file__)), "input_receipt_sha256": receipt(OUT / "INPUTS.json")["sha256"],
              "regenerate": REGENERATE, "dependencies": "Python standard library", "elapsed_seconds": time.perf_counter()-started}
    write(OUT / "RESULT.json", result)
    print(json.dumps({k: result[k] for k in ("status", "computed_cases", "body_UNKNOWN", "all_valid_body_messages", "unsupported_first_header_q0_messages", "maximum_rounds_per_output")}, ensure_ascii=True))


def finalize(assessment):
    assert assessment in ("NOTHING", "SIGNAL")
    result = json.loads((OUT / "RESULT.json").read_text(encoding="utf-8"))
    assert result["computed_cases"] == 16 and result["generator_cap_events"] == 0
    cases = json.loads((OUT / "generated/CASE_COUNTS.json").read_text(encoding="utf-8"))
    inputs = json.loads((OUT / "INPUTS.json").read_text(encoding="utf-8"))
    keys = inputs["literal_keys"]
    rows = []
    lines = ["# Solitaire83 cyclic literal-key trial", "", "One keyword keys the generator and, in the second rule, the label alphabet. All16 rules/144 bodies were read. The83-card deck and cyclic wire layer are experimental adaptations of the primary54-card algorithm; no header protocol or family exclusion is claimed.", "", "| Literal key | Hypothesis | Expected | Test | Numeric result | Tier1 |", "|---|---|---|---|---|---|"]
    for key in keys:
        own = [c for c in cases if c["key_id"] == key["id"]]
        row = {"key_id": key["id"], "literal": key["literal"], "independent_keys": 1, "rules": 2,
               "inspected_case_ids": [c["case_id"] for c in own], "body_outputs_read": 18,
               "body_UNKNOWN": sum(c["body_UNKNOWN"] for c in own),
               "all_valid_nine_body_cases": sum(c["all_valid_nine_bodies"] for c in own),
               "unsupported_first_header_q0_messages": sum(c["unsupported_first_header_q0_messages"] for c in own),
               "status": assessment}
        rows.append(row)
        literal = json.dumps(key["literal"], ensure_ascii=False).replace("|", "&#124;")
        lines.append(f'| {literal} | Keyword Solitaire83 with cyclic nonrepeat increments | Coherent FI/EN body text | Identity/numeric-mixed labels; full state, suffix16 | 2 rules; 18 bodies read; UNKNOWN {row["body_UNKNOWN"]}; valid-nine {row["all_valid_nine_body_cases"]} | {assessment} |')
    (OUT / "KEY_TRIAL_ROWS.md").write_text("\n".join(lines)+"\n", encoding="utf-8")
    result.update({"status": assessment, "key_row_count": 8, "key_rows": rows, "inspected_distinct_keys": 8,
                   "uninspected_keys": 0, "uninspected_cases": 0,
                   "manual_assessment": {"all_case_ids_read": list(range(16)), "body_outputs_read": 144,
                                         "coherent_passages": 0 if assessment == "NOTHING" else "Potential lead",
                                         "finding": "No substantive coherent Finnish/English in any of the144 literal body outputs; isolated fragments insufficient." if assessment == "NOTHING" else "Potential readable passage; parent promotion required, including header explanation.",
                                         "artifact": receipt(OUT / "generated/BODY_TRANSCRIPTS.json")},
                   "key_rows_sha256": receipt(OUT / "KEY_TRIAL_ROWS.md")["sha256"]})
    result["numeric_line"] = f'{assessment}: 8 words × 2 rules = 16 cases; all144 bodies read; {result["body_UNKNOWN"]}/{result["body_slots"]} UNKNOWN slots; 144 body wire roundtrips; {result["unsupported_first_header_q0_messages"]} unsupported initial-header q0; 0 coherent passages.'
    write(OUT / "RESULT.json", result)
    print(json.dumps({"numeric_line": result["numeric_line"], "pins": [receipt(WORK / "scripts/tier1_solitaire83_cyclic.py")]+[receipt(OUT / n) for n in ("INPUTS.json", "RESULT.json", "KEY_TRIAL_ROWS.md", "SOURCE_AND_FIXTURES.json")]}, ensure_ascii=True))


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
