"""Independent finite-group and full-deck audit of affine_action_probe.

Does not import or modify the probed implementation.  Exhaustive affine
maps check the finite certificate theorems; separately materialized decks
reproduce its two deterministic controls and replay them through the complete
affine GAK decoder.  No coordinate candidate is called a plaintext decoder.
"""
from __future__ import annotations

from collections import Counter
import hashlib
import json
from pathlib import Path
import random

from affine_gak import decrypt_labels, encrypt_labels

ROOT = Path(__file__).resolve().parents[1]


def exhaustive_field(modulus):
    signatures = set()
    categories = Counter()
    orbit_lengths = Counter()
    widened_cases = 0
    bits = modulus.bit_length()
    maximum = (modulus - 1) ** 2 + modulus - 1
    assert maximum < 1 << (2 * bits)
    for a in range(1, modulus):
        for b in range(modulus):
            mapping = [(a * x + b) % modulus for x in range(modulus)]
            assert len(set(mapping)) == modulus
            signature = (mapping[0], mapping[1])
            assert signature not in signatures
            signatures.add(signature)
            fixed = sum(x == y for x, y in enumerate(mapping))
            if a == 1:
                assert fixed == (modulus if b == 0 else 0)
                categories["identity" if b == 0 else "nonidentity_translation"] += 1
            else:
                assert fixed == 1
                categories["nontranslation"] += 1
            unseen = set(range(modulus))
            lengths = []
            while unseen:
                start = min(unseen)
                x, length = start, 0
                while x in unseen:
                    unseen.remove(x)
                    length += 1
                    x = mapping[x]
                assert x == start
                if length > 1:
                    lengths.append(length)
            assert len(set(lengths)) <= 1
            for length in set(lengths):
                assert length == modulus or (modulus - 1) % length == 0
                orbit_lengths[str(length)] += 1
            # Simulate the widened, unsigned BV product before URem.  The
            # overflow-free packed expression must equal ordinary integers.
            mask = (1 << (2 * bits)) - 1
            for x in range(modulus):
                assert ((a * x + b) & mask) == a * x + b
                widened_cases += 1
    return {"modulus": modulus, "all_affine_permutations": len(signatures),
            "two_point_images_uniquely_determine_map": True,
            "two_fixed_points_force_identity": True,
            "translation_with_fixed_point_is_identity": True,
            "all_nontrivial_orbits_have_same_length": True,
            "orbit_length_q_or_divides_q_minus_1": True,
            "map_categories": dict(sorted(categories.items())),
            "nontrivial_orbit_lengths_by_map": dict(sorted(orbit_lengths.items(), key=lambda x: int(x[0]))),
            "bv_value_bits": bits, "bv_product_bits": 2 * bits,
            "maximum_product_plus_offset": maximum,
            "overflow_free_product_cases": widened_cases}


def partial_maps(sequences, specs):
    result = []
    for spec in specs:
        an, ai = spec["reference"]
        bn, bi = spec["other"]
        mapping = {}
        for k in range(spec["length"]):
            a, b = sequences[an][ai + k], sequences[bn][bi + k]
            assert a not in mapping or mapping[a] == b
            mapping[a] = b
        assert len(set(mapping.values())) == len(mapping)
        result.append(mapping)
    return result


def validate_coordinate_candidate(sequences, specs, coordinates, modulus):
    assert len(coordinates) == 83 and len(set(coordinates)) == 83
    assert all(0 <= x < modulus for x in coordinates)
    coefficients = []
    for mapping in partial_maps(sequences, specs):
        first, second = list(mapping)[:2]
        a = ((coordinates[mapping[second]] - coordinates[mapping[first]]) *
             pow((coordinates[second] - coordinates[first]) % modulus, -1, modulus)) % modulus
        b = (coordinates[mapping[first]] - a * coordinates[first]) % modulus
        assert a != 0
        assert all((a * coordinates[x] + b - coordinates[y]) % modulus == 0
                   for x, y in mapping.items())
        coefficients.append([a, b])
    return coefficients


def apply_word(maps, word, initial):
    current, path = initial, [initial]
    for signed in word:
        mapping = maps[abs(signed) - 1]
        if signed < 0:
            mapping = {b: a for a, b in mapping.items()}
        assert current in mapping
        current = mapping[current]
        path.append(current)
    return path


