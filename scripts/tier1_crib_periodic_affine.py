"""Exact fixed-P83 periodic-affine crib screen; Python standard library only.

Our declared mathematical model, not a published Noita decoder. Preparation
uses only the named source packet. Actual messages are opened only by --stage
run after source/input/control pins have been verified. No missing coefficient
is guessed, enumerated, optimized or used as a decoder.
"""

import argparse
import hashlib
import json
import sys
from collections import Counter
from pathlib import Path


MOD = 83
DEFAULT_OUT = "results/tier1_crib_periodic_affine_20261011"
SOURCE_FILE = "scripts/tier1_crib_periodic_affine.py"
CANONICAL = "data/derived/messages.json"
CANONICAL_SHA = "b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08"
REGISTRY = "results/plaintext_alphabets_20261011/ALPHABETS.json"
REGISTRY_SHA = "1d3e180b00852c056a314abb6431c407e4e3c6ff82cda9723c124fa0538e80f0"
PACKET = "results/sourced_opening_cribs_20261011/COMPACT_PREFIXES.json"
PACKET_SHA = "ae204ee096a17b2f1dd6d189760c31eae837aacc689a95c27aa9c2d198692298"
ORIGINS = "results/sourced_opening_cribs_20261011/SOURCE_INSTANCES.json"
SOURCES = [
    "AGENTS.md", "notes/SOLVE_GOAL.md", "notes/IDEAS.md", "data/research-map.json",
    "notes/CRIB_ATTACK_PLAN.md", "notes/DECRYPTION_ASSUMPTIONS.md",
    "notes/PLAINTEXT_ALPHABETS.md", "notes/SOURCED_OPENING_CRIBS.md",
    REGISTRY, PACKET, ORIGINS,
    "results/sourced_opening_cribs_20261011/INPUTS.json",
    "results/sourced_opening_cribs_20261011/RESULT.json",
]
# Exact canonical schema and all aliases were supplied before preparation.
ALIASES = {
    "east1": "E1", "west1": "W1", "east2": "E2", "west2": "W2",
    "east3": "E3", "west3": "W3", "east4": "E4", "west4": "W4", "east5": "E5",
}
LENGTHS = [99, 103, 118, 102, 137, 124, 119, 120, 114]
GROUPS = [
    {"id": "G24", "messages": ["E1", "W1", "E2"], "capacity": 24},
    {"id": "G20", "messages": ["E4", "W4", "E5"], "capacity": 20},
]
FRAME = "c0_metadata_c1_event0_header15_body_clock15_phase0_common_key_reset"


def digest(data):
    return hashlib.sha256(data).hexdigest()


def pin(path, relative):
    data = path.read_bytes()
    return {"path": relative, "bytes": len(data), "sha256": digest(data),
            "canonical_LF_sha256": digest(data.replace(b"\r\n", b"\n"))}


def verify_pin(path, expected):
    got = pin(path, expected["path"])
    assert got == expected, (path, got, expected)


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def save(path, value, compact=False):
    path.parent.mkdir(parents=True, exist_ok=True)
    text = json.dumps(value, ensure_ascii=False, indent=None if compact else 2,
                      separators=(",", ":") if compact else None) + "\n"
    path.write_bytes(text.encode("utf-8"))


def encode(values, key, start=0):
    assert key and all(1 <= a < MOD and 0 <= b < MOD for a, b in key)
    return [(key[(start + t) % len(key)][0] * p +
             key[(start + t) % len(key)][1]) % MOD for t, p in enumerate(values)]


def decode(values, key, start=0):
    assert key and all(1 <= a < MOD and 0 <= b < MOD for a, b in key)
    return [((c - key[(start + t) % len(key)][1]) *
             pow(key[(start + t) % len(key)][0], -1, MOD)) % MOD
            for t, c in enumerate(values)]


def primitive(key):
    """Only exact divisor repetition of a complete coefficient stream."""
    for length in range(1, len(key) + 1):
        if len(key) % length == 0 and all(key[t] == key[t % length]
                                        for t in range(len(key))):
            return key[:length]
    raise AssertionError("nonempty complete key required")


