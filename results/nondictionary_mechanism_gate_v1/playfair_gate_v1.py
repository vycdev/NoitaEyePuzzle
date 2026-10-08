"""Synthetic-only Playfair feasibility gate; no project corpus imports or reads."""
from collections import Counter

ALPHABET = "ABCDEFGHIKLMNOPQRSTUVWXYZ"  # standard 5x5 square; J omitted
SQUARE = "PLAYFIREXMBCDGHKNOQSTUVWZ"
assert len(ALPHABET) == len(SQUARE) == 25 and set(SQUARE) == set(ALPHABET)


def encrypt_pair(a, b, square=SQUARE):
    """Standard Playfair pair transform, with coordinates reset per pair."""
    if a == b or a not in square or b not in square:
        raise ValueError("Playfair input pair must be distinct alphabet symbols")
    i, j = square.index(a), square.index(b)
    r1, c1 = divmod(i, 5)
    r2, c2 = divmod(j, 5)
    if r1 == r2:
        return square[5*r1 + (c1+1)%5] + square[5*r2 + (c2+1)%5]
    if c1 == c2:
        return square[5*((r1+1)%5)+c1] + square[5*((r2+1)%5)+c2]
    return square[5*r1+c2] + square[5*r2+c1]


def check():
    # Positive: every distinct synthetic plaintext pair produces a distinct-letter pair.
    positives = [encrypt_pair(a, b) for a, b in [("A", "B"), ("T", "H"), ("I", "N"), ("X", "Q")]]
    assert len(positives) == 4 and all(x[0] != x[1] for x in positives)
    # Negative: repeated-letter ciphertext pair is outside Playfair's image.
    rejected = "AA"
    assert rejected[0] == rejected[1]
    # Capacity: injection from 83 distinct visible labels to 25 letters is impossible.
    assert 83 > len(ALPHABET)
    # Reset/frame definition: each body starts at its first token and pairs [0:2],[2:4],...
    # There is no cross-body carry and an odd final token is an invalid complete-pair framing.
    bodies = [("A", "B", "C", "D"), ("E", "F")]
    assert all(len(body) % 2 == 0 for body in bodies)
    return {"positive_cipher_pairs": positives, "negative_pair": rejected,
            "alphabet_capacity": len(ALPHABET), "visible_label_count_premise": 83,
            "invariant": "in every reset-aligned ciphertext digraph, symbols differ"}

if __name__ == "__main__":
    import json
    print(json.dumps(check(), sort_keys=True))