def verify_reported_certificate(maps, audit):
    cert = audit["certificate"]
    if cert is None:
        assert not audit["conditional_exclusion"]
        return "No certificate reported; bounded non-exclusion only"
    assert audit["conditional_exclusion"]
    if "word" in cert:
        for path in cert["paths"]:
            assert apply_word(maps, cert["word"], path[0]) == path
    else:
        for word, paths in zip(cert["words"], cert["paths"]):
            for path in paths:
                assert apply_word(maps, word, path[0]) == path
    kind = cert["type"]
    if kind == "two_fixed_points_and_moved_point":
        a, b, c = cert["paths"]
        assert a[0] != b[0] and a[0] == a[-1] and b[0] == b[-1] and c[0] != c[-1]
    elif kind == "translation_fixes_one_and_moves_another":
        sums = [0] * len(maps)
        for action in cert["word"]:
            sums[abs(action) - 1] += 1 if action > 0 else -1
        assert not any(sums)
        a, b = cert["paths"]
        assert a[0] == a[-1] and b[0] != b[-1]
    elif kind in ("impossible_affine_orbit_length", "different_nontrivial_orbit_lengths"):
        cycles = [cert["cycle"]] if "cycle" in cert else cert["cycles"]
        for cycle in cycles:
            assert len(set(cycle)) == len(cycle) > 1
            for i, x in enumerate(cycle):
                assert apply_word(maps, cert["word"], x)[-1] == cycle[(i + 1) % len(cycle)]
        if kind == "impossible_affine_orbit_length":
            length = len(cycles[0])
            assert length != audit["modulus"] and (audit["modulus"] - 1) % length
        else:
            assert len({len(c) for c in cycles}) > 1
    else:
        assert kind == "same_two_points_disagree_on_third"
        first, second = cert["paths"]
        assert first[0][0] != first[1][0]
        assert all(first[i][0] == second[i][0] and first[i][-1] == second[i][-1] for i in (0, 1))
        assert first[2][0] == second[2][0] and first[2][-1] != second[2][-1]
    return "Certificate paths and affine-group contradiction independently verified"


def verify_tiny_control(control):
    cert = control["certificate"]
    pieces = [(cert["word"], cert["paths"])] if "word" in cert else list(zip(cert["words"], cert["paths"]))
    count = max(abs(a) for word, _ in pieces for a in word)
    maps = [{} for _ in range(count)]
    for word, paths in pieces:
        for path in paths:
            assert len(path) == len(word) + 1
            for i, signed in enumerate(word):
                a, b = path[i:i + 2]
                if signed < 0:
                    a, b = b, a
                mapping = maps[abs(signed) - 1]
                assert a not in mapping or mapping[a] == b
                mapping[a] = b
    assert all(len(set(mapping.values())) == len(mapping) for mapping in maps)
    assert verify_reported_certificate(maps, {"modulus": control["modulus"],
                                              "conditional_exclusion": True, "certificate": cert})
    return True


def reconstruct_control(sequences, specs, record):
    modulus, seed = record["modulus"], record["seed"]
    rng = random.Random(seed)
    events = [(n, i) for n, seq in sequences.items() for i in range(len(seq))]
    parent = {e: e for e in events}
    def root(e):
        while parent[e] != e:
            parent[e] = parent[parent[e]]
            e = parent[e]
        return e
    for spec in specs:
        an, ai = spec["reference"]
        bn, bi = spec["other"]
        for k in range(spec["length"]):
            parent[root((an, ai + k))] = root((bn, bi + k))
    roots = {e: root(e) for e in events}
    assigned = {r: rng.randrange(26) for r in dict.fromkeys(roots.values())}
    plaintext = {n: [assigned[roots[(n, i)]] for i in range(len(seq))] for n, seq in sequences.items()}
    if modulus == 83:
        top = 0
        locations = rng.sample(list(range(1, modulus)), 26)
        actions = [(rng.randrange(1, modulus), r) for r in locations]
    else:
        top = 1
        squares = sorted({x * x % modulus for x in range(1, modulus)})
        choices = rng.sample([a for a in squares if a != 1], 26)
        actions = [(a, 0) for a in choices]
    assert [list(a) for a in actions] == record["true_actions"]
    assert top == record["initial_top"]
    physical = {}
    for name, plain in plaintext.items():
        deck, out = list(range(modulus)), []
        for p in plain:
            a, b = actions[p]
            # Stored calibration coefficients describe the inverse action.
            deck = [deck[(a * x + b) % modulus] for x in range(modulus)]
            out.append(deck[top])
        physical[name] = out
    observed = sorted({x for seq in physical.values() for x in seq})
    rng.shuffle(observed)
    remaining = [x for x in range(modulus) if x not in observed]
    rng.shuffle(remaining)
    coordinates = observed + remaining[:83 - len(observed)]
    scale = pow((coordinates[1] - coordinates[0]) % modulus, -1, modulus)
    shift = -scale * coordinates[0] % modulus
    normalized = [(scale * x + shift) % modulus for x in coordinates]
    assert normalized == record["true_normalized_coordinates"]
    lookup = {x: label for label, x in enumerate(coordinates)}
    ciphertext = {n: [lookup[x] for x in seq] for n, seq in physical.items()}
    affine_windows = validate_coordinate_candidate(ciphertext, specs, normalized, modulus)
    actual_actions = {}
    for p, (a, b) in enumerate(actions):
        actual_a = pow(a, -1, modulus)
        selector = ((a - 1) * top + b) % modulus
        assert selector != 0
        actual_actions[str(p)] = {"a": actual_a, "r": selector, "b": -actual_a * selector % modulus}
    relative_coordinates = [(x - top) % modulus for x in coordinates]
    key = {"modulus": modulus, "label_coordinates": relative_coordinates,
           "initial_top_coordinate": 0, "actions": actual_actions}
    for name, seq in ciphertext.items():
        plain = list(map(str, plaintext[name]))
        assert encrypt_labels(plain, actual_actions, relative_coordinates, modulus) == seq
        assert decrypt_labels(seq, key) == plain
    return {"modulus": modulus, "seed": seed, "messages_replayed": len(ciphertext),
            "symbols_replayed": sum(map(len, ciphertext.values())),
            "observed_labels": len(observed), "materialized_deck_replay": True,
            "stored_coefficients_are_inverse_physical_actions": True,
            "complete_affine_gak_compatibility_verified": True,
            "normalized_map_reproduced_exactly": True,
            "all_conditional_affine_windows_verified": True,
            "window_coefficients": affine_windows,
            "calibration_limit": "Generic affine actions for 83; square-subgroup-only and 50 observed labels for 101; no unknown-map recovery calibration."}


