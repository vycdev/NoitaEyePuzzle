"""Independent feedback audit and explicit extensions; never fits a plaintext.

Reads the frozen corpus and original JSON, but imports no original cipher
implementation. All correspondence results are conditional on equal plaintext
at the registered offsets. Bounds use no correspondence assumption.
"""
from __future__ import annotations

from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path
import hashlib
import json
import random

ROOT = Path(__file__).resolve().parents[1]


def add(row, key, value):
    row[key] = row.get(key, 0) + value
    if not row[key]:
        del row[key]


def scope_key(name, seqs, scope):
    if scope == "shared":
        return "common"
    if scope == "header":
        return ":".join(map(str, seqs[name][1:6]))
    return name


def state_terms(seq, i, model, lag):
    if model == "single":
        return [("F", str(seq[i - lag]), 1)]
    if model == "pair":
        return [("F", f"{seq[i-1]},{seq[i-2]}", 1)]
    if model == "separable":
        return [("F1", str(seq[i-1]), 1), ("F2", str(seq[i-2]), 1)]
    if model == "linear1_table2":
        return [("linear1", "slope", seq[i-1]), ("F2", str(seq[i-2]), 1)]
    if model == "table1_linear2":
        return [("F1", str(seq[i-1]), 1), ("linear2", "slope", seq[i-2])]
    if model.startswith("sameF_"):
        coefficient = int(model.split("_")[1])
        return [("F", str(seq[i-1]), 1), ("F", str(seq[i-2]), coefficient)]
    degree = int(model[-1])
    terms = [("poly", "constant", 1)]
    for total in range(1, degree + 1):
        for a in range(total + 1):
            b = total - a
            terms.append(("poly", f"u^{a}v^{b}", seq[i-1] ** a * seq[i-2] ** b))
    return terms


def make_rows(seqs, families, model="single", lag=1, mixed=True,
              scope="shared", omit_entry=False):
    history = lag if model == "single" else 2
    rows, sources = [], []
    for family, windows in families.items():
        if not windows:
            continue
        first = windows[0]
        for other in windows[1:]:
            for relative in range(history if omit_entry else 0, len(first["values"])):
                ai, bi = first["start"] + relative, other["start"] + relative
                if min(ai, bi) < history:
                    continue
                an, bn = first["message"], other["message"]
                aseq, bseq = seqs[an], seqs[bn]
                row = {}
                if mixed:
                    add(row, f"x:{aseq[ai]}", 1)
                    add(row, f"x:{bseq[bi]}", -1)
                for n, seq, i, sign in [(an, aseq, ai, -1 if mixed else 1),
                                         (bn, bseq, bi, 1 if mixed else -1)]:
                    group = scope_key(n, seqs, scope)
                    for table, state, value in state_terms(seq, i, model, lag):
                        add(row, f"{table}:{group}:{state}", sign * value)
                rhs = 0 if mixed else aseq[ai] - bseq[bi]
                if row or rhs:
                    rows.append((row, rhs))
                    sources.append({"family": family, "relative": relative,
                                    "reference": [an, ai], "other": [bn, bi]})
    return rows, sources


