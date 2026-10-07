#!/usr/bin/env python3
"""Synthetic audit of additive cycle consistency for arbitrary body offsets."""
from __future__ import annotations

import itertools
import json
import random
import sys
from pathlib import Path
from typing import Iterable

N = 83
LENGTHS = (98, 102, 117, 101, 136, 123, 118, 119)
SEED = 2026100708
DIFFERENCE_BASIS = (18, 21, 26, 33, 35, 41, 48, 59, 60, 64, 69)
SURROGATE_COUNT = 0


def require(ok: bool, message: str) -> None:
    if not ok:
        raise RuntimeError(message)


def old_pair_projection(events: list[tuple[int, int, int, int]], q: Iterable[int], mod: int) -> bool:
    difference_set = {(a - b) % mod for a in q for b in q}
    grouped: dict[tuple[int, int], list[int]] = {}
    for body, pos, cipher, _plain in events:
        grouped.setdefault((body, cipher), []).append(pos % mod)
    return all((a - b) % mod in difference_set
               for positions in grouped.values()
               for a, b in itertools.combinations(positions, 2))


def linear_consistent(events: list[tuple[int, int, int, int]], mod: int,
                      cipher_count: int, body_count: int, plain_count: int) -> tuple[bool, int]:
    """Check X_c - O_b - Q_p = i over the prime field, by elimination."""
    offset0 = cipher_count
    plain0 = offset0 + body_count
    variable_count = plain0 + plain_count
    matrix: list[list[int]] = []
    for body, pos, cipher, plain in events:
        row = [0] * (variable_count + 1)
        row[cipher] = 1
        row[offset0 + body] = (row[offset0 + body] - 1) % mod
        row[plain0 + plain] = (row[plain0 + plain] - 1) % mod
        row[-1] = pos % mod
        matrix.append(row)
    pivot_row = 0
    for col in range(variable_count):
        pivot = next((r for r in range(pivot_row, len(matrix)) if matrix[r][col] % mod), None)
        if pivot is None:
            continue
        matrix[pivot_row], matrix[pivot] = matrix[pivot], matrix[pivot_row]
        row = matrix[pivot_row]
        inv = pow(row[col] % mod, -1, mod)
        for j in range(col, variable_count + 1):
            row[j] = (row[j] * inv) % mod
        for r in range(pivot_row + 1, len(matrix)):
            factor = matrix[r][col] % mod
            if factor:
                other = matrix[r]
                for j in range(col, variable_count + 1):
                    other[j] = (other[j] - factor * row[j]) % mod
        pivot_row += 1
        if pivot_row == len(matrix):
            break
    for row in matrix[pivot_row:]:
        if not any(value % mod for value in row[:variable_count]) and row[-1] % mod:
            return False, pivot_row
    return True, pivot_row


def encode_positive(rng: random.Random) -> tuple[list[int], list[int], list[int], list[list[int]], list[list[int]]]:
    x = list(range(N))
    rng.shuffle(x)
    invx = [x.index(y) for y in range(N)]
    support = rng.sample(range(N), 24)
    # The corrected plant has exactly 24 plaintext classes and an injective
    # rank-to-coordinate table over those classes.
    q = support[:]
    offsets = [rng.randrange(N) for _ in LENGTHS]
    plaintext = [[rng.randrange(len(support)) for _ in range(length)] for length in LENGTHS]
    cipher = [[invx[(i + offsets[b] + q[p]) % N]
               for i, p in enumerate(row)] for b, row in enumerate(plaintext)]
    for b, row in enumerate(plaintext):
        for i, p in enumerate(row):
            require(x[cipher[b][i]] == (i + offsets[b] + q[p]) % N, "planted equation failed")
    require(len(q) == 24 and len(set(q)) == 24, "planted Q must be injective over 24 plaintext classes")
    return x, support, offsets, plaintext, cipher


def to_events(cipher: list[list[int]], plaintext: list[list[int]]) -> list[tuple[int, int, int, int]]:
    require(len(cipher) == len(plaintext), "body count mismatch")
    events = []
    for b, (crow, prow) in enumerate(zip(cipher, plaintext)):
        require(len(crow) == len(prow), "body length mismatch")
        events.extend((b, i, c, p) for i, (c, p) in enumerate(zip(crow, prow)))
    return events


def toy_positive_and_mutation() -> dict[str, object]:
    # Mod-5 known-key plant; two bodies make the shared body-offset variable live.
    mod, cipher_count, body_count, plain_count = 5, 2, 2, 2
    x, offsets, q = [2, 4], [0, 1], [2, 1]
    events = []
    for b in range(body_count):
        for c in range(cipher_count):
            for p in range(plain_count):
                pos = (x[c] - offsets[b] - q[p]) % mod
                events.append((b, pos, c, p))

    def exhaustive(rows: list[tuple[int, int, int, int]]) -> bool:
        # Gauge O_0=0; enumerate every injective X and every shared Q on Z_5.
        for coords in itertools.permutations(range(mod), cipher_count):
            for o1 in range(mod):
                for qvals in itertools.product(range(mod), repeat=plain_count):
                    offs = (0, o1)
                    if all((coords[c] - offs[b] - qvals[p] - pos) % mod == 0
                           for b, pos, c, p in rows):
                        return True
        return False

    consistent, rank = linear_consistent(events, mod, cipher_count, body_count, plain_count)
    require(consistent and exhaustive(events), "toy positive/exhaustive oracle failed")
    corrupted = list(events)
    b, pos, cipher, plain = corrupted[-1]
    corrupted[-1] = (b, pos, 1 - cipher, plain)
    neg_consistent, neg_rank = linear_consistent(corrupted, mod, cipher_count, body_count, plain_count)
    require(not neg_consistent and not exhaustive(corrupted), "toy negative/exhaustive oracle failed")
    return {"modulus": mod, "event_count": len(events), "positive_linear_consistent": consistent,
            "positive_exhaustive_feasible": exhaustive(events), "positive_rank": rank,
            "one_event_mutation_linear_consistent": neg_consistent,
            "one_event_mutation_exhaustive_feasible": exhaustive(corrupted), "negative_rank": neg_rank,
            "enumerated_injective_coordinate_maps": 20, "enumerated_offset_and_q_assignments_per_map": 125}