def main():
    report_path = ROOT / "results/affine_action_probe.json"
    report = json.loads(report_path.read_text("utf-8"))
    corpus_path = ROOT / "data/derived/messages.json"
    data = json.loads(corpus_path.read_text("utf-8"))["messages"]
    sequences = {n: m["values"] for n, m in data.items()}
    specs = report["conditional_specs"]
    maps = partial_maps(sequences, specs)
    assert [len(m) for m in maps] == report["partial_map_sizes"]
    result = {"status": "INDEPENDENT AFFINE ACTION FORMULATION AUDIT; no Eye coordinate map or plaintext",
              "corpus_sha256": hashlib.sha256(corpus_path.read_bytes()).hexdigest(),
              "affine_action_probe_sha256": hashlib.sha256(report_path.read_bytes()).hexdigest(),
              "field_theorems": [exhaustive_field(q) for q in (83, 101)],
              "conditional_partial_maps_rebuilt": len(maps),
              "reported_finite_certificates": [verify_reported_certificate(maps, a) for a in report["finite_audits"]],
              "tiny_reported_certificate_controls_verified": sum(verify_tiny_control(c) for c in report["certificate_verifier_controls"]),
              "materialized_control_replays": [reconstruct_control(sequences, specs, c) for c in report["planted_controls"]],
              "smt_formulation_review": {"coordinate_injectivity": "83 bounded distinct variables in F83/F101; valid",
                                         "gauge": "Two distinct unknown physical coordinates can be normalized to 0/1 by a global affine transform; initial top must remain unconstrained",
                                         "products": "ZeroExt from 7 to 14 before multiply/add and URem14; exact maximum 10100 below 16384",
                                         "aliases": "Two agreeing points force equal affine maps; two fixed points force identity. Valid derived background constraints",
                                         "core_limit": "Tracked-window UNSAT cores are relative to all derived alias/identity background proofs; not standalone minimal-subset certificates"},
              "limits": ["Partial map signatures deduplicate formal words; different exponent histories can be lost. Passing the bounded word search is incomplete.",
                         "Independent per-window maps are necessary conditions, weaker than a common action codebook and actual state evolution.",
                         "Coordinate SAT would require direct replay of every window but would not constitute an Eye action key or decoder.",
                         "No legitimate Eye plaintext supervision exists in this audit; no arbitrary code classes are fed to action recovery."]}
    output = ROOT / "results/affine_action_verify.json"
    output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({"exhaustive_affine_maps": sum(f["all_affine_permutations"] for f in result["field_theorems"]),
                      "partial_maps": len(maps), "control_replays": [r["complete_affine_gak_compatibility_verified"] for r in result["materialized_control_replays"]]}))


if __name__ == "__main__":
    main()
