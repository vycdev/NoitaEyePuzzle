#!/usr/bin/env python3
"""One fixed-P Quagmire-III-style83 Finnish-literary crib screen.

The LUMIKKI-derived permutation is a cipher key operation, not a new P order.
No old executable is imported; every numeric/character operation is local.
"""
from __future__ import annotations

import argparse
from collections import Counter
import gzip
import hashlib
import json
from pathlib import Path
import sys
from datetime import datetime, timezone

MOD = 83
PERIOD = 7
WORD = "LUMIKKI"
OWN_SOURCE = "scripts/tier1_finnish_quagmire_iii83.py"
DEFAULT_OUT = "results/tier1_finnish_quagmire_iii83_20261012"
MESSAGE_IDS = ("east1", "west1", "east2", "west2", "east3", "west3", "east4", "west4", "east5")
MESSAGE_LENGTHS = (99, 103, 118, 102, 137, 124, 119, 120, 114)
EYE_SHA = "b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08"
GROUPS = {"G24": (24, ("east1", "west1", "east2")), "G20": (20, ("east4", "west4", "east5"))}


def stableunique(text):
    return "".join(dict.fromkeys(text))


def book(P):
    assert isinstance(P, str) and len(P) == MOD and len(set(P)) == MOD
    if any(ch not in P for ch in WORD):
        raise ValueError("unsupported literal book keyword")
    C = stableunique(WORD + P)
    assert len(C) == MOD and set(C) == set(P)
    B = tuple(P.index(ch) for ch in C)
    S = tuple(B.index(i) for i in range(MOD))
    assert all(B[S[i]] == S[B[i]] == i for i in range(MOD))
    return C, B, S


def validate_key(K):
    assert len(K) == PERIOD and all(type(k) is int and 0 <= k < MOD for k in K)
    return tuple(K)


def encrypt(text, P, K, offset=0):
    K = validate_key(K)
    _, B, S = book(P)
    ranks = {ch: i for i, ch in enumerate(P)}
    return [B[(S[ranks[ch]] + K[(offset + t) % PERIOD]) % MOD] for t, ch in enumerate(text)]


def decrypt(values, P, K, offset=0):
    K = validate_key(K)
    _, B, S = book(P)
    assert all(type(y) is int and 0 <= y < MOD for y in values)
    return "".join(P[B[(S[y] - K[(offset + t) % PERIOD]) % MOD]] for t, y in enumerate(values))


def identify(text, values, P):
    """First seven known pairs identify the entire key, including primitive1.

    Short input leaves explicit holes, never an enumerated/fitted completion.
    Remaining constraints are intentionally checked by a separate function so
    proved prior aliases can be reported without a second Eye test.
    """
    assert len(values) >= len(text)
    _, _, S = book(P)
    ranks = {ch: i for i, ch in enumerate(P)}
    residuals = [(S[values[t]] - S[ranks[ch]]) % MOD for t, ch in enumerate(text[:PERIOD])]
    if len(residuals) < PERIOD:
        return {"status": "UNIDENTIFIED", "observed_slots": residuals,
                "missing_slots": list(range(len(residuals), PERIOD))}
    return {"status": "COMPLETE", "key": tuple(residuals)}


def check_crib(text, values, P, K):
    K = validate_key(K)
    _, _, S = book(P)
    ranks = {ch: i for i, ch in enumerate(P)}
    witnesses = []
    for t, ch in enumerate(text):
        h = (S[values[t]] - S[ranks[ch]]) % MOD
        if h != K[t % PERIOD]:
            witnesses.append({"event": t, "phase": t % PERIOD,
                              "character": ch, "observed": values[t],
                              "derived_residual": h, "required_residual": K[t % PERIOD]})
    return {"status": "CONTRADICTION" if witnesses else "CRIB_HIT",
            "events": len(text), "post_identification": max(0, len(text) - PERIOD),
            "contradiction_count": len(witnesses), "first_witness": witnesses[0] if witnesses else None}


def primitive(K):
    K = validate_key(K)
    return 1 if len(set(K)) == 1 else PERIOD


def phase_map(P, k):
    _, B, S = book(P)
    return tuple(B[(S[P.index(ch)] + k) % MOD] for ch in sorted(P))


def affine_map(B):
    a, b = (B[1] - B[0]) % MOD, B[0]
    return a != 0 and all(B[i] == (a * i + b) % MOD for i in range(MOD))


def pin_bytes(data):
    return {"bytes": len(data), "raw_SHA256": hashlib.sha256(data).hexdigest()}


def pin(path):
    return pin_bytes(Path(path).read_bytes())


def write_json(path, obj):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")


