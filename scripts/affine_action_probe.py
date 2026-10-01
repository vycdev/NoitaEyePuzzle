"""Conditional shared-coordinate affine window probe; never a plaintext.

The physical coordinate map is unknown and injective. It is not replaced
by an identity deck through an arbitrary permutation gauge. The only valid
normalization here is a global affine change of the coordinate field.
"""
from __future__ import annotations

from collections import defaultdict, deque
from itertools import combinations
from pathlib import Path
import argparse
import hashlib
import json
import random
import sys
import tempfile
import time

ROOT = Path(__file__).resolve().parents[1]


def load_contexts():
    seqs = {n: m["values"] for n, m in json.loads((ROOT / "data/derived/messages.json").read_text("utf-8"))["messages"].items()}
    source = json.loads((ROOT / "results/nonlinear_feedback.json").read_text("utf-8"))
    families = source["registered_contexts"]
    specs = []
    for family, windows in families.items():
        first = windows[0]
        for window in windows[1:]:
            specs.append({"family": family, "reference": [first["message"], first["start"]],
                          "other": [window["message"], window["start"]], "length": len(first["values"])})
        for window in windows:
            n, start = window["message"], window["start"]
            assert seqs[n][start:start+len(window["values"])] == window["values"]
    return seqs, specs


def partial_maps(seqs, specs):
    out = []
    for index, spec in enumerate(specs):
        an, ai = spec["reference"]
        bn, bi = spec["other"]
        mapping = {}
        for relative in range(spec["length"]):
            a, b = seqs[an][ai+relative], seqs[bn][bi+relative]
            assert a not in mapping or mapping[a] == b
            mapping[a] = b
        assert len(set(mapping.values())) == len(mapping)
        out.append({"id": index, "spec": spec, "mapping": mapping})
    return out


def apply_word(maps, word, start):
    value = start
    path = [value]
    for action in word:
        index = abs(action)-1
        mapping = maps[index]["mapping"]
        if action < 0:
            mapping = {b: a for a, b in mapping.items()}
        if value not in mapping:
            return None
        value = mapping[value]
        path.append(value)
    return path


def known_cycles(mapping):
    cycles, seen = [], set()
    for start in sorted(mapping):
        if start in seen:
            continue
        path, at = [], {}
        current = start
        while current in mapping and current not in at:
            at[current] = len(path)
            path.append(current)
            current = mapping[current]
        seen.update(path)
        if current in at:
            cycle = path[at[current]:]
            cycles.append(cycle)
    return cycles


def finite_certificate(maps, word, mapping, modulus):
    fixed = [a for a, b in mapping.items() if a == b]
    moved = [a for a, b in mapping.items() if a != b]
    counts = [0] * len(maps)
    for action in word:
        counts[abs(action)-1] += 1 if action > 0 else -1
    if len(fixed) >= 2 and moved:
        labels = fixed[:2]+moved[:1]
        return {"type": "two_fixed_points_and_moved_point", "word": list(word),
                "paths": [apply_word(maps, word, x) for x in labels]}
    if not any(counts) and fixed and moved:
        return {"type": "translation_fixes_one_and_moves_another", "word": list(word),
                "paths": [apply_word(maps, word, x) for x in [fixed[0], moved[0]]],
                "generator_exponent_sums": counts}
    cycles = [cycle for cycle in known_cycles(mapping) if len(cycle) > 1]
    for cycle in cycles:
        if len(cycle) != modulus and (modulus-1) % len(cycle):
            return {"type": "impossible_affine_orbit_length", "word": list(word),
                    "cycle": cycle, "cycle_length": len(cycle), "modulus": modulus,
                    "paths": [apply_word(maps, word, x) for x in cycle]}
    if len({len(cycle) for cycle in cycles}) > 1:
        return {"type": "different_nontrivial_orbit_lengths", "word": list(word),
                "cycles": cycles, "modulus": modulus,
                "paths": [apply_word(maps, word, x) for cycle in cycles for x in cycle]}
    return None


