"""Conditional algebraic audit of an unknown cyclic ciphertext wheel over F83.

This tests an ASSUMPTION: corresponding isomorph windows encode identical
plaintext and consequently differ by a constant wheel offset. Equality
patterns alone do not prove this assumption. Rejections are conditional.
"""
from __future__ import annotations

import itertools
import json
import random

from corpus import ROOT, load
from structure import equality_pattern

MOD = 83
PATTERNS = {"first_group_core": "a-b-cb-ac", "last_group_core": "ab-c----b-ac",
            "last_group_long_gap": "a-----b---b--a"}


def signature(pattern: str) -> tuple[int, ...]:
    values = []
    for i, char in enumerate(pattern):
        values.append(f"wildcard_{i}" if char == "-" else char)
    return equality_pattern(values)


def find_windows(sequences: dict, pattern: str) -> list[dict]:
    target = signature(pattern)
    width = len(target)
    result = []
    for name, seq in sequences.items():
        for start in range(len(seq) - width + 1):
            sub = seq[start:start + width]
            if equality_pattern(sub) == target:
                result.append({"message": name, "start": start, "values": sub})
    return result


def equations(windows: list[dict]) -> list[list[int]]:
    rows = []
    if not windows:
        return rows
    ref = windows[0]["values"]
    for window in windows[1:]:
        seq = window["values"]
        for i in range(1, len(ref)):
            row = [0] * MOD
            for symbol, coefficient in ((seq[i], 1), (ref[i], -1), (seq[0], -1), (ref[0], 1)):
                row[symbol] = (row[symbol] + coefficient) % MOD
            if any(row):
                rows.append(row)
    return rows


def rref(rows: list[list[int]]) -> tuple[list[list[int]], list[int]]:
    matrix = [r.copy() for r in rows]
    pivots = []
    row_index = 0
    for col in range(MOD):
        pivot = next((i for i in range(row_index, len(matrix)) if matrix[i][col]), None)
        if pivot is None:
            continue
        matrix[row_index], matrix[pivot] = matrix[pivot], matrix[row_index]
        scale = pow(matrix[row_index][col], -1, MOD)
        matrix[row_index] = [(scale * v) % MOD for v in matrix[row_index]]
        for i in range(len(matrix)):
            if i == row_index:
                continue
            factor = matrix[i][col]
            if factor:
                matrix[i] = [(a - factor * b) % MOD for a, b in zip(matrix[i], matrix[row_index])]
        pivots.append(col)
        row_index += 1
        if row_index == len(matrix):
            break
    return matrix[:row_index], pivots


def audit(rows: list[list[int]]) -> dict:
    matrix, pivots = rref(rows)
    free = [i for i in range(MOD) if i not in pivots]
    # Express each wheel ordinal as a linear functional of free variables.
    expressions = [[0] * len(free) for _ in range(MOD)]
    for j, col in enumerate(free):
        expressions[col][j] = 1
    for row, pivot in zip(matrix, pivots):
        expressions[pivot] = [(-row[col]) % MOD for col in free]
    collisions = [[a, b] for a, b in itertools.combinations(range(MOD), 2) if expressions[a] == expressions[b]]
    certificate = None
    if collisions:
        a, b = collisions[0]
        augmented = [row + [int(i == j) for j in range(len(rows))] for i, row in enumerate(rows)]
        reduced, cert_pivots = rref(augmented)
        difference = [0] * MOD
        difference[a], difference[b] = 1, MOD - 1
        multipliers = [0] * len(rows)
        for row, pivot in zip(reduced, cert_pivots):
            factor = difference[pivot]
            difference = [(x - factor * y) % MOD for x, y in zip(difference, row[:MOD])]
            multipliers = [(x + factor * y) % MOD for x, y in zip(multipliers, row[MOD:])]
        assert not any(difference)
        certificate = {"forced_equal": [a, b], "equation_multipliers_mod83": multipliers}
    return {"equations": len(rows), "rank": len(pivots), "nullity": len(free),
            "forced_equal_symbol_pairs": collisions,
            "bijective_wheel_impossible": bool(collisions),
            "caveat": "No forced pair is a necessary-condition pass, not proof that a fully distinct permutation solution exists.",
            "rref": matrix, "pivot_columns": pivots, "collision_certificate": certificate}


def control() -> dict:
    rng = random.Random(20261001)
    labels = list(range(MOD))
    rng.shuffle(labels)
    # An actual mixed wheel with constant shifts must satisfy all equations.
    path = [0, 3, 9, 18, 5, 9, 13, 0, 5]
    windows = [{"values": [labels[(s + x) % MOD] for x in path]} for s in (2, 17, 41, 69)]
    rows = equations(windows)
    inverse = {symbol: i for i, symbol in enumerate(labels)}
    assert all(sum(c * inverse[i] for i, c in enumerate(row)) % MOD == 0 for row in rows)
    result = audit(rows)
    assert not result["bijective_wheel_impossible"]
    bad = [0] * MOD
    bad[3], bad[7] = 1, -1
    contradiction = audit([bad])
    assert [3, 7] in contradiction["forced_equal_symbol_pairs"]
    return {"actual_mixed_wheel_passes": True, "known_collision_detected": True}


def main() -> None:
    seqs = {n: m["values"] for n, m in load().items()}
    families = {}
    all_rows = []
    for name, pattern in PATTERNS.items():
        windows = find_windows(seqs, pattern)
        rows = equations(windows)
        all_rows.extend(rows)
        families[name] = {"pattern": pattern, "windows": windows, "audit": audit(rows)}
        if name == "last_group_core":
            # Dropping a column relaxes the identical-plaintext assumption at that
            # relative position for every occurrence. Passing is only necessary.
            sensitivity = []
            for dropped in range(len(pattern)):
                shortened = [{**w, "values": [v for i, v in enumerate(w["values"]) if i != dropped]} for w in windows]
                check = audit(equations(shortened))
                sensitivity.append({"dropped_relative_position": dropped, "rank": check["rank"],
                                    "forced_collision_count": len(check["forced_equal_symbol_pairs"])})
            families[name]["one_column_relaxation"] = sensitivity
    combined = audit(all_rows)
    result = {"modulus": MOD, "assumption": "ALL listed windows within EACH family encode identical plaintext under a cyclic wheel and constant relative shifts",
              "controls": control(), "families": families, "combined": combined,
              "conclusion": "Contradictions reject the stated conjunction, not all autokey ciphers or meaningful messages. Accidental isomorphs, disrupted matches, different plaintext, homophony or non-cyclic state remain alternatives."}
    (ROOT / "results" / "wheel_constraints.json").write_text(json.dumps(result, indent=2) + "\n", "utf-8", newline="\n")
    print(json.dumps({"families": {n: {"occurrences": len(f["windows"]), "rank": f["audit"]["rank"],
                                         "forced_collisions": len(f["audit"]["forced_equal_symbol_pairs"])} for n, f in families.items()},
                      "combined_rank": combined["rank"], "combined_forced_collisions": len(combined["forced_equal_symbol_pairs"])}, indent=2))


if __name__ == "__main__":
    main()
