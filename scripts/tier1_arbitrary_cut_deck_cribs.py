#!/usr/bin/env python3
"""Tier1 forced injective cuts; actual access requires separate root approval."""
import argparse
import base64
import collections
import copy
import datetime
import gzip
import hashlib
import json
import platform
import random
import sys
import time
import unicodedata
from pathlib import Path

DECK = 83
PULL = 3
PULL_INVERSE = 28
CAP_SECONDS = 3600
DEADLINE = datetime.datetime(2026, 10, 14, 18, 45, 18, tzinfo=datetime.timezone.utc)
SOURCE_PACKAGE = "results/grimm_small_cribs_20261012"
OWN_PACKAGE = "results/tier1_arbitrary_cut_deck_cribs_20261012"
SCRIPT = "scripts/tier1_arbitrary_cut_deck_cribs.py"
CONTEXT = [
    "AGENTS.md", "notes/SOLVE_GOAL.md", "notes/IDEAS.md",
    "notes/ARBITRARY_CUT_DECK_PLAN_20261012.md",
    "notes/SMALL_ALPHABET_DECK_PLAN_20261012.md",
    "notes/LETTER_POWER_DECK_PLAN_20261012.md", "data/research-map.json",
]
GUARDED_CONTEXT = ["AGENTS.md", "notes/SOLVE_GOAL.md"]
OLD_RESULT = "results/tier1_small_fixedhold3_cribs_20261012/RESULT.json"
CANONICAL = "data/derived/messages.json"
CANONICAL_PIN = (834847, "b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08")
EXPECTED_FILES = {
    "COMPACT_PREFIXES.json": (400837, "192a86dad5674fcc074bca9f7bce9efc54ba4d314c61b5027c3c80f07fd368c3"),
    "ALPHABETS.json": (3855, "a4bca7ad34bee22f81b2f5905991ec0d6e59bcafb54708e40cb179128c009d08"),
    "RESULT.json": (6146, "50a571e7a8e1b816398a7fef9f6deeb291e5b93df09c29a40dd30c023b16074e"),
    "INPUTS.json": (4745, "731485d2e436efc8cb771fef48676af5d8b218d30c2862caa315278387c841d2"),
    "MANIFEST.json": (2987, "7258a9c096718579ab1bc8e70fab3ac1a27b9a4f532f9532ce76c34b712212a2"),
}
INVENTORIES = collections.OrderedDict([
    ("EN27", "ABCDEFGHIJKLMNOPQRSTUVWXYZ "),
    ("FI30", "ABCDEFGHIJKLMNOPQRSTUVWXYZ\u00c5\u00c4\u00d6 "),
    ("EN31", "ABCDEFGHIJKLMNOPQRSTUVWXYZ .,!?"),
    ("FI34", "ABCDEFGHIJKLMNOPQRSTUVWXYZ\u00c5\u00c4\u00d6 .,!?"),
])
ELIGIBILITY = {"EN27": 126, "FI30": 215, "EN31": 166, "FI34": 272}
GROUPS = {
    "G24": {"capacity": 24, "members": ["east1", "west1", "east2"], "canonical_start": 1},
    "G20": {"capacity": 20, "members": ["east4", "west4", "east5"], "canonical_start": 1},
}
MEMBERS = ["east1", "west1", "east2", "west2", "east3", "west3", "east4", "west4", "east5"]
LENGTHS = [99, 103, 118, 102, 137, 124, 119, 120, 114]


def now():
    return datetime.datetime.now(datetime.timezone.utc)


def stamp():
    return now().isoformat()


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def json_bytes(obj):
    return (json.dumps(obj, indent=2, ensure_ascii=True) + "\n").encode("ascii")


def pin(raw, path=None):
    result = {"bytes": len(raw), "sha256": sha(raw)}
    if path is not None:
        result["path"] = path
    return result


def require(condition, message):
    if not condition:
        raise ValueError(message)


def put(out, relative, obj, binary=False):
    target = out / relative
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(obj if binary else json_bytes(obj))


def compressed(out, relative, raw):
    put(out, relative, gzip.compress(raw, mtime=0), binary=True)
    return dict(pin((out / relative).read_bytes(), relative),
                uncompressed_bytes=len(raw), uncompressed_sha256=sha(raw))


def current_source():
    raw = Path(__file__).resolve().read_bytes()
    require(all(x < 128 for x in raw) and b"\r" not in raw, "source must be ASCII/LF")
    return raw, pin(raw, SCRIPT)


def initial(rho):
    return [(i + rho) % DECK for i in range(DECK)]


def step(deck, cut):
    work = deck.copy()
    work[0], work[cut] = work[cut], work[0]
    return [work[(PULL * i) % DECK] for i in range(DECK)]


def literal_scatter(deck, cut):
    # Independent old-slot scatter, rather than the pull-index implementation.
    work = list(deck)
    held, picked = work[0], work[cut]
    work[0] = picked
    work[cut] = held
    result = [-1] * DECK
    for old_slot, card in enumerate(work):
        result[(PULL_INVERSE * old_slot) % DECK] = card
    require(sorted(result) == list(range(DECK)), "literal scatter permutation")
    return result


def literal_encode(text, table, rho, metadata=0):
    deck = initial(rho)
    values = [metadata]
    cuts, states = [], []
    for character in text:
        cut = table[character]
        require(1 <= cut < DECK, "nonzero fixture cut")
        values.append(deck[cut])
        cuts.append(cut)
        deck = literal_scatter(deck, cut)
        states.append(deck.copy())
    return {"values": values, "cuts": cuts, "states": states, "text": text}


def ordinary_encode(text, identified, rho, metadata):
    deck = initial(rho)
    values = [metadata]
    for character in text:
        require(character in identified, "ordinary encoder action is unknown")
        cut = identified[character]
        require(1 <= cut < DECK, "ordinary encoder nonzero cut")
        values.append(deck[cut])
        deck = step(deck, cut)
    return values


def force_message(values, rho, record_states=False, deadline=None):
    deck = initial(rho)
    cuts, states, zero, first = [], [], [], {}
    for event, card in enumerate(values[1:]):
        if deadline is not None and time.monotonic() > deadline:
            raise TimeoutError("wall-clock cap while forcing message")
        cut = deck.index(card)
        witness = {
            "event": event, "canonical_index": event + 1, "card": card,
            "cut": cut, "deck_before_sha256": sha(bytes(deck)),
        }
        cuts.append(cut)
        if cut == 0:
            zero.append(witness)
        elif cut not in first:
            first[cut] = witness
        deck = step(deck, cut)
        if record_states:
            states.append(deck.copy())
    return {
        "cuts": cuts, "states": states, "zero_witnesses": zero,
        "first_occurrences": first, "final_deck": deck,
    }