def independent_reduce(rows, modulus, mixed):
    """Sparse elimination with independently implemented provenance tracking."""
    variables = [f"x:{i}" for i in range(83)] if mixed else []
    variables += sorted({k for row, _ in rows for k in row if not k.startswith("x:")})
    order = {v: i for i, v in enumerate(variables)}
    basis = {}
    contradiction = None
    for ri, (original, rhs) in enumerate(rows):
        row = {k: v % modulus for k, v in original.items() if v % modulus}
        rhs %= modulus
        proof = {ri: 1}
        while row:
            pivot = min(row, key=order.__getitem__)
            if pivot not in basis:
                scale = pow(row[pivot], -1, modulus)
                row = {k: v * scale % modulus for k, v in row.items()}
                rhs = rhs * scale % modulus
                proof = {k: v * scale % modulus for k, v in proof.items()}
                basis[pivot] = (row, rhs, proof)
                break
            old, old_rhs, old_proof = basis[pivot]
            factor = row[pivot]
            for key, value in old.items():
                row[key] = (row.get(key, 0) - factor * value) % modulus
                if not row[key]:
                    del row[key]
            rhs = (rhs - factor * old_rhs) % modulus
            for key, value in old_proof.items():
                proof[key] = (proof.get(key, 0) - factor * value) % modulus
                if not proof[key]:
                    del proof[key]
        if not row and rhs and contradiction is None:
            contradiction = {k: v * pow(rhs, -1, modulus) % modulus for k, v in proof.items()}
    # Reverse substitution expresses the coordinates in the free variables.
    expressions = {}
    for variable in reversed(variables):
        if variable not in basis:
            expressions[variable] = {variable: 1}
            continue
        row, _, _ = basis[variable]
        result = {}
        for key, value in row.items():
            if key == variable:
                continue
            for free, coefficient in expressions[key].items():
                result[free] = (result.get(free, 0) - value * coefficient) % modulus
                if not result[free]:
                    del result[free]
        expressions[variable] = result
    collisions = [[a, b] for a, b in combinations(range(83), 2)
                  if mixed and expressions[f"x:{a}"] == expressions[f"x:{b}"]]
    return {"equations": len(rows), "rank": len(basis), "observed_variables": len(variables),
            "inconsistent": contradiction is not None,
            "forced_coordinate_collisions": collisions}


def interval_width(values, modulus):
    values = sorted(set(values))
    if len(values) <= 1:
        return len(values)
    # Enumerate each possible occupied left endpoint, rather than max-gap code.
    return min(max((v - left) % modulus for v in values) + 1 for left in values)


def bound(seqs, modulus, lag=1, scope="shared", pair=False, full=False,
          direction="forward", fixed_groups=None):
    neighbors = defaultdict(set)
    locations = defaultdict(list)
    history = 2 if pair else lag
    for name, seq in seqs.items():
        for i in range(history + 1, len(seq)):
            previous = (seq[i-1], seq[i-2]) if pair else (seq[i-lag],)
            group = fixed_groups[name] if fixed_groups is not None else scope_key(name, seqs, scope)
            state = (group,) + previous
            neighbors[state].add(seq[i])
            locations[state].append([name, i])
    scales = []
    for inv_a in range(1, modulus):
        worst, witness = 0, None
        for state, successors in neighbors.items():
            width = interval_width([(inv_a * v) % modulus for v in successors], modulus)
            if width > worst:
                worst, witness = width, state
        record = {"inverse_a": inv_a, "worst_required_width": worst}
        if full:
            record.update(state=list(witness), successors=sorted(neighbors[witness]),
                          current_positions=locations[witness])
        scales.append(record)
    best = min(scales, key=lambda r: (r["worst_required_width"], r["inverse_a"]))
    return {"modulus": modulus, "lag": lag if not pair else None, "scope": scope, "direction": direction,
            "state": "ordered (c_(i-1),c_(i-2))" if pair else "c_(i-lag)",
            "minimum_required_contiguous_alphabet": best["worst_required_width"],
            "best_inverse_a": best["inverse_a"],
            "observed_states": len(neighbors),
            "states_with_multiple_successors": sum(len(v) > 1 for v in neighbors.values()),
            "maximum_successor_cardinality": max(map(len, neighbors.values())),
            "all_scale_witnesses": scales if full else None}


def original_certificates(seqs, original):
    checked = 0
    for collection in ["correspondence_audits", "entry_reset_sensitivity"]:
        for item in original[collection]:
            cert = item["audit"].get("certificate")
            if not cert:
                continue
            mixed = item["mixed_ciphertext_coordinates"]
            lag, modulus = item["lag"], item["modulus"]
            nvars = 166 if mixed else 83
            total = [0] * (nvars + 1)
            for term in cert["terms"]:
                source = term["source"]
                an, ai = source["reference"]
                bn, bi = source["other"]
                ap, bp = seqs[an][ai-lag], seqs[bn][bi-lag]
                ac, bc = seqs[an][ai], seqs[bn][bi]
                assert [ap, bp] == source["previous_symbols"]
                assert [ac, bc] == source["current_symbols"]
                row = [0] * (nvars + 1)
                terms = [(ac, 1), (bc, -1), (83+ap, -1), (83+bp, 1)] if mixed else [(ap, 1), (bp, -1)]
                for index, coefficient in terms:
                    row[index] = (row[index] + coefficient) % modulus
                if not mixed:
                    row[-1] = (ac - bc) % modulus
                assert row == term["equation"]
                total = [(x + term["multiplier"] * y) % modulus for x, y in zip(total, row)]
            assert total == cert["linear_combination"]
            checked += 1
    return checked