def read_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def core_controls(alphabets):
    """Four fresh full-key/fulltext fixtures plus small independent boundaries.

    Source parsing/provenance checks are added after the new packet is imported.
    These tests never open the canonical input.
    """
    fixtures = (
        ("P83-015", (2, 17, 81, 0, 45, 9, 63), "WELCOME, TRAVELLER! A LUMIKKI MESSAGE HAS SEVEN CLOCK POSITIONS. 0123456789"),
        ("P83-016", (82, 4, 29, 58, 11, 0, 37), "VAKA VANHA VÄINÄMÖINEN LAULOI. TÄMÄ ON UUSI VIESTI JA SALAINEN KIRJOITUS."),
        ("P83-025", (13, 67, 1, 42, 80, 6, 25), "LUMIKKI JA SEITSEMÄN KÄÄPIÖTÄ. WELCOME TO THE FOREST; READ THE WHOLE MESSAGE."),
        ("P83-011", (36, 0, 72, 5, 19, 82, 44), "HYVÄÄ PÄIVÄÄ, MATKAAJA! THE KEY HAS SEVEN RESIDUES AND EVERY CHARACTER COUNTS."),
    )
    rows = []
    for aid, K, text in fixtures:
        P = alphabets[aid]["characters"]
        assert all(ch in P for ch in text), (aid, "control text unsupported")
        C, _, _ = book(P)
        # The independent character definition does not call encrypt/decrypt.
        independent = [P.index(C[(C.index(ch) + K[t % PERIOD]) % MOD]) for t, ch in enumerate(text)]
        emitted = encrypt(text, P, K)
        assert emitted == independent
        recovered = identify(text[:24], emitted, P)
        assert recovered["status"] == "COMPLETE" and recovered["key"] == K
        assert check_crib(text[:24], emitted, P, K)["status"] == "CRIB_HIT"
        inverted = decrypt(emitted, P, K)
        independent_plain = "".join(C[(C.index(P[y]) - K[t % PERIOD]) % MOD] for t, y in enumerate(emitted))
        assert inverted == independent_plain == text
        assert encrypt(inverted, P, K) == emitted
        assert decrypt(emitted[:15], P, K) + decrypt(emitted[15:], P, K, 15) == text
        assert decrypt(emitted[15:], P, K, 15) == text[15:]
        assert decrypt(emitted[15:], P, K, 0) != text[15:]
        damaged = emitted.copy()
        damaged[11] = (damaged[11] + 1) % MOD
        assert identify(text[:24], damaged, P)["key"] == K
        assert check_crib(text[:24], damaged, P, K)["status"] == "CONTRADICTION"
        rows.append({"alphabet": aid, "expected_key": K, "recovered_key": recovered["key"],
                     "text": text, "ciphertext": emitted, "exact_key": True, "exact_fulltext": True,
                     "post_identification_constraints": 17, "carry_and_corruption": "PASS"})
    cases = Counter()
    P = alphabets["P83-016"]["characters"]
    C, B, S = book(P)
    K = fixtures[1][1]
    for phase in range(PERIOD):
        for ch in P:
            y = encrypt(ch, P, K, phase)[0]
            assert y == P.index(C[(C.index(ch) + K[phase]) % MOD])
            assert decrypt([y], P, K, phase) == ch
            cases["independent_phase_character_inverses"] += 1
    for n in (0, 1, 6, 7, 8, 14, 15, 16, 20, 24, 83):
        text = (P + P)[:n]
        enc = encrypt(text, P, K)
        assert decrypt(enc, P, K) == text
        got = identify(text, enc, P)
        if n < PERIOD:
            assert got["status"] == "UNIDENTIFIED" and got["missing_slots"] == list(range(n, PERIOD))
        else:
            assert got["key"] == K and check_crib(text, enc, P, K)["status"] == "CRIB_HIT"
        cases["boundary_lengths"] += 1
    assert primitive(K) == 7 and primitive((21,) * 7) == 1
    for k in (0, 82):
        assert phase_map(P, k) == tuple(encrypt(ch, P, (k,) * 7)[0] for ch in sorted(P))
    assert phase_map(P, 0) == tuple(P.index(ch) for ch in sorted(P))
    assert all(B[S[i]] == i for i in range(MOD))
    for text in ("", "A", "AAA", "ABABA", "  A  B ", "ÖÄÅ öäå. 09", P):
        enc = encrypt(text, P, K)
        assert decrypt(enc, P, K) == text
        cases["selected_repeat_space_wrap_sequences"] += 1
    for ignored in (0, 66, 82):
        packet = [ignored] + encrypt(fixtures[1][2], P, K)
        assert decrypt(packet[1:], P, K) == fixtures[1][2]
        cases["metadata_invariance"] += 1
    assert len(book(P)[0]) == 83 and not affine_map(B)
    # A selected synthetic rotation is a control, never a registered trial P.
    R = P[3:] + P[:3]
    chars = sorted(P)
    assert tuple((R.index(ch) + 3) % MOD for ch in chars) == phase_map(P, 0)
    assert len({(B[(S[i] + 1) % MOD] - i) % MOD for i in range(MOD)}) > 1
    new_phase = phase_map(P, 21)
    old_II = {tuple(B[(P.index(ch) + d) % MOD] for ch in chars) for d in range(MOD)}
    assert new_phase not in old_II
    try:
        encrypt("\U0001f642", P, K)
        raise AssertionError("unsupported character accepted")
    except KeyError:
        pass
    cases["selected_cross_P_identity_full83_alias"] += 1
    cases["selected_nonconstant_translation_and_samebook_II_nonaliases"] += 2
    cases["unsupported_character_guard"] += 1
    return {"status": "PASS", "fresh_exact_key_fulltext_controls": rows,
            "counts": dict(cases), "primitive1_7_identity_wrap_reset_corruption": "PASS",
            "canonical_access": False, "old_module_execution": False}


