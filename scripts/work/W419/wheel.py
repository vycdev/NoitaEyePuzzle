"""Fixed ESA affine wheel, carrier validation, and an independent forward route."""

import csv
import hashlib
import io
import json
import re
import subprocess
import sys
import unicodedata
from collections import Counter
from dataclasses import dataclass
from itertools import groupby, product
from pathlib import Path
from string import ascii_uppercase

ROOT = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT), str(ROOT / "scripts")]
from scripts.corpus import triangles
from scripts.work.W134 import framing
from scripts.work.W342.replay import panels_from_native

NOTE = ROOT / "notes/work/WORK_W419.md"
RESULTS = ROOT / "results/work/W419"
GENERATED = ROOT / "generated/work_W419"
HERE = Path(__file__).resolve().parent
HEAD = ascii_uppercase + "ÅÄÖ "
ALPHABET = (HEAD + "".join(chr(n) for n in range(32, 127) if chr(n) not in HEAD))[:83]
INDEX = {letter: rank for rank, letter in enumerate(ALPHABET)}
SIZES = (97, 101, 116, 100, 135, 122, 117, 118, 112)
SOURCES = {
    "EN": ("data/reference_texts/kalevala_english_pg5186.txt", "RUNE I."),
    "FI": ("data/reference_texts/kalevala_finnish_pg7000.txt", "Ensimmäinen runo"),
}


@dataclass(frozen=True)
class Setting:
    advance: str
    reset: str
    scale: str

    @property
    def translation(self):
        return "ESA" if self.scale == "MWYA" else "MWYA"

    @property
    def name(self):
        return f"{self.advance}-{self.reset}-{self.scale}"

    def coefficients(self, j):
        return (
            1 + INDEX[self.scale[j % len(self.scale)]],
            INDEX[self.translation[j % len(self.translation)]],
        )


MENU = tuple(Setting(*entry) for entry in product(
    ("track", "together"), ("panel", "row"), ("MWYA", "ESA")
))


@dataclass(frozen=True)
class Cell:
    row: int
    direction: int
    glyph: int


@dataclass(frozen=True)
class Visit:
    direction: int
    cursors: tuple
    scale: int
    translation: int

    @property
    def phase(self):
        return tuple(j % 12 for j in self.cursors)

    @property
    def coefficients(self):
        return self.scale, self.translation

    @property
    def chart_state(self):
        return self.direction, self.phase

    @property
    def absolute_state(self):
        return self.direction, self.cursors


def cursor_schedule(payload, setting):
    """Streaming update used by the inverse, after stripping the frame."""
    last_row = None
    counts = [0, 0]
    for cell in payload:
        if setting.reset == "row" and cell.row != last_row:
            counts = [0, 0]
        last_row = cell.row
        a, b = setting.coefficients(counts[cell.direction])
        yield Visit(cell.direction, tuple(counts), a, b)
        if setting.advance == "together":
            counts[0] += 1
            counts[1] += 1
        else:
            counts[cell.direction] += 1


def reference_schedule(physical_orientations, setting):
    """Derive both counts independently by position in a native scope."""
    groups = groupby(
        physical_orientations, key=lambda cell: cell[0] if setting.reset == "row" else 0
    )
    for _, group in groups:
        directions = tuple(direction for _, direction in group)
        for t, direction in enumerate(directions):
            counts = ((t, t) if setting.advance == "together"
                      else (directions[:t].count(0), directions[:t].count(1)))
            j = counts[direction]
            scale_letter = setting.scale[j % len(setting.scale)]
            shift_letter = setting.translation[j % len(setting.translation)]
            yield Visit(direction, counts, ord(scale_letter) - 64, ord(shift_letter) - 65)


def forward_chart(a, b):
    """Walk the whole chart, using integer addition in place of multiplication."""
    chart = [b]
    for _ in range(82):
        chart.append((chart[-1] + a) % 83)
    assert len(set(chart)) == 83
    return tuple(chart)


