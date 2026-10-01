"""Conditional cyclic-wheel window audit with up to two action-error boundaries.

An interior action mismatch changes the offset for the following outputs. Each
segment gets its own arbitrary offset, rather than deleting one output equation.
No plaintext, wheel key, repaired corpus, or general cipher exclusion is inferred.
"""
from __future__ import annotations

from collections import Counter
from itertools import combinations, permutations
from pathlib import Path
import hashlib
import json
import random

ROOT = Path(__file__).resolve().parents[1]
MOD = 83
SOURCE = ROOT / "results/wheel_constraints.json"
CORPUS = ROOT / "data/derived/messages.json"


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def pattern(values):
    seen = {}
    return tuple(seen.setdefault(value, len(seen)) for value in values)


def load_inputs():
    old = json.loads(SOURCE.read_text(encoding="utf-8"))
    assert old["modulus"] == MOD
    seqs = {name: item["values"] for name, item in
            json.loads(CORPUS.read_text(encoding="utf-8"))["messages"].items()}
    families = {}
    for name, item in old["families"].items():
        signature = pattern([f"unique_{i}" if letter == "-" else letter
                             for i, letter in enumerate(item["pattern"])])
        width = len(signature)
        rebuilt = []
        for message, seq in seqs.items():
            for start in range(len(seq)-width+1):
                values = seq[start:start+width]
                if pattern(values) == signature:
                    rebuilt.append({"message": message, "start": start, "values": values})
        assert rebuilt == item["windows"]
        families[name] = {"pattern": item["pattern"], "windows": rebuilt}
    assert [len(item["windows"]) for item in families.values()] == [6, 3, 4]
    return seqs, families


def add_scaled(target, source, scale, modulus):
    for column, value in source.items():
        result = (target.get(column, 0)+scale*value) % modulus
        if result:
            target[column] = result
        else:
            target.pop(column, None)


def equations(families, boundaries, modulus=MOD):
    """Eliminate each independent segment/window offset using its first output."""
    rows = []
    for name, family in families.items():
        windows = family["windows"]
        width = len(windows[0]["values"])
        cuts = sorted(k for n, k in boundaries if n == name)
        assert len(cuts) == len(set(cuts))
        assert all(0 < k < width-1 for k in cuts)
        bounds = [0]+cuts+[width]
        ref = windows[0]["values"]
        for begin, end in zip(bounds, bounds[1:]):
            for other_index, window in enumerate(windows[1:], 1):
                other = window["values"]
                for column in range(begin+1, end):
                    row = {}
                    for label, value in ((other[column], 1), (ref[column], -1),
                                         (other[begin], -1), (ref[begin], 1)):
                        add_scaled(row, {label: 1}, value, modulus)
                    if row:
                        rows.append({"coefficients": row, "origin": {
                            "family": name, "other_window_index": other_index,
                            "segment": [begin, end], "output_relative_column": column}})
    return rows


def collision_certificate(rows, modulus=MOD, labels=MOD):
    """Sparse Gaussian elimination; return a row-space equality certificate."""
    basis = {}
    for index, equation in enumerate(rows):
        row = equation["coefficients"].copy()
        combination = {index: 1}
        while row:
            pivot = min(row)
            factor = row[pivot]
            if pivot in basis:
                old, old_combination = basis[pivot]
                add_scaled(row, old, -factor, modulus)
                add_scaled(combination, old_combination, -factor, modulus)
            else:
                inverse = pow(factor, -1, modulus)
                basis[pivot] = ({c: v*inverse % modulus for c, v in row.items()},
                                {c: v*inverse % modulus for c, v in combination.items()})
                break
    free = [label for label in range(labels) if label not in basis]
    expressions = {label: {label: 1} for label in free}
    for pivot in sorted(basis, reverse=True):
        row, _ = basis[pivot]
        expression = {}
        for column, value in row.items():
            if column != pivot:
                add_scaled(expression, expressions[column], -value, modulus)
        expressions[pivot] = expression
    seen = {}
    pair = None
    for label in range(labels):
        expression = tuple(sorted(expressions[label].items()))
        if expression in seen:
            pair = [seen[expression], label]
            break
        seen[expression] = label
    if pair is None:
        return {"rank": len(basis), "certificate": None}
    difference, combination = {pair[0]: 1, pair[1]: modulus-1}, {}
    while difference:
        pivot = min(difference)
        assert pivot in basis
        factor = difference[pivot]
        row, old_combination = basis[pivot]
        add_scaled(difference, row, -factor, modulus)
        add_scaled(combination, old_combination, factor, modulus)
    certificate = {"forced_equal_labels": pair,
                   "row_combination_mod83": [list(x) for x in sorted(combination.items())]}
    verify_certificate(rows, certificate, modulus)
    return {"rank": len(basis), "certificate": certificate}