def old_phase_aliases(alphabets, old_words):
    """Source-only complete character-map relations to declared old phase maps.

    This audits exactly the old29 inventories/books and ordinary shifts. It is
    not an extra Eye/key menu. A relation alone transfers no old negative:
    matching whole source window, frame and completed old status are required.
    """
    relations = {}
    summary = Counter()
    for aid, item in alphabets.items():
        P = item["characters"]
        if any(ch not in P for ch in WORD):
            continue
        chars = sorted(P)
        newmaps = {phase_map(P, k): k for k in range(MOD)}
        records = []
        for old_id, old_item in alphabets.items():
            if old_id == "P83-030":
                continue
            R = old_item["characters"]
            if set(P) != set(R):
                summary["different_inventory_old_P_pairs"] += 1
                continue
            q = tuple(R.index(ch) for ch in chars)
            for model, word in [("ordinary_vigenere", None)] + [("quagmire_ii", w) for w in old_words]:
                if word is not None and any(ch not in R for ch in word):
                    summary["unsupported_old_book"] += 1
                    continue
                old_B = tuple(range(MOD)) if word is None else tuple(R.index(ch) for ch in stableunique(word + R))
                lookup = {tuple(old_B[(x + d) % MOD] for x in q): d for d in range(MOD)}
                mapping = {k: lookup[m] for m, k in newmaps.items() if m in lookup}
                summary["complete_phase_family_comparisons"] += 1
                summary["exact_full83_phase_relations"] += len(mapping)
                if mapping:
                    records.append({"model": model, "old_alphabet": old_id, "old_word": word,
                                    "new_residue_to_old_residue": mapping,
                                    "whole_family_alias": len(mapping) == MOD})
        relations[aid] = records
    return {"status": "SOURCE_ONLY", "new_Eye_credit": 0, "counts": dict(summary),
            "relations": relations,
            "proof_limits": ["Full83 character-to-literal-label maps only; never finite-prefix aliases.",
                             "Constant/zero and cross-P corners are retained explicitly.",
                             "A phase relation is not a completed old tuple or a negative result.",
                             "Old affine wheel has ciphertext feedback, not these independent periodic phases."]}

CONTEXT_PATHS = ["AGENTS.md", "notes/SOLVE_GOAL.md", "notes/IDEAS.md", "data/research-map.json",
                 "notes/CRIB_ATTACK_PLAN.md", "notes/DECRYPTION_ASSUMPTIONS.md", "notes/PLAINTEXT_ALPHABETS.md"]
REGISTRY_PATHS = ["results/plaintext_alphabets_20261011/ALPHABETS.json",
                  "results/tier1_base83_alphabet_bodies_20261011/ALPHABETS.json"]
LITERARY = "results/finnish_literary_cribs_20261012/"
SOURCE_PINS = {
    "COMPACT_PREFIXES.json": (427705, "883091598f006a8076da8c0d80a4df45f18e2481bc7cbd9f8ac01cc8e0df8719"),
    "RESULT.json": (7647, "3e46e6890e6751a0a8318a74089066ca287e1e317a58117cddf4bb572b46c6df"),
    "INPUTS.json": (4636, "e40053a798d776a0c2c1bcab89b0879455a2ab142098c2cda1899d1e60ca6d88"),
    "MANIFEST.json": (2433, "e0ffde22be79a641dc224283684c9a9ee3e66559c0768a0272b448c6852ad9d0"),
    "IMPORT_RECEIPT.json": (2118, "dabf659088c9988a97d1ebeb8f21e19976ac211e5f72edcd70fe0d92bbb0b241")}
OLD_DIRS = {"II": "results/tier1_crib_quagmire83_20261011/",
            "wheel": "results/tier1_crib_keyword_affine_wheel_20261011/",
            "ordinary": "results/tier1_kalevala_crib_periodic_20261011/"}
INPUT_PATHS = CONTEXT_PATHS + REGISTRY_PATHS + [LITERARY + x for x in SOURCE_PINS] + [d + f for d in OLD_DIRS.values() for f in ("INPUTS.json", "RESULT.json")]