class Wheel:
    def __init__(self, setting):
        self.setting = setting
        self.direct = {
            (a, b): tuple((a * p + b) % 83 for p in range(83))
            for a, b in (setting.coefficients(j) for j in range(12))
        }
        self.inverse = {
            (a, b): tuple(((c - b) * pow(a, -1, 83)) % 83 for c in range(83))
            for a, b in self.direct
        }
        self.reference = {ab: forward_chart(*ab) for ab in self.direct}

    def check_all_ranks(self):
        for j in range(12):
            ab = self.setting.coefficients(j)
            direct, inverse, chart = self.direct[ab], self.inverse[ab], self.reference[ab]
            for rank in range(83):
                assert inverse[direct[rank]] == direct[inverse[rank]] == rank
                assert direct[rank] == chart[rank]
                assert inverse[rank] == chart.index(rank)
        return 12 * 83

    def decode(self, wire, schedule):
        assert len(wire) == len(schedule)
        return tuple(self.inverse[v.coefficients][c] for c, v in zip(wire, schedule))

    def encode(self, plain, schedule):
        assert len(plain) == len(schedule)
        return tuple(self.direct[v.coefficients][p] for p, v in zip(plain, schedule))

    def reference_decode(self, wire, schedule):
        return tuple(self.reference[v.coefficients].index(c) for c, v in zip(wire, schedule))

    def reference_encode(self, plain, schedule):
        return tuple(self.reference[v.coefficients][p] for p, v in zip(plain, schedule))


def utc():
    return subprocess.check_output(["date", "-u", "+%Y-%m-%dT%H:%M:%SZ"], text=True).strip()


def sha(payload):
    return hashlib.sha256(payload).hexdigest()


def write_json(path, obj):
    data = (json.dumps(obj, ensure_ascii=False, indent=2) + "\n").encode()
    path.write_bytes(data)
    return dict(path=str(path.relative_to(ROOT)), bytes=len(data), sha256=sha(data))


def source_data():
    sources, hashes = {}, {}
    for language, (relative, opening) in SOURCES.items():
        raw = (ROOT / relative).read_bytes()
        hashes[relative] = sha(raw)
        lines = raw.decode("utf-8-sig").splitlines()
        start = next(i for i, line in enumerate(lines) if line.strip() == opening)
        end = next(i for i in range(start, len(lines)) if lines[i].startswith("*** END OF"))
        text = unicodedata.normalize("NFC", "\n".join(lines[start + 1:end]).upper())
        normalized = re.sub(r"[^A-ZÅÄÖ]+", " ", text).strip()
        sources[language] = tuple(INDEX[char] for char in normalized)
    return sources, hashes


def synthetic_rows(payload_size):
    """Make complete paired rows and, when needed, a final up triangle."""
    rows = []
    remaining = payload_size + 2
    for goal in (16, 18, 20) * 10:
        width = min(goal, remaining)
        whole, up = divmod(width, 2)
        rows.extend(([0] * (3 * whole + 2 * up), [0] * (3 * whole + up)))
        remaining -= width
        if not remaining:
            return rows
    raise AssertionError("Synthetic panel exceeds layout budget")