def main() -> int:
    if sys.flags.optimize != 0:
        raise RuntimeError("optimized Python disables some intended controls")
    # Previously pinned Q has all 83 modular differences, so pair projection
    # admits every ciphertext stream for this menu.
    qdiff = {(a - b) % N for a in DIFFERENCE_BASIS for b in DIFFERENCE_BASIS}
    require(len(DIFFERENCE_BASIS) <= 30 and len(qdiff) == N, "frozen difference-basis control failed")

    # Explicit minimal cycle: old pair test sees only valid phase differences 1/2,
    # while the additive equations leave the nonzero field residual 1.
    cycle = [(0, 0, 0, 0), (0, 1, 0, 1), (0, 2, 1, 0), (0, 4, 1, 1)]
    old_cycle_pass = old_pair_projection(cycle, DIFFERENCE_BASIS, N)
    cycle_consistent, cycle_rank = linear_consistent(cycle, N, 2, 1, 2)
    require(old_cycle_pass and not cycle_consistent, "explicit stronger-than-pair counterexample failed")
    cycle_residual = (0 - 1 - 2 + 4) % N
    require(cycle_residual == 1, "cycle certificate residual changed")

    rng = random.Random(SEED)
    x, q_support, offsets, plaintext, cipher = encode_positive(rng)
    planted = to_events(cipher, plaintext)
    positive_old = old_pair_projection(planted, DIFFERENCE_BASIS, N)
    positive_new, positive_rank = linear_consistent(planted, N, N, len(cipher), len(q_support))
    require(positive_old and positive_new and len(set(x)) == N and len(q_support) == 24,
            "83-label positive control failed")

    # Fixed predeclared corruption: increment the first cipher label by one.
    corrupted_cipher = [row[:] for row in cipher]
    corrupted_cipher[0][0] = (corrupted_cipher[0][0] + 1) % N
    corrupted = to_events(corrupted_cipher, plaintext)
    negative_old = old_pair_projection(corrupted, DIFFERENCE_BASIS, N)
    negative_new, negative_rank = linear_consistent(corrupted, N, N, len(cipher), len(q_support))
    require(negative_old and not negative_new, "83-label fixed mutation did not discriminate")

    toy = toy_positive_and_mutation()
    result = {
        "schema": "offset-rotor-shared-coordinate-cycle-audit-v1",
        "status": "PASS_SYNTHETIC_ONLY",
        "condition": "For known candidate plaintext ranks, every event imposes X_cipher - O_body - Q_plain = position mod 83; the complete system must be linearly consistent over F_83. This retains common cipher-label coordinates, one shared offset per body, and shared plaintext-rank coordinates.",
        "necessary_not_sufficient": "Linear consistency is necessary; it does not enforce X bijection or |image(Q)|<=30. A surviving system is not a candidate decode.",
        "old_relaxation": {"basis": list(DIFFERENCE_BASIS), "basis_size": len(DIFFERENCE_BASIS),
                           "difference_coverage": len(qdiff)},
        "explicit_cycle_counterexample": {"events_body_pos_cipher_plain": [list(e) for e in cycle],
            "old_pair_projection_pass": old_cycle_pass, "additive_cycle_consistent": cycle_consistent,
            "elimination_rank": cycle_rank, "signed_equation_residual_mod_83": cycle_residual},
        "toy_exhaustive_oracle": toy,
        "synthetic_83_label": {"seed": SEED, "lengths": list(LENGTHS), "total_events": sum(LENGTHS),
            "plaintext_class_count": len(q_support), "positive_key_bijective": len(set(x)) == N,
            "positive_q_injective": len(q_support) == 24 and len(set(q_support)) == 24,
            "positive_q_image_size": len(set(q_support)),
            "positive_offsets": offsets, "positive_old_pair_projection_pass": positive_old,
            "positive_additive_system_consistent": positive_new, "positive_elimination_rank": positive_rank,
            "fixed_one_event_mutation": {"body": 0, "position": 0, "cipher_label_increment_mod_83": 1},
            "negative_old_pair_projection_pass": negative_old,
            "negative_additive_system_consistent": negative_new, "negative_elimination_rank": negative_rank},
        "surrogate_count": SURROGATE_COUNT,
        "scope": "No actual/derived Eye data evaluated. No cipher-family exclusion. Condition requires a plaintext candidate and therefore is a conditional structural check; applying it to Eye data needs candidate plaintexts or another source of known plaintext."
    }
    out = Path(__file__).resolve().parent / "RESULT.json"
    with out.open("x", encoding="utf-8", newline="\n") as f:
        json.dump(result, f, ensure_ascii=False, indent=2, allow_nan=False)
        f.write("\n")
    print(json.dumps({"status": result["status"], "old_pair_passes": [old_cycle_pass, positive_old, negative_old],
                      "new_consistency": [cycle_consistent, positive_new, negative_new],
                      "positive_labels": N, "total_events": sum(LENGTHS)}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