def load_alphabets(input_root):
    records = []
    for rel in REGISTRY_PATHS:
        records += read_json(input_root / rel)["alphabets"]
    assert [a["id"] for a in records] == [f"P83-{i:03d}" for i in range(1, 31)]
    for a in records:
        P = a["characters"]
        assert isinstance(P, str) and len(P) == len(set(P)) == 83
        assert hashlib.sha256(P.encode("utf-8")).hexdigest() == a["UTF8_sha256"]
        assert a["codepoints"] == [f"U+{ord(ch):04X}" for ch in P]
    return {a["id"]: a for a in records}


def validate_hypothesis(h):
    assert isinstance(h, dict) and isinstance(h["text"], str)
    assert h["group"] in GROUPS
    capacity, members = GROUPS[h["group"]]
    assert h["capacity"] == capacity and h["members"] == list(members)
    assert type(h["length"]) is int and h["length"] == len(h["text"]) <= capacity
    assert hashlib.sha256(h["text"].encode("utf-8")).hexdigest() == h["UTF8_sha256"]
    assert isinstance(h["origins"], list) and h["origins"]
    for o in h["origins"]:
        assert o["language"] == "Finnish"
        assert o["case"] in ("ORIGINAL_NFC_QUOTE", "NFC_UPPERCASE_NFC_HYPOTHESIS")
        assert o["source_kind"] in ("A14_NORMALIZED_GRIMM_CONTENTS_TITLE", "KALEVALA_RUNO_OPENING_PG7000")
    assert isinstance(h["prior_exact_group_text_aliases"], list)
    assert type(h["new_exact_group_text"]) is bool


def load_packet(input_root, alphabets):
    for name, (size, digest) in SOURCE_PINS.items():
        assert pin(input_root / LITERARY / name) == {"bytes": size, "raw_SHA256": digest}, name
    packet = read_json(input_root / LITERARY / "COMPACT_PREFIXES.json")
    assert packet["schema"] == "finnish_literary_cribs_v1" and packet["status"] == "READY_SOURCE_ONLY"
    H = packet["hypotheses"]
    assert len(H) == 330 and len({h["id"] for h in H}) == 330
    assert len({(h["group"], h["text"]) for h in H}) == 330
    runos, titles, instances = set(), set(), set()
    supported = 0
    for h in H:
        validate_hypothesis(h)
        for o in h["origins"]:
            assert o["instance_id"] not in instances
            instances.add(o["instance_id"])
            if o["source_kind"] == "KALEVALA_RUNO_OPENING_PG7000":
                runos.add(o["runo"])
                assert o["source_packet"] == "results/kalevala_opening_cribs_20261011/SOURCE_INSTANCES.json"
            else:
                titles.add(o["title_ordinal"])
        eligible = [aid for aid, a in alphabets.items() if all(ch in a["characters"] for ch in h["text"])]
        assert eligible == h["eligible_alphabet_ids"]
        supported += len(eligible)
    assert runos == titles == set(range(1, 51)) and len(instances) == 400 and supported == 4092
    assert packet["counts"]["internal_alias_instances"] == 70
    return packet


def old_scopes(input_root):
    old = {name: {f[:-5]: read_json(input_root / d / f) for f in ("INPUTS.json", "RESULT.json")} for name, d in OLD_DIRS.items()}
    ii = old["II"]["RESULT"]
    assert ii["status"] == "NOTHING" and ii["counts"]["actual_executed_tuples"] == ii["counts"]["CONTRADICTION"] == 347320
    ordinary = old["ordinary"]["RESULT"]
    assert ordinary["status"] == "NOTHING" and ordinary["model_counts"]["vigenere"]["contradictory"] == 35800
    assert old["ordinary"]["INPUTS"]["assumptions"]["periods_or_lags"] == list(range(1, 11))
    assert old["II"]["INPUTS"]["mask_lengths"] == list(range(1, 11))
    assert old["wheel"]["RESULT"]["rule"] == "p[t]=a*(Q(c[t+2])-Q(c[t+1]))+b mod83; a nonzero; fixed keyword Q"
    return old


def prior_relation(aid, h, K, audit):
    """No negative transfer without the exact KOC group/text origin certificate.

    The current pool's other origins are new titles; no old prose/SOC/GEN
    negative is imported merely because some initial characters coincide.
    """
    refs = [r for r in h["prior_exact_group_text_aliases"] if r["packet"] == "KOC"]
    matches = []
    for r in audit["relations"].get(aid, []):
        mapping = {int(k): v for k, v in r["new_residue_to_old_residue"].items()}
        if all(k in mapping for k in K):
            matches.append({"old_model": r["model"], "old_alphabet": r["old_alphabet"],
                            "old_word": r["old_word"], "old_key7": [mapping[k] for k in K],
                            "exact_KOC_window_references": refs,
                            "completed_prior_negative": bool(refs), "full83_phase_maps": True,
                            "frame": "c0metadata_c1phase0_header15carry_commonreset"})
    return matches


