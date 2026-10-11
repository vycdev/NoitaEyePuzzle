#!/usr/bin/env python3
"""Analytical crib feasibility for arbitrary bijective F83 label coordinates.

No optimizer or arbitrary completion. Partial compatibility is not decryption.
Controls and fixed input pins precede public Eye access in the run stage.
"""
import argparse
import collections
import datetime
import gzip
import hashlib
import itertools
import json
import math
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
DOCS = ("AGENTS.md", "notes/SOLVE_GOAL.md", "notes/IDEAS.md", "data/research-map.json",
        "notes/DECRYPTION_ASSUMPTIONS.md", PLAN, PREFLIGHT, REGISTRY, "notes/PLAINTEXT_ALPHABETS.md")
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
GROUPS = (("A", ("east1", "west1", "east2"), 23),
          ("B", ("east4", "west4", "east5"), 19))
MESSAGE_ORDER = ("east1", "west1", "east2", "west2", "east3", "west3", "east4", "west4", "east5")
EQUATION = "p[t]=R(c[t+2])-R(c[t+1])+B mod83; arbitrary bijection R:labels0..82->F83; common B0..82"
RECOVERY = "Earliest closing trace index then earliest start with same label and nonzero loop length mod83 gives B=sum(loop p)*inverse(length) mod83; R(v_i)=prefixsum(p)[i]-i*B with R(v_0)=0"
FRAME = {
    "direction": "canonical forward", "metadata_cipher_indices": [0],
    "metadata_rule": "ignore c0; it does not set a coordinate or clock",
    "initial_observed_cipher_index": 1, "initial_label": 66, "gauge": "R(66)=0",
    "first_plaintext_cipher_index": 2, "first_plaintext_phase": 0,
    "header_cipher_indices": "2..15", "header_plaintext_slots": "0..13",
    "body_first_cipher_index": 16, "body_first_plaintext_slot": 14,
    "body_entry_state": "actual previous c15; same R,B, no reset",
    "message_reset": "observed c1, all9 c1=66; same R,B per original message",
    "padding": "none", "dropped_text_slots": 0, "trailing_rule": "one text character per edge",
    "spaces_case_punctuation": "unchanged fixed registry; unsupported crib characters never removed",
}
ACCESS_DEVIATION = {
    "path": "results/plaintext_alphabets_20261011/RESULT.json", "bytes": 119056,
    "raw_sha256": "cf6f00c356c98c56da3b341b133c5f17fefacd3cb419a144a95c1eba11270813",
    "timing": "metadata-only hash during source preflight before2026-10-11 15:43:19 UTC; before source finalization, controls or actual Eye work",
    "context": "Exact inventory receipt was authorized in preceding crib tasks, but omitted from this task's narrowed allowlist.",
    "disclosure": "Reported to root before source preparation; root acknowledged disclosure and instructed recording without reread.",
    "limits": "No candidate,private,answer or truth input accessed; no blinding claim. Receipt is not reread by this implementation.",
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


def write_json(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, ensure_ascii=True, indent=2) + "\n", encoding="utf-8", newline="\n")


def normalize(text):
    return " ".join(unicodedata.normalize("NFC", unicodedata.normalize("NFC", text).upper()).split())


