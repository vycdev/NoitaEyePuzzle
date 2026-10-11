#!/usr/bin/env python3
"""Fixed83 affine ciphertext-autokey analytical crib identification, Tier1.

No historical imports, coordinate/key fitting, scoring or source downloads.
prepare runs known numerical controls before run opens the public Eye packet.
"""
import argparse
import collections
import datetime
import gzip
import hashlib
import itertools
import json
import pathlib
import random
import unicodedata

MOD = 83
REGISTRY = "results/plaintext_alphabets_20261011/ALPHABETS.json"
REGISTRY_SHA = "1d3e180b00852c056a314abb6431c407e4e3c6ff82cda9723c124fa0538e80f0"
EYE = "data/derived/messages.json"
EYE_SHA = "b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08"
PLAN = "notes/CRIB_ATTACK_PLAN.md"
PLAN_SHA = "44640c0844836cf0d047e06628f1d9832f358aa996d19c18abcf90bb88390f3f"
PREFLIGHT = "results/crib_preflight_20261011/RESULT.json"
PREFLIGHT_SHA = "c235612b50f5d6ef7012dac54442db15144ebea938d528641b88dc9071eabcde"
CRIBS = (
    ("G01", "TERVETULOA MATKAAJA", 19),
    ("G02", "HYV\u00c4\u00c4 P\u00c4IV\u00c4\u00c4, ETSIJ\u00c4", 20),
    ("G03", "NOIDAN SALAINEN VIESTI", 22),
    ("G04", "KOLMISILM\u00c4N SALAISUUS", 21),
    ("G05", "WELCOME TO THE WORLD", 20),
    ("G06", "GREETINGS, TRAVELLER", 20),
    ("G07", "A MESSAGE FOR YOU", 17),
    ("G08", "THE SONG OF KALEVALA", 20),
)
GROUPS = (("A", ("east1", "west1", "east2"), 24),
          ("B", ("east4", "west4", "east5"), 20))
MESSAGE_ORDER = ("east1", "west1", "east2", "west2", "east3", "west3", "east4", "west4", "east5")
DOCS = ("AGENTS.md", "notes/SOLVE_GOAL.md", "notes/IDEAS.md", "data/research-map.json",
        "notes/DECRYPTION_ASSUMPTIONS.md", PLAN, PREFLIGHT, REGISTRY,
        "results/plaintext_alphabets_20261011/RESULT.json", "notes/PLAINTEXT_ALPHABETS.md")
EQUATION = "p[t]=A*(y[t]-y[t-1])+B mod83, A=1..82, y[-1]=V, y[t]=c[t+1]"
INVERSE = "y[t]=previous_y+inverse(A)*(p[t]-B) mod83, previous_y=V initially"
RECOVERY = "Earliest lexicographic pair1<=t<u with distinct untransformed F83 gap residues; A=(p[t]-p[u])*inverse(g[t]-g[u]) mod83; reject A0; B=p[t]-A*g[t]; V=y[0]-inverse(A)*(p[0]-B)"
FRAME = {
    "cipher_coordinates": "identity numerical0..82", "direction": "canonical forward",
    "metadata_cipher_indices": [0], "metadata_rule": "ignore c0; it does not supply V",
    "first_plaintext_cipher_index": 1, "first_plaintext_phase": 0,
    "header_cipher_indices": "1..15", "header_plaintext_slots": "0..14",
    "body_first_cipher_index": 16, "body_first_plaintext_slot": 15,
    "body_entry_cipher_state": "actual y14=c15; same A,B, no reset",
    "message_reset": "same complete A,B,V at c1 for each original message",
    "padding": "none", "dropped_slots": 0, "trailing_rule": "one character per event",
    "space_case_punctuation": "unchanged fixed registry; exact characters retained",
}


def sha(data):
    return hashlib.sha256(data).hexdigest()


def now():
    return datetime.datetime.now(datetime.timezone.utc).isoformat()