def force_corpus(messages, rho, record_states=False, deadline=None):
    traces, witnesses, zero = {}, {}, []
    for member in MEMBERS:
        trajectory = force_message(messages[member], rho, record_states, deadline)
        traces[member] = trajectory
        for cut, occurrence in trajectory["first_occurrences"].items():
            if cut not in witnesses:
                witnesses[cut] = dict(occurrence, member=member)
        zero.extend(dict(x, member=member) for x in trajectory["zero_witnesses"])
    return {
        "rho": rho, "traces": traces, "support_size": len(witnesses),
        "support": sorted(witnesses), "first_occurrences": list(witnesses.values()),
        "zero_witnesses": zero,
    }


def support_status(corpus, inventory):
    size = len(inventory)
    if corpus["zero_witnesses"]:
        return "NONZERO_CONTRADICTION", corpus["zero_witnesses"][0]
    if corpus["support_size"] > size:
        return "SUPPORT_EXCESS", corpus["first_occurrences"][size]
    return "SUPPORT_PERMITS", None


def derive_map(text, cuts, inventory):
    require(isinstance(text, str) and text, "empty crib is not a source hypothesis")
    unsupported = sorted(set(text) - set(inventory), key=ord)
    if unsupported:
        return {"status": "INELIGIBLE_UNSUPPORTED", "unsupported": unsupported}
    require(len(cuts) >= len(text), "short cipher trajectory")
    identified, inverse = {}, {}
    for event, character in enumerate(text):
        cut = cuts[event]
        if cut == 0:
            return {"status": "NONZERO_CONTRADICTION", "event": event, "cut": cut}
        if character in identified and identified[character] != cut:
            return {
                "status": "REPEATED_LETTER_CONTRADICTION", "event": event,
                "character": character, "previous_cut": identified[character], "cut": cut,
            }
        if cut in inverse and inverse[cut] != character:
            return {
                "status": "DISTINCT_LETTER_CONTRADICTION", "event": event,
                "character": character, "previous_character": inverse[cut], "cut": cut,
            }
        identified[character] = cut
        inverse[cut] = character
    return {
        "status": "PARTIAL_UNKNOWN" if len(identified) < len(inventory) else "SYNTHETIC_COMPLETE",
        "identified": identified, "inverse": inverse,
        "missing_letters": [c for c in inventory if c not in identified],
        "identified_count": len(identified),
    }


def group_check(text, corpus, group, inventory, identified):
    checked = 0
    for member in GROUPS[group]["members"]:
        candidate = derive_map(text, corpus["traces"][member]["cuts"], inventory)
        checked += len(text)
        if candidate["status"] not in ("PARTIAL_UNKNOWN", "SYNTHETIC_COMPLETE"):
            return False, checked, dict(candidate, member=member)
        if candidate["identified"] != identified:
            return False, checked, {"status": "MEMBER_MAP_CONTRADICTION", "member": member}
    return True, checked, None


def partial_message(values, trace, identified, inventory, rho):
    inverse = {cut: character for character, cut in identified.items()}
    chars = [inverse.get(cut) for cut in trace["cuts"]]
    symbols = [character if character is not None else "?CUT%02d" % cut
               for character, cut in zip(chars, trace["cuts"])]
    gaps = [{"event": i, "canonical_index": i + 1, "cut": cut, "symbol": symbols[i]}
            for i, (character, cut) in enumerate(zip(chars, trace["cuts"]))
            if character is None]
    require(all(c is None or c in inventory for c in chars), "partial character outside inventory")
    # A wire replay uses forced numeric cuts, irrespective of gaps.
    deck = initial(rho)
    replay = [values[0]]
    for cut in trace["cuts"]:
        replay.append(deck[cut])
        deck = step(deck, cut)
    require(replay == values, "wire replay disagreement")
    full_text = "".join(chars) if not gaps else None
    ordinary = False
    if full_text is not None:
        require(ordinary_encode(full_text, identified, rho, values[0]) == values,
                "ordinary full-text reencryption disagreement")
        ordinary = True
    return {
        "metadata": values[0], "text_events": len(chars), "characters": chars,
        "symbols": symbols, "gaps": gaps, "identified_text": full_text,
        "header_characters": chars[:15], "body_characters": chars[15:],
        "wire_replay_matches": True, "ordinary_full_reencryption": ordinary,
        "ordinary_header_and_body_with_carry": ordinary,
        "complete_key": False,
    }


def validate_packet(packet, alphabet_doc):
    require(isinstance(packet, dict) and isinstance(alphabet_doc, dict), "source objects")
    expected = [
        {"id": iid, "characters": chars, "size": len(chars)}
        for iid, chars in INVENTORIES.items()
    ]
    inventory_rows = alphabet_doc.get("inventories")
    require(isinstance(inventory_rows, list) and len(inventory_rows) == 4, "four inventories")
    for row, wanted in zip(inventory_rows, expected):
        require(all(row.get(k) == v for k, v in wanted.items()), "literal inventory/order mismatch")
        require(len(set(row["characters"])) == row["size"], "inventory duplicate")
        require(row.get("UTF8_sha256") == sha(row["characters"].encode("utf-8")), "inventory text pin")
    require(packet.get("inventories") == inventory_rows, "packet inventories differ")
    require(packet.get("groups") == GROUPS, "exact group/reset schema")
    hypotheses = packet.get("hypotheses")
    require(isinstance(hypotheses, list) and len(hypotheses) == 312, "312 source hypotheses")
    counts, seen = collections.Counter(), set()
    origin_count = 0
    for index, row in enumerate(hypotheses):
        require(isinstance(row, dict), "source hypothesis object")
        wanted_id = "SPC%03d" % (index + 1) if index < 219 else "GRM%03d" % (index - 218)
        require(row.get("id") == wanted_id, "unchanged SPC / appended GRM namespace")
        group = row.get("group")
        require(group in GROUPS, "source group")
        for field in ("capacity", "members", "canonical_start"):
            require(row.get(field) == GROUPS[group][field], "source membership/framing")
        text = row.get("text")
        require(isinstance(text, str) and 0 < len(text) <= GROUPS[group]["capacity"], "source short text")
        require(unicodedata.normalize("NFC", text) == text, "source text NFC")
        require(unicodedata.normalize("NFC", text.upper()) == text, "literal uppercase source")
        require(row.get("length") == len(text), "source actual length")
        require(row.get("UTF8_sha256") == sha(text.encode("utf-8")), "source text hash")
        require(row.get("shorter_than_group_capacity") == (len(text) < GROUPS[group]["capacity"]),
                "short source flag")
        identity = (group, text)
        require(identity not in seen, "duplicate group/text source hypothesis")
        seen.add(identity)
        origins = row.get("origins")
        require(isinstance(origins, list) and origins, "source origins must remain")
        for origin in origins:
            require(isinstance(origin, dict) and all(k in origin for k in
                    ("id", "pool", "source_id", "source_case", "provenance", "complete_record_reference")),
                    "explicit source-case/provenance/reference")
        origin_count += len(origins)
        eligible, unsupported = [], {}
        for iid, chars in INVENTORIES.items():
            bad = sorted(set(text) - set(chars), key=ord)
            if bad:
                unsupported[iid] = bad
            else:
                eligible.append(iid)
                counts[iid] += 1
        require(row.get("eligible_inventory_ids") == eligible, "sparse eligibility mismatch")
        require(row.get("unsupported_by_inventory") == unsupported, "sparse unsupported mismatch")
    require(dict(counts) == ELIGIBILITY, "fixed eligibility126/215/166/272")
    require(origin_count == 760, "760 origin references")
    return {"hypotheses": 312, "origins": origin_count, "eligible": dict(counts),
            "nominal_pairs": 1248, "supported_pairs": 779, "unsupported_pairs": 469}