def bounded_word_search(maps, modulus, max_depth=6, max_records=20000):
    operators = []
    for entry in maps:
        mapping = entry["mapping"]
        # Two fixed observed points already force identity; it adds no word.
        if all(a == b for a, b in mapping.items()):
            continue
        operators.append((entry["id"]+1, mapping))
        operators.append((-(entry["id"]+1), {b: a for a, b in mapping.items()}))
    records, signatures, agreeing_pairs = [], {}, defaultdict(list)
    todo = deque()
    tested = 0
    deepest = 0
    def register(word, mapping):
        nonlocal tested, deepest
        tested += 1
        deepest = max(deepest, len(word))
        cert = finite_certificate(maps, word, mapping, modulus)
        if cert:
            return cert
        signature = tuple(sorted(mapping.items()))
        if signature in signatures:
            return None
        # Equal action on two distinct unknown coordinates determines its
        # affine coefficients; disagreement on a third is then impossible.
        peers = set()
        keys = list(combinations(signature, 2))
        for key in keys:
            peers.update(agreeing_pairs[key])
        for peer in peers:
            old_word, old_map = records[peer]
            conflicts = [x for x in mapping if x in old_map and mapping[x] != old_map[x]]
            if conflicts:
                shared = [x for x in mapping if x in old_map and mapping[x] == old_map[x]]
                assert len(shared) >= 2
                labels = shared[:2]+conflicts[:1]
                return {"type": "same_two_points_disagree_on_third", "words": [list(old_word), list(word)],
                        "paths": [[apply_word(maps, w, x) for x in labels] for w in [old_word, word]]}
        index = len(records)
        records.append((word, mapping))
        signatures[signature] = index
        for key in keys:
            agreeing_pairs[key].append(index)
        todo.append(index)
        return None
    certificate = None
    for action, mapping in operators:
        certificate = register((action,), mapping)
        if certificate:
            break
    while todo and not certificate and len(records) < max_records:
        word, mapping = records[todo.popleft()]
        if len(word) >= max_depth:
            continue
        for action, outer in operators:
            if action == -word[-1]:
                continue
            composed = {a: outer[b] for a, b in mapping.items() if b in outer}
            if len(composed) < 2:
                continue
            certificate = register(word+(action,), composed)
            if certificate or len(records) >= max_records:
                break
    return {"modulus": modulus, "max_depth": max_depth, "max_records": max_records,
            "partial_words_tested": tested, "distinct_partial_maps": len(records),
            "deepest_word_tested": deepest, "record_cap_reached": len(records) >= max_records,
            "conditional_exclusion": certificate is not None, "certificate": certificate,
            "pass_scope": "No certificate in this bounded search is not proof of affine extendability."}


def verify_finite_certificate(maps, result):
    cert = result["certificate"]
    if cert is None:
        return True
    if "word" in cert:
        word = cert["word"]
        for path in cert["paths"]:
            assert path == apply_word(maps, word, path[0])
    else:
        for word, paths in zip(cert["words"], cert["paths"]):
            for path in paths:
                assert path == apply_word(maps, word, path[0])
    kind = cert["type"]
    if kind == "two_fixed_points_and_moved_point":
        a, b, c = cert["paths"]
        assert a[0] != b[0] and a[0] == a[-1] and b[0] == b[-1] and c[0] != c[-1]
    elif kind == "translation_fixes_one_and_moves_another":
        sums = [0] * len(maps)
        for action in cert["word"]:
            sums[abs(action)-1] += 1 if action > 0 else -1
        assert not any(sums)
        a, b = cert["paths"]
        assert a[0] == a[-1] and b[0] != b[-1]
    elif kind == "impossible_affine_orbit_length":
        cycle = cert["cycle"]
        assert len(cycle) > 1 and len(set(cycle)) == len(cycle)
        for i, x in enumerate(cycle):
            assert apply_word(maps, cert["word"], x)[-1] == cycle[(i+1) % len(cycle)]
        assert len(cycle) != result["modulus"] and (result["modulus"]-1) % len(cycle)
    elif kind == "different_nontrivial_orbit_lengths":
        assert len({len(c) for c in cert["cycles"]}) > 1
        for cycle in cert["cycles"]:
            for i, x in enumerate(cycle):
                assert apply_word(maps, cert["word"], x)[-1] == cycle[(i+1) % len(cycle)]
    else:
        assert kind == "same_two_points_disagree_on_third"
        a, b = cert["paths"]
        assert a[0][0] != a[1][0]
        assert a[0][0] == b[0][0] and a[1][0] == b[1][0]
        assert a[0][-1] == b[0][-1] and a[1][-1] == b[1][-1]
        assert a[2][0] == b[2][0] and a[2][-1] != b[2][-1]
    return True


