"""W300's fixed F83 pitch-mixer menu, controls and reproducible inspection output."""

import csv
import hashlib
import json
import random
import sys
import time
from collections import Counter
from dataclasses import dataclass
from functools import lru_cache
from itertools import groupby, product
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts"))
from corpus import NAMES
from latin_homophonic_search import constrained_shuffle

import replay

DATA = ROOT / "data/derived"
GENERATED = ROOT / "generated/work_W300"
RESULTS = ROOT / "results/work/W300"
PITCHES = ((7, 3, 7, 4, 9), (4, 0, 11, 8, 5))
HEAD = "ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ "
ALPHABET = (HEAD + "".join(chr(code) for code in range(32, 127) if chr(code) not in HEAD))[:83]
PALETTE = frozenset(HEAD + ".,!?'\"-:;()")
PANELS = ("E1", "W1", "E2", "W2", "E3", "W3", "E4", "W4", "E5")
ALL_A = (0,) * 9
EAST_WEST = (0, 1, 0, 1, 0, 1, 0, 1, 0)
ROTATED = EAST_WEST[1:] + EAST_WEST[:1]
SEED = 20261203300
COUNT = 39
PREFIX = 24
EN = (
    "THE MORNING TRAIN WAS DELAYED BY FOG. WHEN IT FINALLY ARRIVED, THE STATIONMASTER "
    "CARRIED TWO BAGS TO THE LAST CARRIAGE AND ASKED THE DRIVER TO WAIT FOR THE POSTMAN.",
    "THE WATER WAS STILL LOW ENOUGH TO CROSS. WE LEFT OUR SHOES WITH THE CHILDREN "
    "AND FOLLOWED THE STONES THAT THE FARMER HAD MARKED WITH PIECES OF WHITE CHALK.",
    "EVERY SATURDAY NORA OPENED THE READING ROOM BEFORE BREAKFAST. PEOPLE BROUGHT "
    "THEIR OWN COFFEE AND LEFT THE NEWSPAPERS FOLDED ON THE LONG TABLE BY THE WINDOW.",
)
FI = (
    "JUNA OLI MYÖHÄSSÄ SUMUN TAKIA. KUN SE VIIMEIN SAAPUI, ASEMAPÄÄLLIKKÖ KANTOI KAKSI "
    "LAUKKUA VIIMEISEEN VAUNUUN JA PYYSI KULJETTAJAA ODOTTAMAAN POSTINKANTAJAA.",
    "JOESSA OLI VIELÄ NIIN VÄHÄN VETTÄ, ETTÄ PÄÄSIMME SEN YLI. JÄTIMME KENGÄT "
    "LASTEN LUO JA ASTUIMME KIVILLE, JOTKA MAANVILJELIJÄ OLI MERKINNYT LIIDULLA.",
    "NORA AVASI LUKUSALIN JOKA LAUANTAI ENNEN AAMIAISTA. IHMISET TOIVAT OMAN KAHVINSA "
    "JA JÄTTIVÄT SANOMALEHDET TAITELTUINA PITKÄLLE PÖYDÄLLE IKKUNAN VIEREEN.",
)


@dataclass(frozen=True)
class Setting:
    schedule: str
    starts: tuple
    transpose: bool
    diagonal: int
    indicator: bool
    identity: bool = False

    @property
    def clear_count(self):
        return 2 if self.indicator else 1

    @property
    def label(self):
        frame = "indicator" if self.indicator else "cell0"
        if self.identity:
            return f"identity/{frame}"
        convention = "transpose" if self.transpose else "forward"
        return f"{self.schedule}/{convention}/D{self.diagonal}/{frame}"


PITCHED = tuple(
    Setting(schedule, starts, transpose, diagonal, indicator)
    for schedule, starts in (("allA", ALL_A), ("eastA-westB", EAST_WEST), ("rotated", ROTATED))
    for transpose, diagonal, indicator in product((False, True), (0, 1), (False, True))
)
MENU = PITCHED + tuple(Setting("identity", ALL_A, False, 0, frame, True) for frame in (False, True))


def matrix(row, width, transpose, diagonal):
    return tuple(tuple(row[(i - j if transpose else j - i) % width] + diagonal * (i == j)
                       for j in range(width)) for i in range(width))


