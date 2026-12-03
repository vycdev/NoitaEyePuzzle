"""Qualify and run the W199 literal settings on nine-panel packets."""

import csv
import hashlib
import json
import random
import subprocess
import sys
from collections import Counter
from dataclasses import asdict
from itertools import product
from pathlib import Path
from time import perf_counter

import affine
import equations


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
RESULTS = ROOT / "results/work/W199"
NOTE = ROOT / "notes/work/WORK_W199.md"
MESSAGES = ROOT / "data/derived/messages.json"
TRIGRAMS = ROOT / "data/derived/trigrams.csv"
sys.path.extend([str(ROOT / "scripts"), str(HERE.parent / "W060"), str(HERE.parent / "W118")])
from corpus import NAMES
import oracle

SHORT_NAMES = tuple(name[0].upper() + name[-1] for name in NAMES)
SEED = 20261203199
PREFIX = 25
NULLS = 39
MAX_ATTEMPTS = 4096
MENU = tuple(affine.settings())
UNIQUE = {setting.transform: setting for setting in reversed(MENU)}
PAIR_TRANSFORMS = tuple(dict.fromkeys(setting.transform[:3] for setting in MENU))


def now():
    return subprocess.check_output(["date", "-u", "+%Y-%m-%dT%H:%M:%SZ"], text=True).strip()


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write_json(name, data):
    path = RESULTS / (name + ".json")
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def pin_protocol():
    text = NOTE.read_text(encoding="utf-8")
    protocol = text.split("## Test as fixed before running\n", 1)[1]
    protocol = protocol.split("## What was run\n", 1)[0]
    return hashlib.sha256(protocol.encode("utf-8")).hexdigest()


def body_doubles(body):
    return sum(a == b for a, b in zip(body, body[1:]))


def primary_settings():
    return [setting for setting in MENU if UNIQUE[setting.transform] == setting]


def exhaustive_controls():
    field = affine.FIELD
    expected_no = {
        ("TOXICGOLD", "matrix"): ((30, 2), (0, 35), (35, 17)),
        ("TOXICGOLD", "transpose"): ((73, 51), (0, 35), (69, 57)),
        ("MAGNUMOPUS", "matrix"): ((10, 23), (10, 28), (22, 16)),
        ("MAGNUMOPUS", "transpose"): ((11, 28), (10, 28), (17, 15)),
    }
    assert len(MENU) == 24 and len(UNIQUE) == 20 and len(PAIR_TRANSFORMS) == 10
    for setting in MENU:
        expected = expected_no[setting.word, setting.orientation][affine.ARMS.index(setting.arm)]
        header = (affine.INDICATOR,) if setting.phase else ()
        assert equations.encode((13, 14), setting) == header + expected
        assert affine.decode(header + expected, setting) == (13, 14)

    pivot_case = ((0, 4, 3, 5), (17, 22), True)
    for matrix, vector, swapped in (*PAIR_TRANSFORMS, pivot_case):
        image = set()
        inv = affine.inverse(matrix)
        for pair in product(range(field), repeat=2):
            wire = equations.emit_pair(pair, matrix, vector, swapped)
            assert affine.decode_pair(*wire, inv, vector, swapped) == pair
            assert equations.equation_pair(wire, matrix, vector, swapped) == pair
            image.add(wire)
        assert len(image) == field**2

    for matrix in ((1, 2, 2, 4), (0, 0, 0, 0), (0, 3, 0, 7)):
        checks = (
            lambda: affine.inverse(matrix),
            lambda: equations.equation_pair((0, 0), matrix, (0, 0), False),
        )
        for check in checks:
            try:
                check()
            except ValueError:
                continue
            raise AssertionError(f"singular matrix accepted: {matrix}")

    for setting in primary_settings():
        header = (affine.INDICATOR,) if setting.phase else ()
        for rank in range(field):
            wire = header + ((rank + setting.vector[0]) % field,)
            assert affine.decode(wire, setting) == (rank,)
            equations.verify(wire, (rank,), setting)
    return {
        "known_answer_NO_settings": len(MENU),
        "exhaustive_pair_checks": (len(PAIR_TRANSFORMS) + 1) * field**2,
        "zero_leading_pivot_pair_checks": field**2,
        "singular_matrices_rejected_by_both_routes": 3,
        "singleton_checks": len(UNIQUE) * field,
    }


