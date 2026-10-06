"""Full-vector synthetic round trips over unrestricted canonical base-5 triples."""
from __future__ import annotations

import itertools
import json
import random
import time
from pathlib import Path

OUT = Path(__file__).resolve().parent
SEED = 2026100619
CODEBOOK_SIZE = 27
BODY_LENGTHS = (31, 29)
PERMS = tuple(itertools.permutations(range(3)))
DIRECTIONS = (False, True)


def digits(label: int) -> tuple[int, int, int]:
    a, rem = divmod(label, 25)
    b, c = divmod(rem, 5)
    return a, b, c


def label_of(t: tuple[int, int, int]) -> int:
    return 25 * t[0] + 5 * t[1] + t[2]


def encode_vector(plain: list[tuple[int, int, int]], perm: tuple[int, int, int], reverse: bool, period: int) -> list[int]:
    # Independent explicit block encoder: serialize each coordinate row, then
    # undo the selected stream direction and per-token slot permutation.
    serial: list[int] = []
    for start in range(0, len(plain), period):
        block = plain[start:start + period]
        for coordinate in range(3):
            serial.extend(row[coordinate] for row in block)
    if reverse:
        serial = list(reversed(serial))
    inv = tuple(perm.index(j) for j in range(3))
    ciphertext = []
    for i in range(0, len(serial), 3):
        # serial digits are in permuted input-slot order; restore canonical slots.
        token = tuple(serial[i + inv[j]] for j in range(3))
        ciphertext.append(label_of(token))
    return ciphertext


def decode_vector(ciphertext: list[int], perm: tuple[int, int, int], reverse: bool, period: int) -> list[tuple[int, int, int]]:
    transformed = [d for value in ciphertext for d in (digits(value)[j] for j in perm)]
    if reverse:
        transformed.reverse()
    # Direct full-vector oracle consumes each reset block as three contiguous
    # coordinate rows; it does not call the encoder or support-mask helpers.
    result: list[tuple[int, int, int]] = []
    cursor = 0
    for start in range(0, len(ciphertext), period):
        width = min(period, len(ciphertext) - start)
        rows = [transformed[cursor + k * width:cursor + (k + 1) * width] for k in range(3)]
        if any(len(row) != width for row in rows):
            raise AssertionError("truncated coordinate row")
        result.extend((rows[0][j], rows[1][j], rows[2][j]) for j in range(width))
        cursor += 3 * width
    if cursor != len(transformed):
        raise AssertionError("unconsumed digit suffix")
    return result


def main() -> None:
    started = time.monotonic()
    rng = random.Random(SEED)
    universe = list(itertools.product(range(5), repeat=3))
    codebook = rng.sample(universe, CODEBOOK_SIZE)
    body_rows = []
    total = 0
    partial_cases = 0
    max_label = 0
    for body_index, n in enumerate(BODY_LENGTHS):
        plain = list(codebook) + [codebook[(i * 7 + body_index) % CODEBOOK_SIZE] for i in range(n - CODEBOOK_SIZE)]
        # Ensure deterministic but varied order while retaining all codewords.
        plain[:CODEBOOK_SIZE] = codebook
        settings = 0
        for perm in PERMS:
            for reverse in DIRECTIONS:
                for period in range(1, n + 1):
                    cipher = encode_vector(plain, perm, reverse, period)
                    recovered = decode_vector(cipher, perm, reverse, period)
                    if recovered != plain:
                        raise AssertionError({"body": body_index, "perm": perm, "reverse": reverse, "period": period})
                    if len(cipher) != n or not all(0 <= value <= 124 for value in cipher):
                        raise AssertionError("carrier must remain in canonical 0..124 domain")
                    max_label = max(max_label, max(cipher))
                    settings += 1
                    total += 1
                    if n % period:
                        partial_cases += 1
        body_rows.append({"body_index": body_index, "length": n, "settings_checked": settings,
                          "contains_full_sampled_codebook": len(set(plain)) >= CODEBOOK_SIZE})
    result = {
        "status": "PASS_FULL_VECTOR_ROUNDTRIPS",
        "scope": "Synthetic algebraic control only; unrestricted canonical carriers 0..124, not the observed 0..82 alphabet. Tests the exact encode/decode inverse for body-local fixed slot permutation, whole-digit direction, reset-aligned period and actual-width final block.",
        "seed": SEED,
        "sampled_codebook": [list(row) for row in codebook],
        "menu": {"slot_permutations": [list(p) for p in PERMS], "directions": list(DIRECTIONS),
                 "periods": "all 1..body_length", "body_lengths": BODY_LENGTHS,
                 "final_partial_block": "width=min(period, remaining tokens)"},
        "settings_checked": total,
        "partial_final_block_cases": partial_cases,
        "maximum_cipher_label": max_label,
        "body_results": body_rows,
        "elapsed_seconds": round(time.monotonic() - started, 3),
    }
    with (OUT / "roundtrip_controls.json").open("x", encoding="utf-8", newline="\n") as f:
        json.dump(result, f, indent=2)
        f.write("\n")


if __name__ == "__main__":
    main()
