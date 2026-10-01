"""Exact reference-action elimination before bounded affine-coordinate SMT.

A shared injective coordinate map is only a necessary condition. Neither a
timeout nor a fitted coordinate map supplies an Eye plaintext or decoder.
"""
from __future__ import annotations

from collections import defaultdict, deque
from pathlib import Path
import argparse
import hashlib
import json
import random
import sys
import tempfile
import time

import affine_action_probe as probe

ROOT = Path(__file__).resolve().parents[1]


def propagated_case(maps, modulus, multiplier, reference_index=12, selected=(12, 13, 6)):
    """Exact two-point action recovery from coordinates reachable after gauge."""
    source, target = next((u, v) for u, v in maps[reference_index]["mapping"].items() if u != v)
    known, actions = {source: 0, target: 1}, {reference_index: [multiplier, 1]}
    steps = []
    def failure(action, edge, direction, label, value):
        if label in known and known[label] != value:
            return {"type": "coordinate_mismatch", "action": action, "edge": edge,
                    "direction": direction, "label": label, "existing": known[label], "value": value}
        other = next((x for x, y in known.items() if x != label and y == value), None)
        if other is not None:
            return {"type": "injectivity_collision", "action": action, "edge": edge,
                    "direction": direction, "labels": [other, label], "value": value}
        return None
    while True:
        before = len(known), len(actions)
        for index in selected:
            mapping = maps[index]["mapping"]
            if index not in actions:
                ready = [[u, v] for u, v in mapping.items() if u in known and v in known]
                if len(ready) >= 2:
                    (u, v), (w, z) = ready[:2]
                    a = (known[z]-known[v])*pow((known[w]-known[u]) % modulus, -1, modulus) % modulus
                    b = (known[v]-a*known[u]) % modulus
                    assert a
                    actions[index] = [a, b]
                    steps.append({"type": "derive_action", "action": index, "pairs": ready[:2], "coefficients": [a, b]})
            if index not in actions:
                continue
            a, b = actions[index]
            for u, v in mapping.items():
                if u in known:
                    label, value, direction = v, (a*known[u]+b) % modulus, "forward"
                elif v in known:
                    label, value, direction = u, (known[v]-b)*pow(a, -1, modulus) % modulus, "inverse"
                else:
                    continue
                contradiction = failure(index, [u, v], direction, label, value)
                if contradiction:
                    return {"multiplier": multiplier, "anchors": [source, target],
                            "steps": steps, "contradiction": contradiction, "conditional_rejection": True}
                if label not in known:
                    steps.append({"type": "derive_coordinate", "action": index, "edge": [u, v],
                                  "direction": direction, "label": label, "value": value})
                    known[label] = value
        if before == (len(known), len(actions)):
            return {"multiplier": multiplier, "anchors": [source, target], "steps": steps,
                    "contradiction": None, "conditional_rejection": False,
                    "forced_coordinates": known, "derived_actions": actions}


def verify_propagated_case(maps, modulus, case, reference_index=12):
    """Replay recorded assertions without calling the producing propagator."""
    source, target = case["anchors"]
    assert source != target and maps[reference_index]["mapping"][source] == target
    assert 0 < case["multiplier"] < modulus
    known, actions = {source: 0, target: 1}, {reference_index: [case["multiplier"], 1]}
    def equation(step):
        u, v = step["edge"]
        assert maps[step["action"]]["mapping"][u] == v
        a, b = actions[step["action"]]
        if step["direction"] == "forward":
            assert u in known
            return v, (a*known[u]+b) % modulus
        assert step["direction"] == "inverse" and v in known
        return u, (known[v]-b)*pow(a, -1, modulus) % modulus
    for step in case["steps"]:
        if step["type"] == "derive_action":
            action = step["action"]
            assert action not in actions
            (u, v), (w, z) = step["pairs"]
            assert u != w and maps[action]["mapping"][u] == v and maps[action]["mapping"][w] == z
            a, b = step["coefficients"]
            assert a and (a*known[u]+b) % modulus == known[v] and (a*known[w]+b) % modulus == known[z]
            actions[action] = [a, b]
        else:
            assert step["type"] == "derive_coordinate"
            label, value = equation(step)
            assert label == step["label"] and value == step["value"]
            assert label not in known and value not in known.values()
            known[label] = value
    fail = case["contradiction"]
    if fail is None:
        assert not case["conditional_rejection"]
        assert known == case["forced_coordinates"] and actions == case["derived_actions"]
        return True
    assert case["conditional_rejection"]
    label, value = equation(fail)
    assert value == fail["value"]
    if fail["type"] == "coordinate_mismatch":
        assert label == fail["label"] and label in known and known[label] == fail["existing"] != value
    else:
        assert fail["type"] == "injectivity_collision"
        other, assigned = fail["labels"]
        assert assigned == label and other != label and other in known and known[other] == value
    return True