def recover(plaintext, trace):
    assert len(trace) == len(plaintext) + 1 and trace
    assert all(0 <= x < MOD for x in plaintext + trace)
    prefix = [0]
    for p in plaintext:
        prefix.append((prefix[-1] + p) % MOD)
    loop = next(((start, end) for end in range(1, len(trace)) for start in range(end)
                 if trace[start] == trace[end] and (end - start) % MOD != 0), None)
    result = {"status": "UNIDENTIFIED_B", "actual_B": None, "identifying_loop": None,
              "partial_R": {str(trace[0]): 0}, "visited_label_count": len(set(trace)),
              "known_coordinate_count": 1,
              "missing_coordinate_labels": sorted(set(range(MOD)) - {trace[0]}),
              "remaining_R_entries": MOD - 1, "full_coordinate_key_identified": False,
              "prefix_plaintext_sums": prefix, "trace": trace, "coordinate_trace": None,
              "mismatch_witnesses": [], "first_mismatch": None,
              "injective_partial_map": None, "completion_count": None,
              "completion_formula": "(83-k)! for a consistent injective partial map only",
              "conditional_remaining_permutation_count": None}
    if loop is None:
        result["reason"] = "No repeated-label loop with invertible length; B and coordinates not guessed."
        return result
    start, end = loop
    length = end - start
    loop_sum = (prefix[end] - prefix[start]) % MOD
    b = loop_sum * pow(length % MOD, -1, MOD) % MOD
    coords = [(prefix[i] - i * b) % MOD for i in range(len(trace))]
    assigned = {}
    first_position = {}
    owners = {}
    witnesses = []
    for i, (label, coordinate) in enumerate(zip(trace, coords)):
        if label in assigned and assigned[label] != coordinate:
            j = first_position[label]
            witnesses.append({"kind": "same_label_coordinate_mismatch", "label": label,
                              "trace_indices": [j, i], "cipher_indices": [j + 1, i + 1],
                              "coordinates": [assigned[label], coordinate],
                              "loop_length": i - j, "loop_plaintext_sum": (prefix[i] - prefix[j]) % MOD,
                              "required_length_times_B": ((i - j) * b) % MOD})
        if coordinate in owners and owners[coordinate][0] != label:
            other, j = owners[coordinate]
            witnesses.append({"kind": "distinct_label_coordinate_collision", "labels": [other, label],
                              "trace_indices": [j, i], "cipher_indices": [j + 1, i + 1],
                              "coordinate": coordinate})
        if label not in assigned:
            assigned[label] = coordinate
            first_position[label] = i
        if coordinate not in owners:
            owners[coordinate] = (label, i)
    consistent = not witnesses
    result.update({"actual_B": b,
                   "identifying_loop": {"start_trace_index": start, "end_trace_index": end,
                                         "cipher_indices": [start + 1, end + 1], "label": trace[start],
                                         "length": length, "sum_plaintext_mod83": loop_sum,
                                         "length_inverse_mod83": pow(length % MOD, -1, MOD)},
                   "partial_R": {str(label): assigned[label] for label in sorted(assigned)},
                   "known_coordinate_count": len(assigned),
                   "missing_coordinate_labels": sorted(set(range(MOD)) - set(assigned)),
                   "remaining_R_entries": MOD - len(assigned),
                   "conditional_remaining_permutation_count": str(math.factorial(MOD - len(assigned))),
                   "coordinate_trace": coords, "mismatch_witnesses": witnesses,
                   "first_mismatch": witnesses[0] if witnesses else None,
                   "injective_partial_map": consistent,
                   "completion_count": str(math.factorial(MOD - len(assigned))) if consistent else "0",
                   "full_coordinate_key_identified": consistent and len(assigned) == MOD,
                   "status": ("COMPLETE COORDINATE KEY" if len(assigned) == MOD else "PARTIAL COORDINATE COMPATIBILITY") if consistent else "NOTHING:coordinate_contradiction",
                   "reason": "Same-label equalities and distinct-label inequalities satisfied" if consistent else "Exact coordinate constraints fail"})
    return result


def encode(plaintext, r, b, initial=66):
    assert len(r) == MOD and set(r.values()) == set(range(MOD)) and set(r) == set(range(MOD))
    inverse = {coordinate: label for label, coordinate in r.items()}
    state = r[initial]
    trace = [initial]
    for p in plaintext:
        state = (state + p - b) % MOD
        trace.append(inverse[state])
    return trace


def decode(trace, r, b):
    return [(r[v] - r[u] + b) % MOD for u, v in zip(trace, trace[1:])]


