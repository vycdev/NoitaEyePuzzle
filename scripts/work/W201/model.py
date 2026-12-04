"""Literal modular clocks, physical framing, and the two public verse sources."""

import csv
import hashlib
import json
import re
import runpy
import sys
import unicodedata
from functools import lru_cache
from itertools import accumulate, cycle, islice, product
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]
W004 = ROOT / "scripts/work/W004"
sys.path.insert(0, str(W004))
ALPHABET = runpy.run_path(str(W004 / "trial.py"))["ALPHABET"]
sys.path.remove(str(W004))

NAMES = ("E1", "W1", "E2", "W2", "E3", "W3", "E4", "W4", "E5")
LONG_NAMES = tuple(("east" if name[0] == "E" else "west") + name[1] for name in NAMES)
LENGTHS = (98, 102, 117, 101, 136, 123, 118, 119, 113)
STEPS = ((1, 2, 3), (2, 5, 7, 3, 1))
KEYWORDS = ("PAHASILMÄ", "KOLMISILMÄ")
SIGNS = (1, -1)
MENU = tuple(product(range(len(STEPS)), KEYWORDS, SIGNS))
MODULUS = len(ALPHABET)
PREFIX = 24
CSV = ROOT / "data/derived/trigrams.csv"
MESSAGES = ROOT / "data/derived/messages.json"
EDITIONS = {
    "EN": ROOT / "data/reference_texts/kalevala_english_pg5186.txt",
    "FI": ROOT / "data/reference_texts/kalevala_finnish_pg7000.txt",
}
GENERATED = ROOT / "generated/work_W201/scratch"
RESULTS = ROOT / "results/work/W201"
NOTE = ROOT / "notes/work/WORK_W201.md"


@lru_cache(maxsize=None)
def rotations(steps, size, phase=0):
    """Direct quotient/remainder clock, with an optional rotated start."""
    rotated = steps[phase:] + steps[:phase]
    partial = tuple(accumulate(rotated, initial=0))
    return tuple(
        (cycles * partial[-1] + partial[slot]) % MODULUS
        for cycles, slot in (divmod(t, len(steps)) for t in range(size))
    )


def stepped(steps, size):
    offset = 0
    for increment in islice(cycle(steps), size):
        yield offset
        offset = (offset + increment) % MODULUS


@lru_cache(maxsize=None)
def keyed(keyword):
    return "".join(dict.fromkeys(keyword + ALPHABET))


def decode(body, setting):
    schedule, keyword, sign = setting
    alphabet = keyed(keyword)
    shifts = rotations(STEPS[schedule], len(body))
    return "".join(alphabet[(rank - sign * shift) % MODULUS] for rank, shift in zip(body, shifts))


def encode(text, setting):
    schedule, keyword, sign = setting
    plain = keyed(keyword)
    shifts = rotations(STEPS[schedule], len(text))
    return tuple((plain.index(char) + sign * shift) % MODULUS for char, shift in zip(text, shifts))


def replay_encode(text, setting, chart, frame=()):
    """Forward encoder using a separate alphabet construction and clock."""
    schedule, keyword, sign = setting
    alphabet = []
    for char in keyword + ALPHABET:
        if char not in alphabet:
            alphabet.append(char)
    return tuple(frame) + tuple(
        chart[(alphabet.index(char) + sign * offset) % MODULUS]
        for char, offset in zip(text, stepped(STEPS[schedule], len(text)))
    )


def non_double(row):
    return all(left != right for left, right in zip(row, row[1:]))


def csv_panel_records():
    panels = {name: [] for name in LONG_NAMES}
    with CSV.open(encoding="utf-8", newline="") as stream:
        for row in csv.DictReader(stream):
            records = panels[row["message"]]
            assert int(row["index"]) == len(records)
            digits = row["digits_base5"]
            assert len(digits) == 3 and set(digits) <= set("01234")
            value = int(row["value"])
            assert value == int(digits, 5)
            records.append((int(row["row_pair"]), row["type"], digits, value))
    return panels