def certificate_controls(modulus):
    """Small impossible partial actions exercise each signed path verifier."""
    def entries(mappings):
        return [{"id": i, "mapping": mapping} for i, mapping in enumerate(mappings)]
    examples = [
        ("two_fixed_points_and_moved_point", entries([{0: 0, 1: 1, 2: 3}]), (1,)),
        ("impossible_affine_orbit_length", entries([{0: 1, 1: 2, 2: 0}]), (1,)),
        ("translation_fixes_one_and_moves_another",
         entries([{0: 1, 1: 0, 2: 2, 3: 3}, {0: 0, 1: 2, 2: 1, 3: 3}]),
         (1, 2, -1, -2)),
    ]
    other_length = 41 if modulus == 83 else 4
    cycle_map = {0: 1, 1: 0}
    cycle_map.update({i: 2+(i-1) % other_length for i in range(2, 2+other_length)})
    examples.append(("different_nontrivial_orbit_lengths", entries([cycle_map]), (1,)))
    controls = []
    for expected, maps, word in examples:
        mapping = {x: path[-1] for x in maps[0]["mapping"]
                   if (path := apply_word(maps, word, x)) is not None}
        certificate = finite_certificate(maps, word, mapping, modulus)
        assert certificate["type"] == expected
        result = {"modulus": modulus, "certificate": certificate}
        assert verify_finite_certificate(maps, result)
        controls.append(result)
    maps = entries([{0: 3, 1: 4, 2: 5}, {0: 3, 1: 4, 2: 6}])
    result = bounded_word_search(maps, modulus)
    assert result["certificate"]["type"] == "same_two_points_disagree_on_third"
    assert verify_finite_certificate(maps, result)
    controls.append({"modulus": modulus, "certificate": result["certificate"]})
    return controls


def affine_coefficients(coords, entry, modulus):
    mapping = entry["mapping"]
    a, b = list(mapping)[:2]
    multiplier = (coords[mapping[b]]-coords[mapping[a]]) * pow((coords[b]-coords[a]) % modulus, -1, modulus) % modulus
    offset = (coords[mapping[a]]-multiplier*coords[a]) % modulus
    assert multiplier
    assert all((multiplier*coords[x]+offset-coords[y]) % modulus == 0 for x, y in mapping.items())
    return [multiplier, offset]


