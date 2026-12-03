"""Independent forward disk and physical replay for W198."""

import importlib.util
from itertools import groupby
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]


def disk(keyword):
    tail = "ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ " + "".join(map(chr, range(32, 127)))
    base = "".join(dict.fromkeys(tail))[:83]
    return "".join(dict.fromkeys(keyword + base))


def forward_row(plain, chart, sign, indicator, marker_position):
    # Rotate the chart into ciphertext order, then look up each plaintext symbol.
    shift = (indicator if sign == 1 else 83 - indicator) % 83
    shifted_chart = chart[-shift:] + chart[:-shift] if shift else chart
    glyphs = [shifted_chart.index(char) for char in plain]
    if marker_position is not None:
        glyphs.insert(marker_position, indicator)
    return tuple(glyphs)


def reencrypt(raw_rows, plaintext_rows, keyword, sign, mode):
    chart = disk(keyword)
    body_indicator = raw_rows[0][1]
    ciphertext = []
    for pair, (raw, plain) in enumerate(zip(raw_rows, plaintext_rows)):
        local = raw[1:] if pair == 0 else raw
        if mode == "body":
            marker = 0 if pair == 0 else None
            indicator = body_indicator
        else:
            marker = int(mode == "late")
            indicator = local[marker]
        encoded = forward_row(plain, chart, sign, indicator, marker)
        ciphertext.append(raw[:1] + encoded if pair == 0 else encoded)
    assert len(ciphertext) == len(raw_rows) == len(plaintext_rows)
    return tuple(ciphertext)


def physical_input():
    spec = importlib.util.spec_from_file_location("w086_physical", ROOT / "scripts/work/W086/replay.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    panels = module.physical_panels()
    raw_groups = {
        name: tuple(tuple(cell[3] for cell in pair) for _, pair in groupby(cells, key=lambda cell: cell[0]))
        for name, cells in panels.items()
    }
    return raw_groups, module.load()


def verify_picture(expected, ciphertext):
    rows = expected["rows"]
    picture = [[None] * len(row) for row in rows]
    values = [value for row in ciphertext for value in row]
    assert len(values) == len(expected["trigrams"])
    for triangle, value in zip(expected["trigrams"], values):
        outer, bottom = divmod(value, 5)
        top, middle = divmod(outer, 5)
        for (row, column), pupil in zip(triangle["coordinates"], (top, middle, bottom)):
            assert picture[row][column] is None
            picture[row][column] = pupil
    assert picture == rows
    return sum(map(len, picture))