def oracle(plaintext, trace):
    # Independent direct segment sums across every equality constraint; no propagation loop.
    candidates = []
    for end in range(1, len(trace)):
        for start in range(end):
            if trace[start] == trace[end] and (end - start) % MOD:
                total = sum(plaintext[start:end]) % MOD
                candidates.append(total * pow((end - start) % MOD, MOD - 2, MOD) % MOD)
    if not candidates:
        return None, None
    b = candidates[0]
    coordinates = [(sum(plaintext[:i]) - i * b) % MOD for i in range(len(trace))]
    equality_iff = all((trace[i] == trace[j]) == (coordinates[i] == coordinates[j])
                      for i, j in itertools.combinations(range(len(trace)), 2))
    return b, equality_iff


def capacity(characters, text, run_length):
    unsupported = sorted(set(text) - set(characters), key=ord)
    reasons = ["unsupported_characters"] if unsupported else []
    if len(text) > run_length:
        reasons.append("whole_crib_exceeds_shared_transition_run")
    return {"eligible": not reasons, "reasons": reasons, "unsupported_characters": unsupported,
            "crib_length": len(text), "shared_transition_run": run_length}


def controls():
    rng = random.Random(2026101121)
    fixtures = []
    for index in range(4):
        coordinates = list(range(MOD))
        rng.shuffle(coordinates)
        offset = coordinates[66]
        r = {label: (value - offset) % MOD for label, value in enumerate(coordinates)}
        b = rng.randrange(MOD)
        trace = [66, 7, 66] + [label for label in range(MOD) if label != 66]
        plaintext = decode(trace, r, b)
        check = recover(plaintext, trace)
        assert check["identifying_loop"]["length"] == 2
        assert check["status"] == "COMPLETE COORDINATE KEY"
        assert check["actual_B"] == b and check["partial_R"] == {str(k): v for k, v in r.items()}
        assert oracle(plaintext, trace) == (b, True)
        assert encode(plaintext, r, b) == trace
        assert decode(encode(plaintext, r, b), r, b) == plaintext
        assert encode(plaintext[14:], r, b, initial=trace[14])[1:] == trace[15:]
        for metadata in (0, 27, 82):
            packet = [metadata] + trace
            assert decode(packet[1:], r, b) == plaintext
            assert encode(plaintext[14:], r, b, initial=packet[15])[1:] == packet[16:]
        assert encode([], r, b) == [66] and decode([66], r, b) == []
        assert encode([b, b], r, b) == [66, 66, 66]
        lap = [66] + [label for label in range(MOD) if label != 66] + [66]
        lap_text = decode(lap, r, b)
        assert len(lap_text) == MOD and sum(lap_text) % MOD == 0
        assert recover(lap_text, lap)["status"] == "UNIDENTIFIED_B"
        assert oracle(lap_text, lap) == (None, None)
        fixtures.append({"id": index + 1, "seed": 2026101121, "actual_B": b,
                         "actual_normalized_R": {str(k): v for k, v in r.items()},
                         "short_identifying_loop": [0, 2], "trace_positions": len(trace),
                         "exact_B_R_recovery": True, "exact_full_plaintext_recovery": True,
                         "ordinary_full_reencryption": True, "ordinary_carried_body_reencryption": True,
                         "83_edge_lap_B_unidentified": True})
    conflicting = recover([1, 3, 3, 2], [66, 1, 66, 2, 66])
    assert conflicting["status"] == "NOTHING:coordinate_contradiction"
    assert any(w["kind"] == "same_label_coordinate_mismatch" for w in conflicting["mismatch_witnesses"])
    assert oracle([1, 3, 3, 2], [66, 1, 66, 2, 66]) == (2, False)
    collision = recover([1, 3, 1], [66, 1, 66, 2])
    assert collision["first_mismatch"]["kind"] == "distinct_label_coordinate_collision"
    assert oracle([1, 3, 1], [66, 1, 66, 2]) == (2, False)
    assert recover([], [66])["status"] == "UNIDENTIFIED_B"
    assert recover([1], [66, 1])["status"] == "UNIDENTIFIED_B"
    assert not capacity("AB ", "AC", 2)["eligible"]
    assert not capacity("AB ", "AB A", 3)["eligible"]
    return {"status": "PASS", "fresh_exact_full_coordinate_recoveries": 4, "fixtures": fixtures,
            "negative_controls": {"conflicting_cycles": conflicting, "injectivity_collision": collision},
            "boundaries": "83-edge lap does not identify B; empty,no-return,c0 ignored,header14/body c16 carry,reset,p=B repeats,unsupported/too-long",
            "oracle": "direct loop segment sums and all-pair equality iff coordinate equality",
            "limits": "Known numeric synthetic keys, not blind solver recovery, planted validation or an actual-input fitted solver."}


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