def bareiss(matrix_rows):
    """Fraction-free elimination with row pivots for the signed determinant."""
    work = [list(row) for row in matrix_rows]
    sign, previous = 1, 1
    width = len(work)
    for i in range(width - 1):
        pivot_row = next((j for j in range(i, width) if work[j][i]), None)
        if pivot_row is None:
            return 0
        if pivot_row != i:
            work[i], work[pivot_row] = work[pivot_row], work[i]
            sign = -sign
        pivot = work[i][i]
        for j in range(i + 1, width):
            for k in range(i + 1, width):
                numerator = pivot * work[j][k] - work[j][i] * work[i][k]
                work[j][k], remainder = divmod(numerator, previous)
                assert remainder == 0
            work[j][i] = 0
        previous = pivot
    return sign * work[-1][-1]


@lru_cache(maxsize=None)
def inverse(matrix_rows):
    """Invert with independently pivoted Gauss–Jordan elimination over F83."""
    width = len(matrix_rows)
    work = [list(row) + [int(i == j) for j in range(width)]
            for i, row in enumerate(matrix_rows)]
    for i in range(width):
        pivot_row = next((j for j in range(i, width) if work[j][i] % 83), None)
        if pivot_row is None:
            return None
        work[i], work[pivot_row] = work[pivot_row], work[i]
        scale = pow(work[i][i], -1, 83)
        work[i] = [(value * scale) % 83 for value in work[i]]
        for j in range(width):
            if j != i:
                factor = work[j][i]
                work[j] = [(a - factor * b) % 83 for a, b in zip(work[j], work[i])]
    return tuple(tuple(row[width:]) for row in work)


def multiply(matrix_rows, column):
    return tuple(sum(a * b for a, b in zip(row, column)) % 83 for row in matrix_rows)


def used_sizes(raw, setting, width=5):
    return sorted({(int((setting.starts[panel] + block) % 2), min(width, len(stream) - start))
                   for panel, stream in enumerate(raw)
                   for block, start in enumerate(range(setting.clear_count, len(stream), width))})


def decode(raw, panel, setting, ranks, rows=PITCHES, width=5):
    ciphertext = tuple(ranks[glyph] for glyph in raw[setting.clear_count:])
    if setting.identity:
        return ciphertext
    phase = setting.starts[panel]
    plaintext = []
    for start in range(0, len(ciphertext), width):
        block = ciphertext[start:start + width]
        undo = inverse(matrix(rows[phase], len(block), setting.transpose, setting.diagonal))
        assert undo is not None, (setting.label, panel, start)
        plaintext.extend(multiply(undo, block))
        phase ^= 1
    return tuple(plaintext)


def clean_body(stream):
    return all(a != b for a, b in zip(stream, stream[1:]))


def load_eyes():
    glyph_rows = {name: [] for name in NAMES}
    with (DATA / "trigrams.csv").open(encoding="utf-8", newline="") as handle:
        for record in csv.DictReader(handle):
            glyph_rows[record["message"]].append(record)
    reference = replay.geometry(DATA / "messages.json")
    raw = []
    for name, (_, cells, reference_glyphs) in zip(NAMES, reference):
        records = glyph_rows[name]
        assert len(records) == len(cells)
        for position, (record, cell) in enumerate(zip(records, cells)):
            assert int(record["index"]) == cell["index"] == position
            assert int(record["row_pair"]) == cell["row_pair"]
            assert record["type"] == cell["type"]
            assert tuple(map(int, record["digits_base5"])) == tuple(cell["digits"])
        stream = tuple(int(record["value"]) for record in records)
        assert stream == reference_glyphs
        assert stream[1] == 66 and clean_body(stream[1:])
        raw.append(stream)
    assert sum(map(len, raw)) == 1036
    chart = tuple(sorted({glyph for stream in raw for glyph in stream[1:]}))
    assert len(chart) == len(ALPHABET) == len(set(ALPHABET)) == 83
    return raw, reference, chart


