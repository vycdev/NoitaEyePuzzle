"""Independent W060 encoder and ciphertext-equivalence witness."""

from collections import Counter


# Literal alphabet transcribed independently from the W004 ordering rule.
CHART = "ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ !\"#$%&'()*+,-./0123456789:;<=>?@[\\]^_`abcdefghijklmnopqrstuvwxyz{|}~"[:83]
STEPS = (7, 6, 7, 5, 6, 7, 6, 8, 6, 10, 5, 6, 5, 7, 6, 5, 9)


def encode(text, key):
    phase, slope, intercept = key
    if not (0 <= phase < 17 and 0 < slope < 83 and 0 <= intercept < 83):
        raise ValueError("Illegal replay key")
    cycle = STEPS[phase:] + STEPS[:phase]
    output = []
    for position, symbol in enumerate(text):
        turns, remainder = divmod(position, 17)
        distance = 111 * turns + sum(cycle[:remainder])
        output.append((slope * CHART.index(symbol) + intercept + distance) % 83)
    return output


def verify_text(rows, key, ciphertext):
    return len(rows) == len(ciphertext) and all(
        encode(text, key) == body for text, body in zip(rows, ciphertext)
    )


def same_trail(before, after):
    return (
        len(before) == len(after)
        and (before[0], before[-1]) == (after[0], after[-1])
        and Counter(zip(before[:-1], before[1:])) == Counter(zip(after[:-1], after[1:]))
        and Counter(before) == Counter(after)
    )
