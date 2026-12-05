"""W417 literal orb staircase screen and matched controls."""

import csv
import hashlib
import json
import random
import re
import sys
import time
import unicodedata
from collections import Counter
from functools import lru_cache
from pathlib import Path

import replay


ROOT = Path(__file__).resolve().parents[3]
RESULTS = ROOT / "results/work/W417"
BULK = ROOT / "generated/work_W417/scratch"
CSV_PATH = ROOT / "data/derived/trigrams.csv"
JSON_PATH = ROOT / "data/derived/messages.json"
SOURCES = {
    "EN": ROOT / "data/reference_texts/kalevala_english_pg5186.txt",
    "FI": ROOT / "data/reference_texts/kalevala_finnish_pg7000.txt",
}
NAMES = ("east1", "west1", "east2", "west2", "east3", "west3", "east4", "west4", "east5")
LABELS = ("E1", "W1", "E2", "W2", "E3", "W3", "E4", "W4", "E5")
LENGTHS = (97, 101, 116, 100, 135, 122, 117, 118, 112)
ORB_ORDER = (7, 3, 0, 1, 4, 10, 8, 9, 6, 5, 2)
ORDERS = {"printed": ORB_ORDER, "reversed": ORB_ORDER[::-1]}
LETTERS_AND_SPACE = "ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ "
PALETTE = frozenset(LETTERS_AND_SPACE)
ALPHABET = LETTERS_AND_SPACE + "".join(chr(i) for i in range(32, 127) if chr(i) not in PALETTE)[:53]
MOD = 83
WIDTH = 66
MASTER_SEED = 20261203417
HISTOGRAM_CAP = 10_000
REPLICATES = 39
PREFIX = 24
MENU = tuple(
    (placement, emission, sign)
    for placement in ORDERS
    for emission, sign in (("column", 1), ("column", -1), ("identity", 1),
                           ("identity", -1), ("column", 0))
)
PRIMARY = tuple(setting for setting in MENU if setting[1] == "column" and setting[2])

sys.path.insert(0, str(ROOT / "scripts"))
from lag4_isomorph_precision import EulerSampler


def setting_name(setting):
    placement, emission, sign = setting
    return f"{placement}/{emission}/{sign:+d}"


@lru_cache(maxsize=None)
def schedule(setting, width):
    placement, emission, sign = setting
    order = ORDERS[placement]
    sites = [
        (column, row)
        for row in range(max(order) + 1)
        for column, orb in enumerate(order)
        if row <= orb
    ][:width]
    by_column = [[] for _ in order]
    row_scan = []
    for source, (column, row) in enumerate(sites):
        entry = (source, sign * order[column] * (row + 1))
        by_column[column].append(entry)
        row_scan.append(entry)
    if emission == "column":
        return tuple(entry for column in by_column for entry in column)
    return tuple(row_scan)


def encode(text, setting, chart, frame):
    values = list(frame)
    for start in range(0, len(text), WIDTH):
        block = text[start:start + WIDTH]
        for index, shift in schedule(setting, len(block)):
            values.append(chart[(ALPHABET.index(block[index]) + shift) % MOD])
    return tuple(values)


def decode(raw_values, setting, ranks):
    payload = raw_values[2:]
    output = []
    for start in range(0, len(payload), WIDTH):
        block = payload[start:start + WIDTH]
        text = [""] * len(block)
        for glyph, (index, shift) in zip(block, schedule(setting, len(block))):
            text[index] = ALPHABET[(ranks[glyph] - shift) % MOD]
        assert all(text)
        output.extend(text)
    return "".join(output)


def independent_encode(text, setting, chart, frame):
    placement, emission, sign = setting
    return replay.forward(text, ORDERS[placement], emission, sign, chart, frame)


def book_runes(language):
    document = SOURCES[language].read_text(encoding="utf-8-sig")
    if language == "EN":
        poem = document.split("\nEPILOGUE\n", 1)[0]
        sections = re.split(r"(?m)^RUNE [IVXL]+\.[ \t]*$", poem)[1:]
        sections = [section.lstrip().split("\n", 1)[1] for section in sections]
        pattern = r"[A-Z]+"
    else:
        poem = document.split("\n*** END OF THE PROJECT GUTENBERG", 1)[0]
        sections = re.split(r"(?m)^ {2,4}[A-ZÄÖÅ][a-zäöå]+ runo[ \t]*$", poem)[1:]
        pattern = r"[A-ZÅÄÖ]+"
    assert len(sections) == 50
    return tuple(" ".join(re.findall(pattern, unicodedata.normalize("NFC", section).upper()))
                 for section in sections)


