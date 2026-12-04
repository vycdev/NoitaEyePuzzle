"""Run the frozen W279 menu, qualify it and retain exact per-panel outputs."""

import csv
import hashlib
import io
import json
import random
import sys
import time
from collections import Counter
from itertools import product
from pathlib import Path
from typing import NamedTuple

import replay

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts"))
from corpus import NAMES
from latin_homophonic_search import constrained_shuffle

NOTE = ROOT / "notes/work/WORK_W279.md"
CSV = ROOT / "data/derived/trigrams.csv"
PHYSICAL = ROOT / "data/derived/messages.json"
OUTPUT = ROOT / "generated/work_W279/outputs.json"
RECEIPT = ROOT / "results/work/W279/receipt.json"
HEAD = "ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ "
ALPHABET = (HEAD + "".join(chr(n) for n in range(32, 127) if chr(n) not in HEAD))[:83]
MENU = tuple(product((2, 3, 4), ("big", "little"), ("subtract", "add", "digitwise")))
MASTER_SEED = 20261203279
NULL_COUNT = 39
PREFIX = 24
PLANT_EN = (
    "AT DUSK THE FERRY REACHED THE ISLAND. THE LAST PASSENGERS CARRIED THEIR BAGS "
    "UP THE SLOPE WHILE THE CREW TIED THE BOAT TO THE PIER AND CLOSED THE GATE. "
    "THE LIGHTHOUSE KEEPER WAITED BY THE ROAD WITH A LAMP IN EACH HAND."
)
PLANT_FI = (
    "LAUTTA SAAPUI SAARELLE ILTAHÄMÄRÄSSÄ. VIIMEISET MATKUSTAJAT KANTOIVAT "
    "LAUKKUNSA RINNETTÄ YLÖS, KUN MIEHISTÖ KIINNITTI VENEEN LAITURIIN JA "
    "SULKI PORTIN. MAJAKANVARTIJA ODOTTELI TIEN VARRESSA LYHTY KUMMASSAKIN KÄDESSÄ."
)


class Panel(NamedTuple):
    raw: list
    rows: list
    sites: list