def validate_canonical(obj):
    require(isinstance(obj, dict) and isinstance(obj.get("messages"), dict), "canonical messages dictionary")
    records = obj["messages"]
    require(set(records) == set(MEMBERS), "exact nine canonical member keys")
    messages = {}
    for member, expected_length in zip(MEMBERS, LENGTHS):
        record = records[member]
        require(isinstance(record, dict) and isinstance(record.get("values"), list), "values integer list")
        values = record["values"]
        require(len(values) == expected_length, "canonical length " + member)
        require(all(type(x) is int and 0 <= x < DECK for x in values), "canonical card range")
        messages[member] = values
    return messages


def reject_call(function, *args):
    try:
        function(*args)
    except (ValueError, TypeError, KeyError):
        return True
    raise ValueError("expected rejection did not occur")


def affine_table(table, chars):
    values = [table[c] for c in chars]
    if len(values) < 3:
        return True
    slope = (values[1] - values[0]) % DECK
    return all(value == (values[0] + slope * rank) % DECK
               for rank, value in enumerate(values))


def controls():
    reports, fixtures = [], []
    state_cells, events, identified_total, gap_total = 0, 0, 0, 0
    first_fixture = None
    for number, (iid, chars) in enumerate(INVENTORIES.items()):
        seed = 270701 + number
        shuffled = list(range(1, DECK))
        random.Random(seed).shuffle(shuffled)
        table = dict(zip(chars, shuffled))
        require(len(set(table.values())) == len(chars), "fixture injection")
        require(not affine_table(table, chars), "fresh full table must be non-affine")
        require(not affine_table(table, chars[:12]), "identified fixture slice must be non-affine")
        rho = [9, 24, 51, 77][number]
        crib = chars[:12] + chars[2:8] + chars[:6]
        require(len(crib) == 24, "24-event synthetic crib")
        expected_map = {character: table[character] for character in crib}
        planted, messages = {}, {}
        for member_index, member in enumerate(MEMBERS):
            tail = chars[-1] + chars[0] + chars[-2] + chars[1] + chars
            tail += chars[(member_index + number) % 12] + chars[-3] + chars[2]
            planted[member] = literal_encode(crib + tail, table, rho,
                                              (5 + 7 * number + member_index) % DECK)
            messages[member] = planted[member]["values"]
        corpus = force_corpus(messages, rho, record_states=True)
        require(corpus["support_size"] == len(chars), "all planted letters used")
        require(support_status(corpus, chars)[0] == "SUPPORT_PERMITS", "known full support")
        derived = derive_map(crib, corpus["traces"]["east1"]["cuts"], chars)
        require(derived["status"] == "PARTIAL_UNKNOWN", "24-event map stays partial")
        require(derived["identified"] == expected_map, "exact identified table")
        require(derived["missing_letters"] == list(chars[12:]), "exact unfilled letters")
        require(set(derived["inverse"]) == set(expected_map.values()), "no unknown filling")
        require(group_check(crib, corpus, "G24", chars, expected_map)[0], "every group member")
        gaps = 0
        for member in MEMBERS:
            trace = corpus["traces"][member]
            known = planted[member]
            require(trace["cuts"] == known["cuts"], "all forced cuts exact")
            require(trace["states"] == known["states"], "every full deck state exact")
            partial = partial_message(messages[member], trace, expected_map, chars, rho)
            wanted = [character if character in expected_map else None for character in known["text"]]
            require(partial["characters"] == wanted, "all partial continuation characters and gaps")
            for event, cut in enumerate(known["cuts"]):
                wanted_symbol = known["text"][event] if wanted[event] is not None else "?CUT%02d" % cut
                require(partial["symbols"][event] == wanted_symbol, "stable symbolic cut label")
            require(partial["characters"][24] is None and partial["characters"][25] == chars[0],
                    "known character after unknown gap")
            require(not partial["ordinary_full_reencryption"], "gapped output not ordinary full text")
            require(not partial["complete_key"], "no short-crib full-key claim")
            events += len(trace["cuts"])
            state_cells += len(trace["states"]) * DECK
            gaps += len(partial["gaps"])
        identified_total += len(expected_map)
        gap_total += gaps
        report = {
            "id": "C%04d" % (number + 1), "inventory_id": iid, "seed": seed, "rho": rho,
            "crib_events": 24, "full_known_key_entries": len(table),
            "identified_entries_exact": len(expected_map), "unidentified_entries": len(chars) - 12,
            "non_affine_full_and_identified_table": True, "all_nine_partial_trace_exact": True,
            "all_nine_deck_states_exact": True, "known_character_after_gap": True,
            "stable_gap_cut_labels": True, "gaps_checked": gaps, "status": "PASS",
            "complete_short_crib_key_recovery_credit": 0,
            "known_table_sha256": sha(json_bytes(table)),
            "identified_map": expected_map,
        }
        reports.append(report)
        fixture = {"control": report, "inventory": chars, "crib": crib, "known_table": table,
                   "planted_messages": planted}
        fixtures.append(fixture)
        if first_fixture is None:
            first_fixture = (chars, table, rho, crib, messages, corpus, expected_map)

    chars, table, rho, crib, messages, corpus, expected_map = first_fixture
    all_letter = literal_encode(chars, table, rho, 17)
    forced_all = force_message(all_letter["values"], rho, True)
    complete = derive_map(chars, forced_all["cuts"], chars)
    require(complete["status"] == "SYNTHETIC_COMPLETE" and complete["identified"] == table,
            "separate all-letter table recovery")
    require(forced_all["states"] == all_letter["states"], "all-letter full states")
    require(ordinary_encode(chars, complete["identified"], rho, 17) == all_letter["values"],
            "separate all-letter ordinary reencryption")

    # Check every selector, swap anchor, card and pull/scatter orientation.
    independent_cells = 0
    for cut in range(DECK):
        deck = initial((7 * cut + 19) % DECK)
        a, b = step(deck, cut), literal_scatter(deck, cut)
        require(a == b and a[0] == deck[cut], "literal swap/pull orientation")
        require(all(a.index(card) == b.index(card) for card in range(DECK)), "literal inverse all cards")
        independent_cells += DECK

    bad_cuts = corpus["traces"]["east1"]["cuts"][:24]
    bad_repeat = bad_cuts.copy()
    bad_repeat[12] = table[chars[3]]
    require(derive_map(crib, bad_repeat, chars)["status"] == "REPEATED_LETTER_CONTRADICTION",
            "repeated letter conflict")
    bad_collision = bad_cuts.copy()
    bad_collision[1] = bad_collision[0]
    require(derive_map(crib, bad_collision, chars)["status"] == "DISTINCT_LETTER_CONTRADICTION",
            "distinct letter collision")
    zero_values = messages["east1"].copy()
    zero_values[2] = zero_values[1]
    zero_trace = force_message(zero_values, rho)
    require(zero_trace["zero_witnesses"][0]["event"] == 1, "zero selector witness")
    zero_messages = dict(messages, east1=zero_values)
    zero_corpus = force_corpus(zero_messages, rho)
    require(support_status(zero_corpus, chars)[0] == "NONZERO_CONTRADICTION", "zero branch rejection")
    excess_status, excess_witness = support_status(corpus, chars[:-1])
    require(excess_status == "SUPPORT_EXCESS" and excess_witness["cut"] in corpus["support"],
            "support N+1 witness")
    changed_metadata = messages["east1"].copy()
    changed_metadata[0] = (changed_metadata[0] + 37) % DECK
    require(force_message(changed_metadata, rho)["cuts"] == corpus["traces"]["east1"]["cuts"],
            "opaque c0 metadata")
    body_reset = force_message([messages["east1"][0]] + messages["east1"][16:], rho)
    require(body_reset["cuts"] != corpus["traces"]["east1"]["cuts"][15:], "wrong body reset distinguishable")
    corrupted_text = list(crib)
    corrupted_text[12] = chars[3]
    corrupted = literal_encode("".join(corrupted_text), table, rho, 5)["values"]
    require(derive_map(crib, force_message(corrupted, rho)["cuts"], chars)["status"]
            == "REPEATED_LETTER_CONTRADICTION", "ciphertext corruption detected")
    corrupted_member = dict(messages, west1=corrupted)
    require(not group_check(crib, force_corpus(corrupted_member, rho), "G24", chars, expected_map)[0],
            "all group members checked")
    require(force_message([3], rho)["cuts"] == [], "empty metadata-only stream")
    singleton = literal_encode(chars[0], table, rho, 19)
    require(derive_map(chars[0], force_message(singleton["values"], rho)["cuts"], chars)
            ["identified"] == {chars[0]: table[chars[0]]}, "singleton identified map")
    require(derive_map("A-", [2, 3], INVENTORIES["EN27"])["status"] == "INELIGIBLE_UNSUPPORTED",
            "punctuation unsupported, no repair")
    require(derive_map("\u00c4", [7], INVENTORIES["FI30"])["identified"] == {"\u00c4": 7},
            "literal Finnish Unicode map")
    require(derive_map("\u00c4", [7], INVENTORIES["EN27"])["status"] == "INELIGIBLE_UNSUPPORTED",
            "Finnish unsupported EN")
    require(unicodedata.normalize("NFC", "a\u0308".upper()) == "\u00c4", "Unicode NFC case fixture")
    require(reject_call(derive_map, "", [], chars), "empty source rejected")
    complete_known_text = crib + chars[0:4]
    known_only = literal_encode(complete_known_text, table, rho, 8)
    known_partial = partial_message(known_only["values"], force_message(known_only["values"], rho),
                                    expected_map, chars, rho)
    require(known_partial["ordinary_full_reencryption"] and not known_partial["complete_key"],
            "fully identified corpus text with incomplete unused action table")
    schema_messages = {}
    for member, length in zip(MEMBERS, LENGTHS):
        text = "".join(chars[i % len(chars)] for i in range(length - 1))
        schema_messages[member] = {"values": literal_encode(text, table, rho, 12)["values"]}
    schema = {"messages": schema_messages}
    require(len(validate_canonical(schema)) == 9, "synthetic exact canonical schema")
    wrong = copy.deepcopy(schema)
    del wrong["messages"]["east5"]
    reject_call(validate_canonical, wrong)
    wrong = copy.deepcopy(schema)
    wrong["messages"]["east1"]["values"][3] = 1.0
    reject_call(validate_canonical, wrong)

    receipt = {
        "schema": "arbitrary_cut_controls_v1", "status": "PASS", "created_utc": stamp(),
        "fresh_partial_controls": reports, "fresh_exact_identified_map_controls": 4,
        "four_full_partial_traces_and_deck_states": True,
        "identified_entries_compared": identified_total, "continuation_gaps_compared": gap_total,
        "literal_state_events_compared": events, "literal_state_cells_compared": state_cells,
        "independent_all_selector_inverse_cells": independent_cells,
        "separate_all_letter_complete_table_control": {"entries": len(chars), "status": "PASS"},
        "guards": {
            key: "PASS" for key in [
                "repeat_conflict", "distinct_collision", "zero_cut", "support_excess_witness",
                "partial_unfilled_table", "known_after_gap", "stable_symbolic_gaps",
                "cipher_corruption", "metadata_ignored", "all_group_members", "common_reset",
                "header15_carry", "wrong_body_reset", "empty_stream", "singleton",
                "unsupported_punctuation", "Finnish_Unicode", "whole_NFC_case",
                "synthetic_canonical_schema", "missing_member", "noninteger_card",
                "ordinary_known_text_with_partial_key",
            ]
        },
        "actual_short_crib_complete_key_recovery_credit": 0,
        "canonical_accesses": 0, "blindness_claim": False,
        "controls_are_known_synthetic_keys_not_actual_recovery": True,
    }
    return receipt, fixtures