def pin(path, label=None):
    raw = path.read_bytes()
    lf = raw.replace(b"\r\n", b"\n")
    return {"path": label or str(path), "bytes": len(raw), "raw_sha256": sha(raw),
            "BOM_preserving_LF_bytes": len(lf), "BOM_preserving_LF_sha256": sha(lf)}


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def write_json(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, ensure_ascii=True, indent=2) + "\n", encoding="utf-8", newline="\n")


def normalize(text):
    return " ".join(unicodedata.normalize("NFC", unicodedata.normalize("NFC", text).upper()).split())


def encode(plaintext, key, previous=None):
    assert 1 <= key["A"] < MOD and 0 <= key["B"] < MOD and 0 <= key["V"] < MOD
    state = key["V"] if previous is None else previous
    inverse = pow(key["A"], -1, MOD)
    wire = []
    for p in plaintext:
        assert 0 <= p < MOD
        state = (state + inverse * (p - key["B"])) % MOD
        wire.append(state)
    return wire


def decode(ciphertext, key, previous=None):
    assert 1 <= key["A"] < MOD
    state = key["V"] if previous is None else previous
    result = []
    for y in ciphertext:
        result.append((key["A"] * (y - state) + key["B"]) % MOD)
        state = y
    return result


def recover(crib, ciphertext):
    assert len(crib) == len(ciphertext)
    signed = [None] + [ciphertext[t] - ciphertext[t - 1] for t in range(1, len(ciphertext))]
    gaps = [None] + [x % MOD for x in signed[1:]]
    pair = next(((t, u) for t, u in itertools.combinations(range(1, len(crib)), 2)
                 if gaps[t] != gaps[u]), None)
    base = {"selected_plaintext_pair": list(pair) if pair else None,
            "gap_signed_differences": signed, "gap_F83_residues": gaps,
            "actual_key": {"A": None, "B": None, "V": None},
            "free_key_entries": ["A", "B", "V"], "predicted_crib_residues": None,
            "contradiction_plaintext_slots": [], "contradiction_cipher_indices": [],
            "whole_crib_consistent": False}
    if pair is None:
        return {**base, "status": "UNCLEAR:rank_deficient", "reason": "No distinct later gap residues; no key guessed."}
    t, u = pair
    a = (crib[t] - crib[u]) * pow((gaps[t] - gaps[u]) % MOD, -1, MOD) % MOD
    b = (crib[t] - a * gaps[t]) % MOD
    if a == 0:
        return {**base, "status": "NOTHING:A0", "reason": "Identified multiplier0 is outside A1..82; V undefined.",
                "actual_key": {"A": 0, "B": b, "V": None}, "free_key_entries": ["V"]}
    v = (ciphertext[0] - pow(a, -1, MOD) * (crib[0] - b)) % MOD
    key = {"A": a, "B": b, "V": v}
    predicted = decode(ciphertext, key)
    errors = [i for i, (p, q) in enumerate(zip(crib, predicted)) if p != q]
    return {**base, "status": "CRIB HIT" if not errors else "NOTHING:contradiction",
            "reason": "Entire crib consistent" if not errors else "Identified parameters contradict remaining crib",
            "actual_key": key, "free_key_entries": [], "predicted_crib_residues": predicted,
            "contradiction_plaintext_slots": errors,
            "contradiction_cipher_indices": [i + 1 for i in errors],
            "first_contradiction": ({"plaintext_slot": errors[0], "cipher_index": errors[0] + 1,
                                     "imposed_p": crib[errors[0]], "predicted_p": predicted[errors[0]]} if errors else None),
            "whole_crib_consistent": not errors}


def oracle_encode(plaintext, key):
    # Independent materialized prefix sums and Fermat inverse, not a state loop.
    inverse = pow(key["A"], MOD - 2, MOD)
    increments = [inverse * (p - key["B"]) % MOD for p in plaintext]
    return [(key["V"] + sum(increments[:i + 1])) % MOD for i in range(len(plaintext))]