def physical_records(rows):
    """Extract triangles directly from alternate ascending physical columns."""
    used = set()
    records = []
    for upper_index in range(0, len(rows), 2):
        top, bottom = rows[upper_index:upper_index + 2]
        for base in range(0, len(top), 3):
            upper = upper_index
            lower = upper + 1
            triangles = (
                ("up", ((upper, base), (upper, base + 1), (lower, base))),
                ("down", ((lower, base + 2), (lower, base + 1), (upper, base + 2))),
            )
            for direction, positions in triangles:
                exists = tuple(col < len(rows[row]) for row, col in positions)
                if not any(exists):
                    continue
                assert all(exists) and used.isdisjoint(positions)
                used.update(positions)
                digits = "".join(str(rows[row][col]) for row, col in positions)
                records.append((upper // 2, direction, digits, int(digits, 5)))
    assert len(used) == sum(map(len, rows))
    return records


def read_eye():
    records = csv_panel_records()
    messages = json.loads(MESSAGES.read_text(encoding="utf-8"))["messages"]
    reference = []
    for name in LONG_NAMES:
        message = messages[name]
        physical = physical_records(message["rows"])
        assert records[name] == physical
        raw = tuple(word[-1] for word in physical)
        assert raw == tuple(message["values"])
        assert raw[1] == 66 and non_double(raw[1:])
        reference.append(raw)
    assert tuple(len(raw) - 1 for raw in reference) == LENGTHS
    chart = tuple(sorted({glyph for raw in reference for glyph in raw[1:]}))
    assert len(chart) == MODULUS == 83
    ranks = {glyph: rank for rank, glyph in enumerate(chart)}
    return tuple(tuple(ranks[glyph] for glyph in raw[1:]) for raw in reference), chart, tuple(reference)


def source(language):
    lines = EDITIONS[language].read_text(encoding="utf-8-sig").splitlines()
    if language == "EN":
        heading = re.compile(r"RUNE [IVXL]+\.")
        first = lines.index("RUNE I.")
        last = lines.index("EPILOGUE")
        skip = 2
    else:
        heading = re.compile(r"\s*[^\W\d_]+ runo")
        first = lines.index("  Ensimmäinen runo")
        last = next(i for i, line in enumerate(lines) if line.startswith("*** END OF"))
        skip = 1
    boundaries = [i for i in range(first, last) if heading.fullmatch(lines[i])] + [last]
    assert len(boundaries) == 51 and boundaries[0] == first
    runes = []
    for lo, hi in zip(boundaries, boundaries[1:]):
        text = unicodedata.normalize("NFC", " ".join(lines[lo + skip:hi])).upper()
        runes.append(re.sub(r"[^A-ZÅÄÖ]+", " ", text).strip())
    return tuple(runes)


def legal_starts(runes, setting):
    """Return all no-double starts by intersecting shifted masks of bad edges."""
    schedule, keyword, sign = setting
    edges = STEPS[schedule]
    alphabet = keyed(keyword)
    codes = tuple(bytes(alphabet.index(c) for c in rune) for rune in runes)
    by_length = {length: [] for length in LENGTHS}
    for index, ranks in enumerate(codes):
        delta = bytes((left - right) % MODULUS for left, right in zip(ranks, ranks[1:]))
        bad = {}
        for step in set(edges):
            table = bytes(int(d == sign * step % MODULUS) for d in range(256))
            bad[step] = int.from_bytes(delta.translate(table), "little")
        legal = int.from_bytes(bytes([1]) * len(ranks), "little")
        previous = 1
        for length in sorted(LENGTHS):
            for edge in range(previous - 1, length - 1):
                legal &= ~(bad[edges[edge % len(edges)]] >> (8 * edge))
            prior = legal.to_bytes(len(ranks), "little")
            by_length[length].extend(
                (index, start) for start, allowed in enumerate(prior[:max(0, len(ranks) - length + 1)])
                if allowed
            )
            previous = length
    return by_length


def pin(path):
    content = path.read_bytes()
    return {
        "path": str(path.relative_to(ROOT)),
        "bytes": len(content),
        "sha256": hashlib.sha256(content).hexdigest(),
    }


def write_json(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return pin(path)