def fresh_commands():
    script = OWN_SOURCE
    fresh = DEFAULT_OUT + "_fresh"
    snapshot = DEFAULT_OUT + "/generated/inputs"
    return [f"python {script} --root . --input-root {snapshot} --out {fresh} --stage prepare",
            f"python {script} --root . --input-root {snapshot} --out {fresh} --stage run",
            f"python {script} --root . --out {fresh} --stage show --start 0 --count 4",
            f"python {script} --root . --out {fresh} --stage finalize"]


def update_manifest(out, extras=()):
    prior = read_json(out / "MANIFEST.json")["entries"] if (out / "MANIFEST.json").exists() else []
    paths = {r["path"] for r in prior} | set(extras)
    entries = [{"path": rel, **pin(out / rel)} for rel in sorted(paths)]
    write_json(out / "MANIFEST.json", {"schema": "raw_artifact_manifest_v1", "entries": entries,
                                      "regeneration": fresh_commands(), "dependencies": "Python3 standard library", "seeds": []})


def prepare(root, input_root, out):
    assert not (out / "generated/ACTUAL_ACCESS.json").exists(), "prepared actual run already exists"
    alphabets = load_alphabets(input_root)
    controls = core_controls(alphabets)
    packet = load_packet(input_root, alphabets)
    # Four exact-schema negative guards; no text repair or additional crib trial.
    original = packet["hypotheses"][0]
    for field, value in (("length", True), ("UTF8_sha256", "0" * 64), ("capacity", 23), ("members", ["east1"])):
        damaged = dict(original, **{field: value})
        try:
            validate_hypothesis(damaged)
            raise RuntimeError("malformed hypothesis accepted")
        except AssertionError:
            pass
    controls["exact_source_schema_negative_guards"] = 4
    scopes = old_scopes(input_root)
    audit = old_phase_aliases(alphabets, scopes["II"]["INPUTS"]["literal_words"])
    books = []
    for aid, a in alphabets.items():
        C, B, S = book(a["characters"])
        books.append({"alphabet": aid, "C": C, "B": B, "S": S, "affine": affine_map(B)})
    assert not any(b["affine"] for b in books)
    counts = Counter(nominal=330 * 30)
    for h in packet["hypotheses"]:
        for aid, a in alphabets.items():
            unsupported = sorted(set(WORD + h["text"]) - set(a["characters"]))
            if unsupported:
                counts["INELIGIBLE_UNSUPPORTED"] += 1
            elif len(h["text"]) < 7:
                counts["UNIDENTIFIED_SOURCE_SHORT"] += 1
            else:
                counts["READY_COMPLETE_KEY"] += 1
                if len(h["text"]) == 7:
                    counts["zero_post_identification_tuples"] += 1
    snapshots, references = [], []
    for rel in INPUT_PATHS:
        data = (input_root / rel).read_bytes()
        target = out / "generated/inputs" / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)
        saved = str(target.relative_to(out)).replace("\\", "/")
        snapshots.append(saved)
        references.append({"input_path": rel, "snapshot": saved, **pin_bytes(data)})
    executed = Path(__file__).read_bytes()
    (out / "generated/EXECUTED_SOURCE.py").write_bytes(executed)
    write_json(out / "CONTROLS.json", controls)
    write_json(out / "generated/BOOKS.json", books)
    write_json(out / "generated/FULL_PHASE_ALIAS_AUDIT.json", audit)
    info = {"schema": "finnish_quagmire_iii_inputs_v1", "status": "CONTROLS_PASS_BEFORE_CANONICAL",
            "source": {"path": OWN_SOURCE, **pin_bytes(executed), "line_endings": "LF; no BOM"},
            "inputs": references, "counts": dict(counts), "fixed_orders": 30,
            "packet_reference": LITERARY + "COMPACT_PREFIXES.json", "source_instances": 400,
            "source_alias_instances": 70, "canonical_access": False,
            "source_only_alias_audit": audit["counts"], "affine_new_books": 0,
            "controls": {"path": "CONTROLS.json", **pin(out / "CONTROLS.json")},
            "regeneration": fresh_commands(), "budget": "about one hour, including actual output reading; capped/unread UNKNOWN"}
    write_json(out / "INPUTS.json", info)
    write_json(out / "READING.json", {"schema": "manual_reading_v1", "read_ids": [], "coherent_ids": [], "displayed_ids": [], "reading_credit": 0})
    (out / "generated/PROTOCOL_SNAPSHOT.md").write_bytes((out / "PROTOCOL.md").read_bytes()) if (out / "PROTOCOL.md").exists() else None
    extra = snapshots + ["generated/EXECUTED_SOURCE.py", "generated/BOOKS.json", "generated/FULL_PHASE_ALIAS_AUDIT.json", "CONTROLS.json", "INPUTS.json", "READING.json"]
    if (out / "PROTOCOL.md").exists():
        extra += ["PROTOCOL.md", "generated/PROTOCOL_SNAPSHOT.md"]
    update_manifest(out, extra)
    print(json.dumps({"stage": "prepare", "status": "PASS", "counts": dict(counts), "source": info["source"], "alias_audit": audit["counts"], "canonical_access": False}))