def action_plant(seqs, specs, modulus, seed):
    """True affine action cipher with Eye event lengths/correspondence graph."""
    rng = random.Random(seed)
    events = [(n, i) for n, s in seqs.items() for i in range(len(s))]
    parent = {event: event for event in events}
    def find(event):
        if parent[event] != event:
            parent[event] = find(parent[event])
        return parent[event]
    for spec in specs:
        an, ai = spec["reference"]
        bn, bi = spec["other"]
        for k in range(spec["length"]):
            parent[find((an, ai+k))] = find((bn, bi+k))
    classes = {event: find(event) for event in events}
    assigned = {root: rng.randrange(26) for root in dict.fromkeys(classes.values())}
    plaintext = {n: [assigned[classes[(n, i)]] for i in range(len(s))] for n, s in seqs.items()}
    if modulus == 83:
        top = 0
        locations = rng.sample(list(range(1, modulus)), 26)
        actions = [(rng.randrange(1, modulus), r) for r in locations]
        subgroup_note = "general affine actions; nonzero distinct displacement from top0"
    else:
        top = 1
        squares = sorted({a*a % modulus for a in range(1, modulus)})
        choices = rng.sample([a for a in squares if a != 1], 26)
        actions = [(a, 0) for a in choices]
        subgroup_note = "multiplicative square-subgroup actions to keep observed labels within83; not generic affine calibration"
    physical, states = {}, {}
    for n, plain in plaintext.items():
        slope, offset = 1, 0
        output, before = [], []
        for letter in plain:
            a, b = actions[letter]
            before.append([slope, offset])
            output.append((slope*(a*top+b)+offset) % modulus)
            slope, offset = slope*a % modulus, (slope*b+offset) % modulus
        physical[n], states[n] = output, before
    observed = sorted({x for seq in physical.values() for x in seq})
    assert len(observed) <= 83
    rng.shuffle(observed)
    remaining = [x for x in range(modulus) if x not in observed]
    rng.shuffle(remaining)
    coords = observed+remaining[:83-len(observed)]
    inverse = {coordinate: label for label, coordinate in enumerate(coords)}
    cipher = {n: [inverse[x] for x in seq] for n, seq in physical.items()}
    maps = partial_maps(cipher, specs)
    coefficients = [affine_coefficients(coords, entry, modulus) for entry in maps]
    for entry, (a, b) in zip(maps, coefficients):
        spec = entry["spec"]
        an, ai = spec["reference"]
        bn, bi = spec["other"]
        sa, oa = states[an][ai]
        sb, ob = states[bn][bi]
        expected_a = sb*pow(sa, -1, modulus) % modulus
        expected_b = (ob-expected_a*oa) % modulus
        assert [a, b] == [expected_a, expected_b]
    alpha = pow((coords[1]-coords[0]) % modulus, -1, modulus)
    beta = -alpha*coords[0] % modulus
    normalized = [(alpha*x+beta) % modulus for x in coords]
    assert normalized[:2] == [0, 1] and len(set(normalized)) == len(normalized)
    for entry in maps:
        affine_coefficients(normalized, entry, modulus)
    return {"modulus": modulus, "seed": seed, "observed_label_count": len(observed),
            "total_label_coordinates": len(coords), "matched_event_lengths": True,
            "matched_plaintext_correspondence_graph": True, "true_coordinate_map_verified": True,
            "global_affine_gauge_verified": True, "action_scope": subgroup_note,
            "true_actions": actions, "initial_top": top, "true_normalized_coordinates": normalized,
            "ciphertext": cipher}


def action_aliases(maps):
    """Two agreeing points prove equal affine actions, without choosing x."""
    parent = list(range(len(maps)))
    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i
    anchors = []
    for a, b in combinations(range(len(maps)), 2):
        ma, mb = maps[a]["mapping"], maps[b]["mapping"]
        common = [x for x in ma if x in mb and ma[x] == mb[x]]
        if len(common) >= 2:
            parent[find(b)] = find(a)
            anchors.append({"actions": [a, b], "agreeing_pairs": [[x, ma[x]] for x in common[:2]]})
    groups = defaultdict(list)
    for i in range(len(maps)):
        groups[find(i)].append(i)
    identity, identity_proofs = [], []
    for root, indices in groups.items():
        for i in indices:
            fixed = [a for a, b in maps[i]["mapping"].items() if a == b]
            if len(fixed) >= 2:
                identity.append(root)
                identity_proofs.append({"root": root, "action": i, "fixed_labels": fixed[:2]})
                break
    return {"root_by_action": [find(i) for i in range(len(maps))],
            "groups": {str(k): v for k, v in groups.items()}, "identity_roots": identity,
            "two_point_proofs": anchors, "identity_two_point_proofs": identity_proofs}


def normalize_coordinates(coords, anchors, modulus):
    a, b = anchors
    scale = pow((coords[b]-coords[a]) % modulus, -1, modulus)
    shift = -scale*coords[a] % modulus
    return [(scale*x+shift) % modulus for x in coords]


