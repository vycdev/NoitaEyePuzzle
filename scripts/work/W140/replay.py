"""Site-to-card replay, including direct permutation checks at stops."""

import csv
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts"))
from corpus import NAMES, triangles


def reset(keyword, alphabet, chart):
    remaining = list(chart)
    leading = []
    for symbol in keyword:
        card = chart[alphabet.index(symbol)]
        if card in remaining:
            remaining.remove(card)
            leading.append(card)
    return leading + remaining


def move(deck, read, h, width):
    if read == 2 * width:
        deck = deck.copy()
        deck[h], deck[width + h], deck[-1] = deck[width + h], deck[-1], deck[h]
        return deck
    rotation = (read + 1) % width
    front, back = deck[:width], deck[width:-1]
    cut = width - rotation
    return back + front[cut:] + front[:cut] + [deck[-1]]


def encode(text, deck, ordinary, h):
    width = len(ordinary)
    glyphs = []
    for character in text:
        read = 2 * width if character == " " else ordinary.index(character)
        glyphs.append(deck[read])
        deck = move(deck, read, h, width)
    return glyphs, deck


def direct_permutation(read, h, width):
    j = 2 * width
    if read == j:
        destinations = list(range(j + 1))
        destinations[h], destinations[j], destinations[width + h] = j, width + h, h
        return destinations
    return (
        [width + (old + read + 1) % width for old in range(width)]
        + list(range(width))
        + [j]
    )


def apply_direct(deck, destinations):
    assert sorted(destinations) == list(range(len(deck)))
    result = [None] * len(deck)
    for old_site, glyph in enumerate(deck):
        result[destinations[old_site]] = glyph
    return result


def check(glyphs, text, failure, deck, ordinary, h):
    """Rebuild the prefix from characters, then certify the first bad site."""
    width = len(ordinary)
    prefix, final = encode(text, deck, ordinary, h)
    assert prefix == list(glyphs[:len(text)])
    if failure is None:
        assert len(text) == len(glyphs)
        return
    index, card, site = failure
    assert index == len(text) < len(glyphs) and glyphs[index] == card
    if text:
        _, before = encode(text[:-1], deck, ordinary, h)
        read = 2 * width if text[-1] == " " else ordinary.index(text[-1])
        assert before[read] == glyphs[index - 1]
        final_direct = apply_direct(before, direct_permutation(read, h, width))
        assert final == final_direct
    assert width <= site < 2 * width and final[site] == card
    assert final.index(card) == site


def read_physical(csv_path, json_path):
    csv_rows = {name: [] for name in NAMES}
    with csv_path.open(encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle):
            name, digits = row["message"], row["digits_base5"]
            value = int(digits, 5)
            assert len(digits) == 3 and value == int(row["value"])
            assert int(row["index"]) == len(csv_rows[name])
            csv_rows[name].append((int(row["row_pair"]), row["type"], digits, value))
    packets = json.loads(json_path.read_text(encoding="utf-8"))["messages"]
    assert set(packets) == set(NAMES)
    csv_raw, physical_raw = [], []
    for name in NAMES:
        packet = packets[name]
        physical = triangles(packet["rows"])
        assert physical == packet["trigrams"]
        physical_values = tuple(item["value"] for item in physical)
        assert list(physical_values) == packet["values"]
        assert [
            (item["row_pair"], item["type"], "".join(map(str, item["digits"])), item["value"])
            for item in physical
        ] == csv_rows[name]
        csv_raw.append(tuple(row[3] for row in csv_rows[name]))
        physical_raw.append(physical_values)
    return tuple(csv_raw), tuple(physical_raw)