def analyze(plain, cipher, period):
    assert len(plain) == len(cipher)
    assert 1 <= period <= 10
    phases, witnesses = [], []
    affine_available = affine_evaluated = repeat_evaluated = 0
    unidentified_equal_available = unidentified_equal_evaluated = 0
    for phase in range(period):
        indices = list(range(phase, len(plain), period))
        seen = {}
        local_witnesses = []
        repeated_checks = 0
        # This precheck rejects repeated p/different c even if no rank-2 pair
        # exists and even if some other phase is entirely unknown.
        for t in indices:
            if plain[t] in seen:
                u = seen[plain[t]]
                repeated_checks += 1
                if cipher[t] != cipher[u]:
                    local_witnesses.append({"kind": "REPEATED_P_DIFFERENT_C",
                                            "event": t, "prior_event": u,
                                            "p": plain[t], "c_prior": cipher[u],
                                            "c_observed": cipher[t]})
            else:
                seen[plain[t]] = t
        repeat_evaluated += repeated_checks
        first = indices[0] if indices else None
        second = next((t for t in indices if plain[t] != plain[first]), None)
        a = b = None
        identifying = None
        checked_events = []
        if second is not None:
            a = ((cipher[second] - cipher[first]) *
                 pow((plain[second] - plain[first]) % MOD, -1, MOD)) % MOD
            b = (cipher[first] - a * plain[first]) % MOD
            identifying = {"events": [first, second],
                           "p": [plain[first], plain[second]],
                           "c": [cipher[first], cipher[second]]}
            if a == 0:
                local_witnesses.append({"kind": "ZERO_MULTIPLIER_NOT_INVERTIBLE",
                                        "event": second, "prior_event": first,
                                        "a": a, "b": b})
            checked_events = [t for t in indices if t not in (first, second)]
            affine_available += len(checked_events)
            for t in checked_events:
                predicted = (a * plain[t] + b) % MOD
                affine_evaluated += 1
                if predicted != cipher[t]:
                    local_witnesses.append({"kind": "AFFINE_PAIR_MISMATCH",
                                            "event": t, "predicted_c": predicted,
                                            "observed_c": cipher[t]})
        elif indices:
            unidentified_equal_available += len(indices) - 1
            # The earlier repeated-p pass evaluated these exact comparisons.
            unidentified_equal_evaluated += len(indices) - 1
        local_witnesses.sort(key=lambda w: (w["event"], w["kind"]))
        for w in local_witnesses:
            witnesses.append({"phase": phase, **w})
        phases.append({
            "phase": phase, "events": indices, "distinct_plain_values": len(seen),
            "identifying_pair": identifying, "a": a, "b": b,
            "hole": a is None,
            "unidentified_constraint": None if a is not None else
                {"kind": "UNSEEN" if not indices else "SINGLE_P_VALUE",
                 "p": None if not indices else plain[first],
                 "c": None if not indices else cipher[first],
                 "relation": "a remains unknown in1..82; b=c-a*p mod83"
                             if indices else "both a and b unknown"},
            "nonzero_multiplier": None if a is None else a != 0,
            "post_identification_available": len(checked_events),
            "post_identification_evaluated": len(checked_events),
            "repeated_p_prechecks_evaluated": repeated_checks,
            "witness_count": len(local_witnesses),
            "first_witness": local_witnesses[0] if local_witnesses else None,
        })
    witnesses.sort(key=lambda w: (w["event"], w["phase"], w["kind"]))
    holes = [q["phase"] for q in phases if q["hole"]]
    complete = not holes
    invertible = complete and all(q["nonzero_multiplier"] for q in phases)
    status = "NOTHING" if witnesses else "UNIDENTIFIED" if holes else "CRIB_HIT"
    key = [[q["a"], q["b"]] for q in phases] if complete else None
    return {
        "status": status, "period": period, "crib_length": len(plain),
        "phases": phases, "holes": holes,
        "complete_coefficient_set": complete, "complete_invertible_key": invertible,
        "key": key, "primitive_key": primitive(key) if invertible else None,
        "first_witness": witnesses[0] if witnesses else None,
        "witness_count": len(witnesses),
        "post_identification_checks_available": affine_available,
        "post_identification_checks_evaluated": affine_evaluated,
        "same_plain_prechecks_evaluated": repeat_evaluated,
        "unidentified_equal_checks_available": unidentified_equal_available,
        "unidentified_equal_checks_evaluated": unidentified_equal_evaluated,
        "checking_policy": "all known events checked; repeated-p prechecks overlap affine checks",
    }


def oracle_inverse(a):
    """Independent integer Euclid implementation, used only by controls."""
    old_r, r, old_s, s = a, MOD, 1, 0
    while r:
        quotient = old_r // r
        old_r, r = r, old_r - quotient * r
        old_s, s = s, old_s - quotient * s
    assert old_r == 1
    return old_s % MOD


def oracle(plain_text, alphabet, key, start=0):
    """Independent complete character tables, not production encode/decode."""
    tables = []
    for a, b in key:
        forward = {ch: (sum([a] * alphabet.index(ch)) + b) % MOD
                   for ch in alphabet}
        assert len(set(forward.values())) == MOD
        backward = {c: ch for ch, c in forward.items()}
        tables.append((forward, backward))
    cipher = [tables[(start + t) % len(key)][0][ch]
              for t, ch in enumerate(plain_text)]
    restored = "".join(tables[(start + t) % len(key)][1][c]
                       for t, c in enumerate(cipher))
    assert restored == plain_text
    return cipher


def oracle_derive(plain, cipher, length):
    key = []
    for phase in range(length):
        ts = list(range(phase, len(plain), length))
        u = next(t for t in ts if plain[t] != plain[ts[0]])
        t = ts[0]
        a = ((cipher[u] - cipher[t]) * oracle_inverse((plain[u] - plain[t]) % MOD)) % MOD
        b = (cipher[t] - a * plain[t]) % MOD
        assert 1 <= a < MOD
        assert all((a * plain[v] + b - cipher[v]) % MOD == 0 for v in ts)
        key.append([a, b])
    return key