WRITTEN = set()


def read_approved_inputs(root, input_root=None):
    base = input_root if input_root is not None else root
    raw_files = {}
    for name, expected in EXPECTED_FILES.items():
        relative = SOURCE_PACKAGE + "/" + name
        raw = (base / relative).read_bytes()
        require((len(raw), sha(raw)) == expected, "scientific source pin mismatch: " + relative)
        raw_files[relative] = raw
    old = (base / OLD_RESULT).read_bytes()
    require((len(old), sha(old)) == (2279, "2e7b45c091aa237b2eeb9faf2f4877deb6a992e6a2dde6a9d2667bdf3e76c96a"),
            "screen02 metadata pin mismatch")
    raw_files[OLD_RESULT] = old
    packet = json.loads(raw_files[SOURCE_PACKAGE + "/COMPACT_PREFIXES.json"])
    alphabet_doc = json.loads(raw_files[SOURCE_PACKAGE + "/ALPHABETS.json"])
    validation = validate_packet(packet, alphabet_doc)
    return raw_files, packet, alphabet_doc, validation


def context_snapshot(root):
    result, pins = [], []
    for relative in CONTEXT:
        raw = (root / relative).read_bytes()
        p = pin(raw, relative)
        pins.append(p)
        result.append({"pin": p, "raw_base64": base64.b64encode(raw).decode("ascii")})
    return result, pins