def integer_certificates(seqs, original):
    certificates = []
    for item in original["entry_reset_sensitivity"]:
        if item["family"] != "combined" or item["modulus"] != 83 or not item["mixed_ciphertext_coordinates"]:
            continue
        lag = item["lag"]
        terms, total = [], {}
        for old in item["audit"]["certificate"]["terms"]:
            sign = -1 if old["multiplier"] == 82 else old["multiplier"]
            assert sign in [-1, 1]
            source = old["source"]
            an, ai = source["reference"]
            bn, bi = source["other"]
            ap, bp = seqs[an][ai-lag], seqs[bn][bi-lag]
            ac, bc = seqs[an][ai], seqs[bn][bi]
            for variable, coefficient in [(f"x:{ac}", 1), (f"x:{bc}", -1),
                                           (f"F:{ap}", -1), (f"F:{bp}", 1)]:
                add(total, variable, sign * coefficient)
            match = []
            for family, windows in original["registered_contexts"].items():
                first = windows[0]
                if first["message"] != an:
                    continue
                relative = ai - first["start"]
                if relative < lag or relative >= len(first["values"]):
                    continue
                if any(w["message"] == bn and w["start"] + relative == bi for w in windows[1:]):
                    match.append({"family": family, "relative": relative})
            assert match
            terms.append({"sign": sign, "reference": [an, ai], "other": [bn, bi],
                          "previous_positions": [[an, ai-lag], [bn, bi-lag]],
                          "previous_symbols": [ap, bp], "current_symbols": [ac, bc],
                          "registered_correspondence": match,
                          "equation": f"x[{ac}]-x[{bc}]-F({ap})+F({bp}) = 0"})
        assert all(k.startswith("x:") for k in total)
        assert sorted(total.values()) == [-1, 1]
        equal = sorted(int(k[2:]) for k in total)
        assert equal in item["audit"]["forced_coordinate_collisions"]
        certificates.append({"lag": lag, "omit_first_positions": lag,
                             "terms": terms, "integer_sum": total, "forced_equal": equal,
                             "modulus_independent": True})
    return certificates


def controls():
    rng = random.Random(2026100183)
    seqs, wins = {}, []
    table = [rng.randrange(83) for _ in range(83)]
    plaintext = [rng.randrange(27) for _ in range(30)]
    for mi in range(3):
        s = [rng.randrange(83)]
        for p in plaintext:
            s.append((p + table[s[-1]]) % 83)
        seqs[str(mi)] = s
        wins.append({"message": str(mi), "start": 1, "values": s[1:]})
    rows, _ = make_rows(seqs, {"plant": wins}, mixed=False)
    assert not independent_reduce(rows, 83, False)["inconsistent"]
    labels = list(range(83))
    rng.shuffle(labels)
    mapped = {n: [labels[v] for v in s] for n, s in seqs.items()}
    windows = [{**w, "values": mapped[w["message"]][1:]} for w in wins]
    rows, _ = make_rows(mapped, {"plant": windows})
    assert not independent_reduce(rows, 83, True)["forced_coordinate_collisions"]
    assert bound(seqs, 83)["minimum_required_contiguous_alphabet"] <= 27
    assert independent_reduce([({}, 1)], 83, False)["inconsistent"]
    assert [3, 7] in independent_reduce([({"x:3": 1, "x:7": -1}, 0)], 83, True)["forced_coordinate_collisions"]
    # Pair plant has a genuine arithmetic two-symbol rule, no arbitrary fitting.
    seqs, wins = {}, []
    for mi in range(3):
        s = [rng.randrange(83), rng.randrange(83)]
        for p in plaintext:
            s.append((p + 4*s[-1] + 7*s[-2] + s[-1]*s[-2]) % 83)
        seqs[str(mi)] = s
        wins.append({"message": str(mi), "start": 2, "values": s[2:]})
    rows, _ = make_rows(seqs, {"plant": wins}, model="poly2", mixed=False)
    assert not independent_reduce(rows, 83, False)["inconsistent"]
    assert bound(seqs, 83, pair=True)["minimum_required_contiguous_alphabet"] <= 27
    # F101 fixture stays in the observed 0..82 label domain without rejection.
    seq101, win101 = {}, []
    tab101 = [rng.randrange(55) for _ in range(83)]
    for mi in range(3):
        s = [rng.randrange(83)]
        for p in plaintext:
            s.append(p + tab101[s[-1]])
        seq101[str(mi)] = s
        win101.append({"message": str(mi), "start": 1, "values": s[1:]})
    rows, _ = make_rows(seq101, {"plant": win101}, mixed=False)
    assert not independent_reduce(rows, 101, False)["inconsistent"]
    mapped = {n: [labels[v] for v in s] for n, s in seq101.items()}
    windows = [{**w, "values": mapped[w["message"]][1:]} for w in win101]
    rows, _ = make_rows(mapped, {"plant": windows})
    assert not independent_reduce(rows, 101, True)["forced_coordinate_collisions"]
    assert bound(seq101, 101)["minimum_required_contiguous_alphabet"] <= 27
    return {"raw_arbitrary_feedback": True, "mixed_label_feedback": True,
            "known_contradiction": True, "known_collision": True,
            "two_symbol_bilinear_rule": True, "bounds_accept_27_symbol_plants": True,
            "field101_raw_and_mixed": True}