def run_controls(alphabets):
    by_id = {q["id"]: q["characters"] for q in alphabets}
    definitions = [
        ("P83-003", [[7, 12]], 31),
        ("P83-015", [[2, 5], [81, 0], [17, 82]], 34),
        ("P83-025", [[82, 31], [3, 17], [19, 0], [41, 62], [5, 13], [73, 1], [2, 80]], 35),
        ("P83-028", [[11, 0], [82, 41], [6, 1], [17, 72], [79, 8],
                      [2, 19], [41, 82], [5, 34], [63, 7], [23, 51]], 44),
    ]
    controls, rank_checks, boundary_checks = [], 0, 0
    for ordinal, (alphabet_id, key, full_length) in enumerate(definitions, 1):
        alphabet, length = by_id[alphabet_id], len(key)
        assert primitive(key) == key
        plain = [(7 * (t % length) + 3 + 19 * (t // length)) % MOD
                 if t < 2 * length else (t * t + 13 * t + ordinal) % MOD
                 for t in range(full_length)]
        text = "".join(alphabet[p] for p in plain)
        cipher = encode(plain, key)
        assert oracle(text, alphabet, key) == cipher
        assert decode(cipher, key) == plain
        assert "".join(alphabet[p] for p in decode(cipher, key)) == text
        assert encode([alphabet.index(ch) for ch in text], key) == cipher
        prefix = analyze(plain[:2 * length], cipher[:2 * length], length)
        assert prefix["status"] == "CRIB_HIT" and prefix["key"] == key
        assert prefix["post_identification_checks_available"] == 0
        one_extra = analyze(plain[:2 * length + 1], cipher[:2 * length + 1], length)
        assert one_extra["status"] == "CRIB_HIT"
        assert one_extra["post_identification_checks_available"] == 1
        recovered = analyze(plain, cipher, length)
        assert recovered["status"] == "CRIB_HIT" and recovered["key"] == key
        assert oracle_derive(plain, cipher, length) == key
        changed = cipher[:]
        changed[2 * length] = (changed[2 * length] + 1) % MOD
        mutation = analyze(plain, changed, length)
        assert mutation["status"] == "NOTHING"
        assert mutation["first_witness"]["event"] == 2 * length
        shorter = analyze(plain[:length - 1], cipher[:length - 1], length)
        assert shorter["status"] == "UNIDENTIFIED" and shorter["key"] is None
        single_values = [(11 * (t % length) + ordinal) % MOD for t in range(3 * length)]
        single = analyze(single_values, encode(single_values, key), length)
        assert single["status"] == "UNIDENTIFIED" and len(single["holes"]) == length
        for n in range(0, 2 * length + 4):
            p = plain[:n]
            c = encode(p, key)
            assert decode(c, key) == p
            assert oracle("".join(alphabet[v] for v in p), alphabet, key) == c
            assert encode(decode(c[:15], key), key) == c[:15]
            assert encode(decode(c[15:], key, 15), key, 15) == c[15:]
            boundary_checks += 1
        header = text[:15]
        body = text[15:]
        assert oracle(header, alphabet, key) == cipher[:15]
        assert oracle(body, alphabet, key, 15) == cipher[15:]
        assert decode(cipher[:15], key) + decode(cipher[15:], key, 15) == plain
        assert encode(plain[15:], key, 15) == cipher[15:]
        assert encode(plain, key) == cipher  # a new message resets clock0
        for phase, (a, b) in enumerate(key):
            table = [sum([a] * p) % MOD for p in range(MOD)]
            assert len(set(table)) == MOD
            for p in range(MOD):
                start = phase
                c = encode([p], key, start)
                assert c == [(table[p] + b) % MOD]
                assert decode(c, key, start) == [p]
                assert oracle(alphabet[p], alphabet, key, start) == c
                rank_checks += 1
        controls.append({
            "id": "FRESH%02d" % ordinal, "alphabet_id": alphabet_id,
            "period": length, "complete_key": key, "primitive_period": length,
            "plaintext_values": plain, "full_plaintext": text, "ciphertext": cipher,
            "identified_key": recovered["key"], "full_plaintext_recovered": True,
            "identifying_prefix_length": 2 * length,
            "zero_and_one_extra_check_prefixes": [2 * length, 2 * length + 1],
            "post_key_mutation": mutation["first_witness"],
            "short_prefix": {"length": length - 1, "holes": shorter["holes"]},
            "single_valued_phases": single["holes"],
            "header15_body_clock15_and_message_reset": True,
            "independent_character_table_inverse_derivation": True,
        })
    before_pair = analyze([5, 1, 2, 5], [7, 8, 9, 8], 3)
    assert before_pair["status"] == "NOTHING" and before_pair["key"] is None
    assert before_pair["first_witness"]["kind"] == "REPEATED_P_DIFFERENT_C"
    zero = analyze([2, 9], [5, 5], 1)
    assert zero["status"] == "NOTHING" and zero["key"] == [[0, 5]]
    assert not zero["complete_invertible_key"]
    repeat_pass = analyze([3, 3, 9, 9], encode([3, 3, 9, 9], [[82, 0]]), 1)
    assert repeat_pass["status"] == "CRIB_HIT"
    base = [[2, 4], [17, 0], [82, 9]]
    assert primitive(base + base) == base
    finite_a = [[2, 0], [2, 0], [3, 1]]
    finite_b = [[2, 0], [2, 0], [3, 1], [2, 0]]
    assert [finite_a[t % 3] for t in range(5)] == [finite_b[t % 4] for t in range(5)]
    assert finite_a[5 % 3] != finite_b[5 % 4]
    assert primitive(finite_a) != primitive(finite_b)
    return {
        "status": "PASS", "Eye_access": False, "fresh_complete_key_controls": 4,
        "exact_complete_keys_recovered": 4, "exact_full_plaintexts_recovered": 4,
        "periods": [1, 3, 7, 10], "all83_phase_rank_checks": rank_checks,
        "boundary_checks": boundary_checks,
        "inverse_oracle": "independent complete character tables and integer Euclid",
        "repeat_contradiction_before_rank2_with_other_holes": before_pair,
        "zero_multiplier_rejected": zero,
        "b_zero_and_a82_supported": True,
        "repeated_plain_same_cipher_accepted": True,
        "exact_divisor_alias": {"key": base + base, "primitive": base},
        "finite_prefix_not_an_alias": {"keyA": finite_a, "keyB": finite_b,
                                       "shared_coefficient_prefix": 5, "next_differs": True},
        "post_key_deliberate_contradictions_rejected": 4,
        "unidentified_coefficients_never_filled": True,
        "controls": controls,
    }


def gen_cribs(note):
    found = []
    for line in note.splitlines():
        parts = [q.strip() for q in line.split("|")]
        if len(parts) == 7 and parts[1] in ["G%02d" % i for i in range(1, 9)]:
            identifier, language, text, length, provenance = parts[1:6]
            assert provenance == "GENERATED GUESS" and len(text) == int(length)
            found.append({"id": identifier, "text": text, "length_codepoints": len(text),
                          "UTF8_sha256": digest(text.encode("utf-8")),
                          "provenance": "GENERATED_GUESS", "language_type": language,
                          "source": "notes/CRIB_ATTACK_PLAN.md exact existing normalized table",
                          "normalization_applied_here": False,
                          "source_instance_ids": []})
    assert [q["id"] for q in found] == ["G%02d" % i for i in range(1, 9)]
    return found


def validate_sources(raw):
    assert digest(raw[REGISTRY]) == REGISTRY_SHA
    assert digest(raw[PACKET]) == PACKET_SHA
    registry = json.loads(raw[REGISTRY])
    packet = json.loads(raw[PACKET])
    origins = json.loads(raw[ORIGINS])
    assert registry["schema"] == "plaintext_alphabet_registry_v1"
    alphabets = registry["alphabets"]
    assert len(alphabets) == 29 and registry["distinct_membership_count"] == 13
    for ordinal, a in enumerate(alphabets, 1):
        assert a["id"] == "P83-%03d" % ordinal
        p = a["characters"]
        assert len(p) == len(set(p)) == a["size"] == MOD
        assert digest(p.encode("utf-8")) == a["UTF8_sha256"]
        assert ["U+%04X" % ord(ch) for ch in p] == a["codepoints"]
    assert packet["schema"] == "sourced_opening_crib_packet_v1"
    assert packet["alphabet_registry_pin"]["sha256"] == REGISTRY_SHA
    source_cribs = packet["cribs"]
    assert len(source_cribs) == 38
    assert len({c["text"] for c in source_cribs}) == 38
    assert len(origins["source_instances"]) == 56
    origin_ids = {q["id"] for q in origins["source_instances"]}
    cribs = []
    for ordinal, c in enumerate(source_cribs, 1):
        assert c["id"] == "SOC%03d" % ordinal
        assert len(c["text"]) == c["length_codepoints"]
        assert digest(c["text"].encode("utf-8")) == c["UTF8_sha256"]
        assert set(c["source_instance_ids"]) <= origin_ids
        eligible = [a["id"] for a in alphabets if all(ch in a["characters"] for ch in c["text"])]
        assert eligible == c["eligible_alphabet_ids"]
        cribs.append({**c, "provenance": "SOURCE"})
    cribs += gen_cribs(raw["notes/CRIB_ATTACK_PLAN.md"].decode("utf-8"))
    assert len(cribs) == 46
    return alphabets, cribs


def assumptions():
    return {
        "cipher": "our exact periodic affine transform over F83",
        "equations": {"encode": "c_t=(a_j*vP(p_t)+b_j) mod83;j=t modL",
                      "decode": "p_t=P[((c_t-b_j)*inverse83(a_j)) mod83]",
                      "identify": "earliest two distinct p values per phase: a=(c_u-c_t)/(p_u-p_t);b=c_t-a*p_t mod83"},
        "key": "all2L coefficients, a_j in1..82 and b_j in0..82; L in1..10",
        "supplied_keyword_keys": 0, "free_cipher_coordinate_entries": 0,
        "cipher_coordinates": "unchanged canonical integer label0..82, no fitted relabeling",
        "plaintext_alphabet": "all29 unchanged fixed registry orders; full characters/codepoints/provenance retained",
        "cribs": "38 unchanged sourced prefixes plus8 exact existing generated FI/EN guesses; no repair/trimming",
        "framing": {"id": FRAME, "direction": "forward", "c0": "ignored preserved metadata",
                    "event0": "c1", "header": "15 plaintext events c1..c15",
                    "body": "c16 onward, event15; same coefficients and clock carried",
                    "reset": "common key and phase0 independently at c1 of every message",
                    "ending": "ordinary single-character affine inverse for every position including singleton/empty",
                    "padding": "none", "spaces_case": "exact fixed P and literal crib characters"},
        "groups": GROUPS,
        "identification": "unseen/single-valued phases stay holes; no enumeration/filling/decoder for partial key",
        "classification": "any phase contradiction=>NOTHING even with holes; else holes=>UNIDENTIFIED; else CRIB_HIT",
        "checks": "all known phase events; repeated-p/different-c contradiction and nonzeroa; all known postbasis affine pairs evaluated",
        "constraint_counts": "postbasis affine checks and repeated-p prechecks overlap, not independent tests; availability and evaluation recorded separately",
        "deduplication": "exact infinite(a,b) coefficient streams by primitive divisor repetition, plus fixedP/model/frame; no shortestfiniteprefix dedup",
        "shared_prefix_limit": "identical labels with same imposed crib/reset repeat constraints, not independent plaintext evidence",
        "structure_limits": "allows adjacent repeats; no universal observed-isomorph,flatness or mod101 guarantee",
        "scope_overlap": "extends prior a_j=1 Vigenere restriction; not historical affine feedback/coordinate/Hill/deck model or family novelty claim",
        "promotion": "crib compatibility alone not SIGNAL; substantive coherent uncribbed FI/EN plus ordinary reencryption required",
        "prior_access": "all9 messages previously exposed; no blinding or heldout claim",
        "prohibited": "no fittedsolver/scorer/null/pvalue/newcrib/alphabet/frame/sourcefetch/oldcodeimport/Tier1review/map",
        "limit": "one bounded Tier1 run; screen negatives apply only to exact tuples",
    }


def fresh_commands(out):
    return ["python %s --root . --input-root . --out results/periodic_affine_FRESH_REGEN --stage prepare" % SOURCE_FILE,
            "python %s --root . --input-root . --out results/periodic_affine_FRESH_REGEN --stage run" % SOURCE_FILE]


def manifest(out):
    generated = out / "generated"
    return [pin(p, p.relative_to(out).as_posix())
            for p in sorted(generated.iterdir()) if p.is_file()]


def prepare(root, input_root, out, schema_correction=False):
    if schema_correction:
        previous = load(out / "INPUTS.json")
        assert load(out / "RESULT.json")["status"] == "READY_NO_EYE_ACCESS"
        raw = {}
        for item in previous["source_inputs"]:
            verify_pin(out / item["snapshot"], item["pin"])
            raw[item["input_path"]] = (out / item["snapshot"]).read_bytes()
        # Preserve the exact original preparation, including its passed controls.
        for name in ["INPUTS.json", "CONTROLS.json", "RESULT.json"]:
            destination = out / "generated" / ("PRE_SCHEMA_" + name)
            assert not destination.exists(), "only the one authorized schema correction"
            destination.write_bytes((out / name).read_bytes())
        original_source = out / "generated/PRE_SCHEMA_EXECUTED_SOURCE.py"
        assert not original_source.exists()
        original_source.write_bytes((out / "generated/EXECUTED_SOURCE.py").read_bytes())
        incident = {
            "stage": "first actual run attempt stopped in canonical schema guard",
            "canonical_file_accessed": True, "canonical_sha256": CANONICAL_SHA,
            "crib_key_computations": 0, "computed_rows": 0,
            "failure": "messages[name] is a record; original guard expected direct numeric list",
            "actual_schema": "dict.messages dict; each entry record['values'] is listint0..82",
            "actual_value_lengths_match_predeclared": LENGTHS,
            "original_source": previous["executed_source"],
            "authorized_correction": "extract record['values']; schema/receipt correction only",
            "equation_menu_crib_alphabet_phase_alias_length_changes": 0,
            "all9_previously_exposed": True, "blindness_claim": False,
            "input_exposure_before_successful_run_source_pin": True,
        }
        save(out / "generated/SCHEMA_ACCESS_INCIDENT.json", incident)
    else:
        assert not out.exists(), "fresh output directory required; no overwrite/rerun"
        raw = {name: (input_root / name).read_bytes() for name in SOURCES}
    alphabets, cribs = validate_sources(raw)
    control = run_controls(alphabets)
    assert control["status"] == "PASS"
    out.mkdir(parents=True, exist_ok=schema_correction)
    generated = out / "generated"
    generated.mkdir(exist_ok=schema_correction)
    (out / ".gitignore").write_bytes(b"generated/\n")
    source_pins = previous["source_inputs"] if schema_correction else []
    if not schema_correction:
        for ordinal, name in enumerate(SOURCES):
            snapshot = "generated/INPUT_%02d_%s" % (ordinal, Path(name).name)
            (out / snapshot).write_bytes(raw[name])
            source_pins.append({"input_path": name, "snapshot": snapshot,
                                "pin": pin(out / snapshot, name)})
    source = (root / SOURCE_FILE).read_bytes()
    (generated / "EXECUTED_SOURCE.py").write_bytes(source)
    save(generated / "ASSUMPTIONS.json", assumptions())
    save(generated / "EXACT_CRIBS.json", cribs)
    save(generated / "FIXED_ALPHABETS.json", alphabets)
    save(out / "CONTROLS.json", control)
    inputs = {
        "schema": "periodic_affine_crib_inputs_v1", "date": "2026-10-11",
        "assumptions": assumptions(), "input_root": str(input_root),
        "source_inputs": source_pins,
        "executed_source": pin(root / SOURCE_FILE, SOURCE_FILE),
        "controls": pin(out / "CONTROLS.json", "CONTROLS.json"),
        "owned_paths": [SOURCE_FILE, out.relative_to(root).as_posix() + "/"],
        "canonical_schema": {"root": "dict.messages dict; each entry record['values'] numeric list", "ordered_aliases": ALIASES,
                             "expected_lengths": LENGTHS, "expected_sha256": CANONICAL_SHA,
                             "read_only_after_controls": True},
        "Eye_access_before_controls": False,
        "original_preparation_Eye_access_before_controls": False,
        "input_exposure_before_successful_run_source_pin": schema_correction,
        "post_original_prepare_source_changes": schema_correction,
        "schema_correction": None if not schema_correction else incident,
        "original_preEye_source": None if not schema_correction else previous["executed_source"],
        "dependencies": {"Python": sys.version, "modules": "standard library only; no oldsource import/execution"},
        "seeds": [], "regeneration": fresh_commands(out),
        "snapshot_regeneration": "Restore exact pinned input files; current mutable ledger bytes may differ later.",
        "all9_previously_exposed": True,
    }
    save(out / "INPUTS.json", inputs)
    save(out / "RESULT.json", {"schema": "periodic_affine_crib_result_v1",
                              "status": "READY_NO_EYE_ACCESS", "controls": control["status"],
                              "executed_source": inputs["executed_source"],
                              "generated_manifest": manifest(out)})
    print(json.dumps({"status": "READY_NO_EYE_ACCESS", "controls": "PASS4/4",
                      "rank_checks": control["all83_phase_rank_checks"],
                      "boundary_checks": control["boundary_checks"],
                      "source": inputs["executed_source"]}, ensure_ascii=False))


def canonical(data):
    parsed = json.loads(data)
    assert isinstance(parsed, dict) and isinstance(parsed["messages"], dict)
    raw = parsed["messages"]
    assert list(raw) == list(ALIASES), "predeclared exact canonical order required"
    messages = {}
    for (name, alias), length in zip(ALIASES.items(), LENGTHS):
        assert isinstance(raw[name], dict) and "values" in raw[name]
        values = raw[name]["values"]
        assert isinstance(values, list) and len(values) == length
        assert all(type(c) is int and 0 <= c < MOD for c in values)
        messages[alias] = values
    return messages


def check_groups(messages):
    records = []
    for g in GROUPS:
        representative = messages[g["messages"][0]]
        pair_lengths = []
        for other_id in g["messages"][1:]:
            other = messages[other_id]
            common = 0
            for x, y in zip(representative[1:], other[1:]):
                if x != y:
                    break
                common += 1
            assert common == g["capacity"]
            pair_lengths.append({"pair": [g["messages"][0], other_id], "from_c1": common})
        records.append({**g, "pairwise_checks": pair_lengths,
                        "independent_plaintext_confirmation": False})
    return records


COUNT_NAMES = [
    "nominal", "unsupported_characters", "shared_window_too_long", "eligible",
    "contradictory_tuples", "unidentified_noncontradictory", "crib_hits",
    "complete_coefficient_sets", "complete_invertible_keys",
    "unidentified_coefficient_phases", "post_identification_checks_available",
    "post_identification_checks_evaluated", "same_plain_prechecks_evaluated",
    "unidentified_equal_checks_available", "unidentified_equal_checks_evaluated",
    "zero_multiplier_phases", "fewer_than_2L_characters",
]


def tally(count, row):
    count["nominal"] += 1
    status = row["status"]
    if status == "CAPACITY_SKIP":
        count["unsupported_characters"] += 1
    elif status == "SHARED_CAPACITY_SKIP":
        count["shared_window_too_long"] += 1
    else:
        count["eligible"] += 1
        count[{"NOTHING": "contradictory_tuples", "UNIDENTIFIED": "unidentified_noncontradictory",
               "CRIB_HIT": "crib_hits"}[status]] += 1
        count["complete_coefficient_sets"] += row["complete_coefficient_set"]
        count["complete_invertible_keys"] += row["complete_invertible_key"]
        count["unidentified_coefficient_phases"] += len(row["holes"])
        for name in ["post_identification_checks_available", "post_identification_checks_evaluated",
                     "same_plain_prechecks_evaluated", "unidentified_equal_checks_available",
                     "unidentified_equal_checks_evaluated"]:
            count[name] += row[name]
        count["zero_multiplier_phases"] += sum(p["a"] == 0 for p in row["phases"])
        count["fewer_than_2L_characters"] += row["crib_length"] < 2 * row["period"]


def row_table(rows):
    lines = ["# Exact periodic affine83 crib tuples", "",
             "One row groups ten periods. N=contradiction, U=unidentified, H=cribhit, S=unsupported character, T=overlength.",
             "Every full coefficient/phase hole/identifying pair/first witness is in manifest-pinned generated/KEY_TRIAL_ROWS.json.",
             "Postbasis columns give available/evaluated affine checks; repeated-p prechecks are additional overlapping comparisons.",
             "Crib compatibility is not SIGNAL; no finite-prefix period deduplication.", "",
             "| P / crib / group | L1..10 | Postbasis available/evaluated | First witness event L1..10 |",
             "|---|---|---|---|"]
    code = {"NOTHING": "N", "UNIDENTIFIED": "U", "CRIB_HIT": "H",
            "CAPACITY_SKIP": "S", "SHARED_CAPACITY_SKIP": "T"}
    for offset in range(0, len(rows), 10):
        batch = rows[offset:offset + 10]
        first = batch[0]
        status = "".join(code[r["status"]] for r in batch)
        checks = ",".join("%s/%s" % (r.get("post_identification_checks_available", "-"),
                                    r.get("post_identification_checks_evaluated", "-")) for r in batch)
        witnesses = ",".join(str(r["first_witness"]["event"]) if r.get("first_witness") else "-"
                             for r in batch)
        lines.append("| %s/%s/%s | %s | %s | %s |" %
                     (first["alphabet_id"], first["crib_id"], first["group"], status, checks, witnesses))
    return "\n".join(lines) + "\n"


def run(root, input_root, out):
    inputs = load(out / "INPUTS.json")
    assert load(out / "RESULT.json")["status"] == "READY_NO_EYE_ACCESS", "only one actual run allowed"
    verify_pin(root / SOURCE_FILE, inputs["executed_source"])
    assert (root / SOURCE_FILE).read_bytes() == (out / "generated/EXECUTED_SOURCE.py").read_bytes()
    verify_pin(out / "CONTROLS.json", inputs["controls"])
    control = load(out / "CONTROLS.json")
    assert control["status"] == "PASS" and control["exact_complete_keys_recovered"] == 4
    raw = {}
    for item in inputs["source_inputs"]:
        path = out / item["snapshot"]
        verify_pin(path, item["pin"])
        raw[item["input_path"]] = path.read_bytes()
    alphabets, cribs = validate_sources(raw)
    assert load(out / "generated/EXACT_CRIBS.json") == cribs
    assert load(out / "generated/FIXED_ALPHABETS.json") == alphabets
    data = (input_root / CANONICAL).read_bytes()  # first Eye access for this task
    assert digest(data) == CANONICAL_SHA
    messages = canonical(data)
    group_checks = check_groups(messages)
    generated = out / "generated"
    (generated / "CANONICAL_MESSAGES.json").write_bytes(data)
    counts = Counter({q: 0 for q in COUNT_NAMES})
    by_provenance = {q: Counter({n: 0 for n in COUNT_NAMES})
                     for q in ("SOURCE", "GENERATED_GUESS")}
    rows, windows, hits = [], [], {}
    for alphabet in alphabets:
        p = alphabet["characters"]
        value = {ch: t for t, ch in enumerate(p)}
        for crib in cribs:
            missing = [{"index": t, "character": ch, "codepoint": "U+%04X" % ord(ch)}
                       for t, ch in enumerate(crib["text"]) if ch not in value]
            for group in GROUPS:
                window_id = "%s/%s/%s" % (alphabet["id"], crib["id"], group["id"])
                cipher = messages[group["messages"][0]][1:1 + len(crib["text"])]
                plain = None if missing else [value[ch] for ch in crib["text"]]
                eligible = not missing and len(crib["text"]) <= group["capacity"]
                if eligible:
                    assert all(messages[mid][1:1 + len(plain)] == cipher for mid in group["messages"])
                    windows.append({"id": window_id, "alphabet_id": alphabet["id"],
                                    "crib_id": crib["id"], "provenance": crib["provenance"],
                                    "group": group["id"], "plain_values": plain,
                                    "cipher_values": cipher, "same_prefix_checks": 3,
                                    "independent_group_evidence": False})
                for period in range(1, 11):
                    common = {"id": window_id + "/L%d" % period,
                              "alphabet_id": alphabet["id"], "crib_id": crib["id"],
                              "provenance": crib["provenance"], "group": group["id"],
                              "period": period, "crib_length": len(crib["text"]), "frame": FRAME}
                    if missing:
                        row = {**common, "status": "CAPACITY_SKIP", "missing_characters": missing,
                               "shared_capacity": group["capacity"], "key": None}
                    elif not eligible:
                        row = {**common, "status": "SHARED_CAPACITY_SKIP", "missing_characters": [],
                               "shared_capacity": group["capacity"], "key": None}
                    else:
                        row = {**common, "window_id": window_id, **analyze(plain, cipher, period)}
                        if row["status"] == "CRIB_HIT":
                            primitive_key = row["primitive_key"]
                            identity = (alphabet["id"], FRAME, tuple(tuple(k) for k in primitive_key))
                            if identity not in hits:
                                hits[identity] = {"id": "KEY%04d" % (len(hits) + 1),
                                                  "alphabet_id": alphabet["id"], "frame": FRAME,
                                                  "complete_key": primitive_key,
                                                  "primitive_period": len(primitive_key), "origins": []}
                            hits[identity]["origins"].append({"tuple_id": row["id"], "period": period,
                                                           "actual_key": row["key"], "crib_id": crib["id"],
                                                           "group": group["id"], "provenance": crib["provenance"]})
                    rows.append(row)
                    tally(counts, row)
                    tally(by_provenance[crib["provenance"]], row)
    assert counts["nominal"] == 29 * 46 * 2 * 10 == len(rows)
    consistent_keys = list(hits.values())
    output = []
    alphabet_by_id = {a["id"]: a for a in alphabets}
    for key_record in consistent_keys:
        p = alphabet_by_id[key_record["alphabet_id"]]["characters"]
        key = key_record["complete_key"]
        for mid, numbers in messages.items():
            values = decode(numbers[1:], key)
            text = "".join(p[v] for v in values)
            from_text = [p.index(ch) for ch in text]
            assert [numbers[0]] + encode(from_text, key) == numbers
            header, body = text[:15], text[15:]
            assert encode([p.index(ch) for ch in header], key) == numbers[1:16]
            assert encode([p.index(ch) for ch in body], key, 15) == numbers[16:]
            assert decode(numbers[16:], key, 15) == values[15:]
            for origin in key_record["origins"]:
                group = next(g for g in GROUPS if g["id"] == origin["group"])
                if mid in group["messages"]:
                    crib = next(c for c in cribs if c["id"] == origin["crib_id"])
                    assert text.startswith(crib["text"])
            output.append({"key_id": key_record["id"], "alphabet_id": key_record["alphabet_id"],
                           "message_id": mid, "metadata_c0": numbers[0],
                           "full_plaintext": text, "header15": header, "body": body,
                           "decoded_characters": len(text), "unread": True,
                           "ordinary_full_fromtext_reencrypted": True,
                           "ordinary_header_fromtext_reencrypted": True,
                           "ordinary_body_fromtext_clock15_reencrypted": True})
    save(generated / "KNOWN_WINDOWS.json", windows, True)
    save(generated / "KEY_TRIAL_ROWS.json", rows, True)
    save(generated / "COMPLETE_CONSISTENT_KEYS.json", consistent_keys)
    save(generated / "FULL_DECODINGS.json", output)
    save(generated / "READ_PACKET.json", {"status": "UNREAD" if output else "NO_COMPLETE_KEY",
                                         "keys": consistent_keys, "outputs": output,
                                         "reading_requirements": "all9 full/header15/body; uncribbed coherence separate from imposed crib"})
    table = row_table(rows).encode("utf-8")
    assert len(table) < 1024 * 1024
    (out / "KEY_TRIAL_ROWS.md").write_bytes(table)
    status = "COMPUTED_UNREAD" if output else "UNCLEAR" if counts["unidentified_noncontradictory"] else "NOTHING"
    counts["deduplicated_consistent_keys"] = len(consistent_keys)
    counts["full_message_decodings"] = len(output)
    counts["decoded_characters"] = sum(q["decoded_characters"] for q in output)
    counts["ordinary_fromtext_full_reencryptions"] = len(output)
    counts["ordinary_fromtext_header_reencryptions"] = len(output)
    counts["ordinary_fromtext_body_reencryptions"] = len(output)
    counts["full_readings"] = counts["header_readings"] = counts["body_readings"] = 0
    counts["unread_full_outputs"] = len(output)
    counts["new_supplied_word_pairs"] = 0
    result = {
        "schema": "periodic_affine_crib_result_v1", "date": "2026-10-11", "status": status,
        "is_SIGNAL": False, "counts": dict(counts),
        "by_provenance": {k: dict(v) for k, v in by_provenance.items()},
        "canonical_messages_pin": pin(generated / "CANONICAL_MESSAGES.json", CANONICAL),
        "executed_source": inputs["executed_source"],
        "source_exactly_matches_executed_snapshot": (root / SOURCE_FILE).read_bytes() == (generated / "EXECUTED_SOURCE.py").read_bytes(),
        "post_prepare_source_changes": False, "aliases_predeclared": True,
        "post_original_prepare_source_changes": inputs["post_original_prepare_source_changes"],
        "input_exposure_before_successful_run_source_pin": inputs["input_exposure_before_successful_run_source_pin"],
        "schema_correction": inputs["schema_correction"],
        "original_preEye_source": inputs["original_preEye_source"],
        "group_checks": group_checks, "assumptions": assumptions(),
        "all_fixed_inputs_retained": {"alphabets": 29, "sourced_cribs": 38, "generated_existing_cribs": 8,
                                      "source_instances": 56, "G03_G04_trimmed": False},
        "reading": "pending root-delegated actual reading" if output else "no full output exists; zero reading credit",
        "limits": ["Any contradiction rejects only that exact P/crib/period/frame tuple, even with other coefficient holes.",
                   "Unidentified coefficients are not excluded, filled or treated as a decoder.",
                   "Complete crib compatibility is not readable uncribbed plaintext or independent shared-prefix evidence.",
                   "All known extra checks evaluated; repeated-p prechecks overlap affine checks.",
                   "No universal no-repeat/isomorph/mod101 or cipher authorship/novelty claim."],
        "generated_manifest": manifest(out), "regeneration": inputs["regeneration"],
    }
    save(out / "RESULT.json", result)
    assert all((out / n).stat().st_size < 1024 * 1024
               for n in ["INPUTS.json", "CONTROLS.json", "RESULT.json", "KEY_TRIAL_ROWS.md"])
    print(json.dumps({"status": status, "counts": dict(counts),
                      "by_provenance": result["by_provenance"], "source": inputs["executed_source"]}, ensure_ascii=False))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", default=".")
    parser.add_argument("--input-root", default=".")
    parser.add_argument("--out", default=DEFAULT_OUT)
    parser.add_argument("--stage", required=True, choices=["prepare", "schema-reprepare", "run"])
    args = parser.parse_args()
    root = Path(args.root).resolve()
    input_root = Path(args.input_root).resolve()
    out = (root / args.out).resolve()
    assert out.is_relative_to(root / "results")
    if args.stage in ("prepare", "schema-reprepare"):
        prepare(root, input_root, out, args.stage == "schema-reprepare")
    else:
        run(root, input_root, out)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
