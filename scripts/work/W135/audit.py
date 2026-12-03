"""Replay sealed W135 outputs with rotating wheels and recorded glyph coordinates."""

import csv
import io
import json
import re
import time
from collections import Counter, defaultdict
from itertools import cycle
from string import ascii_uppercase

from trial import CSV, GENERATED, JSON, NOTE, RESULTS, SHORT, pin, utc, write_json

LETTER = re.compile(r"[A-Za-zÅÄÖåäö]")
BASE = ascii_uppercase + "ÅÄÖ " + "".join(chr(i) for i in range(33, 127) if chr(i) not in ascii_uppercase)[:53]
SOURCES = ("VOGELSTRAUZIBQFJNDHKXMCYPW", "PORTUGALMIXJKSZFWVEDQCNYHB")
STEPS = (7, 6, 7, 5, 6, 7, 6, 8, 6, 10, 5, 6, 5, 7, 6, 5, 9)


def append_unused(leading):
    remaining = list(BASE)
    mixed = []
    for symbol in leading:
        if symbol in remaining:
            remaining.remove(symbol)
            mixed.append(symbol)
    return mixed + remaining


def rotate(wheel, shift):
    at = shift % 83
    return wheel[at:] + wheel[:at]


def rotating_replay(body, frame, setting, sign, glyphs):
    if sign is None:
        frame_rule, roles, direction = setting
        phase = frame % 17 if frame_rule == "frame" else 0
        interrupt = False
    else:
        roles, direction, mode = setting
        phase = 0
        interrupt = mode == "J-skip"
    first, second = SOURCES if roles == "printed" else SOURCES[::-1]
    symbols = append_unused(first)
    wheel = [glyphs[BASE.index(char)] for char in append_unused(second)]
    if sign is not None:
        wheel = rotate(wheel, wheel.index(frame) - symbols.index("I"))
    gear = STEPS if direction == "forward" else STEPS[::-1]
    clock = cycle(gear[phase:] + gear[:phase])
    encoded = [frame]
    for char in body:
        encoded.append(wheel[symbols.index(char)])
        shift = next(clock)
        if interrupt and char == "J":
            shift += next(clock)
        wheel = rotate(wheel, shift if sign is None else sign * shift)
    return encoded


def verify_coordinates(panel, table):
    rows = panel["rows"]
    physical = {(g["row"], g["col"]): g["orientation"] for g in panel["glyphs"]}
    assert len(physical) == len(panel["glyphs"]) == sum(map(len, rows))
    for item in panel["glyphs"]:
        r, c = item["row"], item["col"]
        assert item["x2"] == 2 * c + r % 2 and rows[r][c] == item["orientation"]
    assigned = set()
    values = []
    assert len(panel["trigrams"]) == len(table)
    for i, (trigram, csv_row) in enumerate(zip(panel["trigrams"], table)):
        coords = list(map(tuple, trigram["coordinates"]))
        assert len(set(coords)) == 3 and not (assigned & set(coords))
        assigned.update(coords)
        digits = "".join(str(physical[cell]) for cell in coords)
        assert digits == csv_row["digits_base5"] == "".join(map(str, trigram["digits"]))
        assert int(csv_row["index"]) == i == trigram["index"]
        assert int(csv_row["row_pair"]) == trigram["row_pair"]
        assert csv_row["type"] == trigram["type"] == ("up" if coords[0][0] % 2 == 0 else "down")
        val = int(digits, 5)
        assert val == trigram["value"] == int(csv_row["value"])
        values.append(val)
    assert assigned == physical.keys() and values == panel["values"]
    return values


