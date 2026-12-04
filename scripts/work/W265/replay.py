"""Literal rail encoder, inverse and independent control certificates."""

import math
from collections import Counter
from itertools import chain, zip_longest


LETTERS = "ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ "


def emit(text, orders):
    ciphertext = []
    for front in range(0, len(text), 10):
        block = text[front:front + 10]
        even, odd = block[::2], block[1::2]
        even_read = [even[column] for column in orders[0] if column < len(even)]
        odd_read = [odd[column] for column in orders[1] if column < len(odd)]
        for letter in chain.from_iterable(zip_longest(even_read, odd_read)):
            if letter is not None:
                ciphertext.append((len(ciphertext) + LETTERS.index(letter)) % 83)
    return ciphertext


def inverse(ciphertext, orders):
    text = []
    for front in range(0, len(ciphertext), 10):
        block = ciphertext[front:front + 10]
        clear = [None] * len(block)
        for rail, order in enumerate(orders):
            observed = block[rail::2]
            present = (column for column in order if column < len(observed))
            for step, (rank, column) in enumerate(zip(observed, present)):
                body_index = front + rail + 2 * step
                letter_index = (rank - body_index) % 83
                clear[2 * column + rail] = LETTERS[letter_index]
        text.extend(clear)
    return "".join(text)


def verify(ciphertext, text, orders):
    if len(orders) != 2 or any(sorted(order) != list(range(5)) for order in orders):
        raise ValueError("Illegal rail order")
    if len(ciphertext) != len(text):
        raise ValueError("Incomplete plaintext")
    for observed, candidate in zip(ciphertext, text):
        if inverse(observed, orders) != candidate or emit(candidate, orders) != observed:
            raise ValueError("Literal rail replay disagrees")


def trigram_table(sections):
    grams = Counter()
    contexts = Counter()
    for section in sections:
        for start in range(len(section) - 2):
            gram = section[start:start + 3]
            grams[gram] += 1
            contexts[gram[:2]] += 1
    result = []
    for a in LETTERS:
        for b in LETTERS:
            count = contexts[a + b]
            for c in LETTERS:
                probability = (1 + grams[a + b + c]) / (len(LETTERS) + count)
                result.append(round(math.log(probability) * 1_000_000_000))
    return result


def score(text, table):
    letters = LETTERS
    lookup = {a + b + c: value for (a, b, c), value in zip(
        ((a, b, c) for a in letters for b in letters for c in letters), table
    )}
    return sum(lookup[body[i:i + 3]] for body in text for i in range(len(body) - 2))


def control(parent, shuffled, compatible):
    if len(parent) != len(shuffled):
        raise ValueError("Control has a different number of bodies")
    details = []
    for source, null in zip(parent, shuffled):
        if len(source) != len(null) or source[:24] != null[:24]:
            raise ValueError("Control changed framing")
        repeat_count = lambda row: sum(row[i] == row[i - 1] for i in range(1, len(row)))
        if repeat_count(source) != repeat_count(null):
            raise ValueError("Control changed the adjacent-repeat count")
        changes = []
        for parity in range(2):
            if Counter(source[parity::2]) != Counter(null[parity::2]):
                raise ValueError("Control changed a rail histogram")
            left = source[24 + parity::2]
            right = null[24 + parity::2]
            changed = sum(a != b for a, b in zip(left, right))
            if 4 * changed < len(left):
                raise ValueError("Control changed too few suffix sites")
            changes.append(changed)
        if compatible and any((rank - i) % 83 >= len(LETTERS) for i, rank in enumerate(null)):
            raise ValueError("Compatible control left the palette")
        details.append(changes)
    return details