def verify_certificate(rows, certificate, modulus=MOD):
    """Check the signed row combination without calling elimination."""
    total = [0]*modulus
    indices = []
    for index, multiplier in certificate["row_combination_mod83"]:
        assert 0 <= index < len(rows) and 0 < multiplier < modulus
        indices.append(index)
        for label, value in rows[index]["coefficients"].items():
            total[label] = (total[label]+multiplier*value) % modulus
    assert indices == sorted(set(indices))
    a, b = certificate["forced_equal_labels"]
    assert 0 <= a < modulus and 0 <= b < modulus and a != b
    expected = [0]*modulus
    expected[a], expected[b] = 1, modulus-1
    assert total == expected
    return True


def tiny_controls():
    """Independent permutation enumeration checks known literal passes/failures."""
    checked = permutations_checked = 0
    for modulus in (3, 5):
        for left, right in combinations(range(modulus), 2):
            rows = [{"coefficients": {left: 1, right: modulus-1},
                     "origin": {"control": "unequal_labels_forced_equal"}}]
            found = collision_certificate(rows, modulus, modulus)
            assert found["certificate"] is not None
            verify_certificate(rows, found["certificate"], modulus)
            for key in permutations(range(modulus)):
                assert any(sum(v*key[c] for c, v in row["coefficients"].items())
                           % modulus for row in rows)
                permutations_checked += 1
            checked += 1
        labels = list(range(modulus))
        path = [0, 1, 0, 2, 1]
        family = {"tiny": {"windows": [{"values": [labels[(x+s) % modulus] for x in path]}
                                         for s in range(modulus)]}}
        for boundaries in ([], [("tiny", 2)], [("tiny", 1), ("tiny", 3)]):
            rows = equations(family, boundaries, modulus)
            assert all(sum(v*labels[c] for c, v in row["coefficients"].items())
                       % modulus == 0 for row in rows)
            assert collision_certificate(rows, modulus, modulus)["certificate"] is None
            checked += 1
    return {"control_problems": checked,
            "literal_coordinate_permutations_checked": permutations_checked,
            "known_injective_passes": 6, "known_collision_rejections": checked-6,
            "certificate_replay_passed": True,
            "scope": "A missing equality certificate is not a complete injection test."}


def action_error_controls():
    rng = random.Random(8306101)
    total_events = 0
    for _ in range(100):
        labels = list(range(MOD))
        rng.shuffle(labels)
        coordinates = {label: i for i, label in enumerate(labels)}
        length = rng.randrange(9, 31)
        cut = rng.randrange(1, length-1)
        actions = [rng.randrange(1, MOD) for _ in range(length)]
        other = actions.copy()
        other[cut] = rng.choice([x for x in range(1, MOD) if x != other[cut]])
        outputs = []
        for state, word in zip((rng.randrange(MOD), rng.randrange(MOD)), (actions, other)):
            output = []
            for action in word:
                state = (state+action) % MOD
                output.append(labels[state])
            outputs.append(output)
            total_events += len(output)
        family = {"plant": {"windows": [{"values": row} for row in outputs]}}
        rows = equations(family, [("plant", cut)])
        assert all(sum(v*coordinates[c] for c, v in row["coefficients"].items())
                   % MOD == 0 for row in rows)
        assert collision_certificate(rows)["certificate"] is None
        shifts = [(coordinates[b]-coordinates[a]) % MOD for a, b in zip(*outputs)]
        assert len(set(shifts[:cut])) == len(set(shifts[cut:])) == 1
        assert shifts[0] != shifts[-1]
    return {"seed": 8306101, "literal_wrong_action_plants": 100,
            "literal_emissions": total_events, "hidden_shuffled_wheel": True,
            "different_offset_before_and_after_error": True,
            "first_changed_output_equals_error_action_column": True}