def transform(block, endian, mode, sign):
    if mode == "digitwise":
        operand = [divmod(111 // (83 ** place), 83)[1] for place in range(len(block))]
        if endian == "big":
            operand.reverse()
        return [(digit + sign * shift) % 83 for digit, shift in zip(block, operand)]

    number = 0
    for digit in block if endian == "big" else reversed(block):
        number = number * 83 + digit
    number = (number + sign * 111) % (83 ** len(block))
    return unpack(number, len(block), endian)


def unpack(number, length, endian):
    digits = []
    for _ in range(length):
        number, digit = divmod(number, 83)
        digits.append(digit)
    assert number == 0
    return digits[::-1] if endian == "big" else digits


def direction(mode):
    return 1 if mode == "add" else -1


def decode(values, setting, chart):
    width, endian, mode = setting
    chunks = (values[start:start + width] for start in range(0, len(values), width))
    return "".join(
        ALPHABET[digit] for block in chunks
        for digit in transform([chart.index(glyph) for glyph in block], endian, mode, direction(mode))
    )


def verify(text, panel, setting, chart):
    width, endian, mode = setting
    reencoded = [panel.raw[0]] + replay.encode(
        text, width, endian, direction(mode) * 111, mode != "digitwise", chart
    )
    assert reencoded == panel.raw
    assert replay.render_pupils(reencoded, list(map(len, panel.rows)), panel.sites) == panel.rows


def synthetic_rows(glyphs):
    """Lay out fixture tiles forwards from trigrams, separately from site replay."""
    rows = []
    for start in range(0, len(glyphs), 12):
        group = [(glyph // 25, glyph // 5 % 5, glyph % 5)
                 for glyph in glyphs[start:start + 12]]
        upper = []
        lower = []
        for offset in range(0, len(group), 2):
            a, b, c = group[offset]
            upper.extend((a, b))
            lower.append(c)
            if offset + 1 < len(group):
                d, e, f = group[offset + 1]
                upper.append(f)
                lower.extend((e, d))
        rows.extend((upper, lower))
    return rows


def qualify():
    assert len(set(ALPHABET)) == 83 and ALPHABET[-1] == "o"
    assert min(len(PLANT_EN), len(PLANT_FI)) >= 131
    chart = list(range(82)) + [124]
    checks = Counter()
    coverage = {width: set() for width in (2, 3, 4)}
    for j in range(12):
        texts = (PLANT_EN[:120 + j], PLANT_FI[:120 + (j + 6) % 12])
        for width, endian, mode in MENU:
            setting = width, endian, mode
            for text in texts:
                coverage[width].add(len(text) % width)
                raw = [123] + replay.encode(text, width, endian, direction(mode) * 111,
                                             mode != "digitwise", chart)
                rows = synthetic_rows(raw)
                sites = replay.pupil_sites(rows)
                assert replay.read_pupils(rows, sites) == raw
                decoded = decode(raw[1:], setting, chart)
                assert decoded == text
                verify(decoded, Panel(raw, rows, sites), setting, chart)
                checks["planted_body_settings"] += 1
                checks["planted_pupils"] += len(raw) * 3
    assert all(tails == set(range(width)) for width, tails in coverage.items())
    for k, endian in product(range(1, 5), ("big", "little")):
        modulus = 83 ** k
        edges = (0, 27, 28, 82, 83, 110, 111, 112, 165, 166, 194, 195,
                 83 ** 2, modulus - 112, modulus - 111, modulus - 1)
        for number in sorted({edge % modulus for edge in edges}):
            block = unpack(number, k, endian)
            for mode in ("subtract", "add", "digitwise"):
                sign = direction(mode)
                actual = transform(block, endian, mode, sign)
                assert actual == replay.column_shift(block, endian, sign * 111, mode != "digitwise")
                assert transform(actual, endian, mode, -sign) == block
                checks["edge_block_settings"] += 1
        if k >= 3:
            block = [0, 0, 1] + [0] * (k - 3)
            borrowed = [55, 81, 0] + [0] * (k - 3)
            if endian == "big":
                block, borrowed = block[::-1], borrowed[::-1]
            assert transform(block, endian, "subtract", -1) == borrowed
            assert transform(block, endian, "digitwise", -1) != borrowed
            checks["borrow_through_zero"] += 1
        wrapped = [55] if k == 1 else [55, 81] + [82] * (k - 2)
        added = [27] if k == 1 else [27, 1] + [0] * (k - 2)
        if endian == "big":
            wrapped, added = wrapped[::-1], added[::-1]
        assert transform([0] * k, endian, "subtract", -1) == wrapped
        assert transform([82] * k, endian, "add", 1) == added
        checks["whole_block_wrap"] += 2
    return dict(checks), {width: sorted(tails) for width, tails in coverage.items()}


def read_eye(csv_bytes, physical_bytes):
    physical = json.loads(physical_bytes)["messages"]
    records = {name: [] for name in NAMES}
    for cell in csv.DictReader(io.StringIO(csv_bytes.decode("utf-8"))):
        records[cell["message"]].append(cell)
    assert set(physical) == set(records)
    eyes = {}
    for name in NAMES:
        record = physical[name]
        rows = record["rows"]
        sites = replay.pupil_sites(rows)
        values = [int(cell["value"]) for cell in records[name]]
        assert values == replay.read_pupils(rows, sites) == record["values"]
        assert len(values) == len(sites) == len(record["trigrams"])
        for index, (cell, site, trigram) in enumerate(zip(records[name], sites, record["trigrams"])):
            digits = "".join(str(rows[row][col]) for row, col in site)
            assert index == int(cell["index"]) == trigram["index"]
            assert digits == cell["digits_base5"] and int(digits, 5) == values[index]
            assert [list(coordinate) for coordinate in site] == trigram["coordinates"]
            assert int(cell["row_pair"]) == site[0][0] // 2 == trigram["row_pair"]
            assert cell["type"] == ("up" if site[0][0] % 2 == 0 else "down") == trigram["type"]
        assert values[1] == 66 and len(values) > PREFIX + 1
        assert all(a != b for a, b in zip(values[1:], values[2:]))
        eyes[name] = Panel(values, rows, sites)
    return eyes


def shuffled_panel(panel, rng):
    frame_and_prefix = panel.raw[:1 + PREFIX]
    suffix = panel.raw[1 + PREFIX:]
    draws = []
    for _ in range(100):
        seed = rng.getrandbits(64)
        (shuffled,), (tries,) = constrained_shuffle([suffix], seed)
        draws.append([seed, tries])
        if shuffled[0] == frame_and_prefix[-1]:
            continue
        raw = frame_and_prefix + shuffled
        assert Counter(raw[1:]) == Counter(panel.raw[1:])
        assert all(a != b for a, b in zip(raw[1:], raw[2:]))
        rows = replay.render_pupils(raw, list(map(len, panel.rows)), panel.sites)
        assert replay.read_pupils(rows, panel.sites) == raw
        return Panel(raw, rows, panel.sites), draws
    raise RuntimeError("prefix seam budget exhausted")


def run_menu(panels, chart):
    outputs = []
    for setting in MENU:
        texts = {}
        for name, panel in panels.items():
            decoded = decode(panel.raw[1:], setting, chart)
            assert len(decoded) == len(panel.raw) - 1
            verify(decoded, panel, setting, chart)
            texts[name] = decoded
        outputs.append(texts)
    return outputs


def density(texts):
    return sum(char in HEAD for body in texts.values() for char in body)


def write_json(path, data):
    payload = (json.dumps(data, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    path.write_bytes(payload)
    return {"bytes": len(payload), "sha256": hashlib.sha256(payload).hexdigest()}


def main(qualify_only=False):
    start = time.perf_counter()
    qualification, coverage = qualify()
    if qualify_only:
        print(json.dumps({"qualification": qualification, "tail_remainders": coverage}))
        return
    protocol = NOTE.read_text(encoding="utf-8").split("## Test as fixed before running\n", 1)[1]
    protocol = protocol.split("## What was run\n", 1)[0].strip()
    csv_bytes, physical_bytes = CSV.read_bytes(), PHYSICAL.read_bytes()
    eyes = read_eye(csv_bytes, physical_bytes)
    chart = sorted({value for panel in eyes.values() for value in panel.raw[1:]})
    assert len(chart) == 83
    rng = random.Random(MASTER_SEED)
    draws = []
    null_outputs = []
    for _ in range(NULL_COUNT):
        panels, trace = {}, {}
        for name, panel in eyes.items():
            panels[name], trace[name] = shuffled_panel(panel, rng)
        draws.append(trace)
        null_outputs.append(run_menu(panels, chart))
    eye_outputs = run_menu(eyes, chart)
    densities = []
    for index, setting in enumerate(MENU):
        control_counts = [density(packet[index]) for packet in null_outputs]
        selected = max(range(NULL_COUNT), key=control_counts.__getitem__)
        assert all(
            nulls[index][name][:PREFIX] == text[:PREFIX]
            for nulls in null_outputs for name, text in eye_outputs[index].items()
        )
        densities.append({
            "setting": setting,
            "eye": density(eye_outputs[index]),
            "eye_by_panel": [sum(c in HEAD for c in text) for text in eye_outputs[index].values()],
            "null_in_draw_order": control_counts,
            "selected_draw_one_based": selected + 1,
        })
    outputs = write_json(OUTPUT, {"menu": MENU, "eyes": eye_outputs, "nulls": null_outputs})
    receipt = {
        "protocol_sha256": hashlib.sha256(protocol.encode("utf-8")).hexdigest(),
        "input_sha256": {str(path.relative_to(ROOT)): hashlib.sha256(data).hexdigest()
                         for path, data in ((CSV, csv_bytes), (PHYSICAL, physical_bytes))},
        "order": NAMES,
        "chart": chart,
        "alphabet": ALPHABET,
        "raw_frames": [panel.raw[0] for panel in eyes.values()],
        "body_lengths": [len(panel.raw) - 1 for panel in eyes.values()],
        "qualification": qualification,
        "plant_tail_remainders": coverage,
        "master_seed": MASTER_SEED,
        "null_draw_trace": draws,
        "density_and_selection": densities,
        "exact_physical_body_replays": {
            "eye": len(MENU) * len(eyes), "null": len(MENU) * len(eyes) * NULL_COUNT,
        },
        "outputs": {"path": str(OUTPUT.relative_to(ROOT)), **outputs},
        "runtime_seconds": time.perf_counter() - start,
    }
    write_json(RECEIPT, receipt)
    print(json.dumps({key: value for key, value in receipt.items() if key not in (
        "chart", "null_draw_trace", "density_and_selection"
    )}, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    assert sys.argv[1:] in ([], ["--qualify-only"])
    main(qualify_only=bool(sys.argv[1:]))