def smt_probe(seqs, specs, modulus, timeout_ms, encoding, solver_path=None,
              known_coordinates=None):
    """Exact finite constraints. A timeout remains unknown, never exclusion."""
    sys.path.insert(0, solver_path or str(Path(tempfile.gettempdir()) / "noita_holdswap_z3"))
    import z3
    if not hasattr(z3, "Solver"):
        raise RuntimeError("Existing isolated Z3 package is unreadable under this execution identity; use an accessible --solver-path.")
    maps = partial_maps(seqs, specs)
    aliases = action_aliases(maps)
    largest = max(maps, key=lambda m: len(m["mapping"]))
    anchors = list(largest["mapping"])[:2]
    started = time.perf_counter()
    if encoding == "bv":
        bits = modulus.bit_length()
        wide = 2*bits
        assert (modulus-1)**2+(modulus-1) < 2**wide
        coords = [z3.BitVec(f"x_{i}", bits) for i in range(83)]
        mult = {root: z3.BitVec(f"a_{root}", bits) for root in set(aliases["root_by_action"])}
        offsets = {root: z3.BitVec(f"b_{root}", bits) for root in mult}
        solver = z3.SolverFor("QF_BV")
        bound = lambda value: z3.ULT(value, z3.BitVecVal(modulus, bits))
        field_equation = lambda a, b, source, target: z3.URem(
            z3.ZeroExt(bits, a)*z3.ZeroExt(bits, source)+z3.ZeroExt(bits, b),
            z3.BitVecVal(modulus, wide)) == z3.ZeroExt(bits, target)
    else:
        coords = [z3.Int(f"x_{i}") for i in range(83)]
        mult = {root: z3.Int(f"a_{root}") for root in set(aliases["root_by_action"])}
        offsets = {root: z3.Int(f"b_{root}") for root in mult}
        solver = z3.SolverFor("QF_NIA")
        bound = lambda value: z3.And(0 <= value, value < modulus)
        field_equation = lambda a, b, source, target: (a*source+b) % modulus == target
    solver.set(timeout=timeout_ms, random_seed=8310101)
    solver.add(*(bound(x) for x in coords))
    solver.add(z3.Distinct(*coords))
    solver.add(coords[anchors[0]] == 0, coords[anchors[1]] == 1)
    for root in mult:
        solver.add(bound(mult[root]), mult[root] != 0, bound(offsets[root]))
        if root in aliases["identity_roots"]:
            solver.add(mult[root] == 1, offsets[root] == 0)
    if known_coordinates is not None:
        known_coordinates = normalize_coordinates(known_coordinates, anchors, modulus)
        solver.add(*(x == value for x, value in zip(coords, known_coordinates)))
    for index, entry in enumerate(maps):
        root = aliases["root_by_action"][index]
        equations = [field_equation(mult[root], offsets[root], coords[a], coords[b])
                     for a, b in entry["mapping"].items()]
        solver.assert_and_track(z3.And(*equations), z3.Bool(f"window_{index}"))
    outcome = solver.check()
    result = {"outcome": str(outcome), "modulus": modulus, "timeout_ms": timeout_ms,
              "encoding": encoding, "solver_version": z3.get_version_string(),
              "coordinate_variables": 83, "affine_action_variable_pairs": len(mult),
              "normalization_labels": anchors,
              "fixed_coordinate_positive": known_coordinates is not None,
              "action_aliases": aliases,
              "elapsed_seconds": round(time.perf_counter()-started, 4)}
    if outcome == z3.unknown:
        result["reason"] = solver.reason_unknown()
    elif outcome == z3.unsat:
        result["unsat_core_windows"] = [str(x) for x in solver.unsat_core()]
    else:
        model = solver.model()
        fitted = [model.eval(x).as_long() for x in coords]
        assert len(set(fitted)) == 83 and all(0 <= x < modulus for x in fitted)
        assert [fitted[x] for x in anchors] == [0, 1]
        actions = [affine_coefficients(fitted, entry, modulus) for entry in maps]
        result.update(coordinate_map=fitted, affine_actions=actions,
                      all_registered_correspondences_replayed=True,
                      scope="Necessary-coordinate candidate only; no action update or plaintext recovered.")
    return result


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--max-depth", type=int, default=6)
    parser.add_argument("--max-records", type=int, default=20000)
    parser.add_argument("--solver-case", choices=("eye83", "eye101", "plant83", "plant101"))
    parser.add_argument("--timeout-ms", type=int, default=30000)
    parser.add_argument("--encoding", choices=("bv", "int"), default="bv")
    parser.add_argument("--solver-path")
    parser.add_argument("--fix-planted-coordinates", action="store_true")
    args = parser.parse_args()
    started = time.perf_counter()
    seqs, specs = load_contexts()
    if args.solver_case:
        modulus = 101 if args.solver_case.endswith("101") else 83
        known = None
        if args.solver_case.startswith("plant"):
            plant = action_plant(seqs, specs, modulus, 8310100+modulus)
            seqs = plant["ciphertext"]
            if args.fix_planted_coordinates:
                known = plant["true_normalized_coordinates"]
        else:
            assert not args.fix_planted_coordinates
        result = smt_probe(seqs, specs, modulus, args.timeout_ms, args.encoding, args.solver_path, known)
        result["case"] = args.solver_case
        # Solver telemetry is isolated from deterministic repository output.
        evidence_dir = Path(tempfile.gettempdir()) / "noita_affine_action_probe"
        evidence_dir.mkdir(exist_ok=True)
        evidence_path = evidence_dir / f"{args.solver_case}_{args.encoding}_{args.timeout_ms}_{'fixed' if known is not None else 'unknown_x'}.json"
        evidence_path.write_text(json.dumps(result, indent=2)+"\n", encoding="utf-8", newline="\n")
        print(json.dumps(result | {"temporary_evidence_path": str(evidence_path)}, indent=2))
        return
    maps = partial_maps(seqs, specs)
    audits, controls, certificate_checks = [], [], []
    for modulus in [83, 101]:
        certificate_checks.extend(certificate_controls(modulus))
        plant = action_plant(seqs, specs, modulus, 8310100+modulus)
        planted_maps = partial_maps(plant["ciphertext"], specs)
        control = bounded_word_search(planted_maps, modulus, args.max_depth, args.max_records)
        assert not control["conditional_exclusion"]
        controls.append({k: v for k, v in plant.items() if k != "ciphertext"} | {"finite_word_search": control})
        audit = bounded_word_search(maps, modulus, args.max_depth, args.max_records)
        assert verify_finite_certificate(maps, audit)
        audits.append(audit)
    result = {"status": "CONDITIONAL AFFINE ACTION COORDINATE PROBE; no plaintext",
              "model": "One injective x[0..82] in Fq; for each registered window pair, x[target]=a_j*x[reference]+b_j with a_j!=0.",
              "gauge": "Only a global affine normalization of two distinct labels to 0 and 1. Plants use labels 0/1; SMT records its selected largest-window anchors. Arbitrary label permutation to identity is invalid for the affine physical action group.",
              "corpus_sha256": hashlib.sha256((ROOT / "data/derived/messages.json").read_bytes()).hexdigest(),
              "conditional_specs": specs,
              "partial_map_sizes": [len(entry["mapping"]) for entry in maps],
              "action_aliases": action_aliases(maps),
              "finite_audits": audits, "planted_controls": controls,
              "certificate_verifier_controls": certificate_checks,
              "limits": ["Equal-plaintext correspondence is conditional and does not follow from output equality patterns.",
                         "A passing finite word search does not establish affine extendability; signature deduplication can discard words with different exponent sums.",
                         "A shared-coordinate necessary-condition pass is neither recovered action updates nor plaintext.",
                         "Field 101 control uses a multiplicative subgroup to stay within 83 observed labels and is weaker than a generic affine-action calibration."]}
    (ROOT / "results/affine_action_probe.json").write_text(json.dumps(result, indent=2)+"\n", encoding="utf-8", newline="\n")
    print(json.dumps({"finite_audits": audits, "control_observed_labels": [r["observed_label_count"] for r in controls],
                      "elapsed_seconds": round(time.perf_counter()-started, 3)}, indent=2))


if __name__ == "__main__":
    main()
