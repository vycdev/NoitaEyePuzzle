"""Synthetic-only control for body-local trigram digit-slot permutations."""
from __future__ import annotations

import itertools
import json
import random
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent
LENGTHS = [98, 102, 117, 101, 136, 123, 118, 119]
PERMS = list(itertools.permutations(range(3)))
DIRECTIONS = (False, True)
MAX_PERIOD = 136
SUPPORT_LIMIT = 30
POSITIVE_SEED = 2026100617
NEGATIVE_SEED = 2026100618


def unpack(label: int) -> tuple[int, int, int]:
    a, rem = divmod(label, 25)
    b, c = divmod(rem, 5)
    return a, b, c


def pack(digits: tuple[int, int, int] | list[int]) -> int:
    return 25 * digits[0] + 5 * digits[1] + digits[2]


def decode(body: list[int], perm: tuple[int, int, int], reverse: bool, period: int) -> set[tuple[int, int, int]]:
    stream = [d for value in body for d in (unpack(value)[i] for i in perm)]
    if reverse:
        stream.reverse()
    support: set[tuple[int, int, int]] = set()
    n = len(body)
    for start in range(0, n, period):
        width = min(period, n - start)
        offset = 3 * start
        rows = [stream[offset + j * width:offset + (j + 1) * width] for j in range(3)]
        support.update(zip(*rows))
    return support


def encode(plaintext: list[tuple[int, int, int]], perm: tuple[int, int, int], reverse: bool, period: int) -> list[int]:
    transformed: list[int] = []
    for start in range(0, len(plaintext), period):
        block = plaintext[start:start + period]
        transformed.extend(plaintext[start + j][k] for k in range(3) for j in range(len(block)))
    if reverse:
        transformed.reverse()
    inverse = [perm.index(i) for i in range(3)]
    result = []
    for i in range(0, len(transformed), 3):
        transformed_token = transformed[i:i + 3]
        canonical = tuple(transformed_token[inverse[j]] for j in range(3))
        label = pack(canonical)
        if label > 82:
            raise ValueError("plant escaped canonical 0..82 carrier alphabet")
        result.append(label)
    return result


def search_body(body: list[int]) -> dict:
    best = None
    checked = 0
    all_hits = []
    for perm in PERMS:
        for reverse in DIRECTIONS:
            for period in range(1, min(MAX_PERIOD, len(body)) + 1):
                support = decode(body, perm, reverse, period)
                checked += 1
                size = len(support)
                row = {"permutation": list(perm), "reverse": reverse, "period": period, "support": size}
                if best is None or size < best["support"]:
                    best = row
                if size <= SUPPORT_LIMIT:
                    all_hits.append(row)
    return {"settings_checked": checked, "minimum": best, "support_le_30_count": len(all_hits), "support_le_30": all_hits}


def make_positive() -> dict:
    rng = random.Random(POSITIVE_SEED)
    codebook = list(itertools.islice(itertools.product(range(3), repeat=3), 27))
    rows = []
    bodies = []
    for i, n in enumerate(LENGTHS):
        perm = PERMS[(2 * i + 1) % 6]
        reverse = bool(i % 2)
        period = 3 + (i * 5) % 13
        plaintext = [codebook[(j + rng.randrange(27)) % 27] for j in range(n)]
        # Ensure each body actually exercises the entire shared 27-word codebook.
        plaintext[:27] = codebook
        body = encode(plaintext, perm, reverse, period)
        bodies.append(body)
        rows.append({"permutation": list(perm), "reverse": reverse, "period": period,
                     "source_support": 27, "body_length": n})
    return {"seed": POSITIVE_SEED, "shared_codebook": [list(x) for x in codebook],
            "planted_settings": rows, "bodies": bodies}


def make_negative() -> dict:
    rng = random.Random(NEGATIVE_SEED)
    bodies = [[rng.randrange(83) for _ in range(n)] for n in LENGTHS]
    return {"seed": NEGATIVE_SEED, "bodies": bodies}


def main() -> None:
    started = time.monotonic()
    positive = make_positive()
    negative = make_negative()
    positives = [search_body(body) for body in positive["bodies"]]
    negatives = [search_body(body) for body in negative["bodies"]]
    positive_ok = all(row["minimum"]["support"] <= SUPPORT_LIMIT for row in positives)
    planted_ok = all(any(hit["permutation"] == plant["permutation"] and hit["reverse"] == plant["reverse"] and
                             hit["period"] == plant["period"] and hit["support"] == 27
                             for hit in result["support_le_30"])
                     for result, plant in zip(positives, positive["planted_settings"]))
    negative_rejected = all(row["minimum"]["support"] > SUPPORT_LIMIT for row in negatives)
    result = {
        "status": "PASS_SYNTHETIC_CONTROLS" if positive_ok and planted_ok and negative_rejected else "CONTROL_MISMATCH",
        "scope": "Per-body independent fixed within-trigram digit permutation, whole-digit direction, and reset-aligned period; per-body support<=30 is a necessary filter only, not pooled codebook compatibility.",
        "menu": {"permutations": [list(p) for p in PERMS], "directions": list(DIRECTIONS),
                 "periods": "1..min(136,body_length)", "support_limit": SUPPORT_LIMIT, "body_lengths": LENGTHS},
        "positive": {"plant": positive, "body_results": positives, "all_bodies_pass_filter": positive_ok,
                     "all_planted_settings_recovered": planted_ok},
        "negative": {"plant": negative, "body_results": negatives, "all_bodies_fail_filter": negative_rejected},
        "elapsed_seconds": round(time.monotonic() - started, 3),
    }
    with (OUT / "controls.json").open("x", encoding="utf-8", newline="\n") as f:
        json.dump(result, f, indent=2)
        f.write("\n")


if __name__ == "__main__":
    main()