def prepare(args):
    root, out = pathlib.Path(args.root), pathlib.Path(args.out)
    assert not out.exists(), "Use fresh result directory"
    checks = controls()
    pins = [pin(root / name, name) for name in DOCS]
    assert sha((root / REGISTRY).read_bytes()) == REGISTRY_SHA
    assert sha((root / PLAN).read_bytes()) == PLAN_SHA
    assert sha((root / PREFLIGHT).read_bytes()) == PREFLIGHT_SHA
    prior = read_json(root / PREFLIGHT)
    assert [(c["id"], c["normalized"], c["length"]) for c in prior["cribs"]] == list(CRIBS)
    assert all(normalize(text) == text and len(text) == length for _, text, length in CRIBS)
    assert [tuple(g["messages"]) for g in prior["groups"]] == [g[1] for g in GROUPS]
    assert [g["LCP_by_offset"]["1"] - 1 for g in prior["groups"]] == [23, 19]
    alphabets = registry(read_json(root / REGISTRY))
    preflight = [{"alphabet_id": a["id"], "crib_id": cid, "group_id": gid,
                  **capacity(a["characters"], text, length)}
                 for a in alphabets for cid, text, _ in CRIBS for gid, _, length in GROUPS]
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
              "owned_paths": ["scripts/tier1_crib_coordinate_cycles.py", "results/tier1_crib_coordinate_cycles_20261011/"],
              "source": pin(source), "source_snapshot": "generated/EXECUTED_SOURCE.py",
              "equation": EQUATION, "recovery": RECOVERY, "frame": FRAME,
              "normalization": "NFC,Unicode uppercase,NFC,collapse Unicode whitespace to U+0020,strip; preserve accents/punctuation",
              "registry_ids": [a["id"] for a in alphabets], "registry_sha256": REGISTRY_SHA,
              "controls_before_Eye": "PASS", "fresh_identifiable_controls": 4,
              "pre_Eye_capacity": {"nominal_attempts": len(preflight),
                                    "eligible_attempts": sum(c["eligible"] for c in preflight),
                                    "capacity_skips": sum(not c["eligible"] for c in preflight)},
              "future_Eye_pin": {"path": EYE, "bytes": 834847, "raw_sha256": EYE_SHA},
              "algebra_greenlight": "Root accepted final abstract preflight before source: same-label equality and distinct-label inequality are necessary+sufficient; partial injective maps extend without constructing missing entries. Earliest closing/earliest start tie-break accepted.",
              "duplicate_preflight": "Existing hidden-additive-wheel is the same cipher family. This exact fixed29-alphabet/eight generated-crib constraint screen and c2 framing is new, not family novelty. wheel-piecewise assumes different equal-action alignments; difference-wholeword has a different formula. Failed hidden-wheel-unknown-q-recovery fitted campaigns stay closed; no historical evidence/module execution.",
              "optional_diagnostics": "Not run: only crib feasibility/partial coordinates. No all9 known-coordinate suffix diagnostic or arbitrary completion added.",
              "access_deviation_disclosure": ACCESS_DEVIATION,
              "privacy": "All9 exposed; no private fixture,broad source scan,historical imports/CLI,optimizer,scorer,null,reviewer,freeze or source fetch."}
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
    raw = (root / EYE).read_bytes()  # first actual Eye read for this task
    assert len(raw) == 834847 and sha(raw) == EYE_SHA
    messages = json.loads(raw)["messages"]
    assert list(messages) == list(MESSAGE_ORDER)
    values = {mid: messages[mid]["values"] for mid in MESSAGE_ORDER}
    assert all(all(type(x) is int and 0 <= x < MOD for x in seq) for seq in values.values())
    assert all(v[1] == 66 for v in values.values())
    for _, mids, length in GROUPS:
        assert all(values[m][1:2 + length] == values[mids[0]][1:2 + length] for m in mids)
        assert len({values[m][2 + length] for m in mids}) > 1
    alphabets = registry(read_json(out / "generated/ALPHABETS.json"))
    names = ("nominal_attempts", "capacity_skips", "eligible_attempts", "message_constraint_checks",
             "unidentified_B_attempts", "contradictory_attempts", "partial_compatible_attempts",
             "unique_partial_compatible_maps", "partial_aliases", "complete_coordinate_keys",
             "all9_full_decryption_sets", "full_message_decryptions", "full_text_reads",
             "known_coordinate_diagnostic_sets", "known_coordinate_diagnostic_reads")
    counts = {name: 0 for name in names}
    records = []
    partials = {}
    rows = ["# Arbitrary-coordinate crib constraints", "",
            "One row per alphabet/group/whole generated crib. Partial compatibility is not a full key or plaintext decode. Complete partialR and exact mismatch witnesses are pinned in generated/ATTEMPTS.jsonl.gz.", "",
            "| Attempt | Alphabet | Group | Crib | Status | B | Visited k | Missing R | First mismatch c-index |",
            "|---|---|---|---|---|---:|---:|---:|---:|"]
    for a in alphabets:
        for cid, text, _ in CRIBS:
            for gid, mids, length in GROUPS:
                aid = f"{a['id']}-{gid}-{cid}"
                cap = capacity(a["characters"], text, length)
                counts["nominal_attempts"] += 1
                record = {"attempt_id": aid, "family": "conjugated_additive_ciphertext_autokey_F83",
                          "equation": EQUATION, "source_revision": inputs["source"]["raw_sha256"],
                          "83_adaptation": {"modulus": MOD, "cipher_coordinates": "arbitrary bijection R, gaugeR66=0",
                                             "reserved_plaintext_symbols": [], "forbidden_symbols": [],
                                             "no_repeat_guarantee": False, "p_equals_B": "zero step causes repeated label"},
                          "alphabet": a, "frame": FRAME,
                          "crib": {"id": cid, "literal": text, "length": len(text),
                                   "provenance": "GENERATED GUESS; no authored phrase/answer",
                                   "normalization": inputs["normalization"], "first_cipher_index": 2,
                                   "constraints": "whole crib; no truncation/padding/repair"},
                          "group": {"id": gid, "messages": list(mids), "shared_transition_run": length},
                          "key_rule": {"recovery": RECOVERY, "gauge": "R66=0",
                                       "free_entries": "Exact missing coordinates remain unassigned; no arbitrary completion",
                                       "equivalence": "gauge-fixed exact partial map+B+ordered alphabet; not a complete key alias"},
                          "capacity": cap, "constraint_checks_by_message": None,
                          "actual_B": None, "partial_R": None, "missing_R_labels": None,
                          "completion_count": None, "new_full_decryption_credit": 0, "full_read_credit": 0}
                b, visited, missing, first_error = None, None, None, None
                if not cap["eligible"]:
                    status = "UNCLEAR:capacity"
                    counts["capacity_skips"] += 1
                else:
                    counts["eligible_attempts"] += 1
                    p = [a["characters"].index(c) for c in text]
                    checks = {m: recover(p, values[m][1:2 + len(p)]) for m in mids}
                    record["constraint_checks_by_message"] = checks
                    counts["message_constraint_checks"] += 3
                    check = checks[mids[0]]
                    assert all(c == check for c in checks.values()), "Identical opening constraints should repeat tautologically"
                    b, visited, missing = check["actual_B"], check["visited_label_count"], check["remaining_R_entries"]
                    record.update({"actual_B": b, "partial_R": check["partial_R"],
                                   "missing_R_labels": check["missing_coordinate_labels"],
                                   "remaining_R_entries": missing, "completion_count": check["completion_count"],
                                   "conditional_completion_formula": "(83-k)! only if constraints are consistent/injective"})
                    status = check["status"]
                    if status == "UNIDENTIFIED_B":
                        counts["unidentified_B_attempts"] += 1
                    elif status == "NOTHING:coordinate_contradiction":
                        counts["contradictory_attempts"] += 1
                        first_error = check["first_mismatch"]["cipher_indices"][-1]
                    elif status == "PARTIAL COORDINATE COMPATIBILITY":
                        counts["partial_compatible_attempts"] += 1
                        fingerprint = (a["characters"], b, tuple(sorted(check["partial_R"].items())))
                        if fingerprint in partials:
                            counts["partial_aliases"] += 1
                            partials[fingerprint]["origins"].append(aid)
                        else:
                            counts["unique_partial_compatible_maps"] += 1
                            partials[fingerprint] = {"id": f"P{len(partials) + 1:04d}", "alphabet_id": a["id"],
                                                     "B": b, "partial_R": check["partial_R"],
                                                     "missing_R_labels": check["missing_coordinate_labels"],
                                                     "completion_count": check["completion_count"], "origins": [aid]}
                    else:
                        # Real whole cribs have <=23 edges, hence cannot visit all83 labels.
                        raise AssertionError("Unexpected complete83 coordinate recovery from a <=23-edge crib")
                record["status"] = status
                records.append(record)
                rows.append(f"| {aid} | {a['id']} | {gid} | {cid} | {status} | {b if b is not None else '-'} | {visited if visited is not None else '-'} | {missing if missing is not None else '-'} | {first_error if first_error is not None else '-'} |")
    payload = "".join(json.dumps(r, ensure_ascii=True, separators=(",", ":")) + "\n" for r in records).encode()
    (out / "generated/ATTEMPTS.jsonl.gz").write_bytes(gzip.compress(payload, mtime=0))
    (out / "KEY_TRIAL_ROWS.md").write_text("\n".join(rows) + "\n", encoding="utf-8", newline="\n")
    write_json(out / "generated/PARTIAL_COMPATIBILITIES.json", list(partials.values()))
    write_json(out / "generated/RUN_SUMMARY.json", {"ran_utc": now(), "counts": counts,
               "Eye_pin": pin(root / EYE, EYE), "group_geometry_rechecked": True,
               "uncompressed_assumption_bytes": len(payload)})
    print(json.dumps({"stage": "run", "counts": counts}, ensure_ascii=True))


