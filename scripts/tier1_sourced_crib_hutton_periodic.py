#!/usr/bin/env python3
"""Fixed-P direct83 periodic Hutton-style analytical crib attack.

Exactly versions1/2, periods1..10, all29 fixed alphabets, all38 unchanged SOC
and eight previously declared G cribs. No supplied keyword or unknown deck.
Prepare is source-only plus four fresh complete-key controls per version.
Run opens canonical messages only after the passed controls/source milestone.
Standard library only; no old module execution/import, scorer, null or fitting.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from collections import Counter
from pathlib import Path

N = 83
PERIODS = tuple(range(1, 11))
VERSIONS = (1, 2)
SCRIPT = "scripts/tier1_sourced_crib_hutton_periodic.py"
OUT = "results/tier1_sourced_crib_hutton_periodic_20261011"
REGISTRY = "results/plaintext_alphabets_20261011/ALPHABETS.json"
PACKET = "results/sourced_opening_cribs_20261011/COMPACT_PREFIXES.json"
ORIGINS = "results/sourced_opening_cribs_20261011/SOURCE_INSTANCES.json"
GUESS_NOTE = "notes/CRIB_ATTACK_PLAN.md"
CANONICAL = "data/derived/messages.json"
SOURCES = ("AGENTS.md", "notes/SOLVE_GOAL.md", "notes/IDEAS.md", "data/research-map.json",
           GUESS_NOTE, "notes/DECRYPTION_ASSUMPTIONS.md", "notes/PLAINTEXT_ALPHABETS.md",
           "notes/SOURCED_OPENING_CRIBS.md", REGISTRY, PACKET, ORIGINS,
           "results/sourced_opening_cribs_20261011/INPUTS.json",
           "results/sourced_opening_cribs_20261011/RESULT.json")
ALIASES = {**{f"east{i}": f"E{i}" for i in range(1, 6)},
           **{f"west{i}": f"W{i}" for i in range(1, 5)}}
GROUPS = (("G24", ("E1", "W1", "E2"), 24),
          ("G20", ("E4", "W4", "E5"), 20))
FRAME = "c0_metadata_c1_event0_header15_body_clock15_carry_reset_P"


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def pin(path):
    raw = path.read_bytes()
    return {"bytes": len(raw), "sha256": sha(raw),
            "canonical_LF_sha256": sha(raw.replace(b"\r\n", b"\n"))}


def load(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def dump(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n",
                    encoding="utf-8", newline="\n")


def validate(values, key, book, version, clock):
    if version not in VERSIONS or not key or sorted(book) != list(range(N)):
        raise ValueError("invalid complete key/book/version")
    if type(clock) is not int or clock < 0:
        raise ValueError("invalid clock")
    if not all(type(v) is int and 0 <= v < N for v in values + key):
        raise ValueError("out-of-inventory value")


def encode(values, key, version, start=None, clock=0):
    book = list(range(N)) if start is None else start[:]
    validate(values, key, book, version, clock)
    cipher = []
    for i, value in enumerate(values):
        shift = (1 + key[(clock + i) % len(key)]) % N if version == 1 else (
            2 + key[(clock + i) % len(key)] + book[0]) % N
        x = book.index(value)
        y = (x + shift) % N
        cipher.append(book[y])
        book[x], book[y] = book[y], book[x]
    return cipher, book, clock + len(values)


def decode(cipher, key, version, start=None, clock=0):
    book = list(range(N)) if start is None else start[:]
    validate(cipher, key, book, version, clock)
    plain = []
    for i, value in enumerate(cipher):
        shift = (1 + key[(clock + i) % len(key)]) % N if version == 1 else (
            2 + key[(clock + i) % len(key)] + book[0]) % N
        y = book.index(value)
        x = (y - shift) % N
        plain.append(book[x])
        book[x], book[y] = book[y], book[x]
    return plain, book, clock + len(cipher)


def trajectory(plain, cipher):
    if len(plain) != len(cipher):
        raise ValueError("known plaintext/ciphertext length mismatch")
    book, events = list(range(N)), []
    for t, (p, c) in enumerate(zip(plain, cipher)):
        x, y = book.index(p), book.index(c)
        events.append({"t": t, "x": x, "y": y, "top_before": book[0]})
        book[x], book[y] = book[y], book[x]
    return events, book


def residual(events, version):
    return [(e["y"] - e["x"] - 1) % N if version == 1 else
            (e["y"] - e["x"] - 2 - e["top_before"]) % N for e in events]


def identify(sequence, period):
    if len(sequence) < period:
        return {"status": "UNIDENTIFIED", "known_prefix": sequence[:],
                "missing_positions": list(range(len(sequence), period)),
                "key": None, "post_key_constraints": 0, "first_mismatch": None}
    key = sequence[:period]
    mismatch = next((t for t in range(period, len(sequence))
                     if sequence[t] != key[t % period]), None)
    return {"status": "COMPLETE_MATCH" if mismatch is None else "PERIOD_CONTRADICTION",
            "key": key, "missing_positions": [],
            "post_key_constraints": len(sequence) - period,
            "first_mismatch": mismatch}


def primitive(key):
    for d in range(1, len(key) + 1):
        if len(key) % d == 0 and key == key[:d] * (len(key) // d):
            return key[:d]
    raise AssertionError("no cyclic primitive representation")


def reference(text, chars, key, version, inverse=False, initial=None, clock=0):
    """Separate character-book encoder/inverse and residual oracle."""
    book = list(chars) if initial is None else list(initial)
    output, events = [], []
    for j, token in enumerate(text):
        old = book[:]
        top = chars.index(old[0])
        shift = (key[(clock + j) % len(key)] + (1 if version == 1 else 2 + top)) % N
        if inverse:
            y = next(i for i, ch in enumerate(old) if ch == chars[token])
            x = (y - shift) % N
            output.append(old[x])
        else:
            x = next(i for i, ch in enumerate(old) if ch == token)
            y = (x + shift) % N
            output.append(chars.index(old[y]))
        book = [old[y] if i == x else old[x] if i == y else old[i] for i in range(N)]
        events.append({"t": clock + j, "x": x, "y": y, "top_before": top,
                       "shift": shift, "key": (y - x - (1 if version == 1 else 2 + top)) % N})
    return output, book, clock + len(text), events


def planted_text(chars, key, version, length, variant):
    book, text = list(chars), []
    for t in range(length):
        if t == 0:
            ch = book[0]
        elif t == 1:
            shift = (key[t % len(key)] + (1 if version == 1 else 2 + chars.index(book[0]))) % N
            ch = book[(-shift) % N]
        else:
            ch = chars[(17 * t * t + 11 * variant + 5) % N]
        text.append(ch)
        _, book, _, _ = reference([ch], chars, key, version, initial=book, clock=t)
    return "".join(text)


def controls(registry):
    amap = {a["id"]: a["characters"] for a in registry["alphabets"]}
    specs = (("P83-003", [82], 31), ("P83-015", [81, 0, 41], 32),
             ("P83-025", [0, 82, 13, 1, 41, 77, 5], 33),
             ("P83-028", [81, 3, 0, 82, 7, 41, 5, 13, 77, 1], 34))
    receipts, boundary_count, rank_count = [], 0, 0
    for version in VERSIONS:
        for k, (aid, key, length) in enumerate(specs):
            assert primitive(key) == key
            chars = amap[aid]
            lookup = {c: i for i, c in enumerate(chars)}
            text = planted_text(chars, key, version, length, k + 4 * version)
            values = [lookup[c] for c in text]
            cipher, end_state, clock = encode(values, key, version)
            oracle, oracle_end, _, oracle_events = reference(text, chars, key, version)
            assert cipher == oracle and end_state == [lookup[c] for c in oracle_end]
            trace, trace_end = trajectory(values[:19], cipher[:19])
            sequence = residual(trace, version)
            assert sequence == [e["key"] for e in oracle_events[:19]]
            recovered = identify(sequence, len(key))
            assert recovered["status"] == "COMPLETE_MATCH" and recovered["key"] == key
            plain, decoded_end, decoded_clock = decode(cipher, recovered["key"], version)
            assert plain == values and decoded_end == end_state and decoded_clock == clock
            ref_plain, ref_end, _, _ = reference(cipher, chars, key, version, inverse=True)
            assert "".join(ref_plain) == text and [lookup[c] for c in ref_end] == end_state
            retext = "".join(chars[v] for v in plain)
            assert encode([lookup[c] for c in retext], key, version)[0] == cipher
            header_cipher, body_state, body_clock = encode(values[:15], key, version)
            assert header_cipher == cipher[:15] and body_clock == 15
            body_cipher, body_end, body_end_clock = encode(values[15:], key, version, body_state, 15)
            assert body_cipher == cipher[15:] and body_end == end_state and body_end_clock == clock
            assert decode(cipher[15:], key, version, body_state, 15)[0] == values[15:]
            # Contradiction at the first post-key event is forced, with its
            # preceding trajectory and all key-identifying symbols unchanged.
            changed = cipher[:19]
            changed[len(key)] = (changed[len(key)] + 1) % N
            changed_trace, _ = trajectory(values[:19], changed)
            rejection = identify(residual(changed_trace, version), len(key))
            assert rejection["status"] == "PERIOD_CONTRADICTION"
            assert rejection["first_mismatch"] == len(key)
            short = identify(sequence[:len(key) - 1], len(key))
            assert short["status"] == "UNIDENTIFIED" and short["key"] is None
            if version == 1 and len(key) == 1:
                assert oracle_events[0]["shift"] == 0
                assert oracle_events[0]["x"] == oracle_events[0]["y"]
            if version == 2 and len(key) == 3:
                assert oracle_events[0]["shift"] == 0
                assert oracle_events[0]["x"] == oracle_events[0]["y"]
            if len(key) == 7:
                assert oracle_events[0]["x"] == 0 and oracle_events[0]["y"] != 0
                assert oracle_events[1]["y"] == 0
            counts = sorted(set((0, 1, 2, 6, 7, 8, 14, 15, 16, 17, 28,
                                 len(key) - 1, len(key), len(key) + 1)))
            for count in counts:
                short_text = "".join(chars[(13 * i + k) % N] for i in range(count))
                short_values = [lookup[c] for c in short_text]
                cy, state, end_clock = encode(short_values, key, version)
                ref_cy, ref_state, _, _ = reference(short_text, chars, key, version)
                assert cy == ref_cy and state == [lookup[c] for c in ref_state]
                decoded, ds, dc = decode(cy, key, version)
                assert decoded == short_values and ds == state and dc == end_clock
                assert encode(short_values, key, version)[0] == cy  # reset
                boundary_count += 1
            for state, clock0 in ((list(range(N)), 0), (body_state, 15)):
                character_state = [chars[v] for v in state]
                for rank in range(N):
                    value = state[rank]
                    cy, next_state, _ = encode([value], key, version, state, clock0)
                    ref_cy, ref_state, _, _ = reference([chars[value]], chars, key, version,
                        initial=character_state, clock=clock0)
                    assert cy == ref_cy and next_state == [lookup[c] for c in ref_state]
                    decoded, ds, _ = decode(cy, key, version, state, clock0)
                    assert decoded == [value] and ds == next_state
                    rank_count += 1
            receipts.append({"id": f"V{version}_CONTROL{k + 1}", "version": version,
                "alphabet_id": aid, "period": len(key), "key": key,
                "keyword": "".join(chars[v] for v in key), "text": text,
                "ciphertext": cipher, "recovered": recovered,
                "residuals": sequence, "events": oracle_events,
                "mutated_post_key_rejection": rejection, "short_window": short,
                "exact_key": True, "exact_full_plaintext": True,
                "full_and_body_from_text_reencryption": True})
    assert primitive([4, 7, 19, 4, 7, 19]) == [4, 7, 19]
    # Two passing finite-prefix periods can have different infinite keys.
    ambiguous = [0, 0, 0, 0, 1, 2, 3, 4, 5, 0, 0, 0, 0]
    nine, ten = identify(ambiguous, 9), identify(ambiguous, 10)
    assert nine["status"] == ten["status"] == "COMPLETE_MATCH"
    assert primitive(nine["key"]) != primitive(ten["key"])
    assert nine["key"][13 % 9] != ten["key"][13 % 10]
    return {"status": "PASS", "Eye_access": False,
        "exact_keys_per_version": {"1": 4, "2": 4},
        "exact_full_plaintexts_per_version": {"1": 4, "2": 4},
        "boundary_checks": boundary_count, "all83_rank_checks": rank_count,
        "independent_character_update_inverse_residual_oracle": "PASS",
        "zero_shift_no_swap_both_versions": "PASS", "first_tile_pre_swap_timing": "PASS",
        "period_wrap_reset_header15_body_clock15": "PASS",
        "post_key_mutation_rejected": "PASS", "short_window_unidentified": "PASS",
        "divisor_period_alias": "PASS", "finite_prefix_periods_retained": {"period9": nine, "period10": ten},
        "controls": receipts}


def generated_cribs(note):
    rows = []
    for line in note.splitlines():
        cells = [c.strip() for c in line.split("|")]
        if len(cells) == 7 and cells[1] in {f"G{i:02d}" for i in range(1, 9)}:
            assert cells[5] == "GENERATED GUESS"
            text = cells[3]  # Exact previously normalized table literal.
            assert len(text) == int(cells[4])
            rows.append({"id": cells[1], "text": text, "length_codepoints": len(text),
                         "provenance": "GENERATED_GUESS", "type": cells[2],
                         "UTF8_sha256": sha(text.encode("utf-8")), "source": GUESS_NOTE,
                         "source_instance_ids": []})
    assert [r["id"] for r in rows] == [f"G{i:02d}" for i in range(1, 9)]
    return rows


def assumptions():
    return {"cipher": "fixed-P direct83 periodic shift-and-swap, Hutton-style adaptation",
        "versions": {"1": "s=(1+k[t modL])mod83", "2": "s=(2+k[t modL]+vP(currentbook[0]))mod83"},
        "initial_book": "exact fixed registry P83 order, unrotated, no keyword mixing",
        "key": "unknown complete periodic keyword in P83, period1..10; no supplied keyword",
        "supplied_keyword_count": 0, "unknown_deck_entries": 0,
        "derivation": "known p/C: x=index_book(p),y=index_book(P[C]); k=y-x-1(v1) or y-x-2-vP(book[0])(v2),mod83 before swapping x/y",
        "trajectory": "known plaintext and ciphertext determine all swap states independently of keyword",
        "identification": "firstL residuals identify all key positions when m>=L; m-L remaining equality constraints; m<L stays UNIDENTIFIED and not decoded",
        "key_characters": "K[j]=P[derived residue], unchanged case/space/punctuation; no lore or lexical filtering",
        "verification": "entire unchanged crib residual consistency plus ordinary crib encode/decode for any passing key",
        "primitive_key_dedup": "only true cyclic divisor repetition of complete key; retain different infinite continuations that fit same short prefix; preserve aliases",
        "version1_alias": "alternative2+k is constant key-renaming alias, not another model/test",
        "alphabet": "all29 unchanged ordered P83 inventories; no capacity repairs",
        "cribs": "all38 unchanged SOC current English tablet windows plus exactly eight previously declared G01..G08 normalized FI/EN guesses",
        "source_separation": "SOURCE and GENERATED counts/provenance separate; all56 SOC origins retained through pinned source packet",
        "source_limit": "SOC wording is current English linked to October XML, not authenticated October2020; G cribs are generated guesses, not quotes",
        "capacity": "unsupported characters and G03/G04 groupG20 overlength remain explicit; no trimming/padding/substitution",
        "coordinates": "unchanged literal ciphertext labels0..82 and plaintext P indices",
        "encoder": "before swap, x=index_book(p),y=(x+s)mod83; emit index_P(book[y]); swap x/y",
        "inverse": "before swap, y=index_book(P[c]),x=(y-s)mod83; emit book[x]; swap x/y",
        "frame": FRAME, "reset": "initial exactP and keyword phase0 per message, same key across messages",
        "header_body": "c1..c15 text at clocks0..14; body c16 at clock15 carries book/key phase, no reset",
        "endings": "one text character per label; empty/singleton/odd lengths defined without padding or tail patch",
        "body_reencryption": "replay decoded first15 header characters to obtain complete book and clock15, then encode decoded body unchanged",
        "groups": [{"id": g, "names": list(names), "shared_c1_labels": s} for g, names, s in GROUPS],
        "evidence_limit": "imposed crib and repeated identical group prefixes give compatibility, not independent plaintext confirmation",
        "structure_limit": "no universal no-repeat, arbitrary label-isomorphism, flatness or mod101 guarantee; per-state83-symbol bijection permits ABA/repeats",
        "overlap": "new fixed-P/unknown-periodic-K tuple; old supplied-LUMIKKI mixed-book/rho and82-symbol gap-carrier trials retain scope",
        "success": "complete whole-crib key is CRIB HIT; sustained coherent uncribbed FI/EN plus ordinary full reencryption is SIGNAL",
        "safeguards": "no fitted solver/free entries, scorer/null/p-value, source fetch/old code execution, independent review or historical supplied-key credit; all9 exposed"}


def validate_sources(registry, packet, origins, registry_info):
    alphabets = registry["alphabets"]
    assert [a["id"] for a in alphabets] == [f"P83-{i:03d}" for i in range(1, 30)]
    assert [c["id"] for c in packet["cribs"]] == [f"SOC{i:03d}" for i in range(1, 39)]
    assert len(origins["source_instances"]) == 56
    assert packet["alphabet_registry_pin"]["sha256"] == registry_info["sha256"]
    for a in alphabets:
        assert len(a["characters"]) == len(set(a["characters"])) == N
        assert sha(a["characters"].encode("utf-8")) == a["UTF8_sha256"]
    for c in packet["cribs"]:
        assert len(c["text"]) == c["length_codepoints"] <= 19
        assert sha(c["text"].encode("utf-8")) == c["UTF8_sha256"]
        assert [a["id"] for a in alphabets if set(c["text"]) <= set(a["characters"])] == c["eligible_alphabet_ids"]
    return alphabets, [{**c, "provenance": "SOURCE"} for c in packet["cribs"]]


def manifest(out):
    return [{"path": p.relative_to(out).as_posix(), **pin(p)}
            for p in sorted((out / "generated").iterdir()) if p.is_file()]


def prepare(root, input_root, out):
    if out.exists():
        raise ValueError("fresh output directory required")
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
    lookup = {p["path"]: p for p in sources}
    alphabets, source_cribs = validate_sources(registry, load(out / lookup[PACKET]["snapshot"]),
        load(out / lookup[ORIGINS]["snapshot"]), lookup[REGISTRY])
    guesses = generated_cribs((out / lookup[GUESS_NOTE]["snapshot"]).read_text(encoding="utf-8-sig"))
    executed = out / "generated/EXECUTED_SOURCE.py"
    executed.write_bytes((root / SCRIPT).read_bytes())
    dump(out / "CONTROLS.json", checked)
    dump(out / "generated/ASSUMPTIONS.json", assumptions())
    dump(out / "generated/EXACT_CRIBS.json", source_cribs + guesses)
    dump(out / "generated/FIXED_BOOKS.json", [{"alphabet_id": a["id"],
        "initial_numeric_book": list(range(N)), "initial_character_book": a["characters"],
        "alphabet_UTF8_sha256": a["UTF8_sha256"]} for a in alphabets])
    inputs = {"schema": "periodic_hutton_sourced_inputs_v1", "date": "2026-10-11",
        "assumptions": assumptions(), "source_inputs": sources,
        "executed_source": {"path": SCRIPT, **pin(executed)},
        "controls": {"path": "CONTROLS.json", **pin(out / "CONTROLS.json")},
        "owned_paths": [SCRIPT, OUT + "/"], "input_root": str(input_root),
        "canonical_schema": "predeclared messages dict east1/west1 keys, values list; fixed E/W aliases",
        "Eye_access_before_controls": False, "dependencies": "Python3 standard library only", "seeds": None,
        "prior_information": "all9 exposed, shared groups24/20/header15/ABA/no-repeat facts already known; no blind claim",
        "regeneration": [f"python {SCRIPT} --root . --input-root . --out results/hutton_periodic_FRESH_REGEN --stage prepare",
                         f"python {SCRIPT} --root . --input-root . --out results/hutton_periodic_FRESH_REGEN --stage run"]}
    dump(out / "INPUTS.json", inputs)
    dump(out / "RESULT.json", {"schema": "periodic_hutton_sourced_result_v1",
        "status": "READY_CONTROLS_PASS_NO_EYE_ACCESS", "is_SIGNAL": False,
        "source_pin": inputs["executed_source"], "actual_key_derivations": 0,
        "actual_decryptions": 0, "controls_exact_keys_per_version": {"1": 4, "2": 4},
        "generated_manifest": manifest(out)})
    print(json.dumps({"status": "READY_CONTROLS_PASS_NO_EYE_ACCESS",
        "source_pin": inputs["executed_source"], "controls": {k: checked[k] for k in (
            "exact_keys_per_version", "exact_full_plaintexts_per_version", "boundary_checks", "all83_rank_checks")},
        "cribs": {"SOURCE": len(source_cribs), "GENERATED_GUESS": len(guesses)}}, indent=2))


def canonical(path):
    obj = load(path)
    assert isinstance(obj["messages"], dict) and set(obj["messages"]) == set(ALIASES)
    result = {}
    for name, record in obj["messages"].items():
        values = record["values"]
        assert isinstance(values, list) and values
        assert all(type(v) is int and 0 <= v < N for v in values)
        result[ALIASES[name]] = values
    return result


def tally(rows):
    statuses = Counter(r["status"] for r in rows)
    complete = [r for r in rows if r.get("key") is not None]
    return {"nominal": len(rows), "unsupported_characters": statuses["CAPACITY_SKIP"],
        "shared_window_too_long": statuses["SHARED_CAPACITY_SKIP"],
        "complete_key_derivations": len(complete), "unidentified": statuses["UNIDENTIFIED"],
        "whole_crib_contradictions": statuses["PERIOD_CONTRADICTION"],
        "crib_hits": statuses["CRIB_HIT"],
        "post_key_constraints": sum(r.get("post_key_constraints", 0) for r in complete),
        "fewer_than_two_cycles": sum(r["crib_length"] < 2 * r["period"] for r in complete)}


def run(root, input_root, out):
    inputs, prior = load(out / "INPUTS.json"), load(out / "RESULT.json")
    assert prior["status"] == "READY_CONTROLS_PASS_NO_EYE_ACCESS"
    source_info = inputs["executed_source"]
    assert pin(root / SCRIPT) == {k: source_info[k] for k in ("bytes", "sha256", "canonical_LF_sha256")}
    assert (root / SCRIPT).read_bytes() == (out / "generated/EXECUTED_SOURCE.py").read_bytes()
    assert pin(out / "CONTROLS.json") == {k: inputs["controls"][k] for k in ("bytes", "sha256", "canonical_LF_sha256")}
    assert load(out / "CONTROLS.json")["status"] == "PASS"
    sources = {p["path"]: p for p in inputs["source_inputs"]}
    for p in sources.values():
        assert pin(out / p["snapshot"]) == {k: p[k] for k in ("bytes", "sha256", "canonical_LF_sha256")}
    alphabets, source_cribs = validate_sources(load(out / sources[REGISTRY]["snapshot"]),
        load(out / sources[PACKET]["snapshot"]), load(out / sources[ORIGINS]["snapshot"]), sources[REGISTRY])
    cribs = source_cribs + generated_cribs((out / sources[GUESS_NOTE]["snapshot"]).read_text(encoding="utf-8-sig"))
    messages = canonical(input_root / CANONICAL)  # FIRST Eye input access.
    (out / "generated/CANONICAL_MESSAGES.json").write_bytes((input_root / CANONICAL).read_bytes())
    message_info = {"path": CANONICAL, **pin(input_root / CANONICAL)}
    group_checks = []
    for gid, names, shared in GROUPS:
        reference_stream = messages[names[0]]
        assert all(messages[name][1:shared + 1] == reference_stream[1:shared + 1] for name in names)
        assert len({messages[name][shared + 1] for name in names}) == 3
        group_checks.append({"group": gid, "names": list(names), "shared_c1_labels": shared,
                             "verified": True, "independent_key_confirmation": False})
    rows, trajectories, successful, presentation = [], [], {}, []
    for a in alphabets:
        chars, aid = a["characters"], a["id"]
        lookup = {c: i for i, c in enumerate(chars)}
        for crib in cribs:
            text, cid = crib["text"], crib["id"]
            missing = sorted(set(text) - set(chars))
            for gid, names, shared in GROUPS:
                unavailable = "CAPACITY_SKIP" if missing else "SHARED_CAPACITY_SKIP" if len(text) > shared else None
                if unavailable is None:
                    values = [lookup[c] for c in text]
                    observed = messages[names[0]][1:len(values) + 1]
                    events, end_book = trajectory(values, observed)
                    tid = f"{aid}/{cid}/{gid}"
                    trajectories.append({"id": tid, "events": events,
                        "residual_v1": residual(events, 1), "residual_v2": residual(events, 2),
                        "known_plaintext_values": values, "observed_ciphertext": observed,
                        "final_known_crib_numeric_book": end_book,
                        "final_known_crib_character_book": "".join(chars[v] for v in end_book)})
                for version in VERSIONS:
                    group_rows = []
                    for period in PERIODS:
                        row = {"id": f"{aid}/{cid}/{gid}/V{version}/L{period}", "alphabet_id": aid,
                            "crib_id": cid, "provenance": crib["provenance"], "group": gid,
                            "version": version, "period": period, "crib_length": len(text),
                            "frame": FRAME}
                        if unavailable:
                            row.update(status=unavailable, missing_characters=missing,
                                       shared_capacity=shared, key=None, post_key_constraints=0)
                        else:
                            sequence = residual(events, version)
                            row.update(identify(sequence, period))
                            row["trajectory_id"] = tid
                            if row["key"] is not None:
                                row["keyword"] = "".join(chars[v] for v in row["key"])
                                row["primitive_key"] = primitive(row["key"])
                                row["primitive_period"] = len(row["primitive_key"])
                            if row["status"] == "COMPLETE_MATCH":
                                predicted, _, _ = encode(values, row["key"], version)
                                checks = {}
                                for name in names:
                                    actual = messages[name][1:len(values) + 1]
                                    decoded, _, _ = decode(actual, row["key"], version)
                                    assert predicted == actual and decoded == values
                                    checks[name] = {"whole_crib_match": True, "ordinary_encode_decode": True}
                                row.update(status="CRIB_HIT", group_checks=checks)
                                token = (aid, version, tuple(row["primitive_key"]), FRAME)
                                if token not in successful:
                                    successful[token] = {"id": f"PK{len(successful) + 1:05d}",
                                        "alphabet_id": aid, "version": version, "frame": FRAME,
                                        "key": row["primitive_key"], "period": row["primitive_period"],
                                        "keyword": "".join(chars[v] for v in row["primitive_key"]),
                                        "initial_numeric_book": list(range(N)),
                                        "initial_character_book": chars, "aliases": []}
                                successful[token]["aliases"].append(row["id"])
                                row["deduplicated_key_id"] = successful[token]["id"]
                        rows.append(row)
                        group_rows.append(row)
                    presentation.append((f"{aid}/{cid}/{gid}/V{version}", group_rows))
    amap = {a["id"]: a for a in alphabets}
    outputs = []
    for key in successful.values():
        chars = amap[key["alphabet_id"]]["characters"]
        lookup = {c: i for i, c in enumerate(chars)}
        for name, stream in messages.items():
            values, end_book, clock = decode(stream[1:], key["key"], key["version"])
            text = "".join(chars[v] for v in values)
            encoded, encoded_book, encoded_clock = encode([lookup[c] for c in text], key["key"], key["version"])
            assert [stream[0]] + encoded == stream and encoded_book == end_book and encoded_clock == clock
            header, body = text[:15], text[15:]
            header_cipher, body_book, body_clock = encode([lookup[c] for c in header], key["key"], key["version"])
            assert header_cipher == stream[1:len(header) + 1]
            body_cipher, body_end, body_end_clock = encode([lookup[c] for c in body], key["key"], key["version"], body_book, body_clock)
            assert body_cipher == (stream[16:] if len(text) >= 15 else [])
            assert body_end == end_book and body_end_clock == clock
            outputs.append({"key_id": key["id"], "message": name, "plaintext": text,
                "header15": header, "body": body, "metadata_c0": stream[0],
                "text_length": len(text), "full_from_text_reencryption": True,
                "body_from_text_reencryption": True, "body_entry_clock": body_clock,
                "body_entry_book": body_book, "final_book": end_book,
                "status": "AWAITING_READING"})
    dump(out / "generated/KEY_TRIAL_ROWS.json", rows)
    dump(out / "generated/KNOWN_CRIB_TRAJECTORIES.json", trajectories)
    dump(out / "generated/COMPLETE_CONSISTENT_KEYS.json", list(successful.values()))
    dump(out / "generated/FULL_DECODINGS.json", outputs)
    counts = tally(rows)
    counts.update(deduplicated_consistent_keys=len(successful), full_message_decodings=len(outputs),
        decoded_characters=sum(o["text_length"] for o in outputs), full_readings=0,
        header_readings=0, body_readings=0, new_supplied_word_pairs=0)
    separated = {name: tally([r for r in rows if r["provenance"] == name])
                 for name in ("SOURCE", "GENERATED_GUESS")}
    by_version = {str(v): tally([r for r in rows if r["version"] == v]) for v in VERSIONS}
    lines = ["# Fixed-P periodic Hutton-style crib screen", "",
        "Each row retains all periods1..10 in order. C=period contradiction; H=whole-crib hit; U=unidentified; S=unsupported character; T=shared window too long.",
        "Actual complete key residues/characters, missing positions, every residual trajectory and exact books are in manifest-pinned generated files.",
        "SOURCE SOC and earlier GENERATED G guesses remain separate; no trimming or new cribs. Deduplication uses infinite primitive repetition only.", "",
        "| Alphabet/crib/group/version | L1..10 statuses | m-L constraints, L1..10 | First contradictions, L1..10 |",
        "|---|---|---|---|"]
    codes = {"PERIOD_CONTRADICTION": "C", "CRIB_HIT": "H", "UNIDENTIFIED": "U",
             "CAPACITY_SKIP": "S", "SHARED_CAPACITY_SKIP": "T"}
    for name, batch in presentation:
        statuses = "".join(codes[r["status"]] for r in batch)
        constraints = ",".join(str(r["post_key_constraints"]) for r in batch)
        failures = ",".join(str(r["first_mismatch"]) if r.get("first_mismatch") is not None else "-" for r in batch)
        lines.append(f"| {name} | {statuses} | {constraints} | {failures} |")
    compact_table = out / "KEY_TRIAL_ROWS.md"
    compact_table.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    assert compact_table.stat().st_size < 1048576
    status = "AWAITING_PLAINTEXT_INSPECTION" if successful else "UNCLEAR" if counts["unidentified"] else "NOTHING"
    result = {"schema": "periodic_hutton_sourced_result_v1", "date": "2026-10-11",
        "status": status, "is_SIGNAL": False, "counts": counts,
        "by_provenance": separated, "by_version": by_version,
        "canonical_messages_pin": message_info, "executed_source": inputs["executed_source"],
        "source_exactly_matches_executed_snapshot": True, "post_prepare_source_changes": False,
        "aliases_predeclared": True, "group_checks": group_checks,
        "assumptions": assumptions(), "all_fixed_inputs_retained": True,
        "reading": "zero full-output credit if no compatible complete key; otherwise manual full/header/body reading pending",
        "limits": ["Only this fixed-P/direct83/version1or2/period1..10/exact46crib/frame tuple is screened.",
                   "Imposed cribs and identical shared openings are reused constraints, not independent confirmation.",
                   "Short windows identify complete keys but need not provide two full cycles; actualm-L is recorded.",
                   "No unknown initial deck, coordinate fit, scorer/null, broader-family exclusion or supplied-word-pair credit."],
        "generated_manifest": manifest(out), "regeneration": inputs["regeneration"]}
    dump(out / "RESULT.json", result)
    print(json.dumps({"status": status, "counts": counts, "by_provenance": separated,
                      "canonical_messages_pin": message_info}, indent=2))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--input-root", type=Path, required=True)
    parser.add_argument("--out", type=Path, default=Path(OUT))
    parser.add_argument("--stage", choices=("prepare", "run"), required=True)
    args = parser.parse_args()
    if sys.flags.optimize:
        raise RuntimeError("run without assertion optimization")
    root, input_root = args.root.resolve(), args.input_root.resolve()
    out = args.out.resolve() if args.out.is_absolute() else root / args.out
    (prepare if args.stage == "prepare" else run)(root, input_root, out)


if __name__ == "__main__":
    main()