def run(root, input_root, out):
    info = read_json(out / "INPUTS.json")
    assert info["status"] == "CONTROLS_PASS_BEFORE_CANONICAL"
    assert pin(Path(__file__)) == {k: info["source"][k] for k in ("bytes", "raw_SHA256")}
    assert pin(out / "CONTROLS.json") == {k: info["controls"][k] for k in ("bytes", "raw_SHA256")}
    assert not (out / "generated/ACTUAL_ACCESS.json").exists(), "one actual process already attempted"
    for r in info["inputs"]:
        assert pin(input_root / r["input_path"]) == {k: r[k] for k in ("bytes", "raw_SHA256")}, r["input_path"]
    alphabets = load_alphabets(out / "generated/inputs")
    packet = load_packet(out / "generated/inputs", alphabets)
    old_scopes(out / "generated/inputs")
    audit = read_json(out / "generated/FULL_PHASE_ALIAS_AUDIT.json")
    access = {"started_UTC": datetime.now(timezone.utc).isoformat(), "source_unchanged": True,
              "canonical_original_read_count": 1, "all_nine_previously_exposed": True}
    write_json(out / "generated/ACTUAL_ACCESS.json", access)
    raw = (input_root / "data/derived/messages.json").read_bytes()
    assert len(raw) == 834847 and hashlib.sha256(raw).hexdigest() == EYE_SHA
    raw_target = out / "generated/inputs/data/derived/messages.json"
    raw_target.parent.mkdir(parents=True, exist_ok=True)
    raw_target.write_bytes(raw)
    data = json.loads(raw)
    assert isinstance(data, dict) and isinstance(data["messages"], dict)
    assert set(data["messages"]) == set(MESSAGE_IDS)
    messages = {}
    for name, n in zip(MESSAGE_IDS, MESSAGE_LENGTHS):
        values = data["messages"][name]["values"]
        assert isinstance(values, list) and len(values) == n
        assert all(type(y) is int and 0 <= y < MOD for y in values)
        messages[name] = values
    for group, (capacity, members) in GROUPS.items():
        windows = [messages[name][1:1 + capacity] for name in members]
        assert windows[0] == windows[1] == windows[2]
    access.update({"canonical_pin": pin_bytes(raw), "canonical_access_occurred": True,
                   "exact_schema": "messages dict/exact nine keys/values integer lists0..82/exact lengths"})
    write_json(out / "generated/ACTUAL_ACCESS.json", access)
    counts = Counter(info["counts"])
    counts["canonical_accesses"] = 1
    attempts, candidates, by_semantic = [], [], {}
    for h in packet["hypotheses"]:
        for aid, a in alphabets.items():
            P = a["characters"]
            row = {"hypothesis": h["id"], "alphabet": aid, "group": h["group"], "length": h["length"],
                   "source_reference": LITERARY + "COMPACT_PREFIXES.json#" + h["id"],
                   "source_prior_aliases": h["prior_exact_group_text_aliases"]}
            unsupported = sorted(set(WORD + h["text"]) - set(P))
            if unsupported:
                row.update(status="INELIGIBLE_UNSUPPORTED", unsupported_characters=unsupported, new_Eye_credit=0)
            elif len(h["text"]) < PERIOD:
                row.update(status="UNIDENTIFIED_SOURCE_SHORT", missing_slots=list(range(len(h["text"]), PERIOD)),
                           key7=[None] * PERIOD, new_Eye_credit=0)
            else:
                observed = messages[h["members"][0]][1:1 + h["length"]]
                key = identify(h["text"], observed, P)["key"]
                row.update(key7=key, primitive_period=primitive(key))
                counts["first_seven_identifications"] += 1
                counts["identifying_pairs_observed"] += PERIOD
                relations = prior_relation(aid, h, key, audit)
                row["full_rule_old_phase_relations"] = relations
                proven = [r for r in relations if r["completed_prior_negative"]]
                if proven:
                    row.update(status="PRECLUDED_PRIOR_COMPLETE_RULE", new_Eye_credit=0, prior=proven)
                    counts["PRECLUDED_PRIOR_COMPLETE_RULE"] += 1
                    attempts.append(row)
                    continue
                counts["new_executed_tuples"] += 1
                if relations:
                    counts["rule_alias_new_window_no_prior_transfer"] += 1
                checks = [check_crib(h["text"], messages[name][1:1 + h["length"]], P, key) for name in h["members"]]
                assert checks[0] == checks[1] == checks[2]
                row.update(checks[0], member_checks=len(checks), reused_shared_constraints=True, new_Eye_credit=1)
                counts["whole_crib_events_unique"] += len(h["text"])
                counts["whole_crib_events_reused_members"] += 2 * len(h["text"])
                counts["post_identification_constraints_unique"] += len(h["text"]) - PERIOD
                counts[checks[0]["status"]] += 1
                if checks[0]["status"] == "CRIB_HIT":
                    if len(h["text"]) == PERIOD:
                        counts["CRIB_HIT_zero_post_identification"] += 1
                    # Full character domain plus every periodic phase establishes
                    # infinite-rule equivalence, never finite-crib equivalence.
                    complete_maps = [phase_map(P, k) for k in key]
                    semantic = hashlib.sha256(json.dumps([sorted(P), complete_maps], ensure_ascii=False, separators=(",", ":")).encode()).hexdigest()
                    origin = {"hypothesis": h["id"], "group": h["group"], "crib_length": len(h["text"]),
                              "alphabet": aid, "key7": key, "post_identification_constraints": len(h["text"]) - PERIOD}
                    if semantic in by_semantic:
                        candidate = candidates[by_semantic[semantic]]
                        candidate["origins"].append(origin)
                        counts["complete_semantic_key_alias_origins"] += 1
                    else:
                        candidate = {"id": f"QIII{len(candidates) + 1:04d}", "alphabet": aid,
                                     "key7": key, "primitive_period": primitive(key), "semantic_full83_phase_SHA256": semantic,
                                     "origins": [origin], "book_reference": "generated/BOOKS.json#" + aid,
                                     "fixed_P_reference": REGISTRY_PATHS[1 if aid == "P83-030" else 0] + "#" + aid,
                                     "missing_key_slots": [], "old_phase_relations": relations}
                        by_semantic[semantic] = len(candidates)
                        candidates.append(candidate)
                    row["candidate"] = candidate["id"]
            attempts.append(row)
    outputs = []
    for candidate in candidates:
        P = alphabets[candidate["alphabet"]]["characters"]
        K = candidate["key7"]
        rows = []
        for name in MESSAGE_IDS:
            values = messages[name]
            full = decrypt(values[1:], P, K)
            header, body = full[:15], full[15:]
            assert encrypt(full, P, K) == values[1:]
            assert encrypt(header, P, K) == values[1:16]
            assert encrypt(body, P, K, 15) == values[16:]
            rows.append({"message": name, "metadata_c0": values[0], "metadata_plaintext_credit": 0,
                         "full": full, "header15": header, "body": body,
                         "full_UTF8_sha256": hashlib.sha256(full.encode()).hexdigest(),
                         "uncribbed_suffixes": [{"hypothesis": o["hypothesis"], "start_event": o["crib_length"],
                                                "text": full[o["crib_length"]:]} for o in candidate["origins"]],
                         "ordinary_full_header_body_reencryption": "PASS"})
            counts["all9_full_decodings"] += 1
            counts["ordinary_full_checks"] += 1
            counts["ordinary_header_checks"] += 1
            counts["ordinary_body_checks"] += 1
            counts["decoded_plaintext_events"] += len(full)
        outputs.append({"id": candidate["id"], "alphabet": candidate["alphabet"], "key7": K,
                        "origins": candidate["origins"], "messages": rows})
    counts["unique_complete_semantic_keys"] = len(candidates)
    assert counts["nominal"] == counts["INELIGIBLE_UNSUPPORTED"] + counts["UNIDENTIFIED_SOURCE_SHORT"] + counts["PRECLUDED_PRIOR_COMPLETE_RULE"] + counts["new_executed_tuples"]
    assert counts["new_executed_tuples"] == counts["CONTRADICTION"] + counts["CRIB_HIT"]
    assert pin(Path(__file__)) == {k: info["source"][k] for k in ("bytes", "raw_SHA256")}
    write_json(out / "generated/KEYS.json", candidates)
    write_json(out / "generated/OUTPUTS.json", outputs)
    attempt_data = "".join(json.dumps(r, ensure_ascii=False, separators=(",", ":")) + "\n" for r in attempts).encode()
    (out / "generated/ATTEMPTS.jsonl.gz").write_bytes(gzip.compress(attempt_data, mtime=0))
    result = {"schema": "finnish_quagmire_iii_result_v1", "status": "UNCLEAR" if candidates or counts["UNIDENTIFIED_SOURCE_SHORT"] else "NOTHING",
              "counts": dict(counts), "source": info["source"], "source_unchanged_after_controls_and_access": True,
              "packet_reference": LITERARY + "COMPACT_PREFIXES.json", "complete_keys_reference": "generated/KEYS.json",
              "outputs_reference": "generated/OUTPUTS.json", "canonical_pin": pin_bytes(raw),
              "reading": {"read_keys": 0, "read_full_messages": 0, "unread_keys": len(candidates), "coherent_keys": 0},
              "limits": ["Zero-post-identification hits are constructions, not independent confirmation.",
                         "Short source cribs have missing keys and no decoding credit.",
                         "Shared member checks reuse imposed constraints.", "c0 earns zero plaintext credit.",
                         "Known source aliases are not cipher-negative reuses.", "Unread/capped work remains UNKNOWN."]}
    write_json(out / "RESULT.json", result)
    write_json(out / "ACCOUNTING.json", {"nominal_partition": {k: counts[k] for k in ("nominal", "INELIGIBLE_UNSUPPORTED", "UNIDENTIFIED_SOURCE_SHORT", "PRECLUDED_PRIOR_COMPLETE_RULE", "new_executed_tuples")},
                                          "new_outcomes": {k: counts[k] for k in ("CONTRADICTION", "CRIB_HIT")},
                                          "source_alias_instances_zero_new_credit": 70, "source_known_KOC_hypotheses_not_negatives": 130,
                                          "all_counts": dict(counts)})
    update_manifest(out, ["generated/ACTUAL_ACCESS.json", "generated/inputs/data/derived/messages.json", "generated/KEYS.json", "generated/OUTPUTS.json", "generated/ATTEMPTS.jsonl.gz", "RESULT.json", "ACCOUNTING.json"])
    print(json.dumps({"stage": "actual", "counts": dict(counts), "unread_complete_keys": len(candidates), "source_unchanged": True}))