def finalize(args):
    _, out, inputs = guard(args)
    summary = read_json(out / "generated/RUN_SUMMARY.json")
    counts = summary["counts"]
    counts["historical_supplied_word_pair_credit"] = 0
    counts["coherent_full_plaintext_passages"] = 0
    status = "UNCLEAR" if counts["unidentified_B_attempts"] or counts["partial_compatible_attempts"] else "NOTHING"
    paths = ("generated/EXECUTED_SOURCE.py", "generated/ALPHABETS.json", "generated/CONTROLS.json",
             "generated/CAPACITY_PREFLIGHT.json", "generated/ATTEMPTS.jsonl.gz",
             "generated/PARTIAL_COMPATIBILITIES.json", "generated/RUN_SUMMARY.json")
    commands = [f"python scripts/tier1_crib_coordinate_cycles.py --root <ROOT> --out <FRESH_OUT> --stage {s}"
                for s in ("prepare", "run", "finalize")]
    result = {"schema": 1, "date": "2026-10-11", "status": status, "counts": counts,
              "equation": EQUATION, "recovery": RECOVERY, "frame": FRAME,
              "registry_ids": inputs["registry_ids"], "registry_sha256": REGISTRY_SHA,
              "source": inputs["source"], "source_changes_after_Eye": "none; source matches pre-Eye snapshot",
              "Eye_pin": summary["Eye_pin"], "controls": {"status": "PASS", "four_exact_R_B_plaintext_recoveries": 4,
                      "limitations": "Known synthetic numerical keys with short loop/all83 labels; no blindness or fitted recovery gate."},
              "scope": "Whole eight generated cribs under all29 fixed83 alphabets and exact23/19 transition openings; analytical constraints over every bijection R, not a family exclusion.",
              "complete_assumption_rows": "generated/ATTEMPTS.jsonl.gz", "compact_rows": "KEY_TRIAL_ROWS.md",
              "partial_maps": "generated/PARTIAL_COMPATIBILITIES.json",
              "limits": ["PARTIAL COORDINATE COMPATIBILITY is not a complete key, full decryption or recovered plaintext.",
                         "No return with invertible length leaves B unidentified; no arbitrary B/R guess or completion.",
                         "Same-label equality and different-label injectivity are both required; exact witnesses are preserved.",
                         "(83-k)! counts only injective consistent partial-map extensions. Rejected tuples have0 compatible completions.",
                         "All9 exposed; same shared openings repeat constraints tautologically, not independent confirmation.",
                         "Same family as map hidden-additive-wheel; this is a new crib/framing/fixed-alphabet feasibility screen, not cipher novelty or reopening fitted campaigns.",
                         "p=B permits repeated ciphertext; no universal no-repeat, flatness/mod101, actual-isomorph or Noita-authorship claim.",
                         "No partial suffix diagnostics/full plaintext reads, arbitrary completion, statistical score/null/p-value/reviewer/freeze/map/oldmodule/source fetch."],
              "access_deviation_disclosure": ACCESS_DEVIATION,
              "generated_manifest": [pin(out / p, p) for p in paths], "regeneration": commands,
              "dependencies": "Python3 standard library only"}
    write_json(out / "RESULT.json", result)
    text = "\n".join(["# Arbitrary-coordinate crib consistency scope", "", EQUATION, "", RECOVERY, "",
        "Exact29 registry orders and eight unchanged GENERATED GUESS cribs; c0 ignored,c1 initial66,c2 first text. Header c2..15 has14 text slots; body c16 carries c15 state. Whole shared capacities23/19. No unsupported stripping,truncation or padding.", "",
        "Choose the earliest closing trace index, then earliest start, whose equal labels form a nonzero-length-mod83 loop. Derive B exactly. Prefix sums give every visited coordinate under gaugeR66=0; equal labels must agree and distinct labels cannot collide. Each witness includes exact labels,coordinates,trace and cipher indices. Without an invertible loop,B remains unidentified,not guessed.", "",
        "A consistent injective partial map on k labels has (83-k)! extensions, but none is constructed. Short actual cribs cannot identify83 entries; PARTIAL COORDINATE COMPATIBILITY receives0 full-key,decryption or reading credit. Optional known-coordinate suffix diagnostics are not part of this run.", "",
        "Four fresh known numerical full-permutation/B fixtures begin with a short2-edge loop then visitall83 labels; exact gauge-normalizedR/B/full text and ordinary full/carried-body reencryption must pass before Eye. Independent direct-loop and all-pair coordinate oracles check consistency. An83-edge lap alone leaves B unknown. Conflicting returns,injectivity collision,empty/no-return,c0/carry/reset and capacity negatives are included.", "",
        "Historical hidden-additive-wheel is the same family. The stopped fitted unknown-coordinate solver is not executed/reopened. No family novelty,blindness,no-repeat,flatness,mod101,Noita-authorship or supplied-word credit claimed. Exact metadata-only source-access deviation is disclosed in INPUTS/RESULT; receipt was not reread by this script.", "",
        "Fresh-directory portable commands:", "", "```text", *commands, "```", "",
        "INPUTS pins allowed sources and the unchanged pre-Eye execution snapshot. RESULT.generated_manifest pins ignored artifacts. Execution source is not edited after actual Eye read. Python3 standard library only.", ""])
    (out / "SCOPE_REGEN.md").write_text(text, encoding="utf-8", newline="\n")
    print(json.dumps({"stage": "finalized", "status": status, "counts": counts}, ensure_ascii=True))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", required=True)
    parser.add_argument("--out", required=True)
    parser.add_argument("--stage", choices=("prepare", "run", "finalize"), required=True)
    args = parser.parse_args()
    {"prepare": prepare, "run": run, "finalize": finalize}[args.stage](args)


if __name__ == "__main__":
    main()
