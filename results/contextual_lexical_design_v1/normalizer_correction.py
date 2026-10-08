"""Synthetic exhaustive check of the renewal normalizer identity."""
from __future__ import annotations

from itertools import product
import json
import math

from score import WB, contextual_raw


def check() -> dict:
    alphabet = "ab"
    counts = {
        ("a",): 3, ("b",): 2,
        ("a", "a"): 2, ("a", "b"): 1, ("b", "a"): 1,
        ("a", "a", "b"): 1,
    }
    word_counts = {"a": 2, "ab": 3, "ba": 1}
    total = sum(word_counts.values())
    model = WB(alphabet, counts)

    # This is the old lexical length-mass recurrence, not a fitted quantity.
    q = {}
    for word, count in word_counts.items():
        q[len(word)] = q.get(len(word), 0.0) + 0.5 * count / total
    q[1] = q.get(1, 0.0) + 0.5
    assert abs(sum(q.values()) - 1.0) < 1e-12
    z = [0.0] * 7
    z[0] = 1.0
    for n in range(1, len(z)):
        z[n] = sum(prob * z[n - length]
                   for length, prob in q.items() if length <= n)

    enum = []
    for n in range(len(z)):
        mass = sum(contextual_raw("".join(chars), alphabet, word_counts, model)
                   for chars in product(alphabet, repeat=n))
        enum.append(mass)
        assert abs(mass - z[n]) < 1e-12, (n, mass, z[n])

    # Assert context-dependent emissions really occur in the example, while
    # their total probability and induced token-length distribution do not.
    assert abs(model.p((), "a") - model.p(("a",), "a")) > 1e-6
    for context in [(), ("a",), ("b", "a", "b")]:
        char_mass = sum(model.p(context, c) for c in alphabet)
        assert abs(char_mass - 1.0) < 1e-12

    return {
        "status": "PASS",
        "alphabet": alphabet,
        "word_counts": word_counts,
        "token_length_mass_q": {str(k): q[k] for k in sorted(q)},
        "renewal_Z_by_length": z,
        "exhaustive_contextual_string_mass_by_length": enum,
        "lengths_checked": [0, len(z) - 1],
        "strings_enumerated": sum(len(alphabet) ** n for n in range(len(z))),
        "contextual_character_probabilities_differ_by_context": True,
        "claim": "For each n, sum_x contextual_raw(x) over |x|=n equals old renewal Z_n.",
        "scope": "synthetic toy model only; no project, source, candidate, or truth data read",
    }


if __name__ == "__main__":
    print(json.dumps(check(), indent=2, sort_keys=True))
