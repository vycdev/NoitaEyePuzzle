"""Literal affine digraph settings and the determinant-based inverse."""

from dataclasses import dataclass
from itertools import product


FIELD = 83
INDICATOR = 66
HEAD = "ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ "
ALPHABET = (HEAD + "".join(chr(i) for i in range(32, 127) if chr(i) not in HEAD))[:FIELD]
KEYWORDS = ("TOXICGOLD", "MAGNUMOPUS")
ARMS = ("full", "diagonal", "swapped")
LENGTHS = (98, 102, 117, 101, 136, 123, 118, 119, 113)


def determinant(matrix):
    a, b, c, d = matrix
    return (a * d - b * c) % FIELD


def inverse(matrix):
    a, b, c, d = matrix
    det = determinant(matrix)
    if not det:
        raise ValueError(f"singular matrix over F{FIELD}: {matrix}")
    scale = pow(det, -1, FIELD)
    return tuple(scale * entry % FIELD for entry in (d, -b, -c, a))


@dataclass(frozen=True)
class Setting:
    word: str
    orientation: str
    phase: int
    arm: str
    matrix: tuple
    vector: tuple

    @property
    def label(self):
        return f"{self.word} {self.orientation} phase {self.phase} {self.arm}"

    @property
    def swapped(self):
        return self.arm == "swapped"

    @property
    def transform(self):
        return self.matrix, self.vector, self.swapped, self.phase


def settings():
    for word, orientation, phase, arm in product(
        KEYWORDS, ("matrix", "transpose"), (0, 1), ARMS
    ):
        a, b, c, d, u, v = map(ALPHABET.index, word[:6])
        if orientation == "transpose":
            b, c = c, b
        if arm == "diagonal":
            b = c = 0
        matrix = (a, b, c, d)
        inverse(matrix)
        yield Setting(word, orientation, phase, arm, matrix, (u, v))


def decode_pair(y0, y1, inv, vector, swapped):
    a, b, c, d = inv
    y0 -= vector[0]
    y1 -= vector[1]
    pair = ((a * y0 + b * y1) % FIELD, (c * y0 + d * y1) % FIELD)
    return pair[::-1] if swapped else pair


def decode(wire, setting):
    phase = setting.phase
    if phase and wire[0] != INDICATOR:
        raise ValueError("phase one requires a fixed leading 66")
    inv = inverse(setting.matrix)
    plain = []
    for i in range(phase, len(wire) - 1, 2):
        plain.extend(decode_pair(wire[i], wire[i + 1], inv, setting.vector, setting.swapped))
    if (len(wire) - phase) % 2:
        plain.append((wire[-1] - setting.vector[0]) % FIELD)
    return tuple(plain)


def render(ranks):
    return "".join(ALPHABET[value] for value in ranks)