def nine_message_controls(seqs, families):
    """Literal full-sequence plants, with errors injected only in control plaintext."""
    rng = random.Random(8306103)
    parent = {(name, i): (name, i) for name, seq in seqs.items() for i in range(len(seq))}
    def find(event):
        if parent[event] != event:
            parent[event] = find(parent[event])
        return parent[event]
    for family in families.values():
        first = family["windows"][0]
        for other in family["windows"][1:]:
            # Output0 anchors the shared final L-1 actions; its own action may differ.
            for k in range(1, len(first["values"])):
                parent[find((first["message"], first["start"]+k))] = find(
                    (other["message"], other["start"]+k))
    codes = rng.sample(range(1, MOD), 26)
    assigned = {find(event): rng.randrange(26) for event in parent}
    for family in families.values():
        for occurrence, window in enumerate(family["windows"]):
            assigned[find((window["message"], window["start"]))] = occurrence
    baseline = {name: [assigned[find((name, i))] for i in range(len(seq))]
                for name, seq in seqs.items()}
    labels = list(range(MOD))
    rng.shuffle(labels)
    coordinates = {label: i for i, label in enumerate(labels)}
    initial = {name: rng.randrange(MOD) for name in seqs}
    scenarios = [
        ("one_first_family", [("first_group_core", 1, 4)], False),
        ("one_last_core", [("last_group_core", 2, 2)], False),
        ("one_long_gap", [("last_group_long_gap", 3, 7)], False),
        ("two_same_family", [("last_group_core", 0, 2), ("last_group_core", 0, 6)], False),
        ("two_cross_families", [("last_group_core", 2, 4), ("last_group_long_gap", 2, 8)], False),
        ("adjacent_transposition", [("last_group_core", 0, 2), ("last_group_core", 0, 3)], True),
    ]
    results = []
    for name, errors, transposition in scenarios:
        plain = {n: word.copy() for n, word in baseline.items()}
        events = []
        for family, occurrence, column in errors:
            window = families[family]["windows"][occurrence]
            events.append((window["message"], window["start"]+column))
        if transposition:
            (an, ai), (bn, bi) = events
            assert an == bn and bi == ai+1
            if plain[an][ai] == plain[bn][bi]:
                # Freeze a distinct baseline pair consistently across its class.
                old_root = find((bn, bi))
                replacement = (plain[an][ai]+1) % len(codes)
                for message, word in plain.items():
                    for i in range(len(word)):
                        if find((message, i)) == old_root:
                            word[i] = replacement
            control_base = {n: word.copy() for n, word in plain.items()}
            plain[an][ai], plain[bn][bi] = plain[bn][bi], plain[an][ai]
        else:
            control_base = {n: word.copy() for n, word in plain.items()}
            for message, i in events:
                plain[message][i] = (plain[message][i]+rng.randrange(1, len(codes))) % len(codes)
        cipher = {}
        baseline_cipher = {}
        changed_outputs = 0
        for message, word in plain.items():
            state = baseline_state = initial[message]
            cumulative_difference = 0
            cipher[message] = []
            baseline_cipher[message] = []
            for i, letter in enumerate(word):
                state = (state+codes[letter]) % MOD
                baseline_state = (baseline_state+codes[control_base[message][i]]) % MOD
                cumulative_difference = (cumulative_difference+codes[letter]
                                         -codes[control_base[message][i]]) % MOD
                assert (state-baseline_state) % MOD == cumulative_difference
                cipher[message].append(labels[state])
                baseline_cipher[message].append(labels[baseline_state])
                assert (cipher[message][-1] != baseline_cipher[message][-1]) == bool(cumulative_difference)
                changed_outputs += bool(cumulative_difference)
        if transposition:
            assert changed_outputs == 1
        planted = {family: {"windows": [
            {**window, "values": cipher[window["message"]][window["start"]:
                                                      window["start"]+len(window["values"])]}
            for window in item["windows"]]} for family, item in families.items()}
        boundaries = sorted(set((family, column) for family, _, column in errors))
        base_families = {family: {"windows": [
            {**window, "values": baseline_cipher[window["message"]][window["start"]:
                                                               window["start"]+len(window["values"])]}
            for window in item["windows"]]} for family, item in families.items()}
        base_rows = equations(base_families, [])
        assert all(sum(value*coordinates[label] for label, value in row["coefficients"].items())
                   % MOD == 0 for row in base_rows)
        assert collision_certificate(base_rows)["certificate"] is None
        rows = equations(planted, boundaries)
        assert all(sum(value*coordinates[label] for label, value in row["coefficients"].items())
                   % MOD == 0 for row in rows)
        assert collision_certificate(rows)["certificate"] is None
        results.append({"name": name, "boundaries": [list(x) for x in boundaries],
                        "changed_action_events": [list(x) for x in events],
                        "literal_emissions": sum(map(len, cipher.values())),
                        "baseline_trajectory_comparisons": sum(map(len, cipher.values())),
                        "changed_output_count": changed_outputs,
                        "literal_error_cumulative_shift_verified": True,
                        "independent_message_initial_states": True,
                        "entry_actions_are_distinct_within_every_family": all(
                            len({plain[w["message"]][w["start"]] for w in f["windows"]})
                            == len(f["windows"]) for f in families.values()),
                        "true_injective_wheel_satisfies_all_segment_equations": True,
                        "conditional_test_rejects_true_plant": False})
    return {"seed": 8306103, "cases": results,
            "total_literal_emissions": sum(x["literal_emissions"] for x in results),
            "source_event_lengths_match": True,
            "scope": "Necessary-relation calibration, not blind wheel recovery."}