def show(out, start, count):
    outputs = read_json(out / "generated/OUTPUTS.json")
    selected = outputs[start:start + count]
    reading = read_json(out / "READING.json")
    for output in selected:
        print(json.dumps(output, ensure_ascii=False))
        if output["id"] not in reading["displayed_ids"]:
            reading["displayed_ids"].append(output["id"])
    write_json(out / "READING.json", reading)
    update_manifest(out, ["READING.json"])


def record_reading(out, ids, coherent):
    outputs = read_json(out / "generated/OUTPUTS.json")
    valid = {o["id"] for o in outputs}
    reading = read_json(out / "READING.json")
    for name in ids:
        assert name in valid and name in reading["displayed_ids"]
        if name not in reading["read_ids"]:
            reading["read_ids"].append(name)
    for name in coherent:
        assert name in reading["read_ids"]
        if name not in reading["coherent_ids"]:
            reading["coherent_ids"].append(name)
    reading["reading_credit"] = len(reading["read_ids"]) * 9
    reading["unread_ids"] = sorted(valid - set(reading["read_ids"]))
    reading["read_output_pins"] = [{"id": o["id"], "messages": [{"message": m["message"], "full_UTF8_sha256": m["full_UTF8_sha256"]} for m in o["messages"]]} for o in outputs if o["id"] in reading["read_ids"]]
    write_json(out / "READING.json", reading)
    update_manifest(out, ["READING.json"])
    print(json.dumps({"read_keys": len(reading["read_ids"]), "unread_keys": len(reading["unread_ids"]), "coherent_keys": len(reading["coherent_ids"])}))


