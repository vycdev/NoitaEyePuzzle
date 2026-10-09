"""Visible controls for fixed-hold key ambiguity; never reads Eye inputs."""
from collections import Counter
from itertools import product
import hashlib
import json
from pathlib import Path
import time

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/hold_source_ambiguity_v1"


def bases(n):
    """Forward physical-position permutations; hold is n-1."""
    b2 = list(range(n))
    for i in range(3, n - 1):
        b2[i] = 3 if i == n - 2 else i + 1
    b1 = b2.copy()
    b1[:3] = [1, 2, 0]
    return b1, b2


def encode(word, base, initial):
    deck = list(initial)
    h = len(deck) - 1
    output = []
    for p in word:
        assert 0 <= p < h
        output.append(deck[p])
        deck[p], deck[h] = deck[h], deck[p]
        moved = [None] * len(deck)
        for i, destination in enumerate(base):
            moved[destination] = deck[i]
        deck = moved
    return tuple(output)


def coupled(word):
    return tuple((p - t) % 3 if p < 3 else p for t, p in enumerate(word))


def no_repeats(values):
    return all(x != y for x, y in zip(values, values[1:]))


def frame_selectors(ciphertext, initial):
    """Remove only the swaps, without using either physical base."""
    frame = list(initial)
    h = len(frame) - 1
    coordinates = []
    for label in ciphertext:
        x = frame.index(label)
        assert x != h
        coordinates.append(x)
        frame[x], frame[h] = frame[h], frame[x]
    return coordinates


def check():
    started = time.monotonic()
    protocol = json.loads((OUT / "PROTOCOL.json").read_text(encoding="utf8"))
    for name, expected in protocol["source_sha256"].items():
        assert hashlib.sha256((ROOT / name).read_bytes()).hexdigest() == expected
    rows = []
    b1, b2 = bases(6)
    for length in range(7):
        law1, law2 = Counter(), Counter()
        for word in product(range(4), repeat=length):
            y1 = encode(word, b1, range(6))
            y2 = encode(word, b2, range(6))
            assert y1 == encode(coupled(word), b2, range(6))
            assert no_repeats(y1) and no_repeats(y2)
            law1[y1] += 1
            law2[y2] += 1
        assert law1 == law2
        rows.append({"length": length, "words": 4 ** length,
                     "distinct_streams": len(law1)})
        assert time.monotonic() - started < protocol["budget_seconds"]
    b1, b2 = bases(83)
    initial = [(37 * i + 11) % 83 for i in range(83)]
    full = []
    lengths = [98, 102, 117, 101, 136, 123, 118, 119, 114]
    for j, length in enumerate(lengths):
        word = tuple((t * t + 17 * t + 31 * j) % 27 for t in range(length))
        ciphertext = encode(word, b1, initial)
        assert ciphertext == encode(coupled(word), b2, initial)
        assert no_repeats(ciphertext)
        coordinates = frame_selectors(ciphertext, initial)
        power = list(range(83))
        for x, p in zip(coordinates, word):
            assert power[x] == p
            power = [b1[i] for i in power]
        full.append(list(ciphertext))
    # An explicit boundary: equality of output laws is not equal encryption.
    y1 = encode([0, 0], b1, range(83))
    y2 = encode([0, 0], b2, range(83))
    yc = encode([0, 2], b2, range(83))
    assert y1 != y2 and y1 == yc
    # Common local plaintext prefixes stay common under the time-indexed map.
    prefix = (0, 0, 1, 2, 3, 26)
    assert coupled(prefix + (4,))[:len(prefix)] == coupled(prefix + (5,))[:len(prefix)]
    result = {
        "status": "PASS_VISIBLE_SYNTHETIC_CONTROLS",
        "tiny_rows": rows,
        "tiny_word_count": sum(row["words"] for row in rows),
        "full_size_lengths": lengths,
        "full_size_event_count": sum(lengths),
        "full_size_streams_sha256": hashlib.sha256(
            json.dumps({"lengths": lengths, "outputs": full},
                       separators=(",", ":")).encode()).hexdigest(),
        "identity_deck_witness": {"input": [0, 0], "b1_output": list(y1),
                                  "b2_output": list(y2), "coupled_input": [0, 2],
                                  "b2_coupled_output": list(yc)},
        "scope": "Visible known-key controls only. No actual Eye input or unknown-key recovery."
    }
    assert time.monotonic() - started < protocol["budget_seconds"]
    return result


if __name__ == "__main__":
    result = check()
    rendered = json.dumps(result, indent=2) + "\n"
    (OUT / "RESULT.json").write_bytes(rendered.encode())
    print(rendered, end="")