def physical_replay(packet, raws, panels):
    assert packet == raws
    for encoded, panel in zip(packet, panels):
        into = [["?"] * len(row) for row in panel["rows"]]
        assert len(encoded) == len(panel["trigrams"])
        for value, item in zip(encoded, panel["trigrams"]):
            digits = (value // 25, value // 5 % 5, value % 5)
            for (r, c), digit in zip(item["coordinates"], digits):
                assert into[r][c] == "?"
                into[r][c] = str(digit)
        assert "".join("".join(row) + "5" for row in into) == panel["rendered_stream"]


def ordinary(packet):
    return sum(len(LETTER.findall(body)) for body in packet)


def json_file(path):
    return json.loads(path.read_bytes())


def audit_menu(receipt, unselected, body_key, count_key, sign, raws, panels, glyphs, is_euler):
    templates = None
    counts = {"settings": 0, "null_packets": 0, "null_bodies": 0, "eye_bodies": 0}
    for metadata, recorded in zip(receipt["settings"], unselected):
        setting = metadata["setting"]
        assert setting == recorded["setting"]
        if "eye" in metadata:
            expected = [rotating_replay(body, raw[0], setting, sign, glyphs)
                        for body, raw in zip(metadata["eye"], raws)]
            physical_replay(expected, raws, panels)
            assert ordinary(metadata["eye"]) == metadata["eye_letters"]
            counts["eye_bodies"] += len(expected)
        packet_text = recorded[body_key]
        expected = [
            [rotating_replay(body, raw[0], setting, sign, glyphs) for body, raw in zip(text, raws)]
            for text in packet_text
        ]
        assert len(packet_text) == len(expected) == 39
        if templates is None:
            for packet in expected:
                for actual, control in zip(raws, packet):
                    assert len(actual) == len(control) and actual[:25] == control[:25]
                    assert Counter(actual) == Counter(control)
                    assert all(a != b for a, b in zip(control[1:], control[2:]))
                    if is_euler:
                        assert actual[-1] == control[-1]
                        assert Counter(zip(actual[1:], actual[2:])) == Counter(zip(control[1:], control[2:]))
            templates = expected
        else:
            assert expected == templates
        values = list(map(ordinary, packet_text))
        assert values == metadata[count_key]
        best = min(enumerate(values, 1), key=lambda row: (abs(row[1] - metadata["eye_letters"]), row[0]))
        assert metadata["closest_id"] == best[0] and metadata["closest"] == packet_text[best[0] - 1]
        counts["settings"] += 1
        counts["null_packets"] += len(expected)
        counts["null_bodies"] += sum(map(len, expected))
    assert counts["settings"] == len(unselected) == len(receipt["settings"]) == 8
    return counts, templates


def must_fail(check):
    try:
        check()
    except AssertionError:
        return
    raise ValueError("A deliberate audit mutation was accepted")


def run():
    start = utc()
    tm = time.perf_counter()
    protocol = NOTE.read_bytes().split(b"### Follow-up 8 protocol\n", 1)[1]
    protocol = protocol.split(b"\n### Follow-up 7 protocol\n", 1)[0].strip()
    names = [("east" if label[0] == "E" else "west") + label[1:] for label in SHORT]
    corpus = json_file(JSON)
    assert corpus["row_delimiter"] == 5
    by_name = defaultdict(list)
    for record in csv.DictReader(io.StringIO(CSV.read_text(), newline="")):
        by_name[record["message"]].append(record)
    assert set(by_name) == set(corpus["messages"]) == set(names)
    panels = [corpus["messages"][name] for name in names]
    raw = [verify_coordinates(panel, by_name[name]) for name, panel in zip(names, panels)]
    glyphs = sorted({value for panel in raw for value in panel[1:]})
    main = json_file(RESULTS / "review.json")
    euler = json_file(RESULTS / "euler_controls.json")
    plus = json_file(RESULTS / "indicator_trial.json")
    minus = json_file(RESULTS / "indicator_sign.json")
    specs = (
        ("primary_shuffles", main, "null_outputs.json", "nulls", "null_letters", None, False),
        ("primary_euler", euler, "euler_outputs.json", "texts", "ordinary_letters", None, True),
        ("indicator_add", plus, "indicator_trial_outputs.json", "euler", "euler_letter_counts", 1, True),
        ("indicator_subtract", minus, "indicator_sign_outputs.json", "euler", "euler_letter_counts", -1, True),
    )
    results = {}
    euler_template = None
    for group, receipt, file, body_key, count_key, sign, is_euler in specs:
        values = json_file(GENERATED / file)
        totals, template = audit_menu(receipt, values, body_key, count_key, sign, raw, panels, glyphs, is_euler)
        if is_euler:
            if euler_template is None:
                euler_template = template
            else:
                assert euler_template == template
        results[group] = totals
    first = main["settings"][0]
    changed = BASE[(BASE.index(first["eye"][0][0]) + 1) % 83] + first["eye"][0][1:]
    wrong = rotating_replay(changed, raw[0][0], first["setting"], None, glyphs)
    must_fail(lambda: physical_replay([wrong], raw[:1], panels[:1]))
    wrong_frame = [(raw[0][0] + 1) % 125] + raw[0][1:]
    must_fail(lambda: physical_replay([wrong_frame], raw[:1], panels[:1]))
    panel = panels[0]
    first_triangle = panel["trigrams"][0]
    coords = first_triangle["coordinates"].copy()
    coords[0] = coords[1]
    corrupted = {**panel, "trigrams": [{**first_triangle, "coordinates": coords}, *panel["trigrams"][1:]]}
    must_fail(lambda: verify_coordinates(corrupted, by_name[names[0]]))
    result = {
        "command": "python3 -B scripts/work/W135/audit.py", "start": start, "end": utc(),
        "elapsed_seconds": time.perf_counter() - tm, "protocol": pin(protocol),
        "raw_trigrams": sum(map(len, raw)), "physical_glyphs": 3 * sum(map(len, raw)),
        "deliberate_mutants_rejected": 3, "menu_audits": results,
    }
    print(json.dumps(write_json(RESULTS / "audit.json", result), indent=2))


if __name__ == "__main__":
    run()
