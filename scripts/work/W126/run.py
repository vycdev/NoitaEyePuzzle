"""Run the frozen W126 Porta menu and serialize results for full reading."""

import csv
from dataclasses import dataclass
from hashlib import sha256
import json
from pathlib import Path
from random import Random
import re
import subprocess
import sys
from time import perf_counter, process_time

import physical


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE.parent / "W060"))
from gate import EDITIONS, euler_draw, halves
from solver import ALPHABET, LENGTHS

NOTE = ROOT / "notes/work/WORK_W126.md"
ATLAS = ROOT / "notes/EYE_PASSAGE_CONTEXT_ATLAS_20261029.md"
TRIGRAMS = ROOT / "data/derived/trigrams.csv"
MESSAGES = ROOT / "data/derived/messages.json"
RESULT = ROOT / "results/work/W126"
GENERATED = ROOT / "generated/work_W126"
NAMES = ("east1", "west1", "east2", "west2", "east3", "west3", "east4", "west4", "east5")
SHORT_NAMES = ("E1", "W1", "E2", "W2", "E3", "W3", "E4", "W4", "E5")
DRIVERS = ("SANAISENARKUN", "LUISTENLUKKOJENSISÄLLE", "KOLMISILMÄ")
RANKS = tuple(range(83))


def now():
    return subprocess.check_output(["date", "-u", "+%Y-%m-%dT%H:%M:%SZ"], text=True).strip()


@dataclass(frozen=True)
class Setting:
    driver: str
    chart_name: str
    chart: tuple
    coordinate: tuple
    shifts: tuple

    @property
    def name(self):
        return f"{self.driver}/{self.chart_name}"

    def row(self, rank, shift):
        site = self.coordinate[rank]
        if site < 41:
            return self.chart[41 + (site + shift) % 41]
        if site < 82:
            return self.chart[(site - 41 - shift) % 41]
        return rank


def settings():
    for driver in DRIVERS:
        head = tuple(dict.fromkeys(ALPHABET.index(letter) for letter in driver))
        keyed = head + tuple(rank for rank in RANKS if rank not in head)
        shifts = tuple(ALPHABET.index(letter) % 41 for letter in driver)
        for label, chart in (("plain", RANKS), ("keyed", keyed)):
            coordinate = tuple(chart.index(rank) for rank in RANKS)
            yield Setting(driver, label, chart, coordinate, shifts)


def map_packet(packet, menu):
    return tuple(bytes(menu.row(rank, menu.shifts[t % len(menu.shifts)])
                       for t, rank in enumerate(body))
                 for body in packet)


def text_packet(packet):
    return ["".join(ALPHABET[rank] for rank in body) for body in packet]


def preflight(menu):
    row_checks = 0
    composition_checks = 0
    assert len(ALPHABET) == len(set(ALPHABET)) == 83
    for setting in menu:
        wiring = physical.swapped_rows(setting.chart)
        for shift, row in enumerate(wiring):
            assert set(row) == set(RANKS)
            fixed = tuple(rank for rank in RANKS if row[rank] == rank)
            assert fixed == (setting.chart[82],)
            for rank in RANKS:
                assert row[rank] == setting.row(rank, shift)
                assert row[row[rank]] == rank
                row_checks += 1
        for a in range(41):
            for b in range(41):
                for rank, site in enumerate(setting.coordinate):
                    observed = wiring[b][wiring[a][rank]]
                    if site < 41:
                        predicted = setting.chart[(site + a - b) % 41]
                    elif site < 82:
                        predicted = setting.chart[41 + (site - 41 + b - a) % 41]
                    else:
                        predicted = rank
                    assert observed == predicted
                    composition_checks += 1
    return {"row_checks": row_checks, "composition_checks": composition_checks}


def load_corpus():
    messages = json.loads(MESSAGES.read_text(encoding="utf-8"))["messages"]
    assert set(messages) == set(NAMES)
    csv_rows = {name: [] for name in NAMES}
    with TRIGRAMS.open(encoding="utf-8", newline="") as stream:
        for record in csv.DictReader(stream):
            csv_rows[record["message"]].append(record)
    reference = physical.verify_corpus(messages, csv_rows)
    cipher = tuple(bytes(int(row["value"]) for row in csv_rows[name][1:]) for name in NAMES)
    assert cipher == tuple(bytes(reference[name][1:]) for name in NAMES)
    assert tuple(map(len, cipher)) == LENGTHS
    assert {rank for body in cipher for rank in body} == set(RANKS)
    assert {body[0] for body in cipher} == {66}
    assert all(a != b for body in cipher for a, b in zip(body, body[1:]))
    return messages, cipher