def compact_audit(audit):
    return {k: v for k, v in audit.items() if k != "forced_coordinate_collisions"} | {
        "forced_coordinate_collision_count": len(audit["forced_coordinate_collisions"]),
        "collision_examples": audit["forced_coordinate_collisions"][:6]}


def main():
    corpus_path = ROOT / "data/derived/messages.json"
    seqs = {n: m["values"] for n, m in json.loads(corpus_path.read_text("utf-8"))["messages"].items()}
    original = json.loads((ROOT / "results/nonlinear_feedback.json").read_text("utf-8"))
    families = original["registered_contexts"]
    for windows in families.values():
        for w in windows:
            assert seqs[w["message"]][w["start"]:w["start"]+len(w["values"])] == w["values"]
    reproduction = []
    for collection in ["correspondence_audits", "entry_reset_sensitivity"]:
        for item in original[collection]:
            fs = families if item["family"] == "combined" else {item["family"]: families[item["family"]]}
            rows, _ = make_rows(seqs, fs, lag=item["lag"], mixed=item["mixed_ciphertext_coordinates"],
                                omit_entry=collection == "entry_reset_sensitivity")
            check = independent_reduce(rows, item["modulus"], item["mixed_ciphertext_coordinates"])
            for key in ["equations", "rank", "inconsistent"]:
                assert check[key] == item["audit"][key], (collection, item["family"], key)
            assert check["forced_coordinate_collisions"] == item["audit"].get("forced_coordinate_collisions", [])
            reproduction.append(True)
    original_bounds = []
    for old in original["alphabet_bounds"]:
        new = bound(seqs, old["modulus"], old["lag"], "message" if old["message_specific_F"] else "shared")
        assert new["minimum_required_contiguous_alphabet"] == old["required_contiguous_alphabet_at_least"]
        assert new["best_inverse_a"] == old["inverse_a"]
        original_bounds.append(True)
    extensions = []
    for modulus in [83, 101]:
        for scope in ["shared", "header", "message"]:
            models = [("single", lag) for lag in range(1, 5)] + [("pair", 1), ("separable", 1),
                       ("linear1_table2", 1), ("table1_linear2", 1), ("poly1", 1), ("poly2", 1)]
            for model, lag in models:
                for mixed in ([False] if model.startswith("poly") else [False, True]):
                    for omit in [False, True]:
                        rows, _ = make_rows(seqs, families, model, lag, mixed, scope, omit)
                        audit = independent_reduce(rows, modulus, mixed)
                        extensions.append({"modulus": modulus, "scope": scope, "state_model": model,
                                           "lag": lag if model == "single" else None,
                                           "mixed_ciphertext_coordinates": mixed,
                                           "omit_entry": omit, "audit": compact_audit(audit)})
    linked_scans = []
    for modulus in [83, 101]:
        for mixed in [False, True]:
            for omit in [False, True]:
                passes = []
                for coefficient in range(modulus):
                    rows, _ = make_rows(seqs, families, f"sameF_{coefficient}", 1, mixed, "shared", omit)
                    check = independent_reduce(rows, modulus, mixed)
                    if not check["inconsistent"] and not check["forced_coordinate_collisions"]:
                        passes.append(coefficient)
                linked_scans.append({"modulus": modulus, "mixed_ciphertext_coordinates": mixed,
                                     "omit_first_positions": 2 if omit else 0,
                                     "scope": "shared", "model": "F(c_(i-1))+lambda*F(c_(i-2))",
                                     "tested_coefficients": modulus, "necessary_condition_pass_coefficients": passes})
    pair_bounds = []
    for direction in ["forward", "reverse_body"]:
        streams = seqs if direction == "forward" else {n: [s[0]] + s[:0:-1] for n, s in seqs.items()}
        for modulus in [83, 101]:
            for scope in ["shared", "header", "message"]:
                groups = {n: scope_key(n, seqs, scope) for n in seqs}
                pair_bounds.append(bound(streams, modulus, scope=scope, pair=True, full=True,
                                         direction=direction, fixed_groups=groups))
    result = {"status": "INDEPENDENT AUDIT AND BOUNDED EXTENSIONS; no plaintext recovered",
              "corpus_sha256": hashlib.sha256(corpus_path.read_bytes()).hexdigest(),
              "controls": controls(),
              "original_certificate_combinations_verified": original_certificates(seqs, original),
              "original_correspondence_audits_independently_reproduced": len(reproduction),
              "original_alphabet_bounds_independently_reproduced": len(original_bounds),
              "integer_collision_certificates": integer_certificates(seqs, original),
              "header_groups": {g: [n for n in seqs if scope_key(n, seqs, "header") == g]
                                for g in sorted({scope_key(n, seqs, "header") for n in seqs})},
              "extensions": extensions, "linked_two_symbol_table_scans": linked_scans,
              "pair_state_alphabet_bounds": pair_bounds,
              "model_definitions": {"single": "arbitrary F(c_(i-lag))",
                                    "pair": "arbitrary F(c_(i-1),c_(i-2)); necessary-condition test only",
                                    "separable": "arbitrary F1(c_(i-1))+F2(c_(i-2))",
                                    "linear1_table2": "b*c_(i-1)+F2(c_(i-2))",
                                    "table1_linear2": "F1(c_(i-1))+b*c_(i-2)",
                                    "poly1": "k+b*c_(i-1)+d*c_(i-2)",
                                    "poly2": "poly1+e*c_(i-1)^2+f*c_(i-1)*c_(i-2)+g*c_(i-2)^2"},
              "limits": ["Same plaintext at registered relative positions is an assumption, not established by equality patterns.",
                         "All models use one common plaintext affine scale and one common ciphertext coordinate map.",
                         "Header grouping uses visible first five symbols after the position0 marker; it has two groups.",
                         "Entry omission models dependence on the preceding visible symbols only after enough symbols lie inside each window.",
                         "A reset to hidden seed state, hidden persistent memory, homophony, arbitrary plaintext-code spacing, or message-specific scales is not excluded.",
                         "Mixed-coordinate passing conditions do not prove existence of an injective assignment.",
                         "Reverse-body bounds keep the marker first, reverse all other symbols, and keep original header family membership.",
                         "No arbitrary pair-state table is treated as a recovered mechanism or decoder."]}
    (ROOT / "results/feedback_followup.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({k: result[k] for k in ["controls", "original_certificate_combinations_verified",
                                           "original_correspondence_audits_independently_reproduced",
                                           "original_alphabet_bounds_independently_reproduced", "header_groups"]}, indent=2))
    print(json.dumps([{k: r[k] for k in ["direction", "modulus", "scope", "minimum_required_contiguous_alphabet", "best_inverse_a"]}
                      for r in pair_bounds], indent=2))
    print(json.dumps([{k: r[k] for k in ["modulus", "scope", "state_model", "lag", "mixed_ciphertext_coordinates"]}
                      | {"inconsistent": r["audit"]["inconsistent"], "collisions": r["audit"]["forced_coordinate_collision_count"]}
                     for r in extensions if r["omit_entry"] and r["modulus"] == 83], indent=2))


if __name__ == "__main__":
    main()
