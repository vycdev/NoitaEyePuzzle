"""Independent CSV geometry and full forward replay by turning character lists."""

import csv
from dataclasses import dataclass
from itertools import groupby


@dataclass(frozen=True)
class WireCell:
    pair: int
    direction: str
    digits: tuple
    value: int


@dataclass(frozen=True)
class WireSlot:
    cell: WireCell
    side: int
    pupils: tuple


@dataclass(frozen=True)
class Wire:
    slots: tuple
    rows: tuple
    midpoint_sums: tuple


def split_quinary(number):
    prefix, units = divmod(number, 5)
    hundreds, fives = divmod(prefix, 5)
    if not 0 <= hundreds < 5:
        raise ValueError(f"Value outside quinary trigram domain: {number}")
    return hundreds, fives, units


def write_rows_with_digits(slots, digit_groups):
    coordinates = {}
    for slot, digits in zip(slots, digit_groups):
        for pupil, digit in zip(slot.pupils, digits):
            if pupil in coordinates:
                raise ValueError("CSV pupil assigned twice")
            coordinates[pupil] = digit
    rows = []
    for row, pupils in groupby(sorted(coordinates), key=lambda point: point[0]):
        if row != len(rows):
            raise ValueError("Physical row missing")
        digits = []
        for _, x in pupils:
            if x != 2 * len(digits) + row % 2:
                raise ValueError("Pupil gap or wrong stagger")
            digits.append(coordinates[row, x])
        rows.append(tuple(digits))
    if len(rows) % 2:
        raise ValueError("Incomplete last row")
    return tuple(rows)


def build_wire(cells):
    slots = []
    sums = []
    for pair, group in groupby(cells, key=lambda cell: cell.pair):
        if pair != len(sums):
            raise ValueError("CSV row pairs are not consecutive")
        native = []
        for sequence, cell in enumerate(group):
            tile, parity = divmod(sequence, 2)
            a = 6 * tile
            upper = 2 * pair
            lower = upper + 1
            if parity == 0 and cell.direction == "up":
                pupils = ((upper, a), (upper, a + 2), (lower, a + 1))
            elif parity == 1 and cell.direction == "down":
                pupils = ((lower, a + 5), (lower, a + 3), (upper, a + 4))
            else:
                raise ValueError("CSV direction disagrees with the canonical tile pattern")
            native.append((cell, pupils))
        locations = sorted(x for _, pupils in native for _, x in pupils)
        midpoint_sum = locations[0] + locations[-1]
        sums.append(midpoint_sum)
        for cell, pupils in native:
            leftmost = min(x for _, x in pupils)
            side = int(leftmost >= midpoint_sum / 2)
            slots.append(WireSlot(cell, side, pupils))
    slots = tuple(slots)
    return Wire(slots, write_rows_with_digits(slots, (slot.cell.digits for slot in slots)), tuple(sums))


def read_wires(path, names):
    cells = {name: [] for name in names}
    with path.open(newline="") as stream:
        for line in csv.DictReader(stream):
            native = cells[line["message"]]
            digits = tuple(map(int, line["digits_base5"]))
            value = int(line["value"])
            if int(line["index"]) != len(native) or split_quinary(value) != digits:
                raise ValueError("CSV index or rank disagrees with its literal digits")
            native.append(WireCell(int(line["row_pair"]), line["type"], digits, value))
    for name in names:
        if len(cells[name]) < 2 or cells[name][1].value != 66:
            raise ValueError(f"{name}: invalid CSV leading indicator")
    return {name: build_wire(cells[name]) for name in names}


def synthetic_wire(lengths):
    cells = []
    for pair, length in enumerate(lengths):
        for i in range(length):
            value = (105, 66)[len(cells)] if len(cells) < 2 else 0
            cells.append(WireCell(pair, ("up", "down")[i % 2], split_quinary(value), value))
    return build_wire(cells)


def replace_values(wire, values):
    if len(values) != len(wire.slots):
        raise ValueError("Replacement would change the wire length")
    return build_wire(WireCell(slot.cell.pair, slot.cell.direction, split_quinary(value), value)
                      for slot, value in zip(wire.slots, values))


def turn_forward(wire, plain, charts, bank, alphabet, self_update=False):
    if len(plain) != len(wire.slots) - 2:
        raise ValueError("Plaintext length does not match the framed wire")
    values = [slot.cell.value for slot in wire.slots[:2]]
    previous_pair = None
    for slot, char in zip(wire.slots[2:], plain):
        pair = slot.cell.pair
        if pair != previous_pair:
            previous_pair = pair
            wheels = [list(order) for order in charts]
        source = alphabet.index(char)
        side = slot.side
        values.append(bank[alphabet.index(wheels[side][source])])
        target = side if self_update else 1 - side
        pulse = source + 1
        wheels[target] = wheels[target][pulse:] + wheels[target][:pulse]
    return values, write_rows_with_digits(wire.slots, map(split_quinary, values))


def verify(wire, plain, charts, bank, alphabet, self_update=False):
    values, rows = turn_forward(wire, plain, charts, bank, alphabet, self_update)
    if values != [slot.cell.value for slot in wire.slots] or rows != wire.rows:
        raise AssertionError("Offered text does not forward-replay to the complete wire")
    return len(values), sum(map(len, rows))