def oracle_decode(ciphertext, key):
    previous = [key["V"]] + list(ciphertext[:-1])
    return [(key["A"] * (current - past) + key["B"]) % MOD
            for current, past in zip(ciphertext, previous)]


def controls():
    rng = random.Random(2026101117)
    fixtures = []
    for index, a in enumerate((1, 2, 37, 82)):
        key = {"A": a, "B": rng.randrange(MOD), "V": rng.randrange(MOD)}
        plaintext = [rng.randrange(MOD) for _ in range(80)]
        wire = encode(plaintext, key)
        assert wire == oracle_encode(plaintext, key)
        assert decode(wire, key) == oracle_decode(wire, key) == plaintext
        recovered = recover(plaintext[:24], wire[:24])
        assert recovered["status"] == "CRIB HIT" and recovered["actual_key"] == key
        assert encode(decode(wire, recovered["actual_key"]), recovered["actual_key"]) == wire
        assert encode(plaintext[15:], key, previous=wire[14]) == wire[15:]
        assert decode(wire[15:], key, previous=wire[14]) == plaintext[15:]
        # Alter an unused identifying slot, so parameter recovery remains unchanged.
        used = {0, *recovered["selected_plaintext_pair"]}
        negative_slot = next(i for i in range(1, 24) if i not in used)
        negative = plaintext[:24]
        negative[negative_slot] = (negative[negative_slot] + 1) % MOD
        assert not recover(negative, wire[:24])["whole_crib_consistent"]
        for c0 in (0, 27, 82):
            packet = [c0] + wire
            assert decode(packet[1:], key) == plaintext
            assert encode(plaintext[15:], key, previous=packet[15]) == packet[16:]
        assert decode(encode(plaintext, key), key) == plaintext  # identical reset
        assert encode([], key) == [] and decode([], key) == []
        assert encode([key["B"]] * 3, key) == [key["V"]] * 3
        assert decode([key["V"]] * 3, key) == [key["B"]] * 3
        fixtures.append({"id": index + 1, "seed": 2026101117, "actual_key": key,
                         "recovered_key": recovered["actual_key"],
                         "identifying_pair": recovered["selected_plaintext_pair"],
                         "crib_slots": 24, "full_plaintext_slots": 80,
                         "exact_parameter_recovery": True, "exact_plaintext_recovery": True,
                         "ordinary_full_reencryption": True, "ordinary_carried_body_reencryption": True,
                         "negative_crib_rejection": True, "value_B_label_repetition": True})
    assert recover([5] * 4, [0, 1, 3, 6])["status"] == "NOTHING:A0"
    assert recover([5] * 4, [0, 1, 2, 3])["status"] == "UNCLEAR:rank_deficient"
    assert recover([], [])["status"] == "UNCLEAR:rank_deficient"
    assert recover([3], [7])["status"] == "UNCLEAR:rank_deficient"
    return {"status": "PASS", "fresh_identifiable_recoveries": 4, "fixtures": fixtures,
            "oracles": "prefix sums/Fermat inverse, direct observed-gap list arithmetic",
            "boundaries": "empty,singleton,rank deficiency,A0,negative crib,c0 ignore,shared reset,header15 carry,valueB repeats",
            "limits": "Known numeric synthetic keys, not blind/fitted solver gate; no synthetic character inventory used as a candidate."}


def registry(data):
    alphabets = data["alphabets"]
    assert len(alphabets) == 29 and len({a["characters"] for a in alphabets}) == 29
    assert [a["id"] for a in alphabets] == [f"P83-{i:03d}" for i in range(1, 30)]
    for a in alphabets:
        chars = a["characters"]
        assert a["size"] == len(chars) == len(set(chars)) == MOD
        assert all(c.isprintable() for c in chars)
        assert a["codepoints"] == [f"U+{ord(c):04X}" for c in chars]
        assert a["UTF8_sha256"] == sha(chars.encode("utf-8"))
    return alphabets