def model():
    return {
        "schema": "arbitrary_cut_model_v1", "deck_size": DECK,
        "initial_decks": "D0[i]=(i+rho)%83 for every rho0..82",
        "inventories": [{"id": k, "characters": v, "size": len(v)} for k, v in INVENTORIES.items()],
        "letter_action": "fixed injective character->cut in1..82; no affine/rank formula",
        "forward": "emitD[cut]; swapD[0]/D[cut]; newD[i]=work[3*i%83]",
        "inverse": "observed card forces cut=D.index(card); update independent of plaintext",
        "framing": {"c0": "opaque metadata", "first_text": "c1/event0", "reset": "common before c1",
                    "header_events": 15, "body_reset": False},
        "groups": GROUPS,
        "full_support": "allnine nonzero cuts union<=inventory size; checked before crib branches",
        "crib": "stationary repeat constraints and injective distinct-letter constraints",
        "unknown": "stable ?CUTnn gaps; exact forced state continues; entries never filled",
        "classification": "actual compatible maps PARTIAL_UNKNOWN; complete keys impossible from24/20",
        "ordinary_reencryption": "only completely identified text; unused letter entries may remain unknown",
        "wire_replay": "numeric forced-cut replay, separate from ordinary plaintext reencryption",
        "counts": "83 full trajectories separate from source eligibility and actual crib checks",
        "partial_outputs": "allnine/header/body; handoff for human reading; no automatic language score",
        "caps": {"seconds": CAP_SECONDS, "deadline_UTC": DEADLINE.isoformat(), "capped": "UNKNOWN"},
        "no_fitting": "no initial-deck fit, unconstrained cut completion, language score or nonlinear search",
        "novelty": "unrestricted-cut leaf of old fixed-hold model; no new mechanism claim",
        "prior": "screen02 affine cuts subset; <=24 and single82cycle bounds do not close this slice",
    }


def file_record(out, relative):
    raw = (out / relative).read_bytes()
    p = pin(raw, relative)
    if relative.endswith(".gz"):
        decoded = gzip.decompress(raw)
        p.update(uncompressed_bytes=len(decoded), uncompressed_sha256=sha(decoded))
    return p


def write_manifest(out, source_pin):
    previous = []
    if (out / "MANIFEST.json").exists():
        previous = [entry["path"] for entry in json.loads((out / "MANIFEST.json").read_bytes())["files"]]
    paths = sorted((set(previous) | WRITTEN) - {"MANIFEST.json"})
    manifest = {
        "schema": "arbitrary_cut_manifest_v1", "algorithm": "SHA256 raw bytes;gzip raw and decoded",
        "source": source_pin, "files": [file_record(out, p) for p in paths],
        "self_pin": "reported externally;not recursive",
        "regeneration": "COMMANDS.md", "dependencies": "Python3.9+ standard library",
    }
    (out / "MANIFEST.json").write_bytes(json_bytes(manifest))
    return pin((out / "MANIFEST.json").read_bytes(), "MANIFEST.json")


_original_put = put


def put(out, relative, obj, binary=False):
    _original_put(out, relative, obj, binary)
    WRITTEN.add(relative)


def parser_controls(packet, alphabet_doc):
    validate_packet(packet, alphabet_doc)
    tests = []
    for label, mutate in [
        ("length_not_inherited", lambda p: p["hypotheses"][0].update(length=25)),
        ("sparse_unsupported_cannot_be_repaired",
         lambda p: p["hypotheses"][0].update(eligible_inventory_ids=["EN27"])),
        ("source_case_provenance_required", lambda p: p["hypotheses"][0]["origins"][0].pop("source_case")),
        ("group_membership_exact", lambda p: p["hypotheses"][0].update(members=["east1"])),
    ]:
        changed = copy.deepcopy(packet)
        mutate(changed)
        reject_call(validate_packet, changed, alphabet_doc)
        tests.append({"id": label, "status": "PASS"})
    altered = copy.deepcopy(alphabet_doc)
    altered["inventories"][1]["characters"] = altered["inventories"][1]["characters"].replace("\u00c5", "A")
    reject_call(validate_packet, packet, altered)
    tests.append({"id": "literal_Finnish_inventory_unicode", "status": "PASS"})
    return tests


