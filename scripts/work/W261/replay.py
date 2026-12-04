"""Physical row encoder for the W261 route and independent Eye frame reader."""

import string


def chart_letters(keyword, mixed):
    head = "ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ "
    tail = sorted(set(string.printable).intersection(map(chr, range(32, 127))) - set(head))
    direct = head + "".join(tail[:53])
    return "".join(dict.fromkeys(keyword + direct)) if mixed else direct


def grid_pass(tape, key, arm):
    width = len(key)
    rows = [tape[start:start + width] for start in range(0, len(tape), width)]
    if arm == "identity":
        return [cell for row in rows for cell in row]
    if arm == "distinct":
        columns = list(zip(key, range(width)))
        return [row[column] for _, column in sorted(columns) for row in rows if column < len(row)]
    assert arm == "tied"
    return [
        cell
        for letter in sorted(set(key))
        for row in rows
        for name, cell in zip(key, row)
        if name == letter
    ]


def grid_encode(tape, passes, arm):
    for key in passes:
        tape = grid_pass(tape, key, arm)
    return tape


def encrypt(text, chart, keyword, mixed, passes, arm, frame):
    alphabet = chart_letters(keyword, mixed)
    tape = [chart[alphabet.index(character)] for character in text]
    return [frame] + grid_encode(tape, passes, arm)