def propagation_audit(maps, modulus, reference_index=12, selected=(12, 13, 6)):
    cases = [propagated_case(maps, modulus, a, reference_index, selected) for a in range(1, modulus)]
    assert all(verify_propagated_case(maps, modulus, case, reference_index) for case in cases)
    return {"modulus": modulus, "reference_index": reference_index, "selected_action_indices": list(selected),
            "selected_specs": [maps[i]["spec"] for i in selected],
            "complete_nonzero_multiplier_enumeration": True,
            "conditional_exclusion": all(case["conditional_rejection"] for case in cases),
            "surviving_multipliers": [case["multiplier"] for case in cases if not case["conditional_rejection"]],
            "independent_trace_replay_passed": True, "cases": cases}


def event_overlap(specs, heldout_index, seqs=None):
    parent = {}
    def find(x):
        parent.setdefault(x, x)
        if parent[x] != x:
            parent[x] = find(parent[x])
        return parent[x]
    for i, spec in enumerate(specs):
        if i == heldout_index:
            continue
        an, ai = spec["reference"]
        bn, bi = spec["other"]
        for k in range(spec["length"]):
            parent[find((an, ai+k))] = find((bn, bi+k))
    held = specs[heldout_index]
    an, ai = held["reference"]
    bn, bi = held["other"]
    implied = [k for k in range(held["length"])
               if find((an, ai+k)) == find((bn, bi+k))]
    result = {"heldout_index": heldout_index, "spec": held,
            "preimplied_relative_columns": implied,
            "new_relative_columns": [k for k in range(held["length"]) if k not in implied],
            "scope": "Transitive event plaintext equality, not independent affine-equation count."}
    if seqs is not None:
        old = {(seqs[an][ai+k], seqs[bn][bi+k]) for k in implied}
        new = {(seqs[an][ai+k], seqs[bn][bi+k]) for k in result["new_relative_columns"]}
        result.update(preimplied_distinct_label_pairs=len(old), new_event_distinct_label_pairs=len(new),
                      newly_distinct_label_pairs=len(new-old), duplicated_old_label_pairs=len(old & new))
    return result


def eliminate_reference(mapping, modulus, multiplier):
    """Solve x[v]=A*x[u]+1 symbolically, with first edge x[u]=0,x[v]=1.

Every returned coordinate is s[label]*r[component]+t[label]. Cycles can
force a component seed. Identical expressions on two labels reject A.
"""
    first_source, first_target = next((u, v) for u, v in mapping.items() if u != v)
    assert first_source != first_target and 0 < multiplier < modulus
    inverse = pow(multiplier, -1, modulus)
    adjacency = defaultdict(list)
    for u, v in mapping.items():
        adjacency[u].append((v, multiplier, 1))
        adjacency[v].append((u, inverse, -inverse % modulus))
    component, scale, offset, forced, contradictions = {}, {}, {}, {}, []
    roots = [first_source] + [x for x in range(83) if x != first_source]
    for root in roots:
        if root in component:
            continue
        component[root], scale[root], offset[root] = root, 1, 0
        if root == first_source:
            forced[root] = 0
        todo = deque([root])
        while todo:
            u = todo.popleft()
            for v, a, b in adjacency[u]:
                s, t = a*scale[u] % modulus, (a*offset[u]+b) % modulus
                if v not in component:
                    component[v], scale[v], offset[v] = root, s, t
                    todo.append(v)
                else:
                    assert component[v] == root
                    alpha, beta = (scale[v]-s) % modulus, (offset[v]-t) % modulus
                    if alpha:
                        value = -beta*pow(alpha, -1, modulus) % modulus
                        if root in forced and forced[root] != value:
                            contradictions.append({"type": "inconsistent_cycle", "edge": [u, v]})
                        forced[root] = value
                    elif beta:
                        contradictions.append({"type": "inconsistent_cycle", "edge": [u, v]})
    assert offset[first_target] == 1 and component[first_target] == first_source
    seen = {}
    for label in range(83):
        root = component[label]
        expression = ((0, 0, (scale[label]*forced[root]+offset[label]) % modulus)
                      if root in forced else (root, scale[label], offset[label]))
        if expression in seen:
            contradictions.append({"type": "forced_coordinate_collision", "labels": [seen[expression], label]})
        seen[expression] = label
    return {"multiplier": multiplier, "anchors": [first_source, first_target],
            "component": component, "scale": scale, "offset": offset, "forced": forced,
            "contradictions": contradictions, "allowed": not contradictions}