def plant_texts():
    books = {language: book_runes(language) for language in SOURCES}
    packets = []
    windows = []
    for replicate in range(4):
        packet = []
        records = []
        for panel, length in enumerate(LENGTHS):
            language = ("EN", "FI")[(replicate + panel) % 2]
            rune = replicate * len(NAMES) + panel
            verse = books[language][rune]
            start = next(match.start() for match in re.finditer(r"\S+", verse)
                         if match.start() >= len(verse) // 2)
            text = verse[start:start + length]
            assert len(text) == length and set(text) <= PALETTE
            records.append({"edition": language, "rune": rune + 1, "start": start, "length": length})
            packet.append(text)
        packets.append(tuple(packet))
        windows.append(records)
    return packets, windows


def no_doubles(values):
    return all(a != b for a, b in zip(values, values[1:]))


def validate_inversion():
    assert ALPHABET == replay.ALPHABET and len(set(ALPHABET)) == MOD
    assert sum(orb + 1 for orb in ORB_ORDER) == WIDTH
    chart = tuple(range(MOD))
    ranks = {glyph: rank for rank, glyph in enumerate(chart)}
    frame = (31, 66)
    tests = []
    chars = 0
    for setting in MENU:
        placement, emission, sign = setting
        for width in range(1, WIDTH + 1):
            expected = replay.tape(ORDERS[placement], width, emission)
            assert schedule(setting, width) == tuple(
                (source, sign * shift) for source, shift in expected
            )
            assert sorted(source for source, _ in expected) == list(range(width))
            tests.append((setting, "".join(ALPHABET[(41 * i + width) % MOD]
                                           for i in range(WIDTH + width))))
        for rank in range(MOD):
            tests.append((setting, ALPHABET[rank] * WIDTH))
    for setting, text in tests:
        wire = independent_encode(text, setting, chart, frame)
        assert wire[:2] == frame
        assert encode(text, setting, chart, frame) == wire
        assert decode(wire, setting, ranks) == text
        chars += len(text)

    packets, windows = plant_texts()
    doubles = {}
    for setting in PRIMARY:
        repeat_count = 0
        for packet in packets:
            wire = tuple(independent_encode(text, setting, chart, frame) for text in packet)
            assert tuple(decode(values, setting, ranks) for values in wire) == packet
            assert tuple(encode(text, setting, chart, frame) for text in packet) == wire
            for other in MENU:
                if other != setting:
                    assert tuple(decode(values, other, ranks) for values in wire) != packet
            repeat_count += sum(a == b for values in wire for a, b in zip(values[1:], values[2:]))
        doubles[setting_name(setting)] = repeat_count
    return {
        "width_checks": len(MENU) * WIDTH,
        "all_rank_block_checks": len(MENU) * MOD,
        "probe_characters": chars,
        "plant_windows": windows,
        "plant_packets": len(packets) * len(PRIMARY),
        "plant_panel_round_trips": len(packets) * len(PRIMARY) * len(NAMES),
        "plant_payload_characters": len(packets) * len(PRIMARY) * sum(LENGTHS),
        "plant_cipher_adjacent_doubles": doubles,
        "plant_sources_sha256": {edition: digest(path) for edition, path in SOURCES.items()},
    }


def load_eyes():
    fields = {name: [] for name in NAMES}
    with CSV_PATH.open(newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            fields[row["message"]].append(row)
    messages = json.loads(JSON_PATH.read_text(encoding="utf-8"))["messages"]
    panels = tuple(replay.read_physical(messages[name]) for name in NAMES)
    raw = []
    digits_by_value = {}
    for name, panel, size in zip(NAMES, panels, LENGTHS):
        rows = fields[name]
        assert tuple(int(row["index"]) for row in rows) == tuple(range(len(rows)))
        assert tuple((int(row["row_pair"]), row["type"]) for row in rows) == panel.csv_places
        digits = tuple(tuple(map(int, row["digits_base5"])) for row in rows)
        values = tuple(int(row["value"]) for row in rows)
        assert values == panel.values == tuple(int(row["digits_base5"], 5) for row in rows)
        assert digits == panel.digits
        assert panel.sites == tuple(tuple(map(tuple, trigram["coordinates"]))
                                    for trigram in messages[name]["trigrams"])
        assert replay.target_rows(values, messages[name]) == panel.rows
        assert values[1] == 66 and len(values) == size + 2 and no_doubles(values[1:])
        for value, triple in zip(values, digits):
            assert digits_by_value.setdefault(value, triple) == triple
        raw.append(values)
    chart = tuple(sorted({glyph for values in raw for glyph in values[1:]}))
    assert len(chart) == MOD
    return tuple(raw), chart, tuple(messages[name] for name in NAMES), panels, digits_by_value


def histogram(values, rng):
    frozen = values[:PREFIX + 1]
    tail = list(values[PREFIX + 1:])
    for attempt in range(1, HISTOGRAM_CAP + 1):
        rng.shuffle(tail)
        trial = frozen + tuple(tail)
        if no_doubles(trial[1:]):
            return trial, attempt
    raise RuntimeError("Protected-opening histogram shuffle hit its attempt cap")


def sample_controls(eyes):
    master = random.Random(MASTER_SEED)
    seeds = {arm: [master.getrandbits(64) for _ in range(REPLICATES)]
             for arm in ("histogram", "euler")}
    samplers = [EulerSampler(values[PREFIX:]) for values in eyes]
    packets = {}
    summaries = {}
    for arm, children in seeds.items():
        draws = []
        summaries[arm] = []
        for child_seed in children:
            rng = random.Random(child_seed)
            trial = []
            attempts = []
            for values, sampler in zip(eyes, samplers):
                if arm == "histogram":
                    twin, tries = histogram(values, rng)
                else:
                    twin = values[:PREFIX] + tuple(sampler.draw(rng))
                    tries = 1
                assert twin[:PREFIX + 1] == values[:PREFIX + 1]
                assert len(twin) == len(values) and no_doubles(twin[1:])
                assert Counter(twin[1:]) == Counter(values[1:])
                if arm == "euler":
                    assert twin[-1] == values[-1]
                    assert Counter(zip(twin[1:], twin[2:])) == Counter(zip(values[1:], values[2:]))
                trial.append(twin)
                attempts.append(tries)
            draws.append(tuple(trial))
            changed = [sum(a != b for a, b in zip(values, twin)) for values, twin in zip(eyes, trial)]
            summaries[arm].append({
                "seed": child_seed,
                "changed_by_panel": changed,
                "attempts": attempts,
                "packet_sha256": hashlib.sha256(b"".join(bytes(value) for value in trial)).hexdigest(),
            })
        packets[arm] = draws
    return packets, summaries


def inspect_packet(packet, menu, chart, messages, panels, digits_by_value):
    ranks = {value: rank for rank, value in enumerate(chart)}
    expected_rows = [replay.target_rows(values, message) for values, message in zip(packet, messages)]
    expected_digits = [tuple(digits_by_value[glyph] for glyph in values) for values in packet]
    outputs = {}
    for setting in menu:
        texts = []
        counts = []
        for values, panel, rows, digits in zip(packet, panels, expected_rows, expected_digits):
            decoded = decode(values, setting, ranks)
            assert encode(decoded, setting, chart, values[:2]) == values
            forward = independent_encode(decoded, setting, chart, values[:2])
            assert forward == values, (setting, len(values))
            assert tuple(replay.base5_digits(value) for value in forward) == digits
            assert replay.physical_replay(forward, panel) == rows
            texts.append(decoded)
            counts.append(sum(char in PALETTE for char in decoded))
        outputs[setting_name(setting)] = {"texts": texts, "counts": counts, "total": sum(counts)}
    return outputs


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write_readings(filename, selected):
    path = BULK / filename
    with path.open("w", encoding="utf-8", newline="\n") as writer:
        for label, output in selected:
            writer.write(f"\n{label} | palette {output['total']}\n")
            for name, text in zip(LABELS, output["texts"]):
                writer.write(f"{name}\t{text}\n")
    return {"path": str(path.relative_to(ROOT)), "bytes": path.stat().st_size, "sha256": digest(path)}


def main():
    start = time.perf_counter()
    plants = validate_inversion()
    print("Inversion checks passed", flush=True)
    eyes, chart, messages, panels, digits_by_value = load_eyes()
    matched, null_summaries = sample_controls(eyes)
    primary = inspect_packet(eyes, MENU, chart, messages, panels, digits_by_value)
    arms = {
        arm: [inspect_packet(packet, MENU, chart, messages, panels, digits_by_value)
              for packet in controls]
        for arm, controls in matched.items()
    }
    selections = {}
    files = {"eye": write_readings("reading-eye.txt", primary.items())}
    for arm, packets in arms.items():
        selections[arm] = {}
        selected = []
        for key in primary:
            ranked = sorted(enumerate(packets, 1), key=lambda row: (-row[1][key]["total"], row[0]))
            selections[arm][key] = [index for index, _ in ranked[:2]]
            selected.extend((f"{key} | {arm} {index}", packet[key]) for index, packet in ranked[:2])
        files[arm] = write_readings(f"reading-{arm}.txt", selected)
    packets = 1 + sum(map(len, arms.values()))
    receipt = {
        "master_seed": MASTER_SEED,
        "names": LABELS,
        "raw_frames": [values[0] for values in eyes],
        "payload_lengths": LENGTHS,
        "alphabet": ALPHABET,
        "cipher_chart": chart,
        "inputs_sha256": {str(path.relative_to(ROOT)): digest(path) for path in (CSV_PATH, JSON_PATH)},
        "settings": [setting_name(setting) for setting in MENU],
        "plant_checks": plants,
        "control_diagnostics": null_summaries,
        "eye_palette_counts": {key: output["counts"] for key, output in primary.items()},
        "null_palette_totals": {
            arm: {key: [row[key]["total"] for row in draws] for key in primary}
            for arm, draws in arms.items()
        },
        "selected_replicates": selections,
        "reading_files": files,
        "packet_round_trips": packets * len(MENU),
        "panel_round_trips": packets * len(MENU) * len(NAMES),
        "raw_triangles_replayed": packets * len(MENU) * sum(map(len, eyes)),
        "elapsed_seconds": time.perf_counter() - start,
    }
    (RESULTS / "trial.json").write_text(json.dumps(receipt, ensure_ascii=False, indent=2) + "\n",
                                        encoding="utf-8")
    print(f"{receipt['panel_round_trips']} physical round trips, {receipt['elapsed_seconds']:.3f}s")


if __name__ == "__main__":
    main()