def load_passages():
    pattern = re.compile(
        r"^\| (P\d{2}) \| ([EW]\d) \[(\d+),(\d+)\) / ([EW]\d) \[(\d+),(\d+)\)"
        r" \| (-?\d+) \| (\d+) \| (\d+)/(\d+) \| (\d+) \|",
        re.MULTILINE,
    )
    passages = []
    for key, left, a, end_a, right, b, end_b, displacement, length, distinct, repeats, literal in (
        pattern.findall(ATLAS.read_text(encoding="utf-8"))
    ):
        a, b, length = map(int, (a, b, length))
        assert int(end_a) - a == int(end_b) - b == length
        assert b - a == int(displacement) and int(distinct) + int(repeats) == length
        passages.append((key, SHORT_NAMES.index(left), a, SHORT_NAMES.index(right), b, length,
                         int(distinct), int(literal)))
    assert [row[0] for row in passages] == [f"P{i:02}" for i in range(1, 19)]
    return passages


def inspect_arrows(cipher, decoded, setting, passages, verify_pattern):
    details = []
    unique = set()
    unique_passes = set()
    for key, left, a, right, b, length, atlas_distinct, atlas_literal in passages:
        left_slice, right_slice = cipher[left][a:a + length], cipher[right][b:b + length]
        assert len(left_slice) == len(right_slice) == length
        pairs = set(zip(left_slice, right_slice))
        if verify_pattern:
            assert len(set(left_slice)) == len(set(right_slice)) == len(pairs) == atlas_distinct
            assert sum(x == y for x, y in zip(left_slice, right_slice)) == atlas_literal
        violations = []
        bank_violations = 0
        for offset, (x, y) in enumerate(zip(left_slice, right_slice)):
            at, bt = a + offset, b + offset
            sa, sb = setting.shifts[at % len(setting.shifts)], setting.shifts[bt % len(setting.shifts)]
            transport = setting.row(setting.row(x, sa), sb)
            assert (transport == y) == (decoded[left][at] == decoded[right][bt])
            bank_violation = setting.coordinate[x] // 41 != setting.coordinate[y] // 41
            bank_violations += bank_violation
            cell_pair = (left, at, right, bt)
            unique.add(cell_pair)
            if transport == y:
                unique_passes.add(cell_pair)
            else:
                violations.append([offset, x, y, sa, sb, transport, bank_violation])
        details.append({
            "id": key, "cells": length, "matches": length - len(violations),
            "bank_violations": bank_violations, "violations": violations,
        })
    return {
        "occurrences": sum(row["cells"] for row in details),
        "matches": sum(row["matches"] for row in details),
        "bank_violations": sum(row["bank_violations"] for row in details),
        "complete_windows": [row["id"] for row in details if row["matches"] == row["cells"]],
        "unique_position_pairs": len(unique),
        "unique_position_matches": len(unique_passes),
        "windows": details,
    }


def known_packets(menu):
    sources = {language: halves(language)[1] for language in ("EN", "FI")}
    result = []
    readings = []
    for index in range(8):
        setting = menu[index % len(menu)]
        language = "EN" if index < 4 else "FI"
        material = sources[language]
        seed = 126100 + index
        rng = Random(seed)
        windows = []
        bodies = []
        for length in LENGTHS:
            for _ in range(256):
                start = rng.randrange(len(material) - length + 1)
                end = start + length
                if all(end <= lo or start >= hi for lo, hi in windows):
                    windows.append((start, end))
                    bodies.append(material[start:end])
                    break
            else:
                raise RuntimeError(f"No nonoverlapping plant window for seed {seed}")
        ciphertext = map_packet(bodies, setting)
        decoded = map_packet(ciphertext, setting)
        assert decoded == tuple(bodies)
        reading = text_packet(decoded)
        assert physical.encode(reading, ALPHABET, setting.driver, setting.chart) == ciphertext
        readings.append(reading)
        result.append({
            "language": language, "seed": seed, "setting": setting.name,
            "source_windows": windows, "correct_cells": sum(map(len, decoded)),
            "plaintext_ranks_used": len({rank for body in decoded for rank in body}),
            "ciphertext_sha256": sha256(b"".join(ciphertext)).hexdigest(),
        })
    return result, readings


