"""Exhaust both unknown ragged column orders on one anonymous rank packet."""

import itertools
import json
import math
import resource
import sys
from time import process_time


ALPHABET = "ABCDEFGHIJKLMNOPQRSTUVWXYZ "
LENGTHS = (98, 102, 117, 101, 136, 123, 118, 119, 113)
WIDTHS = (5, 6)
CPU_LIMIT = 180
MENU = sum(math.factorial(width) ** 2 for width in WIDTHS)
N = len(ALPHABET)
HEADS = bytes(3 * letter for letter in range(N))
LETTER_OF = bytes([letter for letter in range(26) for _ in range(3)] + [26] * 5)
NEXT = bytes(rank + 1 if rank + 1 < 83 and LETTER_OF[rank + 1] == letter
             else HEADS[letter] for rank, letter in enumerate(LETTER_OF))


def inverse_map(length, order):
    """Return ciphertext offsets in plaintext position order for one pass."""
    quotient, remainder = divmod(length, len(order))
    starts = [0] * len(order)
    position = 0
    for column in order:
        starts[column] = position
        position += quotient + (column < remainder)
    return tuple(starts[column] + row
                 for row, column in (divmod(i, len(order)) for i in range(length)))


def legal_decode(ranks, positions):
    expected = bytearray(HEADS)
    letters = bytearray()
    for position in positions:
        rank = ranks[position]
        letter = LETTER_OF[rank]
        if rank != expected[letter]:
            return None
        expected[letter] = NEXT[rank]
        letters.append(letter)
    return bytes(letters)


def trigram_score(rows, table):
    count = sum(max(0, len(row) - 2) for row in rows)
    return math.fsum(
        table[(a * N + b) * N + c]
        for row in rows for a, b, c in zip(row, row[1:], row[2:])
    ) / count


def candidate_keys(rows, widths, stop, counts):
    """Yield every legal candidate while visiting every ordered key pair."""
    for width in widths:
        orders = list(itertools.permutations(range(width)))
        layouts = [
            tuple(inverse_map(len(row), order) for row in rows) for order in orders
        ]
        counts[width] = 0
        for second, second_maps in zip(orders, layouts):
            if stop():
                return
            intermediate = [
                bytes(row[i] for i in layout) for row, layout in zip(rows, second_maps)
            ]
            for first, first_maps in zip(orders, layouts):
                counts[width] += 1
                decoded = []
                for row, layout in zip(intermediate, first_maps):
                    letters = legal_decode(row, layout)
                    if letters is None:
                        break
                    decoded.append(letters)
                else:
                    yield (width, first, second), decoded


def fit(rows, table, threshold, start):
    counts = {}
    legal = {width: 0 for width in WIDTHS}
    best_key = best_text = None
    best_score = -math.inf
    for key, decoded in candidate_keys(rows, WIDTHS, lambda: process_time() - start >= CPU_LIMIT, counts):
        legal[key[0]] += 1
        score = trigram_score(decoded, table)
        if score > best_score or (score == best_score and key < best_key):
            best_key, best_score, best_text = key, score, decoded
    result = {"evaluated_by_width": counts, "legal_by_width": legal}
    if sum(counts.values()) != MENU or process_time() - start >= CPU_LIMIT:
        return {**result, "status": "cap"}
    if best_key is None:
        return {**result, "status": "no_legal_key"}
    return {
        **result,
        "status": "selected" if best_score >= threshold else "abstained",
        "key": best_key,
        "score": best_score,
        "plaintext": ["".join(ALPHABET[letter] for letter in row) for row in best_text],
    }


def main():
    resource.setrlimit(resource.RLIMIT_CPU, (CPU_LIMIT, CPU_LIMIT + 1))
    with open(sys.argv[1], encoding="utf-8") as file:
        scoring = json.load(file)
    if len(scoring["table"]) != N**3 or not math.isfinite(scoring["threshold"]):
        raise ValueError("Invalid score table or threshold")
    packet = json.load(sys.stdin)
    if set(packet) != {"id", "ciphertext"}:
        raise ValueError("Unexpected packet fields")
    rows = [bytes(row) for row in packet["ciphertext"]]
    if tuple(map(len, rows)) != LENGTHS:
        raise ValueError("Incorrect body lengths")
    if any(max(row) >= 83 or any(a == b for a, b in zip(row, row[1:])) for row in rows):
        raise ValueError("Input must use ranks 0–82 with no adjacent doubles")
    result = fit(rows, scoring["table"], scoring["threshold"], 0.0)
    print(json.dumps({**result, "id": packet["id"], "cpu_seconds": process_time()}))


if __name__ == "__main__":
    main()