def capacity(alphabet, crib, run_length):
    unsupported = sorted(set(crib) - set(alphabet["characters"]), key=ord)
    reasons = (["unsupported_characters"] if unsupported else [])
    if len(crib) > run_length:
        reasons.append("whole_crib_exceeds_shared_run")
    return {"eligible": not reasons, "reasons": reasons, "unsupported_characters": unsupported,
            "crib_length": len(crib), "shared_run_length": run_length}


def prepare(args):
    root, out = pathlib.Path(args.root), pathlib.Path(args.out)
    assert not out.exists(), "Use a fresh result directory"
    checks = controls()  # no actual Eye input used by any control
    pins = [pin(root / name, name) for name in DOCS]
    assert sha((root / REGISTRY).read_bytes()) == REGISTRY_SHA
    assert sha((root / PLAN).read_bytes()) == PLAN_SHA
    assert sha((root / PREFLIGHT).read_bytes()) == PREFLIGHT_SHA
    prior = read_json(root / PREFLIGHT)
    assert [(c["id"], c["normalized"], c["length"]) for c in prior["cribs"]] == list(CRIBS)
    assert all(normalize(text) == text and len(text) == n for _, text, n in CRIBS)
    assert [tuple(g["messages"]) for g in prior["groups"]] == [g[1] for g in GROUPS]
    assert [g["LCP_by_offset"]["1"] for g in prior["groups"]] == [24, 20]
    alphabets = registry(read_json(root / REGISTRY))
    preflight = [{"alphabet_id": a["id"], "crib_id": cid, "group_id": gid,
                  **capacity(a, text, count)}
                 for a in alphabets for cid, text, _ in CRIBS for gid, _, count in GROUPS]
    source = pathlib.Path(__file__).resolve()
    raw = source.read_bytes()
    assert b"\r" not in raw and raw.endswith(b"\n") and not raw.endswith(b"\n\n")
    generated = out / "generated"
    generated.mkdir(parents=True)
    (generated / "EXECUTED_SOURCE.py").write_bytes(raw)
    (generated / "ALPHABETS.json").write_bytes((root / REGISTRY).read_bytes())
    write_json(generated / "CONTROLS.json", checks)
    write_json(generated / "CAPACITY_PREFLIGHT.json", preflight)
    inputs = {"schema": 1, "date": "2026-10-11", "prepared_utc": now(), "input_pins": pins,
              "owned_paths": ["scripts/tier1_crib_affine_autokey.py", "results/tier1_crib_affine_autokey_20261011/"],
              "source": pin(source), "source_snapshot": "generated/EXECUTED_SOURCE.py",
              "equation": EQUATION, "inverse": INVERSE, "recovery": RECOVERY, "frame": FRAME,
              "normalization": "NFC,Unicode uppercase,NFC,collapse Unicode whitespace to U+0020,strip; preserve accents/punctuation",
              "registry_ids": [a["id"] for a in alphabets], "registry_sha256": REGISTRY_SHA,
              "controls_before_Eye": "PASS", "fresh_identifiable_controls": 4,
              "pre_Eye_capacity": {"nominal_attempts": len(preflight),
                                    "eligible_attempts": sum(c["eligible"] for c in preflight),
                                    "capacity_skips": sum(not c["eligible"] for c in preflight)},
              "future_Eye_pin": {"path": EYE, "bytes": 834847, "raw_sha256": EYE_SHA},
              "duplicate_preflight": "Current ledger/map inspected. This fixed identity-coordinate affine gap identification with complete A,B,V under all29 registry orders/eight exact cribs was not previously executed. Earlier ordinary Vigenere/plaintext-autokey and unknown-coordinate families differ; no novelty/family exclusion claim.",
              "key_equivalence": "Exact ordered alphabet plus exact(A,B,V) plus fixed frame; no finite-prefix aliases or fitted coordinate conjugacy.",
              "gap_convention": "Raw canonical-coordinate signed differences are retained; distinct means distinct F83 residues, necessary for a defined inverse. No label remap or scale menu.",
              "privacy": "All9 exposed; no private fixture, other generated sources, historical imports/CLI, solver, scorer, null, reviewer, freeze or source fetch."}
    write_json(out / "INPUTS.json", inputs)
    print(json.dumps({"stage": "prepared", "controls": "PASS", "source": inputs["source"],
                      **inputs["pre_Eye_capacity"]}, ensure_ascii=True))