def finalize(out):
    result = read_json(out / "RESULT.json")
    reading = read_json(out / "READING.json")
    n = result["counts"]["unique_complete_semantic_keys"]
    unread = n - len(reading["read_ids"])
    unknown = result["counts"].get("UNIDENTIFIED_SOURCE_SHORT", 0)
    result["status"] = "SIGNAL" if reading["coherent_ids"] else "UNCLEAR" if unread or unknown else "NOTHING"
    result["reading"] = {"read_keys": len(reading["read_ids"]), "read_full_messages": 9 * len(reading["read_ids"]),
                         "read_header_messages": 9 * len(reading["read_ids"]), "read_body_messages": 9 * len(reading["read_ids"]),
                         "unread_keys": unread, "coherent_keys": len(reading["coherent_ids"]), "missing_key_tuples_UNKNOWN": unknown}
    write_json(out / "RESULT.json", result)
    update_manifest(out, ["RESULT.json", "READING.json"])
    print(json.dumps({"status": result["status"], "reading": result["reading"], "source": result["source"]}))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--input-root", type=Path)
    parser.add_argument("--out", type=Path, default=Path(DEFAULT_OUT))
    parser.add_argument("--stage", choices=("prepare", "run", "show", "read", "finalize"), required=True)
    parser.add_argument("--start", type=int, default=0)
    parser.add_argument("--count", type=int, default=4)
    parser.add_argument("--ids", nargs="*", default=[])
    parser.add_argument("--coherent", nargs="*", default=[])
    args = parser.parse_args()
    root = args.root.resolve()
    input_root = (args.input_root or root).resolve()
    out = args.out if args.out.is_absolute() else root / args.out
    if args.stage == "prepare":
        prepare(root, input_root, out)
    elif args.stage == "run":
        run(root, input_root, out)
    elif args.stage == "show":
        show(out, args.start, args.count)
    elif args.stage == "read":
        record_reading(out, args.ids, args.coherent)
    else:
        finalize(out)


if __name__ == "__main__":
    main()