def controls():
    # W060's data normalization is reused without running its gate or solver.
    import gate as w060

    started = now()
    timer = perf_counter()
    assert affine.ALPHABET == w060.solver.ALPHABET == w060.replay.CHART
    assert affine.LENGTHS == w060.solver.LENGTHS
    counts = exhaustive_controls()
    halves = {language: w060.halves(language)[1] for language in ("EN", "FI")}
    phrases = ("THE RIVER ROSE OVERNIGHT.", "YÖLLÄ VESI NOUSI.")
    plant_rows = []
    for setting in primary_settings():
        for phrase in phrases:
            ranks = tuple(affine.ALPHABET.index(letter) for letter in phrase)
            wire = equations.encode(ranks, setting)
            assert affine.decode(wire, setting) == ranks
            equations.verify(wire, ranks, setting)
        for language, half in halves.items():
            lengths = [length - setting.phase for length in affine.LENGTHS]
            starts = [len(half) * (i + 1) // 10 for i in range(len(lengths))]
            assert {length % 2 for length in lengths} == {0, 1}
            character_sum = 0
            doubles = []
            for start, length in zip(starts, lengths):
                source = tuple(half[start:start + length])
                assert len(source) == length
                wire = equations.encode(source, setting)
                recovered = affine.decode(wire, setting)
                assert recovered == source
                equations.verify(wire, recovered, setting)
                character_sum += length
                doubles.append(body_doubles(wire))
            plant_rows.append({
                "setting": setting.label,
                "language": language,
                "window_starts": starts,
                "payload_characters_recovered": character_sum,
                "wire_doubles_by_body": doubles,
            })
    counts["literal_phrase_checks"] = len(UNIQUE) * len(phrases)
    counts["bodies_recovered"] = len(plant_rows) * len(affine.LENGTHS)
    counts["plant_rows"] = plant_rows
    counts["book_sha256"] = {language: digest(path) for language, path in w060.EDITIONS.items()}
    counts["protocol_sha256"] = pin_protocol()
    counts["code_sha256"] = code_pins()
    counts["started_utc"] = started
    counts["finished_utc"] = now()
    counts["seconds"] = perf_counter() - timer
    write_json("qualification", counts)
    print({k: v for k, v in counts.items() if k != "plant_rows"})


def code_pins():
    paths = (HERE / "affine.py", HERE / "equations.py", HERE / "trial.py", ROOT / "scripts/corpus.py",
             HERE.parent / "W118/oracle.py", HERE.parent / "W060/gate.py",
             HERE.parent / "W060/solver.py", HERE.parent / "W060/replay.py")
    return {str(path.relative_to(ROOT)): digest(path) for path in paths}


def load_eyes():
    panels = json.loads(MESSAGES.read_text(encoding="utf-8"))["messages"]
    csv_rows = {name: [] for name in NAMES}
    with TRIGRAMS.open(encoding="utf-8", newline="") as stream:
        for record in csv.DictReader(stream):
            csv_rows[record["message"]].append(record)
    originals = []
    physical = []
    for name in NAMES:
        panel = panels[name]
        rows = panel["rows"]
        slots = oracle.physical_slots(rows)
        values = [int(entry["value"]) for entry in csv_rows[name]]
        assert oracle.read_physical(rows, slots) == values == panel["values"]
        assert len(slots) == len(values) == len(panel["trigrams"])
        for index, (row_pair, direction, cells) in enumerate(slots):
            record = csv_rows[name][index]
            trigram = panel["trigrams"][index]
            digits = [rows[row][column] for row, column in cells]
            assert index == int(record["index"]) == trigram["index"]
            assert row_pair == int(record["row_pair"]) == trigram["row_pair"]
            assert direction == record["type"] == trigram["type"]
            assert digits == list(map(int, record["digits_base5"])) == trigram["digits"]
            assert tuple(map(tuple, trigram["coordinates"])) == cells
        assert "".join("".join(map(str, row)) + "5" for row in rows) == panel["rendered_stream"]
        assert values[1] == affine.INDICATOR
        originals.append(values[1:])
        physical.append((rows, slots, values[0]))
    glyphs = sorted({glyph for body in originals for glyph in body})
    assert len(glyphs) == affine.FIELD
    chart = {glyph: rank for rank, glyph in enumerate(glyphs)}
    assert chart[affine.INDICATOR] == affine.INDICATOR
    packet = tuple(tuple(chart[glyph] for glyph in body) for body in originals)
    assert tuple(map(len, packet)) == affine.LENGTHS
    assert all(not body_doubles(body) for body in packet)
    return packet, glyphs, physical


def matched_nulls(packet):
    rng = random.Random(SEED)
    seen = {packet}
    for packet_id in range(1, NULLS + 1):
        bodies = []
        attempts = []
        for body in packet:
            head = body[:PREFIX]
            for attempt in range(1, MAX_ATTEMPTS + 1):
                tail = list(body[PREFIX:])
                rng.shuffle(tail)
                candidate = head + tuple(tail)
                if not body_doubles(candidate):
                    break
            else:
                raise RuntimeError(f"no accepted null for packet {packet_id}, body {len(bodies)}")
            assert candidate[:PREFIX] == head
            assert len(candidate) == len(body) and Counter(candidate) == Counter(body)
            bodies.append(candidate)
            attempts.append(attempt)
        candidate = tuple(bodies)
        assert candidate not in seen
        seen.add(candidate)
        yield candidate, attempts


def evaluate(packet, glyphs, physical=None):
    rows = []
    known = {}
    for setting in MENU:
        outputs = []
        for index, body in enumerate(packet):
            plain = affine.decode(body, setting)
            equations.verify(body, plain, setting)
            if physical is not None:
                original, slots, frame = physical[index]
                wire = equations.encode(plain, setting)
                values = [frame, *(glyphs[rank] for rank in wire)]
                assert oracle.write_physical(values, original, slots) == original
            outputs.append(plain)
        existing = known.setdefault(setting.transform, outputs)
        assert existing == outputs
        rows.append(outputs)
    return rows


def packet_summary(outputs):
    text_blob = b"".join(bytes(body) for body in outputs)
    return {"ascii_filler": sum(rank >= len(affine.HEAD) for rank in text_blob),
            "payload_rank_sha256": hashlib.sha256(text_blob).hexdigest()}


def eye_trial():
    started = now()
    timer = perf_counter()
    qualification = json.loads((RESULTS / "qualification.json").read_text(encoding="utf-8"))
    assert qualification["protocol_sha256"] == pin_protocol()
    assert qualification["code_sha256"] == code_pins()
    packet, glyphs, physical = load_eyes()
    outputs = evaluate(packet, glyphs, physical)
    text = []
    summary = []
    for setting, bodies in zip(MENU, outputs):
        primary = UNIQUE[setting.transform]
        entry = asdict(setting)
        entry.update(packet_summary(bodies))
        entry.update({"label": setting.label, "determinant": affine.determinant(setting.matrix)})
        if setting == primary:
            text.append("\n" + setting.label + "\n")
            for name, body in zip(SHORT_NAMES, bodies):
                text.append(name + " |" + affine.render(body) + "|\n")
        else:
            entry["alias_of"] = primary.label
        summary.append(entry)
    eye_path = RESULTS / "eye_candidates.txt"
    eye_path.write_text("".join(text).lstrip("\n"), encoding="utf-8")
    null_reports = []
    for candidate, attempts in matched_nulls(packet):
        outputs = evaluate(candidate, glyphs)
        null_reports.append({
            "attempts": attempts,
            "changed_cells_by_body": [sum(a != b for a, b in zip(before, after))
                                      for before, after in zip(packet, candidate)],
            "settings_in_menu_order": [packet_summary(bodies) for bodies in outputs],
        })
    result = {
        "protocol_sha256": pin_protocol(),
        "inputs_sha256": {path.name: digest(path) for path in (MESSAGES, TRIGRAMS)},
        "started_utc": started,
        "finished_utc": now(),
        "seconds": perf_counter() - timer,
        "name_order": SHORT_NAMES,
        "body_lengths": affine.LENGTHS,
        "glyph_chart": glyphs,
        "external_frames": [frame for _, _, frame in physical],
        "declared_settings": len(MENU),
        "distinct_settings": len(UNIQUE),
        "eye_replayed_pairs": sum(sum((n - s.phase) // 2 for n in affine.LENGTHS) for s in MENU),
        "eye_replayed_raw_orientations": 3 * len(MENU) * sum(n + 1 for n in affine.LENGTHS),
        "eye_output_sha256": digest(eye_path),
        "eye_settings_in_menu_order": summary,
        "null_seed": SEED,
        "null_prefix": PREFIX,
        "null_cap_per_body": MAX_ATTEMPTS,
        "null_packets": null_reports,
    }
    write_json("trial", result)
    print({key: value for key, value in result.items()
           if key not in {"eye_settings_in_menu_order", "null_packets", "glyph_chart"}})


if __name__ == "__main__":
    routes = {"controls": controls, "eye": eye_trial}
    if len(sys.argv) != 2 or sys.argv[1] not in routes:
        raise SystemExit("usage: trial.py {controls,eye}")
    routes[sys.argv[1]]()