def prepare(root, out, input_root):
    require(not (out / "PREPARE.json").exists(), "preparation already completed; use fresh owned --out")
    require(not (out / "generated/ACTUAL_ACCESS.json").exists(), "actual stage already attempted")
    require(now() < DEADLINE, "hard deadline reached")
    source_raw, source_pin = current_source()
    context, context_pins = context_snapshot(root)
    put(out, "CONTROL_STAGE.json", {
        "stage": "NEW_SYNTHETIC_CONTROLS", "started_utc": stamp(), "source": source_pin,
        "context_pins": context_pins, "canonical_accesses": 0,
    })
    receipt, fixtures = controls()
    inputs, packet, alphabet_doc, validation = read_approved_inputs(root, input_root)
    receipt["source_parser_controls"] = parser_controls(packet, alphabet_doc)
    receipt["source_packet_validation"] = validation
    receipt["held_source"] = source_pin
    put(out, "CONTROLS.json", receipt)
    compressed(out, "generated/CONTROL_FIXTURES.json.gz", json_bytes(fixtures))
    compressed(out, "generated/CONTEXT_SNAPSHOTS.json.gz", json_bytes(context))
    for relative, raw in inputs.items():
        put(out, "generated/inputs/" + relative, raw, binary=True)
    put(out, "generated/EXECUTED_SOURCE.py", source_raw, binary=True)
    put(out, "MODEL.json", model())
    input_receipt = {
        "schema": "arbitrary_cut_inputs_v1", "primary_root": str(root),
        "scientific_source_pins": [pin(raw, p) for p, raw in inputs.items()],
        "authoritative_instruction_pins": [p for p in context_pins if p["path"] in GUARDED_CONTEXT],
        "context_pins_at_controls": context_pins, "source": source_pin,
        "dependencies": {"Python": platform.python_version(), "libraries": "standard library"},
        "control_seeds": [270701, 270702, 270703, 270704],
        "source_aliases": "all760 origin references retained in immutable snapshotted312 packet",
        "canonical_accesses": 0, "progress_context_is_provenance": True, "blindness_claim": False,
    }
    put(out, "INPUTS.json", input_receipt)
    fresh = OWN_PACKAGE + "/generated/fresh-regeneration"
    command = "python " + SCRIPT + ' --root "' + str(root) + '" --input-root ' + OWN_PACKAGE + "/generated/inputs --out " + fresh
    put(out, "COMMANDS.md", (
        "Python3.9+ standard library; fixed control seeds270701..270704.\n"
        "Use a new owned output directory; actual stage requires explicit root authorization.\n\n"
        + command + " --stage prepare\n" + command + " --stage run --approval ROOT_APPROVED\n"
        "Actual regeneration also needs the raw-pinned canonical file in primary root.\n"
        "No regeneration is executed by this receipt.\n").encode("ascii"), binary=True)
    require(current_source()[1] == source_pin, "source changed during preparation")
    preparation = {
        "schema": "arbitrary_cut_prepare_v1", "status": "READY_FOR_ROOT_LAUNCH",
        "finished_utc": stamp(), "source": source_pin,
        "controls_pin": file_record(out, "CONTROLS.json"), "model_pin": file_record(out, "MODEL.json"),
        "inputs_pin": file_record(out, "INPUTS.json"), "source_validation": validation,
        "full_trajectory_branches_planned": 83,
        "supported_crib_branch_opportunities_only": 64657,
        "unsupported_source_opportunities_zero_crib_checks": 38927,
        "counts_are_plans_not_actual_execution": True, "canonical_accesses": 0,
        "complete_actual_short_crib_key_recovery_credit": 0,
        "source_unchanged": True, "root_launch_required": True,
    }
    put(out, "PREPARE.json", preparation)
    manifest_pin = write_manifest(out, source_pin)
    return {"stage": "prepare", "status": preparation["status"], "source": source_pin,
            "controls": receipt["fresh_exact_identified_map_controls"],
            "literal_state_cells": receipt["literal_state_cells_compared"],
            "canonical_accesses": 0, "manifest": manifest_pin}


def guard_run(root, out, input_root, approval):
    require(approval == "ROOT_APPROVED", "root launch approval token required")
    require(now() < DEADLINE, "hard deadline reached")
    require(not (out / "generated/ACTUAL_ACCESS.json").exists(), "one actual stage only")
    preparation = json.loads((out / "PREPARE.json").read_bytes())
    require(preparation["status"] == "READY_FOR_ROOT_LAUNCH" and preparation["canonical_accesses"] == 0,
            "final zero-canonical preparation required")
    source_raw, source_pin = current_source()
    require(source_pin == preparation["source"], "held source changed")
    for field in ("controls_pin", "model_pin", "inputs_pin"):
        require(file_record(out, preparation[field]["path"]) == preparation[field], "prepared receipt changed")
    require(json.loads((out / "MODEL.json").read_bytes()) == model(), "held model changed")
    receipt = json.loads((out / "CONTROLS.json").read_bytes())
    require(receipt["status"] == "PASS" and receipt["fresh_exact_identified_map_controls"] == 4,
            "four fresh identified-map controls required")
    require(all(row["status"] == "PASS" for row in receipt["fresh_partial_controls"]), "control failed")
    input_receipt = json.loads((out / "INPUTS.json").read_bytes())
    for expected in input_receipt["authoritative_instruction_pins"]:
        require(pin((root / expected["path"]).read_bytes(), expected["path"]) == expected,
                "authoritative instructions changed: " + expected["path"])
    raw_inputs, packet, alphabet_doc, validation = read_approved_inputs(root, input_root)
    require([pin(raw, p) for p, raw in raw_inputs.items()] == input_receipt["scientific_source_pins"],
            "held source inputs changed")
    return source_raw, source_pin, input_receipt, packet, validation