def evaluate_elimination(reduced, original_coords, modulus):
    coords = probe.normalize_coordinates(original_coords, reduced["anchors"], modulus)
    for label in range(83):
        root = reduced["component"][label]
        assert coords[label] == (reduced["scale"][label]*coords[root]+reduced["offset"][label]) % modulus
        if root in reduced["forced"]:
            assert coords[root] == reduced["forced"][root]
    return coords


def reference_audit(maps, modulus, reference_index):
    mapping = maps[reference_index]["mapping"]
    allowed, rejected = [], []
    for a in range(1, modulus):
        reduced = eliminate_reference(mapping, modulus, a)
        if reduced["allowed"]:
            allowed.append(a)
        else:
            rejected.append({"multiplier": a, "contradictions": reduced["contradictions"]})
    return {"modulus": modulus, "reference_index": reference_index,
            "reference_distinct_pairs": len(mapping), "anchors": list(next((u, v) for u, v in mapping.items() if u != v)),
            "allowed_multipliers": allowed, "rejected_multipliers": rejected,
            "complete_multiplier_enumeration": True}


def build_solver(maps, modulus, reduced, reference_index, heldout_index, encoding, z3):
    training = [m for m in maps if m["id"] != heldout_index]
    # Proofs are derived solely from the training maps, never held-out pairs.
    aliases = probe.action_aliases(training)
    roots_by_id = {entry["id"]: aliases["root_by_action"][i] for i, entry in enumerate(training)}
    reference_root = roots_by_id[reference_index]
    used = sorted({x for entry in training for pair in entry["mapping"].items() for x in pair})
    seed_roots = sorted({reduced["component"][x] for x in used} - set(reduced["forced"]))
    other_actions = sorted(set(roots_by_id.values()) - {reference_root})
    if encoding == "bv":
        bits, wide = modulus.bit_length(), 2*modulus.bit_length()
        assert (modulus-1)**2+(modulus-1) < 2**wide
        value = lambda n: z3.BitVecVal(n, wide)
        seeds = {root: z3.BitVec(f"r_{root}", bits) for root in seed_roots}
        slopes = {root: z3.BitVec(f"a_{root}", bits) for root in other_actions}
        shifts = {root: z3.BitVec(f"b_{root}", bits) for root in other_actions}
        solver = z3.SolverFor("QF_BV")
        bound = lambda x: z3.ULT(x, z3.BitVecVal(modulus, bits))
        extend = lambda x: z3.ZeroExt(bits, x)
        def expression(label):
            root = reduced["component"][label]
            if root in reduced["forced"]:
                return value((reduced["scale"][label]*reduced["forced"][root]+reduced["offset"][label]) % modulus)
            return z3.URem(value(reduced["scale"][label])*extend(seeds[root])+value(reduced["offset"][label]), value(modulus))
        affine = lambda a, b, x: z3.URem(extend(a)*x+extend(b), value(modulus))
    else:
        seeds = {root: z3.Int(f"r_{root}") for root in seed_roots}
        slopes = {root: z3.Int(f"a_{root}") for root in other_actions}
        shifts = {root: z3.Int(f"b_{root}") for root in other_actions}
        solver = z3.SolverFor("QF_NIA")
        bound = lambda x: z3.And(0 <= x, x < modulus)
        def expression(label):
            root = reduced["component"][label]
            if root in reduced["forced"]:
                return (reduced["scale"][label]*reduced["forced"][root]+reduced["offset"][label]) % modulus
            return (reduced["scale"][label]*seeds[root]+reduced["offset"][label]) % modulus
        affine = lambda a, b, x: (a*x+b) % modulus
    coordinates = {label: expression(label) for label in used}
    solver.add(*(bound(x) for x in seeds.values()))
    solver.add(z3.Distinct(*coordinates.values()))
    for root in other_actions:
        solver.add(bound(slopes[root]), slopes[root] != 0, bound(shifts[root]))
        if root in aliases["identity_roots"]:
            solver.add(slopes[root] == 1, shifts[root] == 0)
    for entry in training:
        action = roots_by_id[entry["id"]]
        if action == reference_root:
            # This map may have extra edges established by an alias proof.
            a, b = reduced["multiplier"], 1
            for u, v in entry["mapping"].items():
                if encoding == "bv":
                    solver.add(z3.URem(z3.BitVecVal(a, wide)*coordinates[u]+z3.BitVecVal(b, wide), z3.BitVecVal(modulus, wide)) == coordinates[v])
                else:
                    solver.add((a*coordinates[u]+b) % modulus == coordinates[v])
        else:
            solver.add(*(affine(slopes[action], shifts[action], coordinates[u]) == coordinates[v]
                         for u, v in entry["mapping"].items()))
    return solver, coordinates, {"constrained_labels": used, "seed_variables": len(seeds),
                                  "other_action_variable_pairs": len(slopes),
                                  "training_alias_proofs": aliases,
                                  "training_alias_action_original_ids": [m["id"] for m in training],
                                  "omitted_unconstrained_labels": [x for x in range(83) if x not in used]}