def null_packets(cipher, menu, passages):
    result = []
    all_readings = []
    for index in range(12):
        seed = 126200 + index
        rng = Random(seed)
        draw = tuple(bytes(euler_draw(body, rng)) for body in cipher)
        assert all(physical.same_trail(a, b) for a, b in zip(cipher, draw))
        changed = sum(a != b for a, b in zip(cipher, draw))
        assert changed
        settings_result = []
        readings = []
        for setting in menu:
            decoded = map_packet(draw, setting)
            reading = text_packet(decoded)
            assert physical.encode(reading, ALPHABET, setting.driver, setting.chart) == draw
            arrows = inspect_arrows(draw, decoded, setting, passages, verify_pattern=False)
            readings.append(reading)
            settings_result.append({
                "setting": setting.name,
                "arrow_matches": arrows["matches"],
                "unique_position_matches": arrows["unique_position_matches"],
                "complete_windows": arrows["complete_windows"],
            })
        all_readings.append(readings)
        result.append({
            "seed": seed, "changed_bodies": changed, "settings": settings_result,
            "ciphertext_sha256": sha256(b"".join(draw)).hexdigest(),
        })
    return result, all_readings


def eye_menu(menu, messages, cipher, passages):
    results = []
    all_readings = []
    for setting in menu:
        decoded = map_packet(cipher, setting)
        reading = text_packet(decoded)
        assert map_packet(decoded, setting) == cipher
        encoded = physical.encode(reading, ALPHABET, setting.driver, setting.chart)
        assert encoded == cipher
        cells = sum(physical.restore_rows(messages[name], body) for name, body in zip(NAMES, encoded))
        arrows = inspect_arrows(cipher, decoded, setting, passages, verify_pattern=True)
        all_readings.append(reading)
        results.append({
            "setting": setting.name,
            "driver_shifts": setting.shifts,
            "chart": setting.chart,
            "body_cells": sum(map(len, decoded)),
            "physical_glyphs": cells,
            "ciphertext_sha256": sha256(b"".join(encoded)).hexdigest(),
            "text_sha256": sha256(json_bytes(reading)).hexdigest(),
            "arrows": arrows,
        })
    return results, all_readings


def json_bytes(record):
    return (json.dumps(record, ensure_ascii=False, indent=2, sort_keys=True) + "\n").encode()


def pin(path):
    data = path.read_bytes()
    return {
        "path": str(path.relative_to(ROOT)), "bytes": len(data), "sha256": sha256(data).hexdigest(),
    }


def main():
    start_utc, wall, cpu = now(), perf_counter(), process_time()
    menu = tuple(settings())
    protocol = NOTE.read_text(encoding="utf-8").split("## Test as fixed before running\n", 1)[1]
    protocol = protocol.split("## What was run\n", 1)[0].split("### Follow-up", 1)[0]
    source_paths = [
        ATLAS, HERE / "run.py", HERE / "physical.py",
        HERE.parent / "W060/gate.py", HERE.parent / "W060/solver.py",
        HERE.parent / "W060/replay.py", *EDITIONS.values(),
    ]
    receipt = {
        "start_utc": start_utc,
        "protocol_sha256": sha256(protocol.encode()).hexdigest(),
        "inputs_and_code": [pin(path) for path in source_paths],
        "preflight": preflight(menu),
    }
    receipt["plants"], plants = known_packets(menu)
    messages, cipher = load_corpus()
    receipt["inputs_and_code"].extend(pin(path) for path in (MESSAGES, TRIGRAMS))
    passages = load_passages()
    receipt["nulls"], nulls = null_packets(cipher, menu, passages)
    receipt["eye"], eye = eye_menu(menu, messages, cipher, passages)
    outputs = GENERATED / "full_outputs.json"
    outputs.write_bytes(json_bytes({
        "message_order": SHORT_NAMES, "settings": [setting.name for setting in menu],
        "eye": eye, "nulls": nulls, "plants": plants,
    }))
    receipt["generated"] = pin(outputs)
    receipt["end_utc"] = now()
    receipt["wall_seconds"] = perf_counter() - wall
    receipt["cpu_seconds"] = process_time() - cpu
    (RESULT / "primary.json").write_bytes(json_bytes(receipt))


if __name__ == "__main__":
    main()