def run(root, out, input_root, approval):
    source_raw, source_pin, inputs, packet, validation = guard_run(root, out, input_root, approval)
    launch_utc = stamp()
    started_monotonic = time.monotonic()
    stop_time = started_monotonic + min(CAP_SECONDS, (DEADLINE - now()).total_seconds())
    put(out, "generated/ACTUAL_ACCESS.json", {
        "stage": "single_actual", "launch_utc": launch_utc, "approval": approval,
        "source": source_pin, "canonical_access_attempts": 1,
    })
    canonical_raw = (root / CANONICAL).read_bytes()
    require((len(canonical_raw), sha(canonical_raw)) == CANONICAL_PIN, "canonical raw pin mismatch; stop")
    messages = validate_canonical(json.loads(canonical_raw))
    canonical_snapshot = compressed(out, "generated/CANONICAL_INPUT.json.gz", canonical_raw)
    inputs["canonical_accesses"] = 1
    inputs["canonical_pin"] = pin(canonical_raw, CANONICAL)
    inputs["canonical_snapshot"] = canonical_snapshot
    inputs["launch_utc"] = launch_utc
    put(out, "INPUTS.json", inputs)

    corpora, support_rows, support_witnesses = {}, [], []
    count = collections.Counter({
        "source_hypotheses": 312, "nominal_source_pairs": 1248,
        "supported_source_pairs": 779, "unsupported_source_pairs": 469,
        "supported_crib_branch_opportunities": 64657,
        "unsupported_source_branch_opportunities": 38927,
        "full_trajectory_branches_planned": 83, "full_trajectory_branches_completed": 0,
        "full_trajectory_forced_text_events": 0, "full_trajectory_zero_branches": 0,
        "actual_crib_branches_checked": 0, "whole_crib_derived_events": 0,
        "group_member_constraint_events": 0, "partial_compatible_crib_branches": 0,
        "unique_partial_maps": 0, "complete_keys": 0, "allnine_partial_outputs": 0,
        "ordinary_full_text_checks": 0, "ordinary_header_body_carry_checks": 0,
        "numeric_wire_replays": 0, "read_outputs": 0, "canonical_accesses": 1,
        "UNKNOWN_CAP_SUPPORTED_OPPORTUNITIES": 0,
    })
    precluded_by_inventory = collections.Counter({iid: 0 for iid in INVENTORIES})
    permitting_rhos = {iid: [] for iid in INVENTORIES}
    for rho in range(DECK):
        try:
            corpus = force_corpus(messages, rho, deadline=stop_time)
        except TimeoutError:
            break
        corpora[rho] = corpus
        count["full_trajectory_branches_completed"] += 1
        count["full_trajectory_forced_text_events"] += sum(len(x["cuts"]) for x in corpus["traces"].values())
        count["full_trajectory_zero_branches"] += bool(corpus["zero_witnesses"])
        row = {"rho": rho, "support_size": corpus["support_size"], "cuts": corpus["support"],
               "zero_count": len(corpus["zero_witnesses"]), "inventory_results": {}}
        support_witnesses.append({
            "rho": rho, "first_distinct_cut_occurrences": corpus["first_occurrences"],
            "zero_witnesses": corpus["zero_witnesses"],
        })
        for iid, chars in INVENTORIES.items():
            status, witness = support_status(corpus, chars)
            row["inventory_results"][iid] = {"status": status, "inventory_size": len(chars)}
            if status == "SUPPORT_PERMITS":
                permitting_rhos[iid].append(rho)
            else:
                precluded_by_inventory[iid] += 1
                row["inventory_results"][iid]["closing_witness"] = witness
                row["inventory_results"][iid]["distinct_witness_prefix_count"] = (
                    len(chars) + 1 if status == "SUPPORT_EXCESS" else 0)
                row["inventory_results"][iid]["witness_reference"] = {
                    "file": "generated/SUPPORT_WITNESSES.json.gz", "rho": rho,
                }
        support_rows.append(row)
    compressed(out, "generated/FORCED_TRAJECTORIES.json.gz", json_bytes(list(corpora.values())))
    compressed(out, "generated/SUPPORT_WITNESSES.json.gz", json_bytes(support_witnesses))
    put(out, "SUPPORT.json", {
        "schema": "arbitrary_cut_full_support_v1", "rows": support_rows,
        "completed_rhos": len(corpora), "unexamined_rhos": list(range(len(corpora), DECK)),
        "minimum_nonzero_support": min((c["support_size"] for c in corpora.values()), default=None),
        "maximum_nonzero_support": max((c["support_size"] for c in corpora.values()), default=None),
        "inventory_precluded_rhos": dict(precluded_by_inventory), "inventory_permitting_rhos": permitting_rhos,
        "witness_rule": "first N+1 distinct nonzero cuts proves support excess;zero directly illegal",
        "allnine_text_events_per_complete_rho": 1027,
    })

    unique_maps = {}
    trials_path = out / "generated/CRIB_TRIALS.jsonl.gz"
    trials_path.parent.mkdir(parents=True, exist_ok=True)
    WRITTEN.add("generated/CRIB_TRIALS.jsonl.gz")
    with gzip.GzipFile(filename=str(trials_path), mode="wb", mtime=0) as trial_output:
        for iid, chars in INVENTORIES.items():
            for hypothesis in packet["hypotheses"]:
                if iid not in hypothesis["eligible_inventory_ids"]:
                    continue
                for rho in permitting_rhos[iid]:
                    if time.monotonic() > stop_time:
                        continue
                    count["actual_crib_branches_checked"] += 1
                    corpus = corpora[rho]
                    text = hypothesis["text"]
                    representative = GROUPS[hypothesis["group"]]["members"][0]
                    derived = derive_map(text, corpus["traces"][representative]["cuts"], chars)
                    count["whole_crib_derived_events"] += len(text)
                    trial = {"hypothesis_id": hypothesis["id"], "inventory_id": iid, "rho": rho,
                             "status": derived["status"]}
                    if derived["status"] == "PARTIAL_UNKNOWN":
                        fits, checked, contradiction = group_check(text, corpus, hypothesis["group"],
                                                                 chars, derived["identified"])
                        count["group_member_constraint_events"] += checked
                        if not fits:
                            trial["status"] = "GROUP_CONTRADICTION"
                            trial["witness"] = contradiction
                        else:
                            count["partial_compatible_crib_branches"] += 1
                            signature = (iid, rho, tuple(sorted(derived["identified"].items())))
                            if signature not in unique_maps:
                                unique_maps[signature] = {
                                    "id": "ACP%05d" % (len(unique_maps) + 1), "inventory_id": iid, "rho": rho,
                                    "status": "PARTIAL_UNKNOWN", "identified": derived["identified"],
                                    "identified_count": derived["identified_count"],
                                    "missing_letters": derived["missing_letters"], "complete_key": False,
                                    "unassigned_used_cuts": [j for j in corpus["support"] if j not in derived["inverse"]],
                                    "hypothesis_references": [],
                                }
                            unique_maps[signature]["hypothesis_references"].append({
                                "id": hypothesis["id"], "group": hypothesis["group"],
                                "file": "generated/inputs/" + SOURCE_PACKAGE + "/COMPACT_PREFIXES.json",
                            })
                            trial["partial_map_id"] = unique_maps[signature]["id"]
                    else:
                        require(derived["status"] != "SYNTHETIC_COMPLETE", "actual crib cannot identify full alphabet")
                        trial["witness"] = derived
                    count[trial["status"]] += 1
                    trial_output.write((json.dumps(trial, ensure_ascii=True) + "\n").encode("ascii"))

    precluded_opportunities = sum(precluded_by_inventory[iid] * ELIGIBILITY[iid] for iid in INVENTORIES)
    count["full_support_precluded_crib_opportunities_not_executed"] = precluded_opportunities
    count["UNKNOWN_CAP_SUPPORTED_OPPORTUNITIES"] = (
        64657 - precluded_opportunities - count["actual_crib_branches_checked"])
    count["full_trajectory_unknown_rhos"] = DECK - len(corpora)
    count["unique_partial_maps"] = len(unique_maps)
    compressed(out, "generated/PARTIAL_MAPS.json.gz", json_bytes(list(unique_maps.values())))
    output_path = out / "generated/PARTIAL_OUTPUTS.jsonl.gz"
    WRITTEN.add("generated/PARTIAL_OUTPUTS.jsonl.gz")
    unread_maps = []
    with gzip.GzipFile(filename=str(output_path), mode="wb", mtime=0) as output_file:
        for candidate in unique_maps.values():
            if time.monotonic() > stop_time:
                unread_maps.append(candidate["id"])
                continue
            iid, rho = candidate["inventory_id"], candidate["rho"]
            output = {"partial_map_id": candidate["id"], "status": "UNREAD_PARTIAL_HANDOFF",
                      "inventory_id": iid, "rho": rho, "complete_key": False, "messages": {}}
            for member in MEMBERS:
                result = partial_message(messages[member], corpora[rho]["traces"][member],
                                         candidate["identified"], INVENTORIES[iid], rho)
                output["messages"][member] = result
                count["numeric_wire_replays"] += 1
                count["ordinary_full_text_checks"] += result["ordinary_full_reencryption"]
                count["ordinary_header_body_carry_checks"] += result["ordinary_header_and_body_with_carry"]
            output_file.write((json.dumps(output, ensure_ascii=True) + "\n").encode("ascii"))
            count["allnine_partial_outputs"] += 1
    count["UNKNOWN_CAP_PARTIAL_OUTPUTS"] = len(unread_maps)
    put(out, "READING.json", {
        "status": "READING_HANDOFF" if unique_maps else "NO_CANDIDATES",
        "partial_output_reference": "generated/PARTIAL_OUTPUTS.jsonl.gz",
        "partial_maps": len(unique_maps), "produced_allnine_outputs": count["allnine_partial_outputs"],
        "unproduced_capped_partial_map_ids": unread_maps,
        "read_outputs": 0, "readability_claim": False, "complete_key_claim": False,
    })
    require(current_source()[1] == source_pin, "held source changed after canonical access")
    put(out, "ACCOUNTING.json", {
        "counts": dict(count), "per_inventory_precluded_rhos": dict(precluded_by_inventory),
        "identity": "64657 supported opportunities = precluded(no crib execution)+actual crib checks+UNKNOWN cap",
        "actual_crib_checks_are_not_full_support_preclusions": True,
        "four inventories and overlapping hypotheses reuse ciphertext;counts not independent evidence": True,
    })
    result = {
        "schema": "arbitrary_cut_result_v1",
        "status": "READING_HANDOFF" if unique_maps else (
            "UNCLEAR_CAP" if count["UNKNOWN_CAP_SUPPORTED_OPPORTUNITIES"] else "NOTHING"),
        "launch_utc": launch_utc, "finished_utc": stamp(),
        "elapsed_seconds": time.monotonic() - started_monotonic,
        "counts": dict(count), "source": source_pin, "canonical_pin": pin(canonical_raw, CANONICAL),
        "assumptions": model(), "source_unchanged_after_controls_and_access": True,
        "support_minimum": min((c["support_size"] for c in corpora.values()), default=None),
        "support_maximum": max((c["support_size"] for c in corpora.values()), default=None),
        "partial_maps_reference": "generated/PARTIAL_MAPS.json.gz",
        "outputs_reference": "generated/PARTIAL_OUTPUTS.jsonl.gz",
        "limits": [
            "Only all83 ordered initial rotations and literal common pull3;no arbitrary initial deck exclusion.",
            "Allnine c1text/commonreset/header15carry/c0opaque;other framing remains outside scope.",
            "Support excess closes all injective cut tables at that rho/inventory,not general GAK/XGAK.",
            "Compatible cut maps remain partial;unused actions and unknown used cuts are never filled.",
            "No automatic language/readability,blindness,new source-choice or independent evidence claim.",
            "Wire replay is not ordinary full plaintext reencryption;all candidate outputs need actual reading.",
        ],
    }
    put(out, "RESULT.json", result)
    manifest_pin = write_manifest(out, source_pin)
    return {"stage": "run", "status": result["status"], "counts": dict(count),
            "support_minimum": result["support_minimum"], "support_maximum": result["support_maximum"],
            "source": source_pin, "manifest": manifest_pin}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, required=True, help="authoritative primary checkout")
    parser.add_argument("--input-root", type=Path)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--stage", choices=["prepare", "run"], required=True)
    parser.add_argument("--approval", default="")
    args = parser.parse_args()
    root, out = args.root.resolve(), args.out.resolve()
    owner = Path(__file__).resolve().parents[1] / OWN_PACKAGE
    try:
        out.relative_to(owner.resolve())
    except ValueError:
        raise SystemExit("output must stay inside the owned package")
    require(root == Path("C:/Users/Vycto/Documents/GitHub/NoitaEyePuzzle").resolve(),
            "authoritative --root must be the declared primary checkout")
    out.mkdir(parents=True, exist_ok=True)
    try:
        if args.stage == "prepare":
            answer = prepare(root, out, args.input_root.resolve() if args.input_root else None)
        else:
            answer = run(root, out, args.input_root.resolve() if args.input_root else None, args.approval)
        print(json.dumps(answer, ensure_ascii=True))
    except Exception as exc:
        tag = now().strftime("%Y%m%dT%H%M%S%fZ")
        raw, source_pin = current_source()
        put(out, "generated/history/" + tag + "_FAILED_SOURCE.py", raw, binary=True)
        put(out, "generated/history/" + tag + "_FAILURE.json", {
            "stage": args.stage, "source": source_pin, "utc": stamp(),
            "exception": type(exc).__name__, "message": str(exc),
            "canonical_access_attempted": (out / "generated/ACTUAL_ACCESS.json").exists(),
        })
        write_manifest(out, source_pin)
        raise


if __name__ == "__main__":
    main()