def guard(args):
    root, out = pathlib.Path(args.root), pathlib.Path(args.out)
    inputs = read_json(out / "INPUTS.json")
    raw = pathlib.Path(__file__).resolve().read_bytes()
    assert sha(raw) == inputs["source"]["raw_sha256"]
    assert raw == (out / "generated/EXECUTED_SOURCE.py").read_bytes()
    assert read_json(out / "generated/CONTROLS.json")["status"] == "PASS"
    assert sha((out / "generated/ALPHABETS.json").read_bytes()) == REGISTRY_SHA
    return root, out, inputs


def run(args):
    root, out, inputs = guard(args)
    assert not (out / "generated/ATTEMPTS.jsonl.gz").exists(), "One actual run only"
    raw = (root / EYE).read_bytes()  # first actual Eye read, after preparation
    assert len(raw) == 834847 and sha(raw) == EYE_SHA
    messages = json.loads(raw)["messages"]
    assert list(messages) == list(MESSAGE_ORDER)
    values = {m: messages[m]["values"] for m in MESSAGE_ORDER}
    assert all(all(type(x) is int and 0 <= x < MOD for x in seq) for seq in values.values())
    for _, mids, length in GROUPS:
        assert all(values[m][1:1 + length] == values[mids[0]][1:1 + length] for m in mids)
        assert len({values[m][1 + length] for m in mids}) > 1
    alphabets = registry(read_json(out / "generated/ALPHABETS.json"))
    names = ("nominal_attempts", "capacity_skips", "eligible_attempts", "message_recoveries",
             "rank_deficient_attempts", "A0_rejections", "contradictory_attempts", "group_crib_hits",
             "unique_complete_keys", "hit_aliases", "all9_decryption_sets", "message_decryptions",
             "decoded_text_slots", "ordinary_full_reencryptions", "ordinary_context_body_reencryptions")
    counts = {name: 0 for name in names}
    records = []
    candidates = {}
    rows = ["# Fixed83 affine ciphertext-autokey crib attempts", "",
            "One row per declared alphabet/group/crib tuple. Complete assumptions, selected gap pairs and actual(A,B,V), including rejected keys, are pinned in generated/ATTEMPTS.jsonl.gz. A crib hit is compatibility only.", "",
            "| Attempt | Alphabet | Group | Crib | Tuple status | Actual key / candidate | First contradiction c-index |",
            "|---|---|---|---|---|---|---:|"]
    for a in alphabets:
        alphabet = a["characters"]
        for cid, text, _ in CRIBS:
            for gid, mids, length in GROUPS:
                aid = f"{a['id']}-{gid}-{cid}"
                cap = capacity(a, text, length)
                counts["nominal_attempts"] += 1
                record = {"attempt_id": aid, "family": "affine_ciphertext_autokey_F83",
                          "equation": EQUATION, "inverse": INVERSE, "source_revision": inputs["source"]["raw_sha256"],
                          "83_adaptation": {"modulus": MOD, "cipher_coordinates": "identity0..82",
                                             "reserved_plaintext_symbols": [], "forbidden_symbols": [],
                                             "no_repeat": "not guaranteed; p=B gives gap0", "variable_length": False},
                          "alphabet": a, "frame": FRAME,
                          "crib": {"id": cid, "literal": text, "length": len(text),
                                   "provenance": "GENERATED GUESS; no authored phrase/answer claim",
                                   "normalization": inputs["normalization"], "first_cipher_index": 1,
                                   "constraints": "whole crib; no truncation, padding, unsupported removal or repair"},
                          "group": {"id": gid, "messages": list(mids), "shared_c1_run": length},
                          "key_rule": {"recovery": RECOVERY, "equivalence": inputs["key_equivalence"],
                                       "independent_assumptions": "fixed family,alphabet,crib,group,frame; no numerical parameter search",
                                       "A_domain": "1..82", "B_V_domain": "0..82"},
                          "capacity": cap, "recovery_by_message": None, "actual_keys_by_message": None,
                          "candidate_id": None, "new_decryption_credit": 0, "read_credit": 0}
                first_error = None
                if not cap["eligible"]:
                    status = "UNCLEAR:capacity"
                    counts["capacity_skips"] += 1
                    display = "NONE"
                else:
                    counts["eligible_attempts"] += 1
                    crib = [alphabet.index(c) for c in text]
                    checks = {m: recover(crib, values[m][1:1 + len(crib)]) for m in mids}
                    record["recovery_by_message"] = checks
                    record["actual_keys_by_message"] = {m: checks[m]["actual_key"] for m in mids}
                    counts["message_recoveries"] += 3
                    first = checks[mids[0]]
                    display = json.dumps(first["actual_key"], separators=(",", ":"))
                    if any(c["status"] == "UNCLEAR:rank_deficient" for c in checks.values()):
                        status = "UNCLEAR:rank_deficient"
                        counts["rank_deficient_attempts"] += 1
                    elif any(c["status"] == "NOTHING:A0" for c in checks.values()):
                        status = "NOTHING:A0"
                        counts["A0_rejections"] += 1
                    elif not all(c["whole_crib_consistent"] for c in checks.values()):
                        status = "NOTHING:contradiction"
                        counts["contradictory_attempts"] += 1
                        first_error = first["first_contradiction"]["cipher_index"]
                    else:
                        keys = [tuple(c["actual_key"][n] for n in ("A", "B", "V")) for c in checks.values()]
                        assert len(set(keys)) == 1, "Common opening should impose the same identified key"
                        counts["group_crib_hits"] += 1
                        fingerprint = (alphabet, keys[0])
                        if fingerprint in candidates:
                            candidate = candidates[fingerprint]
                            status = "CRIB HIT:alias"
                            counts["hit_aliases"] += 1
                        else:
                            candidate = {"id": f"C{len(candidates) + 1:04d}", "alphabet": a,
                                         "key": first["actual_key"], "origins": []}
                            candidates[fingerprint] = candidate
                            counts["unique_complete_keys"] += 1
                            status = "CRIB HIT:unique"
                            record["new_decryption_credit"] = 1
                        candidate["origins"].append(aid)
                        record["candidate_id"] = candidate["id"]
                        display = candidate["id"] + " " + display
                record["status"] = status
                records.append(record)
                rows.append(f"| {aid} | {a['id']} | {gid} | {cid} | {status} | {display} | {first_error if first_error is not None else '-'} |")
    payload = "".join(json.dumps(r, ensure_ascii=True, separators=(",", ":")) + "\n" for r in records).encode()
    (out / "generated/ATTEMPTS.jsonl.gz").write_bytes(gzip.compress(payload, mtime=0))
    (out / "KEY_TRIAL_ROWS.md").write_text("\n".join(rows) + "\n", encoding="utf-8", newline="\n")
    transcripts = []
    for candidate in candidates.values():
        alphabet, key = candidate["alphabet"]["characters"], candidate["key"]
        output = []
        for mid in MESSAGE_ORDER:
            cipher = values[mid][1:]
            p = decode(cipher, key)
            text = "".join(alphabet[i] for i in p)
            parsed = [alphabet.index(ch) for ch in text]
            assert encode(parsed, key) == cipher
            assert encode(parsed[15:], key, previous=values[mid][15]) == values[mid][16:]
            output.append({"message_id": mid, "metadata_c0": values[mid][0], "FULL": text,
                           "header15": text[:15], "BODY": text[15:], "text_slots": len(text),
                           "ordinary_full_reencryption": True, "ordinary_context_body_reencryption": True,
                           "numeric_wire_replay": True})
        transcripts.append({**candidate, "messages": output})
    counts["all9_decryption_sets"] = len(transcripts)
    counts["message_decryptions"] = len(transcripts) * 9
    counts["decoded_text_slots"] = sum(m["text_slots"] for c in transcripts for m in c["messages"])
    counts["ordinary_full_reencryptions"] = len(transcripts) * 9
    counts["ordinary_context_body_reencryptions"] = len(transcripts) * 9
    write_json(out / "generated/TRANSCRIPTS.json", transcripts)
    write_json(out / "generated/INSPECTION.json", {"read_candidate_ids": [], "coherent_candidate_ids": [],
               "assessment": "No consistent complete key; no output exists to read." if not transcripts else "Awaiting full manual inspection; CRIB HIT alone is not SIGNAL."})
    write_json(out / "generated/RUN_SUMMARY.json", {"ran_utc": now(), "counts": counts,
               "Eye_pin": pin(root / EYE, EYE), "group_geometry_rechecked": True,
               "uncompressed_assumption_bytes": len(payload)})
    print(json.dumps({"stage": "run", "counts": counts}, ensure_ascii=True))


