#!/usr/bin/env python3
"""Independent objective and event-memory legality audit for frozen maps.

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


def physical_legal_eventwise(bodies: list[list[int]], mapping: list[int]) -> tuple[bool, list[dict[str, Any]]]:
    """Track last cipher event per mapped class, resetting at each body."""
    all_legal = True
    checks = []
    for bi, body in enumerate(bodies):
        last_cipher = [-1] * (max(mapping) + 1)
        conflicts = []
        for position, cipher_label in enumerate(body):
            cls = mapping[cipher_label]
            if last_cipher[cls] == cipher_label:
                conflicts.append({"position": position, "class": cls,
                                  "cipher_label": cipher_label})
            last_cipher[cls] = cipher_label
        body_legal = not conflicts
        all_legal = all_legal and body_legal
        checks.append({"body_index": bi, "legal": body_legal,
                       "same_cipher_repeats": conflicts})
    return all_legal, checks


def physical_legal_projection_oracle(bodies: list[list[int]], mapping: list[int]) -> bool:
    """Independent oracle: each class projection must have no adjacent equal cipher labels."""
    for body in bodies:
        for cls in set(mapping):
            projection = [cipher for cipher in body if mapping[cipher] == cls]
            if any(a == b for a, b in zip(projection, projection[1:])):
                return False
    return True


def exhaustive_physical_control() -> dict[str, Any]:
    """Compare event-memory and projection formulations on all requested tiny cases."""
    from itertools import product
    words = [list(word) for size in range(1, 7)
             for word in product(range(3), repeat=size)]
    mappings = [list(mapping) for mapping in product(range(3), repeat=3)]
    comparisons = 0
    for body in words:
        for mapping in mappings:
            eventwise, _ = physical_legal_eventwise([body], mapping)
            projected = physical_legal_projection_oracle([body], mapping)
            if eventwise != projected:
                raise AssertionError({"body": body, "map": mapping,
                                      "eventwise": eventwise, "projection": projected})
            comparisons += 1
    # Each body resets memory: duplicate cipher labels in separate bodies are legal.
    reset_map = [0, 1, 2]
    reset_bodies = [[0], [0]]
    reset_ok, reset_details = physical_legal_eventwise(reset_bodies, reset_map)
    if not reset_ok or not physical_legal_projection_oracle(reset_bodies, reset_map):
        raise AssertionError("memory was not reset between bodies")
    # The two counterexamples distinguish physical legality from plaintext runs.
    repeated_cipher_ok, _ = physical_legal_eventwise([[0, 1, 0]], [0, 0, 1])
    same_class_repeat_bad, _ = physical_legal_eventwise([[0, 2, 0]], [0, 1, 1])
    if not repeated_cipher_ok or same_class_repeat_bad:
        raise AssertionError("event-memory counterexamples failed")
    return {"oracle": "independent per-class ciphertext projection",
            "words_per_map": len(words), "maps": len(mappings),
            "comparisons": comparisons, "comparison": "pass",
            "body_reset_case": {"bodies": reset_bodies, "legal": reset_ok,
                                 "details": reset_details},
            "ciphertext_aba_case_legal": repeated_cipher_ok,
            "different_cipher_same_class_repeat_legal": same_class_repeat_bad}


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
    legal, memory_checks = physical_legal_eventwise(bodies, mapping)
    for bi, body in enumerate(bodies):
        projected = [mapping[label] for label in body]
        counts = [0] * alphabet
        for x in projected:
            counts[x] += 1
            class_counts[x] += 1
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
                             "legal": memory_checks[bi]["legal"],
                             "same_cipher_repeats": memory_checks[bi]["same_cipher_repeats"]})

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
    parser.add_argument("--weights", type=Path)
    parser.add_argument("--alphabet-size", type=int)
    parser.add_argument("--ciphertext", type=Path)
    parser.add_argument("--case-id")
    parser.add_argument("--candidate", type=Path)
    parser.add_argument("--self-check", "--self-test", action="store_true",
                        help="run only the synthetic exhaustive legality control")
    args = parser.parse_args()
    if args.self_check:
        print(json.dumps({"schema": "recency-recovery-audit-v2-control",
                          "source_sha256": sha256(Path(__file__).resolve()),
                          "control": exhaustive_physical_control()}, indent=2, sort_keys=True))
        return
    if any(value is None for value in (args.weights, args.alphabet_size, args.ciphertext,
                                       args.case_id, args.candidate)):
        parser.error("--weights, --alphabet-size, --ciphertext, --case-id, and --candidate are required")
    if not 2 <= args.alphabet_size <= 64:
        raise ValueError("alphabet size must be in 2..64")
    bodies, _case = load_bodies(args.ciphertext, args.case_id)
    weights = load_weights(args.weights, args.alphabet_size)
    candidate = json.loads(args.candidate.read_text(encoding="utf-8"))
    result = evaluate(bodies, weights, args.alphabet_size, candidate)
    result["correction"] = "eventwise ciphertext memory per mapped class, reset at each body"
    result["exclusive_corrected_attempt"] = "recency_recovery_audit_v2"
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
