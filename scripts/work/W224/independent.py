"""Whole-cycle encoder, independent of the tandem trial's streaming inverse."""

from string import ascii_uppercase


# Transcribed independently from the F2257-28 and F2257-31 rows.
HITT = tuple(map(int, "6-9-8-10-6-9-7-8-10-7-9-8-10-6-7-9-10-5-7-6-5-7-10".split("-")))
KRYHA = tuple(map(int, "7 6 7 5 6 7 6 8 6 10 5 6 5 7 6 5 9".split()))
ALPHABET = ascii_uppercase + "ÅÄÖ " + "".join(
    char for char in map(chr, range(33, 127)) if char not in ascii_uppercase
)[:53]


def total_steps(gear, stop, start=0):
    turns, rem = divmod(stop, len(gear))
    return turns * sum(gear) + sum((gear + gear)[start:start + rem])


def displacement(stop, h_weight, k_weight, h_origin=0, k_origin=0):
    return (h_weight * total_steps(HITT, stop, h_origin)
            + k_weight * total_steps(KRYHA, stop, k_origin)) % 83


def encode(plaintext, setting, chart):
    mode, keyword, sign, timing = setting
    mixed = sorted(ALPHABET, key=lambda char: (
        (0, keyword.index(char)) if char in keyword else (1, ALPHABET.index(char))
    ))
    physical_deck = [chart[ALPHABET.index(char)] for char in mixed]
    h_weight = int(mode != "kryha")
    k_weight = 0 if mode == "hitt" else sign
    k_origin = int(mode == "shifted")
    first = int(timing == "before")
    return [physical_deck[(ALPHABET.index(char) + displacement(
        stop, h_weight, k_weight, k_origin=k_origin)) % 83]
        for stop, char in enumerate(plaintext, first)]
