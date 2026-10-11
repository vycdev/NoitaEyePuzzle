#!/usr/bin/env python3
"""One direct83 Hutton2-style source-crib model; standard library only.

Prepare pins only allowlisted sources and runs fresh complete-state controls.
Run opens canonical messages only after the passed controls/source milestone.
No old modules, source fetching, scorer, null, free deck fitting or key menu.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from collections import Counter
from pathlib import Path

N = 83
WORD = "LUMIKKI"
SCRIPT = "scripts/tier1_sourced_crib_hutton2.py"
DEFAULT_OUT = "results/tier1_sourced_crib_hutton2_20261011"
REGISTRY = "results/plaintext_alphabets_20261011/ALPHABETS.json"
PACKET = "results/sourced_opening_cribs_20261011/COMPACT_PREFIXES.json"
ORIGINS = "results/sourced_opening_cribs_20261011/SOURCE_INSTANCES.json"
CANONICAL = "data/derived/messages.json"
SOURCES = ("AGENTS.md", "notes/SOLVE_GOAL.md", "notes/IDEAS.md",
           "data/research-map.json", "notes/CRIB_ATTACK_PLAN.md",
           "notes/DECRYPTION_ASSUMPTIONS.md", "notes/PLAINTEXT_ALPHABETS.md",
           "notes/SOURCED_OPENING_CRIBS.md", REGISTRY, PACKET, ORIGINS,
           "results/sourced_opening_cribs_20261011/INPUTS.json",
           "results/sourced_opening_cribs_20261011/RESULT.json")
ALIASES = {**{f"east{i}": f"E{i}" for i in range(1, 6)},
           **{f"west{i}": f"W{i}" for i in range(1, 5)}}
GROUPS = (("G24", ("E1", "W1", "E2"), 24),
          ("G20", ("E4", "W4", "E5"), 20))


def hash_bytes(data):
    return hashlib.sha256(data).hexdigest()


def pin(path):
    data = path.read_bytes()
    return {"bytes": len(data), "sha256": hash_bytes(data),
            "canonical_LF_sha256": hash_bytes(data.replace(b"\r\n", b"\n"))}


def load(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def dump(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n",
                    encoding="utf-8", newline="\n")


def setup(chars):
    if len(chars) != N or len(set(chars)) != N:
        raise ValueError("fixed alphabet must contain exactly83 distinct characters")
    lookup = {c: i for i, c in enumerate(chars)}
    key = [lookup[c] for c in WORD]
    book = list(dict.fromkeys(key + list(range(N))))
    return lookup, key, book


def rotate(book, rho):
    if type(rho) is not int or not 0 <= rho < N:
        raise ValueError("rotation outside0..82")
    return book[rho:] + book[:rho]


def valid(values, book, key, clock):
    if sorted(book) != list(range(N)) or not key or type(clock) is not int or clock < 0:
        raise ValueError("invalid complete book, keyword or clock")
    if not all(type(v) is int and 0 <= v < N for v in values + key):
        raise ValueError("invalid83-symbol value")


def encode(values, start_book, key, clock=0):
    valid(values, start_book, key, clock)
    book, cipher = start_book[:], []
    for j, value in enumerate(values):
        shift = (2 + key[(clock + j) % len(key)] + book[0]) % N
        x = book.index(value)
        y = (x + shift) % N
        cipher.append(book[y])
        book[x], book[y] = book[y], book[x]
    return cipher, book, clock + len(values)


def decode(cipher, start_book, key, clock=0):
    valid(cipher, start_book, key, clock)
    book, plain = start_book[:], []
    for j, value in enumerate(cipher):
        shift = (2 + key[(clock + j) % len(key)] + book[0]) % N
        y = book.index(value)
        x = (y - shift) % N
        plain.append(book[x])
        book[x], book[y] = book[y], book[x]
    return plain, book, clock + len(cipher)


def identify_rho(first_plain, first_cipher, key, base_book):
    a = base_book.index(first_plain)
    u = base_book.index(first_cipher)
    h = (u - a - key[0] - 2) % N
    return base_book.index(h)


def reference(text, chars, rho, decrypting=False, clock=0, initial=None):
    """Independent character-book oracle, using reconstruction instead of swaps."""
    base = list(dict.fromkeys(WORD + chars))
    book = (base[rho:] + base[:rho]) if initial is None else list(initial)
    output, events = [], []
    for j, token in enumerate(text):
        old = book[:]
        top_value = chars.index(old[0])
        shift = (2 + chars.index(WORD[(clock + j) % len(WORD)]) + top_value) % N
        if decrypting:
            y = next(i for i, c in enumerate(old) if c == chars[token])
            x = (y - shift) % N
            output.append(old[x])
        else:
            x = next(i for i, c in enumerate(old) if c == token)
            y = (x + shift) % N
            output.append(chars.index(old[y]))
        book = [old[y] if i == x else old[x] if i == y else old[i] for i in range(N)]
        events.append({"clock": clock + j, "top_before": old[0],
                       "top_value_before": top_value, "shift": shift,
                       "x": x, "y": y, "top_after": book[0]})
    return output, book, clock + len(text), events


def fresh_control_text(chars, rho, count, variant):
    """Deterministic planted text, chosen using the separate character oracle."""
    base = list(dict.fromkeys(WORD + chars))
    book = base[rho:] + base[:rho]
    text = []
    for t in range(count):
        if t == 0:
            c = book[0]  # First tile is the plaintext endpoint.
        elif t == 1:
            shift = (2 + chars.index(WORD[1]) + chars.index(book[0])) % N
            c = book[(-shift) % N]  # First tile is the ciphertext endpoint.
        else:
            c = chars[(19 * t * t + 7 * variant + 3) % N]
        text.append(c)
        _, book, _, _ = reference([c], chars, rho, clock=t, initial=book)
    return "".join(text)


def controls(registry):
    amap = {a["id"]: a["characters"] for a in registry["alphabets"]}
    # Three literal rotations and one exact initial-no-swap state. All are
    # declared before Eye access; the fourth selector is not an Eye-tuned key.
    specs = (("P83-003", 0, 35), ("P83-015", 82, 36),
             ("P83-025", 41, 37), ("P83-028", "first_shift_zero", 38))
    receipts, enumeration_checks, boundary_checks = [], 0, 0
    for k, (aid, declared_rho, length) in enumerate(specs):
        chars = amap[aid]
        lookup, key, base = setup(chars)
        rho = base.index((-2 - key[0]) % N) if declared_rho == "first_shift_zero" else declared_rho
        initial = rotate(base, rho)
        text = fresh_control_text(chars, rho, length, k)
        values = [lookup[c] for c in text]
        cy, end_book, end_clock = encode(values, initial, key)
        oracle, oracle_end, _, events = reference(text, chars, rho)
        assert cy == oracle and end_book == [lookup[c] for c in oracle_end]
        derived = identify_rho(values[0], cy[0], key, base)
        assert derived == rho
        compatible = []
        for trial_rho in range(N):
            first, _, _, _ = reference(text[:1], chars, trial_rho)
            if first[0] == cy[0]:
                compatible.append(trial_rho)
            enumeration_checks += 1
        assert compatible == [rho]
        recovered, decoded_end, decoded_clock = decode(cy, rotate(base, derived), key)
        assert recovered == values and decoded_end == end_book and decoded_clock == end_clock
        refplain, refend, _, _ = reference(cy, chars, derived, decrypting=True)
        assert "".join(refplain) == text and [lookup[c] for c in refend] == end_book
        # From-text roundtrip, plus carried-state body replay at clock15.
        reencoded, _, _ = encode([lookup[c] for c in "".join(chars[v] for v in recovered)], initial, key)
        assert reencoded == cy
        header_cipher, body_state, body_clock = encode(values[:15], initial, key)
        assert header_cipher == cy[:15] and body_clock == 15
        body_cipher, body_end, body_end_clock = encode(values[15:], body_state, key, 15)
        assert body_cipher == cy[15:] and body_end == end_book and body_end_clock == end_clock
        body_plain, _, _ = decode(cy[15:], body_state, key, 15)
        assert body_plain == values[15:]
        assert events[7]["clock"] == 7 and events[14]["clock"] == 14
        if k == 0:
            assert events[0]["x"] == 0 and events[0]["y"] != 0
            assert events[1]["y"] == 0 and events[1]["x"] != 0
        if declared_rho == "first_shift_zero":
            assert events[0]["shift"] == 0 and events[0]["x"] == events[0]["y"]
            assert events[0]["top_before"] == events[0]["top_after"]
        for count in (0, 1, 2, 6, 7, 8, 14, 15, 16, 17, 28):
            short_text = "".join(chars[(13 * i + 7 * k) % N] for i in range(count))
            short_values = [lookup[c] for c in short_text]
            short_cipher, short_end, short_clock = encode(short_values, initial, key)
            reference_cipher, reference_end, _, _ = reference(short_text, chars, rho)
            assert short_cipher == reference_cipher and short_end == [lookup[c] for c in reference_end]
            roundtrip, decoded_short_end, decoded_short_clock = decode(short_cipher, initial, key)
            assert roundtrip == short_values and decoded_short_end == short_end and decoded_short_clock == short_clock
            boundary_checks += 1
        receipts.append({"id": f"CONTROL{k + 1}", "alphabet_id": aid,
            "rho_selector": declared_rho, "rho": rho, "exact_recovered_rho": derived,
            "first_symbol_enumeration_matches": compatible, "text": text,
            "plaintext_values": values, "ciphertext": cy, "initial_book": initial,
            "initial_character_book": "".join(chars[v] for v in initial),
            "events": events, "full_plaintext_exact": True,
            "independent_character_oracle": True, "full_and_body_reencoding": True})
    # Each state is a full83-symbol permutation: a repeated output or ABA has
    # a valid causal preimage. This records a limitation, not a Noita prediction.
    chars = amap["P83-015"]
    _, key, base = setup(chars)
    repeat_plain, _, _ = decode([8, 8], base, key)
    aba_plain, _, _ = decode([8, 41, 8], base, key)
    assert encode(repeat_plain, base, key)[0] == [8, 8]
    assert encode(aba_plain, base, key)[0] == [8, 41, 8]
    return {"status": "PASS", "Eye_access": False,
            "exact_rotation_recoveries": 4, "exact_full_plaintext_recoveries": 4,
            "independent_first_symbol_rotation_checks": enumeration_checks,
            "boundary_length_checks": boundary_checks,
            "first_tile_plaintext_and_ciphertext_swap": "PASS",
            "zero_shift_no_swap": "PASS", "keyword_wrap": "PASS",
            "header15_clock15_body_carry": "PASS", "controls": receipts,
            "universal_no_repeat": False, "repeat_witness_plain": repeat_plain,
            "repeat_cipher": [8, 8], "ABA_witness_plain": aba_plain,
            "ABA_cipher": [8, 41, 8]}


def assumptions():
    return {"cipher": "direct83 Hutton2-style shift-and-swap adaptation",
        "keyword": WORD, "supplied_keyword_count": 1,
        "alphabet": "all29 unchanged fixed P83 inventories/orders",
        "base_book": "stableunique(LUMIKKI+P83); character values are index_P",
        "initial_state": "left-rotate base book by rho0..82; complete book, no free entries",
        "unknown_parameter_count": 1, "initial_candidate_count": 83,
        "state_count_limit": "83 initial candidates, not83 reachable evolving decks",
        "shift": "s_t=(2+index_P(K[t mod7])+index_P(current first tile)) mod83, before swap",
        "encoder": "x=index_book(p); y=(x+s_t)mod83; emit index_P(book[y]); swap x/y",
        "inverse": "y=index_book(P[c]); x=(y-s_t)mod83; emit book[x]; swap x/y",
        "rho_derivation": "a=index_base(crib0); u=index_base(P[c1]); h=(u-a-index_P(K0)-2)mod83; rho=index_base(P[h])",
        "identification": "first supplied plaintext/ciphertext symbol identifies the complete rho; every remaining source character is a consistency constraint",
        "cribs": "all38 unchanged SOC strings and all56 origins; no case/space/punctuation/escape alteration, truncation or padding",
        "source_limit": "Current English tablet fields linked to October XML; wording not authenticated October2020, no Finnish column",
        "ciphertext": "unchanged literal canonical numerical labels0..82",
        "framing": "forward,c0 ignored preserved metadata,c1 text event0; header c1..c15 consumes15 events; body c16 at clock15 carries book",
        "reset": "same initial book and keyword phase0 independently per message",
        "ending": "one character per label, no padding/drop; empty and singleton defined",
        "context_body_reencryption": "replay header plaintext15 to obtain complete book and clock15, then encode body without reset",
        "groups": [{"id": gid, "names": list(names), "shared_c1_labels": n} for gid, names, n in GROUPS],
        "group_evidence": "separate opening hypotheses; repeated exact shared openings are reused constraints, not independent confirmation",
        "dedup": "successful complete keys by fixed alphabet ID and rho under this fixed word/rule/frame",
        "structure_limits": "No universal no-adjacent-repeat, arbitrary label-isomorphism, flatness or mod101 guarantee; ABA is possible",
        "conditional_shared_prefix": "same complete key/phase implies identical plaintext/state trajectories for identical ciphertext prefixes",
        "label_isomorph_limit": "first-tile numeric feedback ties dynamics to P indices; arbitrary initial deck relabeling need not commute with updates",
        "attribution": "Hutton-style shift/swap and version2 first-tile mechanism are recorded in ledger; this exact83 direct-label/rho adaptation is ours, without Noita or novelty claim",
        "overlap": "different exact tuple from executed fixed complete82 Hutton2/nonzero83-gap carrier and equal83 two-book Chaocipher rotation",
        "success": "whole unchanged crib is CRIB HIT; substantive coherent uncribbed FI/EN plus full ordinary reencryption is SIGNAL",
        "not_claimed": "no fitted solver, free coordinates, scorer/null/p-value, independent review, Tier2 or historical word-pair credit; all9 already exposed"}


def source_check(registry, packet, origins, registry_info):
    alphabets, cribs = registry["alphabets"], packet["cribs"]
    assert [a["id"] for a in alphabets] == [f"P83-{i:03d}" for i in range(1, 30)]
    assert [c["id"] for c in cribs] == [f"SOC{i:03d}" for i in range(1, 39)]
    assert len(origins["source_instances"]) == 56
    assert packet["alphabet_registry_pin"]["sha256"] == registry_info["sha256"]
    for a in alphabets:
        setup(a["characters"])
        assert hash_bytes(a["characters"].encode("utf-8")) == a["UTF8_sha256"]
    for c in cribs:
        assert len(c["text"]) == c["length_codepoints"] <= 19
        assert hash_bytes(c["text"].encode("utf-8")) == c["UTF8_sha256"]
        assert [a["id"] for a in alphabets if set(c["text"]) <= set(a["characters"])] == c["eligible_alphabet_ids"]
    return alphabets, cribs


def generated_manifest(out):
    return [{"path": p.relative_to(out).as_posix(), **pin(p)}
            for p in sorted((out / "generated").iterdir()) if p.is_file()]


def prepare(root, input_root, out):
    if out.exists():
        raise ValueError("prepare requires a fresh output directory")
    # This read is the fixed source registry, not Eye input or prior code.
    registry = load(input_root / REGISTRY)
    checked = controls(registry)
    out.mkdir(parents=True)
    (out / "generated").mkdir()
    (out / ".gitignore").write_text("generated/\n", encoding="utf-8", newline="\n")
    sources = []
    for i, rel in enumerate(SOURCES):
        original = input_root / rel
        snapshot = f"generated/INPUT_{i:02d}_{original.name}"
        (out / snapshot).write_bytes(original.read_bytes())
        sources.append({"path": rel, "snapshot": snapshot, **pin(original)})
    source_lookup = {info["path"]: info for info in sources}
    source_check(registry, load(out / source_lookup[PACKET]["snapshot"]),
                 load(out / source_lookup[ORIGINS]["snapshot"]), source_lookup[REGISTRY])
    executed = out / "generated/EXECUTED_SOURCE.py"
    executed.write_bytes((root / SCRIPT).read_bytes())
    dump(out / "CONTROLS.json", checked)
    dump(out / "generated/ASSUMPTIONS.json", assumptions())
    inputs = {"schema": "direct83_hutton2_sourced_inputs_v1", "date": "2026-10-11",
        "assumptions": assumptions(), "source_inputs": sources,
        "executed_source": {"path": SCRIPT, **pin(executed)},
        "controls": {"path": "CONTROLS.json", **pin(out / "CONTROLS.json")},
        "canonical_schema": "messages dict east1/west1, values list; fixed aliases declared before access",
        "owned_paths": [SCRIPT, DEFAULT_OUT + "/"], "input_root": str(input_root),
        "dependencies": "Python3 standard library only", "seeds": None,
        "Eye_access_before_controls": False,
        "prior_all9_information": "published shared groups/header boundary/no repeats/ABA; all9 exposed, no blind claim",
        "regeneration": [f"python {SCRIPT} --root . --input-root . --out results/hutton2_FRESH_REGEN --stage prepare",
                         f"python {SCRIPT} --root . --input-root . --out results/hutton2_FRESH_REGEN --stage run"]}
    dump(out / "INPUTS.json", inputs)
    dump(out / "RESULT.json", {"schema": "direct83_hutton2_sourced_result_v1",
        "status": "READY_CONTROLS_PASS_NO_EYE_ACCESS", "is_SIGNAL": False,
        "source_pin": inputs["executed_source"], "actual_key_derivations": 0,
        "actual_decryptions": 0, "controls_exact_rho": 4,
        "controls_exact_full_plaintext": 4, "generated_manifest": generated_manifest(out)})
    print(json.dumps({"status": "READY_CONTROLS_PASS_NO_EYE_ACCESS",
        "source_pin": inputs["executed_source"], "controls": {k: checked[k] for k in (
            "exact_rotation_recoveries", "exact_full_plaintext_recoveries",
            "independent_first_symbol_rotation_checks", "boundary_length_checks")}}, indent=2))


def read_canonical(path):
    obj = load(path)
    assert isinstance(obj["messages"], dict)
    assert set(obj["messages"]) == set(ALIASES)
    messages = {}
    for name, record in obj["messages"].items():
        values = record["values"]
        assert isinstance(values, list) and values
        assert all(type(v) is int and 0 <= v < N for v in values)
        messages[ALIASES[name]] = values
    return messages


def run(root, input_root, out):
    inputs, prior = load(out / "INPUTS.json"), load(out / "RESULT.json")
    assert prior["status"] == "READY_CONTROLS_PASS_NO_EYE_ACCESS"
    info = inputs["executed_source"]
    assert pin(root / SCRIPT) == {k: info[k] for k in ("bytes", "sha256", "canonical_LF_sha256")}
    assert (root / SCRIPT).read_bytes() == (out / "generated/EXECUTED_SOURCE.py").read_bytes()
    assert pin(out / "CONTROLS.json") == {k: inputs["controls"][k] for k in ("bytes", "sha256", "canonical_LF_sha256")}
    assert load(out / "CONTROLS.json")["status"] == "PASS"
    sources = {p["path"]: p for p in inputs["source_inputs"]}
    for p in sources.values():
        assert pin(out / p["snapshot"]) == {k: p[k] for k in ("bytes", "sha256", "canonical_LF_sha256")}
    alphabets, cribs = source_check(load(out / sources[REGISTRY]["snapshot"]),
        load(out / sources[PACKET]["snapshot"]), load(out / sources[ORIGINS]["snapshot"]), sources[REGISTRY])
    messages = read_canonical(input_root / CANONICAL)  # FIRST Eye input access.
    (out / "generated/CANONICAL_MESSAGES.json").write_bytes((input_root / CANONICAL).read_bytes())
    message_pin = {"path": CANONICAL, **pin(input_root / CANONICAL)}
    group_checks = []
    for gid, names, shared in GROUPS:
        ref = messages[names[0]]
        assert all(messages[name][1:shared + 1] == ref[1:shared + 1] for name in names)
        assert len({messages[name][shared + 1] for name in names}) == 3
        group_checks.append({"id": gid, "names": list(names), "shared_c1_labels": shared,
                             "verified": True, "independent_key_confirmation": False})
    rows, candidates = [], {}
    for a in alphabets:
        chars = a["characters"]
        lookup, key, base = setup(chars)
        for crib in cribs:
            for gid, names, shared in GROUPS:
                row = {"id": f"{a['id']}/{crib['id']}/{gid}", "alphabet_id": a["id"],
                       "crib_id": crib["id"], "group": gid, "crib_length": len(crib["text"])}
                missing = sorted(set(crib["text"]) - set(chars))
                if missing:
                    row.update(status="CAPACITY_SKIP", missing_characters=missing)
                    rows.append(row)
                    continue
                values = [lookup[c] for c in crib["text"]]
                assert len(values) <= shared
                rho = identify_rho(values[0], messages[names[0]][1], key, base)
                initial = rotate(base, rho)
                predicted, _, _ = encode(values, initial, key)
                checks = {}
                for name in names:
                    observed = messages[name][1:len(values) + 1]
                    decoded, _, _ = decode(observed, initial, key)
                    mismatch = next((i for i, (x, y) in enumerate(zip(values, decoded)) if x != y), None)
                    assert (predicted == observed) == (mismatch is None)
                    checks[name] = {"whole_crib_match": mismatch is None,
                                    "first_mismatch_plain_index": mismatch}
                row.update(rho=rho, initial_numeric_book=initial,
                           initial_character_book="".join(chars[v] for v in initial),
                           predicted_crib_ciphertext=predicted, group_checks=checks)
                if all(c["whole_crib_match"] for c in checks.values()):
                    row["status"] = "CRIB_HIT"
                    token = (a["id"], rho)
                    if token not in candidates:
                        candidates[token] = {"id": f"HK{len(candidates) + 1:04d}",
                            "alphabet_id": a["id"], "rho": rho, "keyword": WORD,
                            "initial_numeric_book": initial,
                            "initial_character_book": row["initial_character_book"], "aliases": []}
                    candidates[token]["aliases"].append(row["id"])
                    row["deduplicated_key_id"] = candidates[token]["id"]
                else:
                    row["status"] = "WHOLE_CRIB_CONTRADICTION"
                rows.append(row)
    amap = {a["id"]: a for a in alphabets}
    outputs = []
    for candidate in candidates.values():
        chars = amap[candidate["alphabet_id"]]["characters"]
        lookup, key, base = setup(chars)
        initial = rotate(base, candidate["rho"])
        for name, stream in messages.items():
            values, final_state, final_clock = decode(stream[1:], initial, key)
            text = "".join(chars[v] for v in values)
            reencoded, encoded_state, encoded_clock = encode([lookup[c] for c in text], initial, key)
            assert [stream[0]] + reencoded == stream
            assert encoded_state == final_state and encoded_clock == final_clock
            header_text, body_text = text[:15], text[15:]
            header_cipher, body_state, body_clock = encode([lookup[c] for c in header_text], initial, key)
            assert header_cipher == stream[1:1 + len(header_text)]
            body_cipher, body_end, body_end_clock = encode([lookup[c] for c in body_text], body_state, key, body_clock)
            assert body_cipher == stream[16:] if len(text) >= 15 else body_cipher == []
            assert body_end == final_state and body_end_clock == final_clock
            outputs.append({"key_id": candidate["id"], "message": name,
                "plaintext": text, "header15": header_text, "body": body_text,
                "metadata_c0": stream[0], "text_length": len(text),
                "full_from_text_reencryption": True, "body_from_text_reencryption": True,
                "body_entry_book": body_state, "body_entry_clock": body_clock,
                "final_book": final_state, "status": "AWAITING_READING"})
    dump(out / "generated/KEY_TRIAL_ROWS.json", rows)
    dump(out / "generated/COMPLETE_CONSISTENT_KEYS.json", list(candidates.values()))
    dump(out / "generated/FULL_DECODINGS.json", outputs)
    counts = Counter(row["status"] for row in rows)
    numerical = {"nominal_tuples": len(rows), "capacity_skips": counts["CAPACITY_SKIP"],
        "eligible_complete_rho_derivations": len(rows) - counts["CAPACITY_SKIP"],
        "whole_crib_contradictions": counts["WHOLE_CRIB_CONTRADICTION"],
        "crib_hits": counts["CRIB_HIT"], "deduplicated_consistent_keys": len(candidates),
        "full_message_decodings": len(outputs), "decoded_characters": sum(o["text_length"] for o in outputs),
        "full_readings": 0, "body_readings": 0, "new_literal_word_pairs": 0,
        "control_exact_rotations": 4, "control_exact_full_plaintexts": 4}
    lines = ["# Direct83 Hutton2 source-crib tuples", "",
        "One LUMIKKI book, one analytically identified rotation, one direct83 rule.",
        "c0 metadata; c1 event0; header15/body clock15 carries book. Shared prefixes reuse constraints.",
        "Exact full books, source/word/alphabet assumptions and failures are manifest-pinned in generated/.", "",
        "| Tuple | Status | Actual rho | First mismatch plaintext index |", "|---|---|---:|---:|"]
    for row in rows:
        failures = [c["first_mismatch_plain_index"] for c in row.get("group_checks", {}).values()
                    if c["first_mismatch_plain_index"] is not None]
        lines.append(f"| {row['id']} | {row['status']} | {row.get('rho', '')} | {min(failures) if failures else ''} |")
    (out / "KEY_TRIAL_ROWS.md").write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    status = "AWAITING_PLAINTEXT_INSPECTION" if candidates else "NOTHING"
    result = {"schema": "direct83_hutton2_sourced_result_v1", "date": "2026-10-11",
        "status": status, "is_SIGNAL": False, "counts": numerical,
        "status_counts": dict(counts), "canonical_messages_pin": message_pin,
        "executed_source": inputs["executed_source"], "source_exactly_matches_snapshot": True,
        "post_prepare_equation_menu_source_changes": False,
        "canonical_aliases_predeclared": True, "group_checks": group_checks,
        "assumptions": assumptions(), "source_packet_unchanged": True,
        "all29_alphabets_all38_prefixes_retained": True,
        "reading": "no full plaintext generated if zero whole-crib-compatible complete states; otherwise manual reading pending",
        "limits": ["Closes only this exact83 registry/38-source/LUMIKKI/direct Hutton2/rho/frame combination.",
                   "No wider Hutton, progressive-deck, language, coordinate or framing exclusion.",
                   "No universal no-repeat/isomorphism/flatness/mod101 explanation or independent crib confirmation.",
                   "No partial key, free book fitting, null/scorer, review or historical supplied-word credit."],
        "generated_manifest": generated_manifest(out), "regeneration": inputs["regeneration"]}
    dump(out / "RESULT.json", result)
    print(json.dumps({"status": status, "counts": numerical, "canonical_messages_pin": message_pin}, indent=2))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--input-root", type=Path, required=True)
    parser.add_argument("--out", type=Path, default=Path(DEFAULT_OUT))
    parser.add_argument("--stage", choices=("prepare", "run"), required=True)
    args = parser.parse_args()
    if sys.flags.optimize:
        raise RuntimeError("run without Python assertion optimization")
    root, input_root = args.root.resolve(), args.input_root.resolve()
    out = args.out.resolve() if args.out.is_absolute() else root / args.out
    (prepare if args.stage == "prepare" else run)(root, input_root, out)


if __name__ == "__main__":
    main()
