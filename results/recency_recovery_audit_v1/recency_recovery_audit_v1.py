#!/usr/bin/env python3
"""Independent objective and physical-legality audit for frozen map candidates.

Inputs are limited to the sanitized ciphertext JSON, a dense train-only A^4
weight table, and one solver candidate JSON. No truth map or language corpus is
loaded by this program.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
from pathlib import Path
from typing import Any


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def load_bodies(path: Path, case_id: str) -> tuple[list[list[int]], dict[str, Any]]:
    doc = json.loads(path.read_text(encoding="utf-8"))
    cases = doc.get("cases")
    if not isinstance(cases, list):
        raise ValueError("ciphertext JSON has no cases array")
    matches = [c for c in cases if c.get("case_id") == case_id]
    if len(matches) != 1:
        raise ValueError(f"expected one case_id={case_id!r}, found {len(matches)}")
    case = matches[0]
    bodies = case.get("ciphertext_bodies")
    if not isinstance(bodies, list) or not bodies:
        raise ValueError("case has no ciphertext_bodies")
    for bi, body in enumerate(bodies):
        if not isinstance(body, list) or any(type(x) is not int or not 0 <= x < 83 for x in body):
            raise ValueError(f"body {bi} must be an array of integer labels in 0..82")
    return bodies, case


def load_weights(path: Path, alphabet: int) -> list[float]:
    tokens = path.read_text(encoding="ascii").split()
    expected = alphabet ** 4
    if len(tokens) != expected:
        raise ValueError(f"weight table has {len(tokens)} values, expected {expected}")
    values = [float(x) for x in tokens]
    if any(not math.isfinite(x) or x < 0 for x in values):
        raise ValueError("weights must be finite and nonnegative")
    return values


def evaluate(bodies: list[list[int]], weights: list[float], alphabet: int,
             candidate: dict[str, Any]) -> dict[str, Any]:
    if candidate.get("alphabet_size") != alphabet:
        raise ValueError("candidate alphabet_size does not match requested alphabet")
    mapping = candidate.get("map")
    if not isinstance(mapping, list) or len(mapping) != 83 or any(
            type(x) is not int or not 0 <= x < alphabet for x in mapping):
        raise ValueError("candidate map must contain 83 integer classes in range")

    class_counts = [0] * alphabet
    quad_sum = 0.0
    windows = 0
    body_results = []
    legal = True
    for bi, body in enumerate(bodies):
        projected = [mapping[label] for label in body]
        counts = [0] * alphabet
        for x in projected:
            counts[x] += 1
            class_counts[x] += 1
        repeats = [cls for cls in range(alphabet)
                   if any(a == b == cls for a, b in zip(projected, projected[1:]))]
        body_legal = not repeats
        legal = legal and body_legal
        local_sum = 0.0
        local_windows = 0
        for i in range(max(0, len(body) - 3)):
            a, b, c, d = (mapping[body[i]], mapping[body[i + 1]],
                          mapping[body[i + 2]], mapping[body[i + 3]])
            ix = ((a * alphabet + b) * alphabet + c) * alphabet + d
            local_sum += weights[ix]
            local_windows += 1
        quad_sum += local_sum
        windows += local_windows
        body_results.append({"body_index": bi, "positions": len(body),
                             "windows": local_windows, "quad_sum": local_sum,
                             "adjacent_repeat_classes": repeats,
                             "legal": body_legal})

    positions = sum(map(len, bodies))
    entropy = 0.0
    if positions:
        for count in class_counts:
            if count:
                p = count / positions
                entropy -= p * math.log(p)
    normalized_entropy = entropy / math.log(alphabet)
    score = quad_sum * normalized_entropy
    reported = {name: candidate.get(name) for name in
                ("quad_sum", "normalized_entropy", "score")}
    differences = {}
    for name, actual in (("quad_sum", quad_sum),
                         ("normalized_entropy", normalized_entropy),
                         ("score", score)):
        value = candidate.get(name)
        differences[name] = (None if not isinstance(value, (int, float)) else value - actual)
    numeric_match = all(
        isinstance(candidate.get(name), (int, float)) and
        abs(candidate[name] - actual) <= 1e-10 * max(1.0, abs(actual))
        for name, actual in (("quad_sum", quad_sum),
                             ("normalized_entropy", normalized_entropy),
                             ("score", score)))
    return {
        "schema": "recency-recovery-audit-v1",
        "alphabet_size": alphabet,
        "cipher_labels": 83,
        "bodies": len(bodies),
        "positions": positions,
        "windows": windows,
        "class_position_counts": class_counts,
        "quad_sum_recomputed": quad_sum,
        "normalized_entropy_recomputed": normalized_entropy,
        "score_recomputed": score,
        "reported_objective": reported,
        "reported_minus_recomputed": differences,
        "objective_fields_match": numeric_match,
        "physically_legal_all_bodies": legal,
        "body_checks": body_results,
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--weights", required=True, type=Path)
    parser.add_argument("--alphabet-size", required=True, type=int)
    parser.add_argument("--ciphertext", required=True, type=Path)
    parser.add_argument("--case-id", required=True)
    parser.add_argument("--candidate", required=True, type=Path)
    args = parser.parse_args()
    if not 2 <= args.alphabet_size <= 64:
        raise ValueError("alphabet size must be in 2..64")
    bodies, _case = load_bodies(args.ciphertext, args.case_id)
    weights = load_weights(args.weights, args.alphabet_size)
    candidate = json.loads(args.candidate.read_text(encoding="utf-8"))
    result = evaluate(bodies, weights, args.alphabet_size, candidate)
    source = Path(__file__).resolve()
    result["receipts"] = {
        "evaluator_source": source.name,
        "evaluator_source_sha256": sha256(source),
        "ciphertext_sha256": sha256(args.ciphertext),
        "weights_sha256": sha256(args.weights),
        "candidate_sha256": sha256(args.candidate),
        "case_id": args.case_id,
    }
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