def null_packets(raw):
    rng = random.Random(SEED)
    for _ in range(COUNT):
        attempts = 0
        for attempts in range(1, 101):
            seed = rng.getrandbits(64)
            tails, tries = constrained_shuffle([stream[PREFIX + 1:] for stream in raw], seed)
            shuffled = [stream[:PREFIX + 1] + tuple(tail) for stream, tail in zip(raw, tails)]
            if all(clean_body(stream[1:]) for stream in shuffled):
                break
        else:
            raise RuntimeError("packet redraw budget exceeded")
        for before, after in zip(raw, shuffled):
            assert before[:PREFIX + 1] == after[:PREFIX + 1]
            assert Counter(before) == Counter(after)
        yield shuffled, {"seed": seed, "packet_attempts": attempts, "body_attempts": tries}


def audit_matrices():
    receipt = {}
    basis_checks = 0
    for phase, transpose, diagonal, width in product(range(2), (False, True), (0, 1), range(1, 6)):
        rows = matrix(PITCHES[phase], width, transpose, diagonal)
        det = bareiss(rows)
        assert det == replay.determinant(width, phase, transpose, diagonal)
        undo = inverse(rows)
        assert (undo is None) == (det % 83 == 0)
        receipt[f"{'AB'[phase]}/{int(transpose)}/{diagonal}/{width}"] = [det, det % 83]
        for j in range(width):
            unit = tuple(int(i == j) for i in range(width))
            column = replay.convolve(unit, replay.SOURCE_PITCHES[phase], transpose, diagonal)
            assert multiply(rows, unit) == column
            if undo is not None:
                assert multiply(undo, column) == unit
            basis_checks += 1
    # Deliberately singular F83 matrix with distinct integer and field determinants.
    singular = ((1, 2), (2, 87))
    assert bareiss(singular) == 83 and inverse(singular) is None
    return receipt, basis_checks