def complete_and_verify(coordinates, maps, modulus, heldout_index):
    fitted = [coordinates.get(label) for label in range(83)]
    assert len(set(coordinates.values())) == len(coordinates)
    unused = iter([x for x in range(modulus) if x not in coordinates.values()])
    for label, x in enumerate(fitted):
        if x is None:
            fitted[label] = next(unused)
    assert len(set(fitted)) == 83
    actions, failed = {}, []
    for entry in maps:
        try:
            actions[entry["id"]] = probe.affine_coefficients(fitted, entry, modulus)
        except AssertionError:
            failed.append(entry["id"])
    assert not [i for i in failed if i != heldout_index]
    return {"coordinate_map": fitted, "replayed_window_actions": actions,
            "failed_windows": failed, "all_registered_correspondences_replayed": not failed,
            "heldout_pass": heldout_index is None or heldout_index not in failed,
            "scope": "Necessary coordinate candidate only. No plaintext or action codebook recovered."}


def dense83_control():
    """Richer exact affine-permutation fixture, not matched Eye supervision."""
    coords = list(range(83))
    random.Random(8310283).shuffle(coords)
    inverse = {coordinate: label for label, coordinate in enumerate(coords)}
    actions = {12: [2, 7], 13: [5, 9], 6: [3, 11]}
    maps = [{"id": i, "mapping": {}, "spec": {"fixture": "dense83 affine permutations"}} for i in range(14)]
    for index, (a, b) in actions.items():
        maps[index]["mapping"] = {label: inverse[(a*x+b) % 83] for label, x in enumerate(coords)}
    cases = [propagated_case(maps, 83, a) for a in range(1, 83)]
    assert all(verify_propagated_case(maps, 83, case) for case in cases)
    survivors = [case for case in cases if not case["conditional_rejection"]]
    assert len(survivors) == 1 and survivors[0]["multiplier"] == 2
    normalized = probe.normalize_coordinates(coords, survivors[0]["anchors"], 83)
    recovered = [survivors[0]["forced_coordinates"][i] for i in range(83)]
    assert recovered == normalized
    return {"seed": 8310283, "modulus": 83, "true_coordinate_map": coords,
            "true_affine_permutations": actions, "surviving_multipliers": [2],
            "full_unknown_coordinate_map_recovered": True, "recovered_coordinates": recovered,
            "surviving_case_trace": survivors[0],
            "scope": "Complete affine-permutation maps give richer supervision than Eye or matched plants; no plaintext recovery claim."}


def stress_true_plants(seqs, specs, per_field=50):
    summary = []
    for q in (83, 101):
        accepted, identity_reference, counts = 0, 0, []
        for serial in range(per_field):
            plant = probe.action_plant(seqs, specs, q, 8311000+1000*q+serial)
            maps = probe.partial_maps(plant["ciphertext"], specs)
            a, b = probe.affine_coefficients(plant["true_normalized_coordinates"], maps[12], q)
            if all(u == v for u, v in maps[12]["mapping"].items()):
                identity_reference += 1
                continue
            case = propagated_case(maps, q, a)
            assert verify_propagated_case(maps, q, case) and not case["conditional_rejection"]
            truth = probe.normalize_coordinates(plant["true_normalized_coordinates"], case["anchors"], q)
            assert all(truth[x] == value for x, value in case["forced_coordinates"].items())
            for index, fitted in case["derived_actions"].items():
                assert probe.affine_coefficients(truth, maps[index], q) == fitted
            accepted += 1
            counts.append(len(case["forced_coordinates"]))
        summary.append({"modulus": q, "seeds_start": 8311000+1000*q, "plants_generated": per_field,
                        "true_nonidentity_reference_branches_accepted": accepted,
                        "identity_reference_cases_not_gauged": identity_reference,
                        "forced_coordinate_counts": counts,
                        "all_forced_coordinates_and_actions_match_truth": True})
    return summary


