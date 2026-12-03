"""Verify ragged transposition and tag legality with literal index-list grids."""

from itertools import permutations
from math import fsum


SYMBOLS = "ABCDEFGHIJKLMNOPQRSTUVWXYZ "
BLOCKS = [tuple(range(start, start + 3)) for start in range(0, 78, 3)] + [tuple(range(78, 83))]
CHART = {rank: symbol for symbol, block in zip(SYMBOLS, BLOCKS) for rank in block}
RANKS = dict(zip(SYMBOLS, BLOCKS))
HEADS = {block[0] for block in BLOCKS}


def forward(tape, order):
    width = len(order)
    grid = [tape[start:start + width] for start in range(0, len(tape), width)]
    return [row[column] for column in order for row in grid if len(row) > column]


def undo(tape, order):
    width = len(order)
    grid = [[None for _ in tape[start:start + width]] for start in range(0, len(tape), width)]
    ranks = iter(tape)
    for column in order:
        for row in grid:
            if len(row) > column:
                row[column] = next(ranks)
    return [rank for row in grid for rank in row]


def encode(text, key):
    _, first, second = key
    visits = {}
    ranks = []
    for symbol in text:
        count = visits.get(symbol, 0)
        bank = RANKS[symbol]
        ranks.append(bank[count % len(bank)])
        visits[symbol] = count + 1
    return forward(forward(ranks, first), second)


def validate_key(key, widths=(5, 6)):
    width, first, second = key
    return width in widths and list(range(width)) == sorted(first) == sorted(second)


def decode_all(ciphertext, key):
    _, first, second = key
    text = []
    for body in ciphertext:
        ranks = undo(undo(body, second), first)
        row = "".join(CHART[rank] for rank in ranks)
        if encode(row, key) != list(body):
            return None
        text.append(row)
    return text


def score(text, table):
    strides = dict(zip(SYMBOLS, range(len(SYMBOLS))))
    values = []
    for body in text:
        for i in range(len(body) - 2):
            a, b, c = map(strides.__getitem__, body[i:i + 3])
            values.append(table[729 * a + 27 * b + c])
    return fsum(values) / len(values)


def offsets(length, order):
    """Map original positions to emitted positions by sorting literal tapes."""
    tape = forward(range(length), order)
    return sorted(range(length), key=tape.__getitem__)


def legal_settings(ciphertext, widths=(5, 6)):
    """Independently enumerate legal settings using a necessary head-rank test."""
    remaining = {}
    candidates = {}
    for width in widths:
        orders = list(permutations(range(width)))
        position_maps = {
            length: [offsets(length, order) for order in orders]
            for length in {len(body) for body in ciphertext}
        }
        admissible = []
        for body in ciphertext:
            maps = position_maps[len(body)]
            relevant = {layout[0] for layout in maps}
            masks = {
                site: sum(1 << i for i, layout in enumerate(maps) if body[layout[site]] in HEADS)
                for site in relevant
            }
            admissible.append([masks[layout[0]] for layout in maps])
        prefix_counts = [0] * len(ciphertext)
        for i, first in enumerate(orders):
            mask = (1 << len(orders)) - 1
            for j, body_masks in enumerate(admissible):
                mask &= body_masks[i]
                prefix_counts[j] += bin(mask).count("1")
                if not mask:
                    break
            while mask:
                bit = mask & -mask
                mask ^= bit
                key = (width, first, orders[bit.bit_length() - 1])
                text = decode_all(ciphertext, key)
                if text is not None:
                    candidates[key] = text
        remaining[width] = prefix_counts
    return candidates, remaining