def finite_audit(families):
    positions = [(name, k) for name, family in families.items()
                 for k in range(1, len(family["windows"][0]["values"])-1)]
    assert len(positions) == 29
    audits = []
    for count in (0, 1, 2):
        cases = []
        ranks, support_sizes = Counter(), Counter()
        for boundaries in combinations(positions, count):
            rows = equations(families, boundaries)
            result = collision_certificate(rows)
            assert result["certificate"] is not None
            # Prefer a smaller proof from one family if it already contradicts.
            # The full-system rank still comes from the full elimination above.
            for family in families:
                indices = [i for i, row in enumerate(rows) if row["origin"]["family"] == family]
                local = collision_certificate([rows[i] for i in indices])["certificate"]
                if local is not None and len(local["row_combination_mod83"]) < len(
                        result["certificate"]["row_combination_mod83"]):
                    result["certificate"] = {"forced_equal_labels": local["forced_equal_labels"],
                        "row_combination_mod83": [[indices[i], value]
                            for i, value in local["row_combination_mod83"]],
                        "certificate_source_family": family}
            assert verify_certificate(rows, result["certificate"])
            ranks[result["rank"]] += 1
            support_sizes[len(result["certificate"]["row_combination_mod83"])] += 1
            cases.append({"boundaries": [list(x) for x in boundaries],
                          "equation_count": len(rows), "rank": result["rank"],
                          "certificate": result["certificate"]})
        assert len(cases) == {0: 1, 1: 29, 2: 406}[count]
        audits.append({"boundary_count": count, "complete_case_count": len(cases),
                       "cross_family_choices_included": True,
                       "rank_histogram": dict(sorted(ranks.items())),
                       "certificate_term_count_histogram": dict(sorted(support_sizes.items())),
                       "every_case_rejects_injective_lookup": True,
                       "every_signed_certificate_replayed": True, "cases": cases})
    return audits


def main():
    seqs, families = load_inputs()
    # Literal calibration comes before conditional Eye conclusions.
    controls = {"tiny": tiny_controls(), "action_errors": action_error_controls(),
                "nine_message": nine_message_controls(seqs, families)}
    result = {
        "status": "conditional_piecewise_translation_exclusion",
        "modulus": MOD,
        "input_sha256": {"results/wheel_constraints.json": sha256(SOURCE),
                         "data/derived/messages.json": sha256(CORPUS)},
        "model": {
            "unknown_lookup": "Injective ciphertext label -> coordinate in F83; arbitrary shared wheel order.",
            "timing": "state += plaintext_action mod83, then emit label at that coordinate.",
            "window_premise": "The final L-1 aligned actions in each registered L-output word agree except at up to two interior action positions in total; action0 may differ.",
            "relaxation": "Each occurrence receives an arbitrary independent offset within each segment; cuts apply to every occurrence of that family.",
            "reset": "Arbitrary entry state for every window; no common reset or literal-prefix premise.",
            "boundary": "A differing action at relative j changes output j and may change every later output; split immediately before output j.",
            "interior": "j=1..L-2; entry output0 and final output L-1 are outside this finite scope.",
        },
        "certificate_schema": {
            "row_combination_mod83": "Sparse [row_index, multiplier] pairs; their signed sum is x[a]-x[b].",
            "equation_order": "Stored family order, increasing segment, increasing other-window index, increasing output column; zero coefficient rows omitted.",
            "row_equation": "x[other[column]]-x[reference[column]]-x[other[segment_begin]]+x[reference[segment_begin]]=0.",
            "replay": "Reconstruct rows from the stored original windows and case boundaries, then sum coefficients mod83; no elimination is used in replay.",
        },
        "families": families,
        "controls": controls,
        "finite_audits": finite_audit(families),
        "limits": [
            "Conditional on the frozen registered windows and the additive-action wheel model.",
            "One/two cuts are counted globally across the three families, including cross-family choices.",
            "Aligned substitutions and adjacent transpositions at two interior positions are covered.",
            "Insertions/deletions can change the correspondence alignment and are outside this test.",
            "Different emission/update timing, nonlinear state actions, and ciphertext repairs are outside this test.",
            "No missing-certificate injection completeness claim, coordinate recovery, plaintext or decoder is inferred.",
        ],
    }
    output = ROOT / "results/wheel_piecewise_probe.json"
    output.write_text(json.dumps(result, indent=2)+"\n", encoding="utf-8", newline="\n")
    print(json.dumps({"controls": controls["tiny"],
                      "literal_emissions": controls["action_errors"]["literal_emissions"]+
                                           controls["nine_message"]["total_literal_emissions"],
                      "finite_cases": [x["complete_case_count"] for x in result["finite_audits"]],
                      "all_signed_certificates_replayed": True}))


if __name__ == "__main__":
    main()