def search(seqs, specs, modulus, reference_index, heldout_index, encoding,
           per_case_ms, total_ms, solver_path, truth=None, only_a=None):
    sys.path.insert(0, solver_path or str(Path(tempfile.gettempdir()) / "noita_holdswap_z3"))
    import z3
    if not hasattr(z3, "Solver"):
        raise RuntimeError("Existing isolated Z3 package is unreadable; use a permitted identity or accessible --solver-path.")
    maps = probe.partial_maps(seqs, specs)
    audit = reference_audit(maps, modulus, reference_index)
    allowed = audit["allowed_multipliers"]
    if only_a is not None:
        assert only_a in allowed
        allowed = [only_a]
    started, attempts, candidate = time.perf_counter(), [], None
    for a in allowed:
        remaining = total_ms-int(1000*(time.perf_counter()-started))
        if remaining <= 0:
            break
        reduced = eliminate_reference(maps[reference_index]["mapping"], modulus, a)
        solver, coordinates, metadata = build_solver(maps, modulus, reduced, reference_index, heldout_index, encoding, z3)
        solver.set(timeout=min(per_case_ms, remaining), random_seed=8310201)
        status = solver.check()
        attempt = {"multiplier": a, "outcome": str(status)}
        if status == z3.unknown:
            attempt["reason"] = solver.reason_unknown()
        attempts.append(attempt)
        if status == z3.sat:
            model = solver.model()
            fitted = {label: model.eval(expr).as_long() if hasattr(expr, "sort") else expr
                      for label, expr in coordinates.items()}
            candidate = complete_and_verify(fitted, maps, modulus, heldout_index)
            candidate["reference_multiplier"] = a
            candidate["elimination_metadata"] = metadata
            if truth is not None:
                expected = probe.normalize_coordinates(truth, reduced["anchors"], modulus)
                candidate["matches_true_coordinates_on_constrained_labels"] = all(fitted[x] == expected[x] for x in fitted)
            break
    tested_set_unsat = len(attempts) == len(allowed) and all(a["outcome"] == "unsat" for a in attempts)
    exhaustive = only_a is None and tested_set_unsat
    return {"outcome": "candidate" if candidate else "unsat" if exhaustive else "unknown",
            "modulus": modulus, "encoding": encoding, "solver_version": z3.get_version_string(),
            "per_multiplier_budget_ms": per_case_ms, "total_budget_ms": total_ms,
            "actual_elapsed_seconds": round(time.perf_counter()-started, 3),
            "reference_audit": audit, "attempts": attempts, "candidate": candidate,
            "heldout_index": heldout_index, "reference_multiplier_supplied": only_a is not None,
            "searched_multiplier_set_exhaustively_unsat": tested_set_unsat,
            "complete_multiplier_refutation": exhaustive,
            "scope": "No exclusion unless every allowed multiplier is exactly UNSAT; candidate is not a decoder."}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--solver-case", choices=("plant83", "plant101", "eye83", "eye101"))
    parser.add_argument("--encoding", choices=("bv", "int"), default="bv")
    parser.add_argument("--reference-index", type=int, default=12)
    parser.add_argument("--holdout-index", type=int)
    parser.add_argument("--per-multiplier-ms", type=int, default=1000)
    parser.add_argument("--total-ms", type=int, default=90000)
    parser.add_argument("--solver-path")
    parser.add_argument("--only-multiplier", type=int)
    args = parser.parse_args()
    seqs, specs = probe.load_contexts()
    assert args.reference_index != args.holdout_index
    if args.solver_case:
        q = 101 if args.solver_case.endswith("101") else 83
        truth, true_a = None, None
        if args.solver_case.startswith("plant"):
            plant = probe.action_plant(seqs, specs, q, 8310100+q)
            seqs, truth = plant["ciphertext"], plant["true_normalized_coordinates"]
            true_a = probe.affine_coefficients(truth, probe.partial_maps(seqs, specs)[args.reference_index], q)[0]
        result = search(seqs, specs, q, args.reference_index, args.holdout_index, args.encoding,
                        args.per_multiplier_ms, args.total_ms, args.solver_path, truth, args.only_multiplier)
        result.update(case=args.solver_case, true_multiplier_calibration_only=true_a)
        if args.holdout_index is not None:
            result["holdout_overlap"] = event_overlap(specs, args.holdout_index, seqs)
        folder = Path(tempfile.gettempdir()) / "noita_affine_coordinates"
        folder.mkdir(exist_ok=True)
        path = folder / f"{args.solver_case}_{args.encoding}_{args.total_ms}_{args.holdout_index}_{args.only_multiplier}.json"
        path.write_text(json.dumps(result, indent=2)+"\n", encoding="utf-8", newline="\n")
        print(json.dumps(result | {"temporary_evidence_path": str(path)}, indent=2))
        return
    started = time.perf_counter()
    maps = probe.partial_maps(seqs, specs)
    audits, controls, exclusions = [], [], []
    for q in (83, 101):
        audits.append(reference_audit(maps, q, args.reference_index))
        exclusions.append(propagation_audit(maps, q, args.reference_index))
        plant = probe.action_plant(seqs, specs, q, 8310100+q)
        planted_maps = probe.partial_maps(plant["ciphertext"], specs)
        a, _ = probe.affine_coefficients(plant["true_normalized_coordinates"], planted_maps[args.reference_index], q)
        reduced = eliminate_reference(planted_maps[args.reference_index]["mapping"], q, a)
        assert reduced["allowed"]
        fitted = evaluate_elimination(reduced, plant["true_normalized_coordinates"], q)
        for entry in planted_maps:
            probe.affine_coefficients(fitted, entry, q)
        plant_cases = [propagated_case(planted_maps, q, trial, args.reference_index) for trial in range(1, q)]
        assert all(verify_propagated_case(planted_maps, q, case, args.reference_index) for case in plant_cases)
        true_case = plant_cases[a-1]
        assert not true_case["conditional_rejection"]
        assert all(fitted[label] == value for label, value in true_case["forced_coordinates"].items())
        controls.append({"modulus": q, "seed": plant["seed"], "true_reference_multiplier": a,
                         "reference_linear_elimination_replays_true_coordinates": True,
                         "all_registered_correspondences_replayed": True,
                         "surviving_multipliers": [case["multiplier"] for case in plant_cases if not case["conditional_rejection"]],
                         "true_branch_trace": true_case, "true_branch_accepted": True,
                         "coordinate_recovery_claimed": False})
    status = ("CONDITIONAL SHARED AFFINE COORDINATE EXCLUSION OVER F83/F101; NO EYE PLAINTEXT"
              if all(c["conditional_exclusion"] for c in exclusions)
              else "REFERENCE AFFINE COORDINATE PROPAGATION UNRESOLVED; NO EYE PLAINTEXT")
    result = {"status": status,
              "corpus_sha256": hashlib.sha256((ROOT / "data/derived/messages.json").read_bytes()).hexdigest(),
              "conditional_specs": specs, "reference_audits": audits, "planted_controls": controls,
              "exact_propagation_certificates": exclusions,
              "true_plant_stress_controls": stress_true_plants(seqs, specs),
              "dense83_recovery_control": dense83_control(),
              "heldout13_overlap": event_overlap(specs, 13, seqs),
              "gauge": "An observed nonfixed reference edge u->v fixes x[u]=0,x[v]=1, hence reference map A*x+1.",
              "limits": ["All correspondence assumptions are conditional.",
                         "Three-pair certificate assumes a single injective label coordinate map; unrelated per-message initial decks are outside scope.",
                         "Exact elimination is not coordinate recovery.",
                         "Incomplete or timed-out multiplier enumeration is unknown.",
                         "A coordinate candidate alone does not recover action assignments or plaintext."]}
    (ROOT / "results/affine_coordinate_search.json").write_text(json.dumps(result, indent=2)+"\n", encoding="utf-8", newline="\n")
    print(json.dumps({"allowed_multiplier_counts": [len(a["allowed_multipliers"]) for a in audits],
                      "true_planted_multipliers": [c["true_reference_multiplier"] for c in controls],
                      "exact_conditional_exclusions": [c["conditional_exclusion"] for c in exclusions],
                      "elapsed_seconds": round(time.perf_counter()-started, 3)}, indent=2))


if __name__ == "__main__":
    main()