def paint(rows, coordinates, glyphs):
    assert len(coordinates) == len(glyphs)
    image = [[None] * len(row) for row in rows]
    for locations, glyph in zip(coordinates, glyphs):
        digits = (glyph // 25, glyph // 5 % 5, glyph % 5)
        for (r, c), digit in zip(locations, digits):
            assert image[r][c] is None
            image[r][c] = digit
    assert all(None not in row for row in image)
    return tuple(map(tuple, image))


def plant_suite(sources):
    assert len(ALPHABET) == len(INDEX) == 83 and ALPHABET[-1] == "o"
    chart = tuple(g for g in range(125) if g % 3 in (0, 2))[:83]
    lookup = {g: rank for rank, g in enumerate(chart)}
    assert len(chart) == 83 and 66 in lookup
    counts = {}
    for setting in MENU:
        wheel = Wheel(setting)
        entry = dict(permutation_checks=wheel.check_all_ranks(), panels=0, payload=0, mutations=0)
        phases = set()
        for source in sources.values():
            start = 0
            for size in SIZES:
                rows = synthetic_rows(size)
                records = triangles(rows)
                metadata = tuple((rec["row_pair"], int(rec["type"] == "down")) for rec in records[2:])
                ref = tuple(reference_schedule(metadata, setting))
                phases.update(visit.cursors[visit.direction] % 12 for visit in ref)
                plaintext = source[start:start + size]
                start += size
                cipher = wheel.reference_encode(plaintext, ref)
                glyphs = (124, 66, *(chart[c] for c in cipher))
                coordinates = [rec["coordinates"] for rec in records]
                rendered = paint(rows, coordinates, glyphs)
                derived = triangles(rendered)
                assert [rec["value"] for rec in derived] == list(glyphs)
                wire = tuple(lookup[rec["value"]] for rec in derived[2:])
                cells = [Cell(rec["row_pair"], int(rec["type"] == "down"), rec["value"])
                         for rec in derived[2:]]
                schedule = tuple(cursor_schedule(cells, setting))
                assert ref == schedule
                decoded = wheel.decode(wire, schedule)
                assert decoded == wheel.reference_decode(wire, ref) == plaintext
                assert wheel.encode(decoded, schedule) == wheel.reference_encode(decoded, ref) == wire
                changed = ((wire[0] + 1) % 83, *wire[1:])
                bad_plain = wheel.decode(changed, schedule)
                replay = wheel.reference_encode(bad_plain, ref)
                mutated = paint(rows, coordinates, (124, 66, *(chart[c] for c in replay)))
                assert bad_plain != plaintext and replay == changed and mutated != rendered
                entry["panels"] += 1
                entry["payload"] += size
                entry["mutations"] += 1
        # The synthetic row-reset per-track arm re-enters phase zero after
        # each row, so a separate long-row fixture exercises missing phases.
        cells = tuple(Cell(0, i % 2, 0) for i in range(28))
        schedule = tuple(cursor_schedule(cells, setting))
        expected = tuple(reference_schedule(tuple((c.row, c.direction) for c in cells), setting))
        assert schedule == expected
        stress_plain = tuple(range(28))
        wire = wheel.reference_encode(stress_plain, expected)
        assert wheel.decode(wire, schedule) == stress_plain and wheel.encode(stress_plain, schedule) == wire
        all_phases = phases | {v.cursors[v.direction] % 12 for v in schedule}
        assert all_phases == set(range(12))
        counts[setting.name] = dict(entry, prose_phases=sorted(phases), phases=sorted(all_phases))
    return counts


def eye_data():
    csv_path, json_path = (ROOT / name for name in (framing.CSV, framing.JSON))
    csv_bytes, json_bytes = csv_path.read_bytes(), json_path.read_bytes()
    hashes = {framing.CSV: sha(csv_bytes), framing.JSON: sha(json_bytes)}
    csv_cells = {panel: [] for panel in framing.ORDER}
    for rec in csv.DictReader(io.StringIO(csv_bytes.decode("utf-8"))):
        panel = framing.BY_NAME[rec["message"]]
        index, glyph = int(rec["index"]), int(rec["value"])
        assert index == len(csv_cells[panel]) and int(rec["digits_base5"], 5) == glyph
        direction = ("up", "down").index(rec["type"])
        csv_cells[panel].append(Cell(int(rec["row_pair"]), direction, glyph))
    native = panels_from_native(json_bytes, csv_bytes, tuple(framing.NAMES[p] for p in framing.ORDER))
    native = {panel: native[framing.NAMES[panel]] for panel in framing.ORDER}
    reference = {}
    for panel in framing.ORDER:
        record = native[panel]
        orient = tuple((min(row for row, _ in points) // 2, int(points[0][0] % 2 != 0))
                       for points in record.coordinates)
        assert tuple((c.row, c.direction) for c in csv_cells[panel]) == orient
        assert tuple(int(digits, 5) for digits in record.digits) == tuple(
            c.glyph for c in csv_cells[panel]
        )
        reference[panel] = orient[2:]
    bodies = {panel: tuple(c.glyph for c in row[1:]) for panel, row in csv_cells.items()}
    assert tuple(len(body) - 1 for body in bodies.values()) == SIZES
    assert all(body[0] == 66 and all(a != b for a, b in zip(body, body[1:]))
               for body in bodies.values())
    chart = tuple(sorted({g for body in bodies.values() for g in body}))
    assert len(chart) == 83
    passages = framing.passages(hashes)
    framing.atlas_windows(bodies, passages)
    return csv_cells, native, reference, bodies, chart, passages, hashes


def report_table(values):
    histogram = Counter(values)
    return {str(value): histogram[value] for value in sorted(histogram)}