def plant_controls():
    assert PITCHES == replay.SOURCE_PITCHES
    worked = (117, 12, 80, 7, 2, 17, 29, 11, 26)
    identity_chart = tuple(range(83))
    known_ranks = tuple(range(1, 9))
    assert replay.encode(known_ranks, (117,), 0, PITCHED[0], identity_chart) == worked
    assert decode(worked, 0, PITCHED[0], dict(enumerate(identity_chart))) == known_ranks

    sparse = tuple(glyph for glyph in range(125) if glyph % 3 != 1)[:83]
    ranks = {glyph: rank for rank, glyph in enumerate(sparse)}
    clear = (117, 66)
    chart_roundtrips = 0
    for setting in MENU:
        test = tuple(range(83))
        legal_panel = next(
            (panel for panel in range(9)
             if setting.identity or inverse(matrix(PITCHES[setting.starts[panel]], 3,
                                                   setting.transpose, setting.diagonal)) is not None),
            None)
        if legal_panel is not None:
            first = clear[:setting.clear_count]
            encoded = replay.encode(test, first, legal_panel, setting, sparse)
            assert encoded[:setting.clear_count] == first
            assert decode(encoded, legal_panel, setting, ranks) == test
            chart_roundtrips += 1

    plant_receipts = []
    total_shapes = set()
    for draw, setting in enumerate(PITCHED):
        shapes, singular, bodies = set(), [], []
        for phase, residue in product(range(2), range(5)):
            panel = (2 * residue + phase + draw) % len(PANELS)
            full = 20 + (setting.starts[panel] ^ phase)
            width = residue or 5
            needed = [(row, 5) for row in range(2)] + [(phase, width)]
            if any(inverse(matrix(PITCHES[row], size, setting.transpose, setting.diagonal)) is None
                   for row, size in needed):
                singular.append((phase, width))
                continue
            length = 5 * full + residue
            if residue == 0:
                length += 5
            language = (residue + phase + draw) % 2
            text = (EN, FI)[language][(draw + phase) % 3].upper()[:length]
            assert len(text) == length
            plain = tuple(ALPHABET.index(character) for character in text)
            first = clear[:setting.clear_count]
            encoded = replay.encode(plain, first, panel, setting, sparse)
            decoded = decode(encoded, panel, setting, ranks)
            assert decoded == plain and replay.encode(decoded, first, panel, setting, sparse) == encoded
            observed_phase = (setting.starts[panel] + (length - 1) // 5) % 2
            assert observed_phase == phase and (length - 1) % 5 + 1 == width
            bodies.append({"panel": PANELS[panel], "length": length, "language": ("EN", "FI")[language]})
            shapes.add((phase, width))
        assert len(shapes) + len(singular) == 10
        assert {body["language"] for body in bodies} == {"EN", "FI"}
        total_shapes.update(shapes)
        plant_receipts.append({"cell": setting.label, "bodies": bodies,
                               "covered": sorted(shapes), "singular": singular})
    assert total_shapes == set(product(range(2), range(1, 6)))
    return plant_receipts, chart_roundtrips


def literal_packet(raw, setting, chart, reference=None):
    ranks = {glyph: rank for rank, glyph in enumerate(chart)}
    texts = []
    for panel, stream in enumerate(raw):
        plain = decode(stream, panel, setting, ranks)
        encoded = replay.encode(plain, stream[:setting.clear_count], panel, setting, chart)
        assert encoded == stream, (setting.label, panel)
        if reference is not None:
            physical, cells, glyphs = reference[panel]
            assert encoded == glyphs
            replay.render_physical(encoded, physical, cells)
        texts.append("".join(ALPHABET[rank] for rank in plain))
    return texts


def palette_stats(text):
    count = sum(character in PALETTE for character in text)
    longest = max((sum(1 for _ in run) for inside, run in groupby(text, PALETTE.__contains__) if inside),
                  default=0)
    return count, longest


def write_json(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def main():
    started = time.monotonic()
    determinants, basis_checks = audit_matrices()
    plants, chart_checks = plant_controls()
    print(f"Preflight passed: {len(determinants)} determinants, {basis_checks} unit columns, "
          f"{len(plants)} bilingual packets, {chart_checks} sparse chart checks.", flush=True)
    raw, reference, chart = load_eyes()
    nulls = list(null_packets(raw))
    raw_receipts = []
    complete = {}
    for setting in MENU:
        usage = used_sizes(raw, setting)
        rejected = [] if setting.identity else [
            (phase, width) for phase, width in usage
            if determinants[f"{'AB'[phase]}/{int(setting.transpose)}/{setting.diagonal}/{width}"][1] == 0]
        record = {"cell": setting.label, "starts": setting.starts, "used_sizes": usage,
                  "singular": rejected}
        raw_receipts.append(record)
        if rejected:
            continue
        eye_texts = literal_packet(raw, setting, chart, reference)
        null_texts = [literal_packet(packet, setting, chart) for packet, _ in nulls]
        eye_stats = [palette_stats(body) for body in eye_texts]
        null_stats = [[palette_stats(body) for body in packet] for packet in null_texts]
        palette_totals = [sum(count for count, _ in packet) for packet in null_stats]
        best_packet = max(range(COUNT), key=palette_totals.__getitem__)
        best_body = max(product(range(COUNT), range(len(PANELS))),
                        key=lambda index: null_stats[index[0]][index[1]][1])
        record.update(eye_palette=sum(count for count, _ in eye_stats),
                      eye_longest=max(length for _, length in eye_stats),
                      null_palette_range=[min(palette_totals), max(palette_totals)],
                      null_longest=max(length for packet in null_stats for _, length in packet),
                      null_packet=best_packet + 1,
                      null_body=[best_body[0] + 1, PANELS[best_body[1]]])
        complete[setting.label] = {"eye": eye_texts, "nulls": null_texts}
    bulk = GENERATED / "literal_outputs.json"
    write_json(bulk, complete)
    receipt = {
        "script_seconds": time.monotonic() - started,
        "regenerate": "python3 -B scripts/work/W300/trial.py",
        "python": sys.version.split()[0],
        "bulk": {"bytes": bulk.stat().st_size, "sha256": hashlib.sha256(bulk.read_bytes()).hexdigest()},
        "panels": PANELS,
        "body_lengths": [len(stream) - 1 for stream in raw],
        "raw_frames": [stream[0] for stream in raw],
        "chart": chart,
        "alphabet": ALPHABET,
        "determinants_integer_and_F83": determinants,
        "unit_columns": basis_checks,
        "sparse_chart_checks": chart_checks,
        "plants": plants,
        "null_seeds": [record for _, record in nulls],
        "menu": raw_receipts,
    }
    write_json(RESULTS / "literal.json", receipt)
    print(f"{len(complete)}/{len(MENU)} legal settings; {len(nulls)} null packets; "
          f"{receipt['script_seconds']:.3f}s.", flush=True)


if __name__ == "__main__":
    main()
