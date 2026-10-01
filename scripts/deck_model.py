"""A reproducible toy witness for a remaining hypothesis, NEVER an eye decryption.

Each plaintext letter chooses a fixed permutation of an 83-card deck. The
permutation puts card at index 1..26 on top and shuffles the other positions.
The top card is emitted. These actions forbid immediate repeats and preserve
the equality pattern of repeated plaintext from different initial decks.
"""
from __future__ import annotations

import json
import random
from collections import Counter

from corpus import ROOT
from structure import equality_pattern, stats


def actions(seed: int = 831026) -> list[list[int]]:
    rng = random.Random(seed)
    result = []
    for p in range(26):
        top = p + 1
        rest = [x for x in range(83) if x != top]
        rng.shuffle(rest)
        result.append([top] + rest)
    return result


def encrypt(text: str, permutations: list[list[int]], deck: list[int] | None = None) -> list[int]:
    state = list(range(83)) if deck is None else deck.copy()
    result = []
    for letter in text:
        move = permutations[ord(letter) - 65]
        state = [state[i] for i in move]
        result.append(state[0])
    return result


def decrypt(ciphertext: list[int], permutations: list[list[int]], deck: list[int] | None = None) -> str:
    state = list(range(83)) if deck is None else deck.copy()
    text = []
    for c in ciphertext:
        index = state.index(c)
        if index not in range(1, 27):
            raise ValueError("invalid plaintext position in toy model")
        p = index - 1
        text.append(chr(p + 65))
        state = [state[i] for i in permutations[p]]
    return "".join(text)


def main() -> None:
    permutations = actions()
    rng = random.Random(20261001)
    # Authored synthetic prose; no claim that these are Noita plaintexts.
    text = "EXAMINETHEEVIDENCEKEEPASSUMPTIONSEXPLICITANDVERIFYEVERYTRANSFORMATIONBEFORECLAIMINGASOLUTION" * 24
    ciphertext = encrypt(text, permutations)
    assert decrypt(ciphertext, permutations) == text
    assert all(a != b for a, b in zip(ciphertext, ciphertext[1:]))
    other = list(range(83))
    rng.shuffle(other)
    phrase = text[:70]
    a = encrypt(phrase, permutations)
    b = encrypt(phrase, permutations, other)
    assert equality_pattern(a) == equality_pattern(b)
    # Headers after an external ID are deliberately a hypothesis, not a deduction.
    header = "EXAMINETHEEVIDENCE"
    c1, c2 = encrypt(header + "FIRSTMESSAGE", permutations), encrypt(header + "SECONDMESSAGE", permutations)
    assert c1[:len(header)] == c2[:len(header)]
    result = {"status": "synthetic mechanism witness; NOT FITTED TO OR DECODING THE EYE CORPUS",
              "action_seed": 831026, "shuffle_seed": 20261001,
              "plaintext": text, "ciphertext": ciphertext,
              "statistics": stats(ciphertext), "roundtrip_verified": True,
              "identical_phrase_equality_pattern_verified": True,
              "shared_header_verified": True,
              "why_no_doubles": "Every allowed action brings a non-top card to the top; deck entries stay distinct.",
              "why_isomorphs": "For fixed plaintext, each output selects a deterministic initial-deck index. Changing the initial deck applies a bijection to all outputs, preserving exactly all equalities.",
              "limitations": ["Unknown action permutations are key material; no evidence for these particular seeded random actions.",
                              "External identifiers/common reset are assumed to model the leading symbol; not established by the data.",
                              "Does not reproduce actual numeric values, actual isomorph locations, resynchronizations or the lag-4 rate.",
                              "Flatness and equalities do not identify a unique cipher; this demonstrates compatibility of broad features only."]}
    (ROOT / "results" / "toy_deck_model.json").write_text(json.dumps(result, indent=2) + "\n", "utf-8", newline="\n")
    print(json.dumps({"toy_roundtrip": True, "toy_alphabet": result["statistics"]["distinct"],
                      "toy_no_doubles": result["statistics"]["adjacent_equal"] == 0,
                      "toy_normalized_ioc": result["statistics"]["normalized_ioc"],
                      "toy_isomorph_preservation": True}, indent=2))


if __name__ == "__main__":
    main()
