"""Forward wheel replay over the independently reconstructed physical wire."""

from itertools import cycle, groupby

from w394_model import ALPHABET, IDENTITY, MATERIALS
from work.W383.physical_replay import split_quinary, write_rows_with_digits


def move(wheel, amount):
    return wheel[amount:] + wheel[:amount]


def emit(wire, plaintext, law, materials=MATERIALS, pulse_pair=None):
    if len(plaintext) != len(wire.slots) - 2:
        raise ValueError("Plaintext length did not match the physical wire")
    symbols = iter(plaintext)
    values = []
    phase = 0
    rows = groupby(wire.slots, key=lambda slot: slot.cell.pair)
    for (pair, group), choice in zip(rows, cycle(law.order)):
        mat = materials[choice]
        wheel = []
        for char in mat.name + ALPHABET:
            if char not in wheel:
                wheel.append(char)
        phase = (phase if law.carry else 0) + mat.suffix
        if pair == pulse_pair:
            phase += 1
        phase %= len(wheel)
        wheel = move(wheel, phase)
        for slot in group:
            if len(values) < 2:
                values.append(slot.cell.value)
                continue
            values.append(ALPHABET.index(wheel[ALPHABET.index(next(symbols))]))
            wheel = move(wheel, mat.room)
            phase = (phase + mat.room) % len(wheel)
    return tuple(values)


def verify(wire, plaintext, law, materials=MATERIALS, relabel=IDENTITY, pulse_pair=None):
    expected = tuple(slot.cell.value for slot in wire.slots)
    forward = emit(wire, plaintext, law, materials, pulse_pair)
    if forward[:2] != expected[:2] or forward[2:] != tuple(relabel[v] for v in expected[2:]):
        raise AssertionError("Forward chart emission differs from the intended wire")
    inverse_label = {after: before for before, after in enumerate(relabel)}
    restored = forward[:2] + tuple(inverse_label[v] for v in forward[2:])
    if write_rows_with_digits(wire.slots, map(split_quinary, restored)) != wire.rows:
        raise AssertionError("Restored physical pupils differ from the original wire")
    return len(restored), sum(map(len, wire.rows))
