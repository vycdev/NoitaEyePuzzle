#!/usr/bin/env python3
"""Two complete-key fixed83 crib screens on unchanged sourced prefix strings.

Standard library only; no imports/execution of historical experiment modules.
Known numerical controls precede public Eye access. Crib consistency is not text.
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
PACKET = "results/sourced_opening_cribs_20261011/COMPACT_PREFIXES.json"
PACKET_SHA = "ae204ee096a17b2f1dd6d189760c31eae837aacc689a95c27aa9c2d198692298"
INSTANCES = "results/sourced_opening_cribs_20261011/SOURCE_INSTANCES.json"
EYE = "data/derived/messages.json"
EYE_SHA = "b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08"
DOCS = ("AGENTS.md", "notes/SOLVE_GOAL.md", "notes/IDEAS.md", "data/research-map.json",
        "notes/DECRYPTION_ASSUMPTIONS.md", "notes/CRIB_ATTACK_PLAN.md",
        "results/crib_preflight_20261011/RESULT.json", "notes/PLAINTEXT_ALPHABETS.md",
        "notes/SOURCED_OPENING_CRIBS.md", REGISTRY, PACKET, INSTANCES,
        "results/sourced_opening_cribs_20261011/INPUTS.json", "results/sourced_opening_cribs_20261011/RESULT.json")
FAMILIES = ("vigenere", "plaintext_autokey")
GROUPS = (("A", ("east1", "west1", "east2"), 24),
          ("B", ("east4", "west4", "east5"), 20))
MESSAGE_ORDER = ("east1", "west1", "east2", "west2", "east3", "west3", "east4", "west4", "east5")
EQUATIONS = {
    "vigenere": "y[t]=p[t]+key[t mod L] mod83; y[t]=c[t+1]",
    "plaintext_autokey": "y[t]=p[t]+(primer[t] if t<L else p[t-L]) mod83; y[t]=c[t+1]",
}
FRAME = {
    "cipher_coordinates": "identity literal0..82", "direction": "canonical forward",
    "metadata_cipher_indices": [0], "metadata_rule": "c0 ignored; no IV contribution",
    "first_text_cipher_index": 1, "first_text_phase": 0,
    "header_cipher_indices": "1..15", "header_text_slots": "0..14",
    "body_first_cipher_index": 16, "body_first_text_slot": 15,
    "reset": "same complete key/primer per original message at c1",
    "carry": "periodic clock15 or complete plaintext history; no body reset",
    "padding": "none", "dropped_text_slots": 0,
    "tail": "one exact fixed-registry character per cipher event",
    "case_space_punctuation": "exact prepared sourced string; no normalization or repairs by decoder",
}


def sha(data):
    return hashlib.sha256(data).hexdigest()


def now():
    return datetime.datetime.now(datetime.timezone.utc).isoformat()


def pin(path, label=None):
    raw = path.read_bytes()
    result = {"path": label or str(path), "bytes": len(raw), "raw_sha256": sha(raw)}
    if path.suffix != ".gz":
        lf = raw.replace(b"\r\n", b"\n")
        result.update({"BOM_preserving_LF_bytes": len(lf), "BOM_preserving_LF_sha256": sha(lf)})
    return result


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def write_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=True, indent=2) + "\n", encoding="utf-8", newline="\n")


def fundamental(key):
    for d in range(1, len(key) + 1):
        if len(key) % d == 0 and all(k == key[i % d] for i, k in enumerate(key)):
            return list(key[:d])
    raise AssertionError("nonempty complete key required")


def encode(family, plain, key):
    assert key and all(0 <= x < MOD for x in key)
    if family == "vigenere":
        return [(p + key[t % len(key)]) % MOD for t, p in enumerate(plain)]
    assert family == "plaintext_autokey"
    return [(p + (key[t] if t < len(key) else plain[t - len(key)])) % MOD for t, p in enumerate(plain)]


def decode(family, cipher, key):
    assert key
    if family == "vigenere":
        return [(y - key[t % len(key)]) % MOD for t, y in enumerate(cipher)]
    assert family == "plaintext_autokey"
    output = []
    for t, y in enumerate(cipher):
        output.append((y - (key[t] if t < len(key) else output[t - len(key)])) % MOD)
    return output


def recover(family, plain, cipher, length):
    assert len(plain) == len(cipher) and len(plain) >= length
    key = [(cipher[t] - plain[t]) % MOD for t in range(length)]
    predicted = encode(family, plain, key)
    mismatches = [i for i, (y, z) in enumerate(zip(cipher, predicted)) if y != z]
    return {"key": key, "canonical_key": fundamental(key) if family == "vigenere" else key,
            "contradiction_text_slots": mismatches, "contradiction_cipher_indices": [i + 1 for i in mismatches],
            "first_contradiction": ({"text_slot": mismatches[0], "cipher_index": mismatches[0] + 1,
                                     "observed_y": cipher[mismatches[0]], "predicted_y": predicted[mismatches[0]]} if mismatches else None),
            "whole_window_consistent": not mismatches,
            "primer_identifying_slots": length, "post_primer_validation_slots": len(plain) - length,
            "at_least_two_full_periods": len(plain) >= 2 * length,
            "period_phase_observation_counts": [len(range(j, len(plain), length)) for j in range(length)]}


def oracle_encode(family, plain, key):
    if family == "vigenere":
        return [(p + k) % MOD for p, k in zip(plain, itertools.cycle(key))]
    queue = collections.deque(key)
    result = []
    for p in plain:
        result.append((p + queue.popleft()) % MOD)
        queue.append(p)
    return result


def oracle_recover(family, plain, cipher, length):
    residuals = [(y - p) % MOD for p, y in zip(plain, cipher)]
    if family == "vigenere":
        ok = all(len(set(residuals[j::length])) == 1 for j in range(length))
    else:
        ok = residuals[length:] == list(plain[:-length])
    return residuals[:length], ok


def body_encode(family, full_plain, key, start=15):
    if family == "vigenere":
        return [(full_plain[t] + key[t % len(key)]) % MOD for t in range(start, len(full_plain))]
    queue = collections.deque(key)
    result = []
    for t, p in enumerate(full_plain):
        mask = queue.popleft()
        if t >= start:
            result.append((p + mask) % MOD)
        queue.append(p)
    return result


def controls():
    fixtures = []
    for fi, family in enumerate(FAMILIES):
        rng = random.Random(2026101131 + fi)
        for index, length in enumerate((2, 4, 7, 10)):
            key = [rng.randrange(MOD) for _ in range(length)]
            if family == "vigenere":
                assert len(fundamental(key)) == length
            plain = [rng.randrange(MOD) for _ in range(80)]
            cipher = encode(family, plain, key)
            assert cipher == oracle_encode(family, plain, key)
            assert decode(family, cipher, key) == plain
            accepted = []
            for assumed in range(1, 11):
                c = recover(family, plain[:40], cipher[:40], assumed)
                expected_key, ok = oracle_recover(family, plain[:40], cipher[:40], assumed)
                assert c["key"] == expected_key and c["whole_window_consistent"] == ok
                if ok:
                    accepted.append((assumed, c["canonical_key"]))
            if family == "vigenere":
                assert {tuple(k) for _, k in accepted} == {tuple(key)}
                assert {l for l, _ in accepted} == set(range(length, 11, length))
            else:
                assert accepted == [(length, key)]
            assert encode(family, decode(family, cipher, key), key) == cipher
            assert body_encode(family, plain, key) == cipher[15:]
            negative = plain[:40]
            negative[length] = (negative[length] + 1) % MOD
            assert not recover(family, negative, cipher[:40], length)["whole_window_consistent"]
            for metadata in (0, 50, 82):
                packet = [metadata] + cipher
                assert decode(family, packet[1:], key) == plain
                assert body_encode(family, plain, key) == packet[16:]
            for n in (0, 1, 14, 15, 16):
                text = plain[:n]
                wire = encode(family, text, key)
                assert decode(family, wire, key) == text
                assert body_encode(family, text, key) == wire[15:]
            short = recover(family, plain[:13], cipher[:13], 10)
            assert short["post_primer_validation_slots"] == 3
            assert not short["at_least_two_full_periods"]
            fixtures.append({"id": index + 1, "family": family, "seed": 2026101131 + fi,
                             "actual_key": key, "recovered_key": accepted[0][1],
                             "accepted_assumed_lengths": [l for l, _ in accepted],
                             "crib_slots": 40, "full_plaintext_slots": 80,
                             "exact_key": True, "exact_plaintext": True,
                             "ordinary_full_reencryption": True, "ordinary_carried_body_reencryption": True,
                             "negative_crib_rejection": True})
    assert fundamental([1, 2, 3, 1, 2]) == [1, 2, 3, 1, 2]
    assert fundamental([1, 2, 1, 2]) == [1, 2]
    return {"status": "PASS", "fresh_exact_key_plaintext_recoveries_per_family": 4, "fixtures": fixtures,
            "oracles": "independent cycle/grouped residuals and deque recurrence",
            "boundaries": "empty,singleton,14/15/16 end boundaries,c0 ignored,header15 carry,reset,negative crib,short13 window constraints",
            "limitations": "Fresh known numerical fixtures, not blind/fitted solver recovery or a planted-key gate."}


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


def source_cribs(packet, alphabets):
    cribs = packet["cribs"]
    assert len(cribs) == len({c["text"] for c in cribs}) == 38
    assert [c["id"] for c in cribs] == [f"SOC{i:03d}" for i in range(1, 39)]
    for c in cribs:
        text = c["text"]
        assert text == unicodedata.normalize("NFC", text)
        assert c["length_codepoints"] == len(text) and 13 <= len(text) <= 19
        assert c["UTF8_sha256"] == sha(text.encode("utf-8"))
        assert c["eligible_alphabet_ids"] == [a["id"] for a in alphabets if set(text) <= set(a["characters"])]
    return cribs


def capacity(alphabet, crib, shared):
    unsupported = sorted(set(crib["text"]) - set(alphabet["characters"]), key=ord)
    reasons = ["unsupported_characters"] if unsupported else []
    if len(crib["text"]) > shared:
        reasons.append("whole_window_exceeds_shared_run")
    return {"eligible": not reasons, "reasons": reasons, "unsupported_characters": unsupported,
            "crib_length": len(crib["text"]), "shared_run_length": shared}


def prepare(args):
    root, out = pathlib.Path(args.root), pathlib.Path(args.out)
    assert not out.exists(), "Use a fresh output directory"
    check = controls()  # no Eye inputs in controls
    pins = [pin(root / name, name) for name in DOCS]
    registry_raw = (root / REGISTRY).read_bytes()
    packet_raw = (root / PACKET).read_bytes()
    assert len(registry_raw) == 78202 and sha(registry_raw) == REGISTRY_SHA
    assert len(packet_raw) == 266225 and sha(packet_raw) == PACKET_SHA
    alphabets = registry(json.loads(registry_raw))
    packet = json.loads(packet_raw)
    cribs = source_cribs(packet, alphabets)
    source = pathlib.Path(__file__).resolve()
    raw = source.read_bytes()
    assert b"\r" not in raw and raw.endswith(b"\n") and not raw.endswith(b"\n\n")
    generated = out / "generated"
    generated.mkdir(parents=True)
    (generated / "EXECUTED_SOURCE.py").write_bytes(raw)
    preflight = [{"alphabet_id": a["id"], "crib_id": c["id"], "group_id": gid,
                  **capacity(a, c, shared)} for a in alphabets for c in cribs for gid, _, shared in GROUPS]
    # Full shared assumptions stored once, referenced from every attempt rather than bulk mirrored.
    compact_cribs = [{k: c[k] for k in ("id", "text", "length_codepoints", "UTF8_sha256", "source_instance_ids")}
                    for c in cribs]
    assumptions = {"schema": 1, "alphabets": alphabets, "cribs": compact_cribs,
                   "source_packet_assumptions": packet["assumptions"],
                   "source_instance_provenance": read_json(root / INSTANCES),
                   "equations": EQUATIONS, "frame": FRAME,
                   "groups": [{"id": gid, "messages": list(mids), "shared_c1_labels": shared} for gid, mids, shared in GROUPS],
                   "source_revision": sha(raw), "registry_sha256": REGISTRY_SHA, "source_packet_sha256": PACKET_SHA,
                   "key_derivation": "FirstL residuals(y-p)mod83 identify all primer entries; whole remaining source window required.",
                   "aliases": "Vigenere minimal divisor period gives same infinite keystream; plaintext-autokey exact lag+primer. Complete tuple includes exact full ordered alphabet and frame.",
                   "provenance_limit": "Current cached English tablet fields with OctoberXML provenance; October2020 wording not authenticated; no Finnish source column.",
                   "forbidden_repairs": packet["assumptions"]["forbidden_repairs"]}
    write_json(generated / "ASSUMPTIONS.json", assumptions)
    write_json(generated / "CONTROLS.json", check)
    write_json(generated / "CAPACITY_PREFLIGHT.json", preflight)
    eligible = sum(p["eligible"] for p in preflight)
    inputs = {"schema": 1, "date": "2026-10-11", "prepared_utc": now(), "input_pins": pins,
              "owned_paths": ["scripts/tier1_sourced_crib_periodic.py", "results/tier1_sourced_crib_periodic_20261011/"],
              "source": pin(source), "source_snapshot": "generated/EXECUTED_SOURCE.py",
              "registry_sha256": REGISTRY_SHA, "source_packet_sha256": PACKET_SHA,
              "controls_before_Eye": "PASS", "fresh_identifiable_controls_per_family": 4,
              "pre_Eye_capacity": {"alphabet_crib_group_tuples": len(preflight), "eligible_tuples": eligible,
                                    "nominal_family_length_attempts": len(preflight) * 20,
                                    "eligible_family_length_attempts": eligible * 20,
                                    "capacity_family_length_attempts": (len(preflight) - eligible) * 20},
              "source_pool": {"distinct_prefixes": 38, "source_origins": 56, "duplicate_origins_not_executed": 18,
                              "case": "Exact prepared NFC original-case or NFC-uppercase prefix; decoder performs no case/whitespace/escape repair"},
              "frame": FRAME, "equations": EQUATIONS,
              "future_Eye_pin": {"path": EYE, "bytes": 834847, "raw_sha256": EYE_SHA},
              "complete_assumption_table": "generated/ASSUMPTIONS.json; exact alphabet/crib/group IDs resolve every attempt",
              "prepared_assumptions_pin": pin(generated / "ASSUMPTIONS.json", "generated/ASSUMPTIONS.json"),
              "duplicate_preflight": "Current ledger/map inspected. Earlier eight-generated-guess mathematical rules are unchanged, but this exact38 sourced original/uppercase-case prefix packet was not run in these two families. No new family novelty claim or historical experiment execution.",
              "privacy": "All9 exposed; exact allowlist only; no private/answer/truth,oldoutputs/moduleimport/CLI,sourcefetch,scorer,null,optimizer,reviewer,freeze,map node or supplied-word credit."}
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
    assert sha((out / "generated/ASSUMPTIONS.json").read_bytes()) == inputs["prepared_assumptions_pin"]["raw_sha256"]
    return root, out, inputs


def run(args):
    root, out, inputs = guard(args)
    assert not (out / "generated/ATTEMPTS.jsonl.gz").exists(), "One actual run only"
    raw = (root / EYE).read_bytes()
    assert len(raw) == 834847 and sha(raw) == EYE_SHA
    messages = json.loads(raw)["messages"]
    assert list(messages) == list(MESSAGE_ORDER)
    values = {mid: messages[mid]["values"] for mid in MESSAGE_ORDER}
    assert all(all(type(y) is int and 0 <= y < MOD for y in v) for v in values.values())
    for _, mids, shared in GROUPS:
        assert all(values[mid][1:1 + shared] == values[mids[0]][1:1 + shared] for mid in mids)
        assert len({values[mid][1 + shared] for mid in mids}) > 1
    assumptions = read_json(out / "generated/ASSUMPTIONS.json")
    alphabets, cribs = assumptions["alphabets"], assumptions["cribs"]
    fields = ("nominal_attempts", "capacity_skips", "eligible_attempts", "message_key_derivations",
              "contradictory_attempts", "group_crib_hits", "hit_aliases", "unique_complete_keys",
              "short_window_checks_without_two_full_periods", "all9_decryption_sets", "message_decryptions",
              "decoded_text_slots", "ordinary_full_reencryptions", "ordinary_context_body_reencryptions")
    counts = {name: 0 for name in fields}
    family_counts = {f: {name: 0 for name in fields} for f in FAMILIES}
    def add(family, field, n=1):
        counts[field] += n
        family_counts[family][field] += n
    records = []
    candidates = {}
    rows = ["# Sourced periodic crib checks", "",
            "Presentation groups L1..10 on one row; generated/ATTEMPTS.jsonl.gz contains every individual tuple, complete actual primer and exact contradiction. Full alphabet/crib/source/frame assumptions are resolved once from generated/ASSUMPTIONS.json.", "",
            "Codes: N@c = contradiction at canonical cipher index c; C = capacity skip; H = unique CRIB HIT; A = successful complete-key alias. A consistent source window is compatibility only.", "",
            "| Family | Alphabet | Crib | Group | Source length | L1..10 result sequence |",
            "|---|---|---|---|---:|---|"]
    for family in FAMILIES:
        for a in alphabets:
            for crib in cribs:
                for gid, mids, shared in GROUPS:
                    cap = capacity(a, crib, shared)
                    summary = []
                    for length in range(1, 11):
                        aid = f"{family[0].upper()}-{a['id']}-{crib['id']}-{gid}-L{length:02d}"
                        add(family, "nominal_attempts")
                        record = {"attempt_id": aid, "assumptions_file": "ASSUMPTIONS.json",
                                  "family": family, "alphabet_id": a["id"], "crib_id": crib["id"], "group_id": gid,
                                  "period_or_lag": length, "capacity": cap, "actual_key": None,
                                  "canonical_key": None, "group_messages": list(mids),
                                  "key_shared_across_group_messages": None, "whole_window_checks_by_message": None,
                                  "undetermined_key_entries": None, "candidate_id": None,
                                  "new_decryption_credit": 0, "read_credit": 0}
                        if not cap["eligible"]:
                            status, token = "UNCLEAR:capacity", "C"
                            add(family, "capacity_skips")
                        else:
                            add(family, "eligible_attempts")
                            p = [a["characters"].index(ch) for ch in crib["text"]]
                            checks = {mid: recover(family, p, values[mid][1:1 + len(p)], length) for mid in mids}
                            add(family, "message_key_derivations", 3)
                            first = checks[mids[0]]
                            assert all(c == first for c in checks.values()), "Shared openings repeat the same imposed constraints"
                            record.update({"actual_key": first["key"], "canonical_key": first["canonical_key"],
                                           "key_shared_across_group_messages": True, "undetermined_key_entries": 0,
                                           "primer_identifying_slots": first["primer_identifying_slots"],
                                           "post_primer_validation_slots": first["post_primer_validation_slots"],
                                           "at_least_two_full_periods": first["at_least_two_full_periods"],
                                           "period_phase_observation_counts": first["period_phase_observation_counts"],
                                           "whole_window_checks_by_message": {mid: {"consistent": checks[mid]["whole_window_consistent"],
                                                "first_contradiction": checks[mid]["first_contradiction"],
                                                "contradiction_text_slots": checks[mid]["contradiction_text_slots"],
                                                "contradiction_cipher_indices": checks[mid]["contradiction_cipher_indices"]} for mid in mids}})
                            if not first["at_least_two_full_periods"]:
                                add(family, "short_window_checks_without_two_full_periods")
                            if not first["whole_window_consistent"]:
                                add(family, "contradictory_attempts")
                                status = "NOTHING:contradiction"
                                token = f"N@{first['first_contradiction']['cipher_index']}"
                            else:
                                add(family, "group_crib_hits")
                                key = first["canonical_key"]
                                fingerprint = (family, a["characters"], tuple(key))
                                if fingerprint in candidates:
                                    candidate = candidates[fingerprint]
                                    status, token = "CRIB HIT:alias", "A"
                                    add(family, "hit_aliases")
                                else:
                                    candidate = {"id": f"C{len(candidates) + 1:04d}", "family": family,
                                                 "alphabet": a, "key": key, "origins": []}
                                    candidates[fingerprint] = candidate
                                    status, token = "CRIB HIT:unique", "H"
                                    add(family, "unique_complete_keys")
                                    record["new_decryption_credit"] = 1
                                candidate["origins"].append(aid)
                                record["candidate_id"] = candidate["id"]
                        record["status"] = status
                        records.append(record)
                        summary.append(f"{length}:{token}")
                    rows.append(f"| {family[0].upper()} | {a['id']} | {crib['id']} | {gid} | {len(crib['text'])} | {';'.join(summary)} |")
    payload = "".join(json.dumps(r, ensure_ascii=True, separators=(",", ":")) + "\n" for r in records).encode()
    (out / "generated/ATTEMPTS.jsonl.gz").write_bytes(gzip.compress(payload, mtime=0))
    row_text = "\n".join(rows) + "\n"
    assert len(row_text.encode()) < 1048576, "Compact grouped table must stay below1MiB"
    (out / "KEY_TRIAL_ROWS.md").write_text(row_text, encoding="utf-8", newline="\n")
    transcripts = []
    for candidate in candidates.values():
        family, chars, key = candidate["family"], candidate["alphabet"]["characters"], candidate["key"]
        output = []
        for mid in MESSAGE_ORDER:
            cipher = values[mid][1:]
            p = decode(family, cipher, key)
            text = "".join(chars[n] for n in p)
            parsed = [chars.index(ch) for ch in text]
            assert encode(family, parsed, key) == cipher
            assert body_encode(family, parsed, key) == values[mid][16:]
            output.append({"message_id": mid, "metadata_c0": values[mid][0], "FULL": text,
                           "header15": text[:15], "BODY": text[15:], "text_slots": len(text),
                           "ordinary_full_reencryption": True, "ordinary_context_body_reencryption": True,
                           "numeric_wire_replay": True})
        transcripts.append({**candidate, "messages": output})
        add(family, "all9_decryption_sets")
        add(family, "message_decryptions", 9)
        add(family, "decoded_text_slots", sum(m["text_slots"] for m in output))
        add(family, "ordinary_full_reencryptions", 9)
        add(family, "ordinary_context_body_reencryptions", 9)
    write_json(out / "generated/TRANSCRIPTS.json", transcripts)
    write_json(out / "generated/INSPECTION.json", {"read_candidate_ids": [], "coherent_candidate_ids": [],
               "assessment": "No consistent complete source-window key; zero outputs to inspect." if not transcripts else "Awaiting manual uncribbed-text inspection; compatibility is not SIGNAL."})
    write_json(out / "generated/RUN_SUMMARY.json", {"ran_utc": now(), "counts": counts, "family_counts": family_counts,
               "Eye_pin": pin(root / EYE, EYE), "shared_opening_geometry_rechecked": True,
               "uncompressed_attempt_bytes": len(payload), "presentation_rows": len(alphabets) * len(cribs) * 4})
    print(json.dumps({"stage": "run", "counts": counts, "family_counts": family_counts}, ensure_ascii=True))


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
    status = "SIGNAL" if counts["coherent_passages"] else ("UNCLEAR" if counts["unread_complete_keys"] else "NOTHING")
    paths = ("generated/EXECUTED_SOURCE.py", "generated/ASSUMPTIONS.json", "generated/CONTROLS.json",
             "generated/CAPACITY_PREFLIGHT.json", "generated/ATTEMPTS.jsonl.gz", "generated/TRANSCRIPTS.json",
             "generated/INSPECTION.json", "generated/RUN_SUMMARY.json")
    commands = [f"python scripts/tier1_sourced_crib_periodic.py --root <ROOT> --out <FRESH_OUT> --stage {s}"
                for s in ("prepare", "run", "read", "finalize")]
    result = {"schema": 1, "date": "2026-10-11", "status": status, "counts": counts,
              "family_counts": summary["family_counts"], "inspection": inspection, "frame": FRAME,
              "equations": EQUATIONS, "registry_sha256": REGISTRY_SHA, "source_packet_sha256": PACKET_SHA,
              "source": inputs["source"], "source_changes_after_Eye": "none; source matches pre-Eye executed snapshot",
              "Eye_pin": summary["Eye_pin"], "controls": {"status": "PASS", "fresh_exact_key_plaintext_recoveries_per_family": 4,
                             "limits": "Known numerical implementation controls, no blind/fitted solver gate."},
              "source_pool": inputs["source_pool"],
              "complete_assumptions": "generated/ASSUMPTIONS.json; each individual attempt resolves family/alphabet/crib/group/frame by exact IDs",
              "actual_key_rows": "generated/ATTEMPTS.jsonl.gz", "compact_grouped_table": "KEY_TRIAL_ROWS.md",
              "presentation_rows": summary["presentation_rows"],
              "scope": "Only two fixed identity-coordinate83 families, periods/lags1..10, all29 registry orders and unchanged38 sourced whole prefixes in A24/B20. No broader family exclusion.",
              "limits": ["No prepared-string repair: original/uppercase case, spaces,punctuation,backslash and exact19-bound source slice retained.",
                         "Current English wording with OctoberXML provenance is not authenticated October2020 wording; no Finnish source column.",
                         "Short13 windows identifyL10 primer but add only3 validation slots; no two-cycle evidence claim.",
                         "Identical openings repeat imposed constraints tautologically. CRIB HIT is compatibility, not readable uncribbed plaintext.",
                         "Neither ordinary83 model guarantees no repeats, flatness/mod101 or actual isomorphs; no Noita-authorship claim.",
                         "All9 exposed; no blind/freshmessage9 claim, optimizer, free coordinates, scorer/null/p-value, historical module execution, reviewer/freeze/map node.",
                         "Source aliases were deduplicated before decoding;18 duplicate origins receive0 additional trial credit. Original eight-guess receipts unchanged."],
              "generated_manifest": [pin(out / p, p) for p in paths], "regeneration": commands,
              "dependencies": "Python3 standard library only"}
    write_json(out / "RESULT.json", result)
    text = "\n".join(["# Sourced periodic crib scope and regeneration", "",
        "Vigenere83: "+EQUATIONS["vigenere"], "", "Plaintext-autokey83: "+EQUATIONS["plaintext_autokey"], "",
        "Exactly29 fixed83 registry orders x38 unchanged SOC prefixes x2 shared opening groups xL1..10 x2 families. Identity cipher coordinates; c0 ignored,c1 phase0,header15/body c16 carries clock/history. No sign/offset/primer menu or text repair.", "",
        "Source prefixes are the prepared original-case/NFC-uppercase first<=19 codepoints.56 source origins deduplicate to38 strings;18 duplicate origins add0 trials. Membership is exact; unsupported combinations keep capacity rows. Current English/sourceXML provenance does not authenticate October2020 wording.", "",
        "Complete firstL residuals are the actual key even in contradictions. Every remaining window slot is checked in all3 group messages. Short13/L10 has3 constraints after its10 primer slots, not two full cycles. Successful Vigenere keys normalize only minimal divisor periods; autokey retains exact lag/primer. Same full ordered alphabet/family/key/frame aliases add0 decode credit.", "",
        "Generated ASSUMPTIONS stores full alphabet/codepoints/source origins/equations/frame once. Every row in ATTEMPTS resolves those immutable IDs and retains actual key/canonical key, exact first/all contradictions, constrained slot counts and capacity. Compact table groups only presentation of L1..10; no attempted tuple is omitted.", "",
        "Eight fresh numerical exact-key/full-plaintext recovery fixtures (four/family), independent cycle/deque arithmetic and negative/boundary controls precede Eye. Known controls are not blind/fitted-solver validation. Ordinary from-character full/carried-body reencryption is separate from numeric replay.", "",
        "Fresh portable commands:", "", "```text", *commands, "```", "",
        "If any candidate exists, actually read every all9 FULL/header15/BODY output, then mark seen candidateIDs with --stage mark --ids C0001,... --assessment <literal assessment>. Notify any sustained coherent uncribbed passage immediately. A compatible imposed source prefix is never SIGNAL alone.", "",
        "SOURCE/INPUTS and RESULT.generated_manifest pin exact execution and ignored outputs. No source changes after Eye, statistical score/null, source fetch, old CLI/import, unknown-coordinate solver, historical-word count credit, reviewer/freeze/map node or root/Git writes.", ""])
    (out / "SCOPE_REGEN.md").write_text(text, encoding="utf-8", newline="\n")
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
