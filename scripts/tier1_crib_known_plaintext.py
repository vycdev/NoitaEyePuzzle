#!/usr/bin/env python3
"""Two fixed83 analytical crib screens; standard library, no historical imports.

prepare executes numeric synthetic fixtures before opening the public Eye packet.
run derives only the prescribed primers. CRIB HIT is compatibility, not recovery.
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
import sys
import unicodedata

MOD = 83
REGISTRY_PATH = "results/plaintext_alphabets_20261011/ALPHABETS.json"
REGISTRY_SHA = "1d3e180b00852c056a314abb6431c407e4e3c6ff82cda9723c124fa0538e80f0"
EYE_PATH = "data/derived/messages.json"
EYE_SHA = "b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08"
PLAN_PATH = "notes/CRIB_ATTACK_PLAN.md"
PLAN_SHA = "44640c0844836cf0d047e06628f1d9832f358aa996d19c18abcf90bb88390f3f"
PREFLIGHT_PATH = "results/crib_preflight_20261011/RESULT.json"
PREFLIGHT_SHA = "c235612b50f5d6ef7012dac54442db15144ebea938d528641b88dc9071eabcde"
FAMILIES = ("vigenere", "plaintext_autokey")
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
MESSAGE_ORDER = ("east1", "west1", "east2", "west2", "east3", "west3",
                 "east4", "west4", "east5")
FRAME = {
    "cipher_coordinates": "identity: literal numerical labels 0..82",
    "direction": "canonical forward", "metadata_cipher_indices": [0],
    "first_plaintext_cipher_index": 1, "first_plaintext_phase": 0,
    "header_cipher_indices": "1..15", "header_plaintext_slots": "0..14",
    "body_first_cipher_index": 16, "body_first_plaintext_slot": 15,
    "reset": "same complete key at c1 per original message; c0 ignored",
    "carry": "Vigenere clock15; plaintext-autokey complete preceding plaintext history",
    "padding": "none", "dropped_text_symbols": 0,
    "case_spaces_punctuation": "exact fixed83 registry; no replacements",
    "trailing_rule": "each event has one retained plaintext character",
}
EQUATIONS = {
    "vigenere": "y[t]=(p[t]+key[t mod L]) mod83; y[t]=c[t+1]",
    "plaintext_autokey": "y[t]=(p[t]+(primer[t] if t<L else p[t-L])) mod83; y[t]=c[t+1]",
}
DOCS = ("AGENTS.md", "notes/SOLVE_GOAL.md", "notes/IDEAS.md",
        "notes/DECRYPTION_ASSUMPTIONS.md", "data/research-map.json",
        PLAN_PATH, PREFLIGHT_PATH, REGISTRY_PATH)
OPTIONAL_DOCS = ("notes/PLAINTEXT_ALPHABETS.md",
                 "results/plaintext_alphabets_20261011/RESULT.json")


def now():
    return datetime.datetime.now(datetime.timezone.utc).isoformat()


def sha(data):
    return hashlib.sha256(data).hexdigest()


def pin(path, name=None):
    data = path.read_bytes()
    lf = data.replace(b"\r\n", b"\n")
    return {"path": name or str(path), "bytes": len(data), "raw_sha256": sha(data),
            "BOM_preserving_LF_bytes": len(lf), "BOM_preserving_LF_sha256": sha(lf)}


def write_json(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=True, indent=2) + "\n", encoding="utf-8", newline="\n")


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def normalize(text):
    return " ".join(unicodedata.normalize("NFC", unicodedata.normalize("NFC", text).upper()).split())


def fundamental(key):
    """Minimal divisor period, identifying the complete infinite keystream."""
    for d in range(1, len(key) + 1):
        if len(key) % d == 0 and all(x == key[i % d] for i, x in enumerate(key)):
            return list(key[:d])
    raise AssertionError("nonempty key required")


def encode(family, plaintext, key):
    assert key and all(0 <= x < MOD for x in key)
    lag = len(key)
    if family == "vigenere":
        return [(p + key[t % lag]) % MOD for t, p in enumerate(plaintext)]
    assert family == "plaintext_autokey"
    return [(p + (key[t] if t < lag else plaintext[t - lag])) % MOD
            for t, p in enumerate(plaintext)]


def decode(family, ciphertext, key):
    assert key
    if family == "vigenere":
        return [(y - key[t % len(key)]) % MOD for t, y in enumerate(ciphertext)]
    assert family == "plaintext_autokey"
    output = []
    for t, y in enumerate(ciphertext):
        output.append((y - (key[t] if t < len(key) else output[t - len(key)])) % MOD)
    return output


def recover(family, crib, ciphertext, length):
    """Every eligible tuple returns its complete assumed-length primer, even rejected."""
    assert len(crib) >= length and len(ciphertext) == len(crib)
    key = [(ciphertext[t] - crib[t]) % MOD for t in range(length)]
    predicted = encode(family, crib, key)
    errors = [t for t, (a, b) in enumerate(zip(predicted, ciphertext)) if a != b]
    return {"key": key, "contradiction_plaintext_slots": errors,
            "contradiction_cipher_indices": [t + 1 for t in errors],
            "validation_slots_after_primer": len(crib) - length,
            "whole_crib_consistent": not errors,
            "canonical_key": fundamental(key) if family == "vigenere" else key}


def reference_encrypt(family, plaintext, key):
    if family == "vigenere":
        return [(p + k) % MOD for p, k in zip(plaintext, itertools.cycle(key))]
    queue = collections.deque(key)
    result = []
    for p in plaintext:
        result.append((p + queue.popleft()) % MOD)
        queue.append(p)
    return result


def reference_recover(family, crib, ciphertext, length):
    residuals = [(y - p) % MOD for p, y in zip(crib, ciphertext)]
    if family == "vigenere":
        columns = [set(residuals[j::length]) for j in range(length)]
        consistent = all(len(s) == 1 for s in columns)
    else:
        consistent = residuals[length:] == list(crib[:-length])
    return residuals[:length], consistent


def body_encrypt(family, full_plaintext, key, start=15):
    if family == "vigenere":
        return [(full_plaintext[t] + key[t % len(key)]) % MOD
                for t in range(start, len(full_plaintext))]
    history = collections.deque(key)
    output = []
    for t, p in enumerate(full_plaintext):
        mask = history.popleft()
        if t >= start:
            output.append((p + mask) % MOD)
        history.append(p)
    return output


def controls():
    receipts = []
    for family_index, family in enumerate(FAMILIES):
        rng = random.Random(2026101101 + family_index)
        for fixture_index, length in enumerate((1, 3, 7, 10)):
            key = [rng.randrange(MOD) for _ in range(length)]
            if family == "vigenere":
                assert len(fundamental(key)) == length
            plaintext = [rng.randrange(MOD) for _ in range(80)]
            wire = encode(family, plaintext, key)
            assert wire == reference_encrypt(family, plaintext, key)
            assert decode(family, wire, key) == plaintext
            assert encode(family, decode(family, wire, key), key) == wire
            recovered = []
            for assumed in range(1, 11):
                test = recover(family, plaintext[:40], wire[:40], assumed)
                oracle_key, oracle_ok = reference_recover(family, plaintext[:40], wire[:40], assumed)
                assert test["key"] == oracle_key and test["whole_crib_consistent"] == oracle_ok
                if oracle_ok:
                    recovered.append((assumed, test["canonical_key"]))
            if family == "vigenere":
                unique = {tuple(k) for _, k in recovered}
                assert unique == {tuple(key)}
                assert {l for l, _ in recovered} == set(range(length, 11, length))
            else:
                assert recovered == [(length, key)]
            bad = plaintext[:40]
            bad[length] = (bad[length] + 1) % MOD
            assert not recover(family, bad, wire[:40], length)["whole_crib_consistent"]
            assert body_encrypt(family, plaintext, key) == wire[15:]
            # Metadata is not a mask/IV. Changing it leaves all decoded events invariant.
            for metadata in (0, 17, 82):
                packet = [metadata] + wire
                assert decode(family, packet[1:], key) == plaintext
                assert packet[16:] == body_encrypt(family, plaintext, key)
            assert decode(family, wire, key) == decode(family, wire, key)  # same reset
            assert encode(family, [], key) == [] and decode(family, [], key) == []
            singleton = [82]
            assert decode(family, encode(family, singleton, key), key) == singleton
            receipts.append({"family": family, "fixture_id": fixture_index + 1,
                             "seed": 2026101101 + family_index, "length": length,
                             "actual_key": key, "recovered_canonical_key": recovered[0][1],
                             "accepted_assumed_lengths": [l for l, _ in recovered],
                             "plaintext_slots": 80, "identifying_crib_slots": 40,
                             "exact_key": True, "exact_plaintext": True,
                             "ordinary_reencryption": True, "negative_crib_rejected": True})
    assert fundamental([1, 2, 3, 1, 2]) == [1, 2, 3, 1, 2]
    assert fundamental([1, 2, 1, 2]) == [1, 2]
    return {"status": "PASS", "fixtures": receipts,
            "exact_key_recoveries": {f: 4 for f in FAMILIES},
            "independent_oracles": "cycle/grouped residuals and deque plaintext feedback",
            "boundary_controls": "empty, singleton, c0 ignored, phase0, header15 carry, reset, negative crib",
            "limitations": "Deterministic known numerical keys; implementation/recovery sanity only, no blind gate or hidden benchmark."}


def validate_registry(data):
    alphabets = data["alphabets"]
    assert len(alphabets) == 29
    assert [a["id"] for a in alphabets] == [f"P83-{i:03d}" for i in range(1, 30)]
    assert len({a["characters"] for a in alphabets}) == 29
    for a in alphabets:
        chars = a["characters"]
        assert a["size"] == len(chars) == len(set(chars)) == MOD
        assert all(ch.isprintable() for ch in chars)
        assert a["codepoints"] == [f"U+{ord(ch):04X}" for ch in chars]
        assert sha(chars.encode("utf-8")) == a["UTF8_sha256"]
    return alphabets


def capacity(alpha, crib, limit):
    unsupported = sorted(set(crib) - set(alpha["characters"]), key=ord)
    reasons = []
    if unsupported:
        reasons.append("unsupported_characters")
    if len(crib) > limit:
        reasons.append("whole_crib_exceeds_shared_run")
    return {"eligible": not reasons, "reasons": reasons,
            "unsupported_characters": unsupported, "crib_length": len(crib), "shared_run_length": limit}


def prepare(args):
    root, out = pathlib.Path(args.root), pathlib.Path(args.out)
    assert not out.exists(), "Fresh output directory required; never overwrite a receipt"
    # Controls precede any Eye read. Root registry is fixed and independently ordered.
    checks = controls()
    pins = [pin(root / name, name) for name in DOCS]
    missing = []
    for name in OPTIONAL_DOCS:
        if (root / name).exists():
            pins.append(pin(root / name, name))
        else:
            missing.append(name)
    assert sha((root / REGISTRY_PATH).read_bytes()) == REGISTRY_SHA
    assert sha((root / PLAN_PATH).read_bytes()) == PLAN_SHA
    assert sha((root / PREFLIGHT_PATH).read_bytes()) == PREFLIGHT_SHA
    prior = read_json(root / PREFLIGHT_PATH)
    assert [(c["id"], c["normalized"], c["length"]) for c in prior["cribs"]] == list(CRIBS)
    assert all(normalize(text) == text and len(text) == n for _, text, n in CRIBS)
    assert [tuple(g["messages"]) for g in prior["groups"]] == [g[1] for g in GROUPS]
    assert [g["LCP_by_offset"]["1"] for g in prior["groups"]] == [24, 20]
    alphabets = validate_registry(read_json(root / REGISTRY_PATH))
    cap = [{"alphabet_id": a["id"], "crib_id": cid, "group_id": gid,
            **capacity(a, crib, limit)}
           for a in alphabets for cid, crib, _ in CRIBS for gid, _, limit in GROUPS]
    source = pathlib.Path(__file__).resolve()
    raw = source.read_bytes()
    assert b"\r" not in raw and raw.endswith(b"\n") and not raw.endswith(b"\n\n")
    generated = out / "generated"
    generated.mkdir(parents=True)
    (generated / "EXECUTED_SOURCE.py").write_bytes(raw)
    (generated / "ALPHABETS.json").write_bytes((root / REGISTRY_PATH).read_bytes())
    write_json(generated / "CONTROLS.json", checks)
    write_json(generated / "CAPACITY_PREFLIGHT.json", cap)
    inputs = {"schema": 1, "prepared_utc": now(), "date": "2026-10-11",
              "owned_paths": ["scripts/tier1_crib_known_plaintext.py", "results/tier1_crib_known_plaintext_20261011/"],
              "input_pins": pins, "optional_named_inputs_absent_at_prepare": missing,
              "source": pin(source), "source_snapshot": "generated/EXECUTED_SOURCE.py",
              "controls_before_Eye": checks["status"], "registry_ids": [a["id"] for a in alphabets],
              "registry_sha256": REGISTRY_SHA, "future_Eye_pin": {"path": EYE_PATH, "bytes": 834847, "sha256": EYE_SHA},
              "normalization": "NFC,Unicode uppercase,NFC,collapse Unicode whitespace to U+0020,strip; retain accents/punctuation",
              "frame": FRAME, "menu": {"families": list(FAMILIES), "periods_or_lags": list(range(1, 11)),
                                           "crib_ids": [c[0] for c in CRIBS], "groups": [g[0] for g in GROUPS]},
              "pre_Eye_capacity": {"alphabet_crib_group_tuples": len(cap),
                                    "eligible_tuples": sum(c["eligible"] for c in cap),
                                    "attempt_rows_including_capacity": len(cap) * 20,
                                    "eligible_attempts": sum(c["eligible"] for c in cap) * 20},
              "duplicate_preflight": "Ledger/map read: earlier literal-word82 feedback/autokey and difference solvers do not implement this exact all29 fixed83 identity-coordinate analytical eight-crib menu. Root preaccess scope explicitly names both screens.",
              "aliases": "Vigenere minimal DIVISOR period of complete key = same infinite keystream; autokey exact lag+primer. Dedup family,exact ordered alphabet,complete key,frame.",
              "structure_limits": "Neither ordinary83 family guarantees no adjacent repeats, flatness, mod101 or explains actual isomorphs. Same ciphertext openings impose same residual equations tautologically.",
              "privacy": "All9 exposed; no blindness/fresh holdout/private fixture/historical module import/scorer/null/solver/reviewer/source fetch."}
    write_json(out / "INPUTS.json", inputs)
    print(json.dumps({"stage": "prepared", "controls": "PASS", **inputs["pre_Eye_capacity"],
                      "source": inputs["source"]}, ensure_ascii=True))


def guarded_inputs(args):
    root, out = pathlib.Path(args.root), pathlib.Path(args.out)
    inputs = read_json(out / "INPUTS.json")
    source = pathlib.Path(__file__).resolve()
    assert sha(source.read_bytes()) == inputs["source"]["raw_sha256"]
    assert source.read_bytes() == (out / "generated/EXECUTED_SOURCE.py").read_bytes()
    assert read_json(out / "generated/CONTROLS.json")["status"] == "PASS"
    assert sha((out / "generated/ALPHABETS.json").read_bytes()) == REGISTRY_SHA
    return root, out, inputs


def run(args):
    root, out, inputs = guarded_inputs(args)
    assert not (out / "generated/ATTEMPTS.jsonl.gz").exists(), "Run once only"
    # First public Eye input access occurs here, after fixed registry, source and controls.
    eye_raw = (root / EYE_PATH).read_bytes()
    assert len(eye_raw) == 834847 and sha(eye_raw) == EYE_SHA
    messages = json.loads(eye_raw)["messages"]
    assert list(messages) == list(MESSAGE_ORDER)
    values = {mid: messages[mid]["values"] for mid in MESSAGE_ORDER}
    assert all(all(type(x) is int and 0 <= x < MOD for x in seq) for seq in values.values())
    for _, names, length in GROUPS:
        assert all(values[name][1:1 + length] == values[names[0]][1:1 + length] for name in names)
        assert len({values[name][1 + length] for name in names}) > 1
    alphabets = validate_registry(read_json(out / "generated/ALPHABETS.json"))
    counts = collections.Counter()
    family_counts = {f: collections.Counter() for f in FAMILIES}
    attempts = []
    candidates = {}
    rows = ["# Fixed83 analytical crib attempts", "",
            "Each row is one cipher/alphabet/group/crib/period tuple. Full key arrays and complete assumptions are pinned in generated/ATTEMPTS.jsonl.gz. CRIB HIT is compatibility, not readable recovery.", "",
            "| Attempt | Family | Alphabet | Group | Crib | L | Tuple result | Derived key/candidate |",
            "|---|---|---|---|---|---:|---|---|"]
    for family in FAMILIES:
        for a in alphabets:
            alphabet = a["characters"]
            for cid, crib, _ in CRIBS:
                for gid, names, shared in GROUPS:
                    cap = capacity(a, crib, shared)
                    for length in range(1, 11):
                        aid = f"{family[:1].upper()}{a['id'][4:]}-{gid}-{cid}-{length:02d}"
                        counts["attempt_rows"] += 1
                        family_counts[family]["attempt_rows"] += 1
                        record = {"attempt_id": aid, "family": family, "equation": EQUATIONS[family],
                                  "source_revision": inputs["source"]["raw_sha256"],
                                  "83_adaptation": {"modulus": 83, "cipher_coordinates": "identity0..82",
                                                     "reserved_plaintext_symbols": [], "forbidden_plaintext_symbols": [],
                                                     "no_repeat_layer": "none; repeated ciphertext possible", "variable_length": False},
                                  "alphabet": a, "frame": FRAME,
                                  "crib": {"id": cid, "literal": crib, "length": len(crib),
                                           "provenance": "GENERATED GUESS; not a sourced authored phrase/answer",
                                           "normalization": inputs["normalization"], "first_cipher_index": 1,
                                           "first_plaintext_slot": 0, "constraints": "whole crib, no truncation/repair"},
                                  "group": {"id": gid, "messages": list(names), "shared_c1_run": shared},
                                  "key_rule": {"assumed_length": length, "derivation": "first L residuals (y-p) mod83",
                                               "independently_supplied_parameters": "family,registryID,cribID,group,L; fixed frame",
                                               "undetermined_entries_if_eligible": 0,
                                               "equivalence": inputs["aliases"]},
                                  "capacity": cap, "actual_keys_by_message": None,
                                  "whole_crib_checks": None, "candidate_id": None,
                                  "new_decryption_credit": 0, "read_credit": 0}
                        if not cap["eligible"]:
                            status = "UNCLEAR:capacity"
                            counts["capacity_attempts"] += 1
                            family_counts[family]["capacity_attempts"] += 1
                            key_ref = "NONE"
                        else:
                            counts["eligible_attempts"] += 1
                            family_counts[family]["eligible_attempts"] += 1
                            plain = [alphabet.index(ch) for ch in crib]
                            checks = {mid: recover(family, plain, values[mid][1:1 + len(plain)], length)
                                      for mid in names}
                            record["actual_keys_by_message"] = {mid: checks[mid]["key"] for mid in names}
                            record["whole_crib_checks"] = checks
                            counts["message_key_derivations"] += 3
                            family_counts[family]["message_key_derivations"] += 3
                            same_key = len({tuple(x["key"]) for x in checks.values()}) == 1
                            hit = same_key and all(x["whole_crib_consistent"] for x in checks.values())
                            if not hit:
                                status = "NOTHING:contradiction"
                                counts["contradictory_attempts"] += 1
                                family_counts[family]["contradictory_attempts"] += 1
                                key_ref = "recorded"
                            else:
                                counts["group_crib_hits"] += 1
                                family_counts[family]["group_crib_hits"] += 1
                                key = checks[names[0]]["canonical_key"]
                                fingerprint = (family, alphabet, tuple(key))
                                alias = fingerprint in candidates
                                if alias:
                                    candidate = candidates[fingerprint]
                                    status = "CRIB HIT:alias"
                                    counts["hit_aliases"] += 1
                                    family_counts[family]["hit_aliases"] += 1
                                else:
                                    candidate = {"id": f"C{len(candidates) + 1:04d}", "family": family,
                                                 "alphabet": a, "key": key, "origins": []}
                                    candidates[fingerprint] = candidate
                                    status = "CRIB HIT:unique"
                                    counts["unique_complete_keys"] += 1
                                    family_counts[family]["unique_complete_keys"] += 1
                                    record["new_decryption_credit"] = 1
                                candidate["origins"].append(aid)
                                record["candidate_id"] = candidate["id"]
                                key_ref = candidate["id"]
                        record["status"] = status
                        attempts.append(record)
                        rows.append(f"| {aid} | {family} | {a['id']} | {gid} | {cid} | {length} | {status} | {key_ref} |")
    # Deterministic gzip: no filename/timestamp, full assumptions retained for every tuple.
    payload = "".join(json.dumps(a, ensure_ascii=True, separators=(",", ":")) + "\n" for a in attempts).encode()
    (out / "generated/ATTEMPTS.jsonl.gz").write_bytes(gzip.compress(payload, mtime=0))
    (out / "KEY_TRIAL_ROWS.md").write_text("\n".join(rows) + "\n", encoding="utf-8", newline="\n")
    decoded = []
    for candidate in candidates.values():
        family, alphabet, key = candidate["family"], candidate["alphabet"]["characters"], candidate["key"]
        output = []
        for mid in MESSAGE_ORDER:
            cipher = values[mid][1:]
            p = decode(family, cipher, key)
            text = "".join(alphabet[x] for x in p)
            parsed = [alphabet.index(ch) for ch in text]
            assert encode(family, parsed, key) == cipher
            assert body_encrypt(family, parsed, key) == values[mid][16:]
            output.append({"message_id": mid, "metadata_c0": values[mid][0], "FULL": text,
                           "header15": text[:15], "BODY": text[15:], "plaintext_slots": len(text),
                           "ordinary_full_reencryption": True, "ordinary_context_body_reencryption": True,
                           "numeric_wire_replay": True})
        decoded.append({**candidate, "messages": output})
    write_json(out / "generated/TRANSCRIPTS.json", decoded)
    inspection = {"read_candidate_ids": [], "coherent_candidate_ids": [], "assessment": "Awaiting actual manual reading; no CRIB HIT is a SIGNAL."}
    if not decoded:
        inspection["assessment"] = "No consistent complete crib key; zero all-nine decryptions or output reads. No candidate text exists to inspect."
    write_json(out / "generated/INSPECTION.json", inspection)
    counts["all9_decryption_sets"] = len(decoded)
    counts["message_decryptions"] = len(decoded) * 9
    counts["decoded_plaintext_slots"] = sum(m["plaintext_slots"] for c in decoded for m in c["messages"])
    counts["ordinary_full_reencryptions"] = len(decoded) * 9
    counts["ordinary_context_body_reencryptions"] = len(decoded) * 9
    counts["metadata_slots_excluded"] = len(decoded) * 9
    write_json(out / "generated/RUN_SUMMARY.json", {"ran_utc": now(), "counts": dict(counts),
                "family_counts": {f: dict(c) for f, c in family_counts.items()},
                "Eye_pin": pin(root / EYE_PATH, EYE_PATH),
                "candidate_ids": [c["id"] for c in decoded],
                "attempts_uncompressed_bytes": len(payload), "group_geometry_rechecked": True})
    print(json.dumps({"stage": "run", "counts": dict(counts), "family_counts": {f: dict(c) for f, c in family_counts.items()}}, ensure_ascii=True))


def read_candidates(args):
    _, out, _ = guarded_inputs(args)
    for candidate in read_json(out / "generated/TRANSCRIPTS.json"):
        if args.ids and candidate["id"] not in args.ids.split(","):
            continue
        print(json.dumps(candidate, ensure_ascii=True, indent=2))


def mark(args):
    _, out, _ = guarded_inputs(args)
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
    _, out, inputs = guarded_inputs(args)
    run_summary = read_json(out / "generated/RUN_SUMMARY.json")
    inspection = read_json(out / "generated/INSPECTION.json")
    counts = run_summary["counts"]
    counts["read_all9_sets"] = len(inspection["read_candidate_ids"])
    counts["full_header15_body_message_outputs_read"] = counts["read_all9_sets"] * 9
    counts["coherent_passages"] = len(inspection["coherent_candidate_ids"])
    counts["unread_complete_keys"] = counts["all9_decryption_sets"] - counts["read_all9_sets"]
    counts["new_historical_supplied_word_pairs"] = 0
    status = "SIGNAL" if counts["coherent_passages"] else ("UNCLEAR" if counts["unread_complete_keys"] else "NOTHING")
    paths = ["generated/EXECUTED_SOURCE.py", "generated/ALPHABETS.json", "generated/CONTROLS.json",
             "generated/CAPACITY_PREFLIGHT.json", "generated/ATTEMPTS.jsonl.gz", "generated/TRANSCRIPTS.json",
             "generated/INSPECTION.json", "generated/RUN_SUMMARY.json"]
    manifest = [pin(out / p, p) for p in paths]
    result = {"schema": 1, "date": "2026-10-11", "status": status, "counts": counts,
              "family_counts": run_summary["family_counts"], "inspection": inspection,
              "frame": FRAME, "equations": EQUATIONS, "registry_ids": inputs["registry_ids"],
              "source": inputs["source"], "Eye_pin": run_summary["Eye_pin"],
              "controls": {"status": "PASS", "fresh_known_key_fixtures_per_family": 4,
                            "claim": "Exact identifiable numeric-key/complete-plaintext recovery fixtures; no blind solver gate."},
              "aliases": inputs["aliases"], "free_eligible_key_entries": 0,
              "attempt_table": "KEY_TRIAL_ROWS.md", "complete_assumption_rows": "generated/ATTEMPTS.jsonl.gz",
              "scope": "Only prescribed29 independently ordered83 alphabets x8 generated cribs x2 shared groups x L1..10 x2 numerical families. No ordinary family exclusion.",
              "limits": ["CRIB HIT is imposed-crib compatibility; identical openings repeat constraints, not independent confirmation.",
                         "All9 public messages exposed; no heldout/freshmessage9 claim.",
                         "No no-repeat guarantee, authored Noita attribution, flatness/mod101 claim or unknown coordinate fit.",
                         "Missing optional named registry note/receipt at prepare is recorded in INPUTS; exact imported ALPHABETS pin fixes inventory.",
                         "No scorer, null, p-value, solver, reviewer, freeze, historical CLI/import or additional family.",
                         "Capacity rows: no crib-derived key or decryption. Contradiction rows: complete assumed primer retained, no full-message decryption."],
              "generated_manifest": manifest,
              "source_changes_after_Eye": "none; source must match preparation snapshot at every stage",
              "regeneration": ["python scripts/tier1_crib_known_plaintext.py --root <ROOT> --out <FRESH_OUT> --stage prepare",
                               "python scripts/tier1_crib_known_plaintext.py --root <ROOT> --out <FRESH_OUT> --stage run",
                               "python scripts/tier1_crib_known_plaintext.py --root <ROOT> --out <FRESH_OUT> --stage read",
                               "python scripts/tier1_crib_known_plaintext.py --root <ROOT> --out <FRESH_OUT> --stage finalize"],
              "dependencies": "Python3 standard library only; no external source or corpus"}
    write_json(out / "RESULT.json", result)
    scope_text = "\n".join([
        "# Fixed83 analytical crib scope and regeneration", "",
        "Two separately recorded families use all29 pinned registry orders, eight unchanged GENERATED GUESS cribs, both24/20 shared groups, and L1..10. c0 is ignored metadata; c1 is phase0; header15 carries into body c16. No dropped/padded text or alternate cipher coordinates.", "",
        "Vigenere alias: minimal divisor period equals the complete infinite repeating stream. Plaintext-autokey keeps exact lag+primer. A complete key is identified from firstL crib residuals; all remaining crib slots must agree in every group message before any full decode. Same openings are tautological constraints, not validation.", "",
        "Complete per-attempt alphabets/codepoints, actual key arrays even for contradicted cribs, and framing are in the ignored gzip JSONL manifest. Capacity/alias rows receive zero additional decode credit. Historical supplied-word pair totals receive zero credit from this analytical screen.", "",
        "Preparation runs eight deterministic known numerical-key recovery controls (four/family), independent recurrence/recovery oracles, negative cribs and header/c0/boundaries before reading Eye. These are implementation checks, not blind solver recoveries.", "",
        "Run in a fresh directory; source snapshot and registry/data hashes are enforced:", "", "```text",
        *result["regeneration"], "```", "",
        "If candidate keys exist, read every displayed full/header/body string and mark actual candidateIDs using --stage mark --ids C0001,... --assessment <literal manual assessment> before finalize. Do not mark unseen candidates. Coherent uncribbed text requires immediate notification; CRIB HIT alone is not SIGNAL.", "",
        "Python3 standard library. All generated outputs are ignored, pinned in RESULT.generated_manifest. Original historical inputs remain unchanged. Source is not edited after the first actual Eye read.", ""])
    (out / "SCOPE_REGEN.md").write_text(scope_text, encoding="utf-8", newline="\n")
    print(json.dumps({"stage": "finalized", "status": status, "counts": counts}, ensure_ascii=True))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", required=True)
    parser.add_argument("--out", required=True)
    parser.add_argument("--stage", choices=("prepare", "run", "read", "mark", "finalize"), required=True)
    parser.add_argument("--ids", default="")
    parser.add_argument("--assessment", default="")
    parser.add_argument("--coherent", action="store_true")
    args = parser.parse_args()
    {"prepare": prepare, "run": run, "read": read_candidates, "mark": mark, "finalize": finalize}[args.stage](args)


if __name__ == "__main__":
    main()
