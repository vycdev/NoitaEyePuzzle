"""Independent W083 replay via the complete equality relation over aligned cells."""

from itertools import combinations, permutations
import re
import sys


def normalize_literal(text):
    return re.sub(r"([A-Z])\1+", r"\1", text)


def physical_packets(root):
    sys.path.insert(0, str(root / "scripts"))
    from corpus import NAMES, load, triangles

    data = load()
    return tuple(
        tuple(trigram["value"] for trigram in triangles(data[name]["rows"]))
        for name in NAMES
    )


def same_partition(letters, glyphs):
    return all(
        (letters[i] == letters[j]) == (glyphs[i] == glyphs[j])
        for i, j in combinations(range(len(letters)), 2)
    )


def scan(packet, heads, tails, starts):
    """Return each placement's first failed test and its prediction evidence."""
    outcomes = {}
    letters_head = "".join(heads)
    tail_positions = [
        tuple(i for i, letter in enumerate(tail) if letter in letters_head)
        for tail in tails
    ]

    for start in starts:
        for i, j in permutations(range(len(packet)), 2):
            h0 = packet[i][start : start + len(heads[0])]
            h1 = packet[j][start : start + len(heads[1])]
            placement = (start, i, j)
            if not (same_partition(heads[0], h0) and same_partition(heads[1], h1)):
                outcomes[placement] = ("local_head", (), ())
                continue
            if not same_partition(letters_head, h0 + h1):
                outcomes[placement] = ("shared_head", (), ())
                continue

            h = h0 + h1
            t0 = packet[i][-len(tails[0]) :]
            t1 = packet[j][-len(tails[1]) :]
            observed = (t0, t1)
            predictions = tuple(
                tuple((k, h[letters_head.index(tail[k])]) for k in positions)
                for tail, positions in zip(tails, tail_positions)
            )
            correct = tuple(
                sum(tail[k] == expected for k, expected in predicted)
                for tail, predicted in zip(observed, predictions)
            )
            if any(len(p) < 5 or c != len(p) for p, c in zip(predictions, correct)):
                stage = "prediction"
            elif not same_partition(letters_head + "".join(tails), h + t0 + t1):
                stage = "full_pair"
            else:
                stage = "witness"
            outcomes[placement] = (stage, predictions, correct)
    return outcomes
