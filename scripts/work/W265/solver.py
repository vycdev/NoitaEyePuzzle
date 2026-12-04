"""Frozen W265 selector. Input is one anonymous packet on stdin."""

import json
import math
import resource
import sys
from collections import defaultdict
from itertools import permutations, product
from operator import add
from time import process_time


ALPHABET = "ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ "
LENGTHS = (98, 102, 117, 101, 136, 123, 118, 119, 113)
LANGUAGES = ("EN", "FI")
MODULUS = 83
SCALE = 10**9
SIZE = len(ALPHABET)
TRIGRAMS = sum(n - 2 for n in LENGTHS)
CPU_LIMIT = 120
ORDERS = tuple(permutations(range(5)))
ORDER_PAIRS = tuple(product(range(len(ORDERS)), repeat=2))
MENU = len(ORDER_PAIRS)
INVERSES = tuple(
    tuple(tuple(eligible.index(column) for column in range(width))
          for width in range(6)
          for eligible in [tuple(column for column in order if column < width)])
    for order in ORDERS
)
RANK = {letter: value for value, letter in enumerate(ALPHABET)}


def key_orders(pair):
    return tuple(ORDERS[index] for index in pair)


def key_indices(orders):
    return tuple(ORDERS.index(tuple(order)) for order in orders)


def cell(length, position):
    block, offset = divmod(position, 10)
    column, parity = divmod(offset, 2)
    block_start = 10 * block
    width = (min(10, length - block_start) + 1 - parity) // 2
    return block_start + parity, (parity, width, column)


def offsets(length, pair):
    result = []
    for i in range(length):
        base, (parity, width, column) = cell(length, i)
        result.append(base + 2 * INVERSES[pair[parity]][width][column])
    return result


def encode(text, pair):
    ciphertext = [0] * len(text)
    for letter, emitted in zip(text, offsets(len(text), pair)):
        ciphertext[emitted] = (RANK[letter] + emitted) % MODULUS
    return ciphertext


def declock(row):
    return bytes((symbol - i) % MODULUS for i, symbol in enumerate(row))


def decode(row, pair):
    return "".join(ALPHABET[row[position]] for position in offsets(len(row), pair))


def train(sections):
    counts = [0] * SIZE**3
    contexts = [0] * SIZE**2
    for text in sections:
        row = tuple(map(RANK.__getitem__, text))
        for a, b, c in zip(row, row[1:], row[2:]):
            context = a * SIZE + b
            counts[context * SIZE + c] += 1
            contexts[context] += 1
    return [round(SCALE * math.log((count + 1) / (contexts[i // SIZE] + SIZE)))
            for i, count in enumerate(counts)]


def direct_score(texts, table):
    total = 0
    for text in texts:
        row = tuple(map(RANK.__getitem__, text))
        total += sum(table[(a * SIZE + b) * SIZE + c] for a, b, c in zip(row, row[1:], row[2:]))
    return total


def score_groups(lengths):
    """Group the trigram sites whose three offsets transform identically."""
    groups = defaultdict(list)
    start = 0
    for length in lengths:
        cells = [cell(length, i) for i in range(length)]
        for a, b, c in zip(cells, cells[1:], cells[2:]):
            groups[(a[1], b[1], c[1])].append((start + a[0], start + b[0], start + c[0]))
        start += length
    return groups


def all_scores(rows, tables):
    """Score all 14,400 keys exactly, reusing repeated trigram contributions."""
    tape = b"".join(rows)
    scores = [[0] * MENU for _ in tables]
    for shape, sites in score_groups(tuple(map(len, rows))).items():
        choices = [tuple(2 * INVERSES[index][width][column] for index in range(len(ORDERS)))
                   for _, width, column in shape]
        parities = tuple(parity for parity, _, _ in shape)
        by_order = [tuple(values[pair[parity]] for values, parity in zip(choices, parities))
                    for pair in ORDER_PAIRS]
        indices = {
            (x, y, z): tuple((tape[a + x] * SIZE + tape[b + y]) * SIZE + tape[c + z]
                             for a, b, c in sites)
            for x, y, z in dict.fromkeys(by_order)
        }
        for language, table in enumerate(tables):
            sums = {choice: sum(map(table.__getitem__, keys)) for choice, keys in indices.items()}
            scores[language] = list(map(add, scores[language], map(sums.__getitem__, by_order)))
    return scores


def distinct_rails(rows):
    rail_counts = []
    for parity in range(2):
        images = set()
        for order in range(len(ORDERS)):
            pair = (order, order)
            images.add(bytes(row[position] for row in rows
                             for position in offsets(len(row), pair)[parity::2]))
        rail_counts.append(len(images))
    return rail_counts


def validate(packet):
    if set(packet) != {"id", "ciphertext"} or not isinstance(packet["id"], str):
        raise ValueError("Expected an opaque ID and ciphertext only")
    rows = packet["ciphertext"]
    if tuple(map(len, rows)) != LENGTHS:
        raise ValueError("Expected the nine canonical body lengths")
    if any(type(x) is not int or not 0 <= x < MODULUS for row in rows for x in row):
        raise ValueError("Ciphertext must contain integer ranks in [0,83)")
    return rows


def fit(packet, model):
    rows = tuple(map(declock, validate(packet)))
    illegal = sum(rank >= SIZE for row in rows for rank in row)
    common = {"id": packet["id"], "menu": MENU, "illegal_cells": illegal}
    if illegal:
        return {**common, "status": "no_legal_route", "scoreable": 0, "best": {}, "selected": None}
    tables = [model["tables"][language] for language in LANGUAGES]
    thresholds = model["thresholds"]
    best = {}
    for language, scores in zip(LANGUAGES, all_scores(rows, tables)):
        winner = max(range(MENU), key=scores.__getitem__)
        pair = ORDER_PAIRS[winner]
        score = scores[winner]
        best[language] = {
            "key": key_orders(pair),
            "score": score,
            "margin": score - thresholds[language],
            "top_ties": scores.count(score),
            "runner_up": max(value for i, value in enumerate(scores) if i != winner),
            "plaintext": [decode(row, pair) for row in rows],
        }
    winner = max(LANGUAGES, key=lambda language: best[language]["margin"])
    selected = winner if best[winner]["margin"] >= 0 else None
    rail_counts = distinct_rails(rows)
    return {
        **common,
        "status": "selected" if selected else "abstained",
        "scoreable": MENU,
        "distinct_by_rail": rail_counts,
        "distinct_plaintexts": math.prod(rail_counts),
        "best": best,
        "selected": selected,
    }


def main():
    resource.setrlimit(resource.RLIMIT_CPU, (CPU_LIMIT, CPU_LIMIT))
    with open(sys.argv[1], encoding="utf-8") as file:
        model = json.load(file)
    result = fit(json.load(sys.stdin), model)
    print(json.dumps({"selection": result, "cpu_seconds": process_time()}, sort_keys=True))


if __name__ == "__main__":
    main()