def read_candidates(args):
    _, out, _ = guard(args)
    for c in read_json(out / "generated/TRANSCRIPTS.json"):
        if not args.ids or c["id"] in args.ids.split(","):
            print(json.dumps(c, ensure_ascii=True, indent=2))


def mark(args):
    _, out, _ = guard(args)
    available = {c["id"] for c in read_json(out / "generated/TRANSCRIPTS.json")}
    selected = set(args.ids.split(",")) if args.ids else set()
    assert selected <= available and args.assessment
    inspection = read_json(out / "generated/INSPECTION.json")
    inspection["read_candidate_ids"] = sorted(set(inspection["read_candidate_ids"]) | selected)
    if args.coherent:
        inspection["coherent_candidate_ids"] = sorted(set(inspection["coherent_candidate_ids"]) | selected)
    inspection["assessment"] = args.assessment
    write_json(out / "generated/INSPECTION.json", inspection)


def finalize(args):
    _, out, inputs = guard(args)
    summary = read_json(out / "generated/RUN_SUMMARY.json")
    inspection = read_json(out / "generated/INSPECTION.json")
    counts = summary["counts"]
    counts["all9_sets_actually_read"] = len(inspection["read_candidate_ids"])
    counts["full_header15_body_outputs_read"] = counts["all9_sets_actually_read"] * 9
    counts["unread_complete_keys"] = counts["unique_complete_keys"] - counts["all9_sets_actually_read"]
    counts["coherent_passages"] = len(inspection["coherent_candidate_ids"])
    counts["historical_supplied_word_pair_credit"] = 0
    status = "SIGNAL" if counts["coherent_passages"] else ("UNCLEAR" if counts["unread_complete_keys"] or counts["rank_deficient_attempts"] else "NOTHING")
    manifest_paths = ("generated/EXECUTED_SOURCE.py", "generated/ALPHABETS.json", "generated/CONTROLS.json",
                      "generated/CAPACITY_PREFLIGHT.json", "generated/ATTEMPTS.jsonl.gz", "generated/TRANSCRIPTS.json",
                      "generated/INSPECTION.json", "generated/RUN_SUMMARY.json")
    manifest = [pin(out / name, name) for name in manifest_paths]
    commands = [f"python scripts/tier1_crib_affine_autokey.py --root <ROOT> --out <FRESH_OUT> --stage {stage}"
                for stage in ("prepare", "run", "read", "finalize")]
    result = {"schema": 1, "date": "2026-10-11", "status": status, "counts": counts,
              "equation": EQUATION, "inverse": INVERSE, "recovery": RECOVERY, "frame": FRAME,
              "registry_ids": inputs["registry_ids"], "registry_sha256": REGISTRY_SHA,
              "source": inputs["source"], "source_changes_after_Eye": "none; source matches pre-Eye executed snapshot",
              "Eye_pin": summary["Eye_pin"], "inspection": inspection,
              "controls": {"status": "PASS", "fresh_exact_identifiable_key_plaintext_recoveries": 4,
                            "limitations": "Known numerical synthetic implementation controls; no blind/fitted solver gate."},
              "equivalence": inputs["key_equivalence"],
              "complete_assumption_rows": "generated/ATTEMPTS.jsonl.gz", "compact_rows": "KEY_TRIAL_ROWS.md",
              "scope": "Only identity-coordinate affine ciphertext-autokey under all29 fixed83 orders/eight exact generated cribs/two whole24/20 shared openings. Negative is not a family exclusion.",
              "limits": ["p=B causes ciphertext repetition; no universal no-repeat, flatness, mod101 or authored Noita claim.",
                         "All9 exposed; no new heldout or message9 validation.",
                         "Same shared ciphertext gives same derived key tautologically; CRIB HIT is compatibility only.",
                         "Rank deficiency retains unresolved A,B,V and zero decryption; no guessed key. A0 is explicitly rejected.",
                         "Capacity skips have no key derivation/decryption; contradictory complete keys are retained but never used to decode full messages.",
                         "No free label coordinates, optimizer, historical CLI/import, source fetch, scorer/null/p-value/freeze/reviewer/map node or supplied-word credit."],
              "generated_manifest": manifest, "regeneration": commands, "dependencies": "Python3 standard library only"}
    write_json(out / "RESULT.json", result)
    text = "\n".join(["# Affine ciphertext-autokey fixed83 crib scope", "", EQUATION, "", INVERSE, "", RECOVERY, "",
        "All29 imported ordered83 inventories and exactlyG01..G08 are unchanged. Unsupported or whole-crib-too-long rows derive no key. c0 ignored metadata; c1 phase0; header15 carries actual c15 state into body c16; one shared complete(A,B,V) reset per original message. No padding or dropped text.", "",
        "The earliest pair is ordered lexicographically over1<=t<u; differences are canonical-coordinate signed gaps reduced in F83, so a distinct pair has an invertible denominator. A0 is rejected. No distinct gap leaves parameters undetermined; no key is guessed. Complete rejected keys and contradiction positions stay in generated assumptions.", "",
        "Four known numeric synthetic parameter/plaintext fixtures and independent prefix-sum/Fermat arithmetic precede Eye. Ordinary full/from-text and carried-body reencryption are distinct from numeric replay. Repeating shared-opening constraints is a crib hit only, not independent verification. ValueB deliberately proves that repeats are allowed by this model.", "",
        "Portable fresh-directory commands:", "", "```text", *commands, "```", "",
        "If hits exist, read each candidate's all9 FULL/header15/BODY outputs before marking its ID with --stage mark --ids C0001,... --assessment <literal assessment>. No unseen candidates receive read credit. A coherent uncribbed passage requires immediate notification and ordinary reencryption; compatibility/printability is not SIGNAL.", "",
        "INPUTS pins exact source and input revisions. RESULT.generated_manifest pins ignored source,registry,controls,capacity,all assumption rows and transcript/inspection outputs. No source edit after actual Eye access; no new historical supplied-word trial credit.", ""])
    (out / "SCOPE_REGEN.md").write_text(text, encoding="utf-8", newline="\n")
    print(json.dumps({"stage": "finalized", "status": status, "counts": counts}, ensure_ascii=True))


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--root", required=True)
    p.add_argument("--out", required=True)
    p.add_argument("--stage", choices=("prepare", "run", "read", "mark", "finalize"), required=True)
    p.add_argument("--ids", default="")
    p.add_argument("--assessment", default="")
    p.add_argument("--coherent", action="store_true")
    args = p.parse_args()
    {"prepare": prepare, "run": run, "read": read_candidates, "mark": mark, "finalize": finalize}[args.stage](args)


if __name__ == "__main__":
    main()
