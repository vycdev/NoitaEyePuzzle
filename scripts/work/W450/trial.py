"""Exhaust the fixed W450 menu on known texts, two null families, and the Eyes."""

import argparse
import csv
import io
import json
import random
import subprocess
import sys
from collections import Counter
from dataclasses import dataclass
from hashlib import sha256
from itertools import product
from pathlib import Path
from time import perf_counter

ROOT = Path(__file__).resolve().parents[3]
sys.path.extend((str(ROOT / "scripts"), str(ROOT / "scripts/work/W060")))

from corpus import NAMES
from gate import euler_draw
from replay import CHART
from solver import ALPHABET

import physical

CSV = ROOT / "data/derived/trigrams.csv"
JSON = ROOT / "data/derived/messages.json"
NOTE = ROOT / "notes/work/WORK_W450.md"
RESULTS = ROOT / "results/work/W450"
GENERATED = ROOT / "generated/work_W450"

WORDS = ("SALAKIELI PALKINTO".replace(" ", ""), "KUVAKIRJOITUSKIELI")
STREAMS = tuple(tuple((ord(letter) - ord("A")) % 5 for letter in word) for word in WORDS)
LANGUAGE_HEAD = "ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ "
INDICATOR = 66
RAW_PAYLOAD = 2
PROTECTED = 25  # Raw frame, then canonical body cells [0,24).
SEED = 20261203450
NULL_COUNT = 39
SHUFFLE_LIMIT = 10_000
PROSE_PUNCTUATION = " .,!?'-:;" + chr(34)
PLANTS = {
    "EN": (
        "AFTER THE RAIN WE WALKED DOWN TO THE RIVER AND FOUND THAT THE WATER "
        "HAD REACHED THE LOWEST STONE OF THE BRIDGE. WE MARKED THE LEVEL ON "
        "THE MAP AND RETURNED TO THE CABIN BEFORE DARK."
    ),
    "FI": (
        "SATEEN JÄLKEEN KÄVELIMME JOELLE JA HUOMASIMME ETTÄ VESI OLI NOUSSUT "
        "SILLAN ALIMPAAN KIVEEN ASTI. MERKITSIMME VEDEN KORKEUDEN KARTTAAN "
        "JA PALASIMME MÖKILLE ENNEN PIMEÄÄ."
    ),
    "FI_no_doubles": (
        "JOEN TAKANA ON PIENI MAJA. SEN OVELTA VOI NÄHDÄ VEDEN JA VANHAN LAITURIN. "
        "VEDEN YLI KULKI USVA. SE KATOSI KUN AURINKO NOUSI."
    ),
    "ranks": ALPHABET,
}


@dataclass(frozen=True)
class Setting:
    assignment: int
    reversed_digits: bool
    reset: str
    arm: str

    @property
    def label(self):
        if self.arm == "zero":
            return "identity"
        assignment = ("SP/K", "K/SP")[self.assignment]
        direction = "reverse" if self.reversed_digits else "canonical"
        return f"{assignment} {direction} {self.reset} {self.arm}"


DECLARED = tuple(Setting(*row) for row in product(
    (0, 1), (False, True), ("panel", "pair"), ("both", "a", "b", "zero")
))
MENU = DECLARED[:4] + tuple(setting for setting in DECLARED[4:] if setting.arm != "zero")


@dataclass
class Panel:
    name: str
    wire: list
    rows: list
    tags: list
    shapes: list

    @property
    def widths(self):
        return list(map(len, self.rows))


def utc():
    return subprocess.check_output(["date", "-u", "+%Y-%m-%dT%H:%M:%SZ"], text=True).strip()


def pin(path):
    data = path.read_bytes()
    return {"path": str(path.relative_to(ROOT)), "bytes": len(data), "sha256": sha256(data).hexdigest()}


def protocol_hash():
    data = NOTE.read_bytes().split(b"## Test as fixed before running\n", 1)[1]
    return sha256(data.split(b"## What was run\n", 1)[0]).hexdigest()


def write_json(path, record):
    data = json.dumps(record, ensure_ascii=False, indent=2) + "\n"
    path.write_text(data, encoding="utf-8")
    return pin(path)


def scalar(rank, reversed_digits, a, b, *, inverse=False):
    high, rest = divmod(rank, 25)
    y, low = divmod(rest, 5)
    x, z = (low, high) if reversed_digits else (high, low)
    if inverse:
        z = (z - b * y) % 5
        y = (y - a * x) % 5
    else:
        y = (y + a * x) % 5
        z = (z + b * y) % 5
    return 25 * z + 5 * y + x if reversed_digits else 25 * x + 5 * y + z


def coeff(setting, j):
    left, right = STREAMS[setting.assignment], STREAMS[1 - setting.assignment]
    a = left[j % len(left)] if setting.arm in ("both", "a") else 0
    b = right[j % len(right)] if setting.arm in ("both", "b") else 0
    return setting.reversed_digits, a, b


def clock(setting, row_pairs):
    origin = 0
    previous_pair = None
    values = []
    for i, pair in enumerate(row_pairs[RAW_PAYLOAD:]):
        if setting.reset == "pair" and pair != previous_pair:
            origin = i
        values.append(i - origin)
        previous_pair = pair
    return values


def agenda(panel, setting):
    phases = clock(setting, panel.tags)
    keys = [coeff(setting, j) for j in phases]
    assert keys == physical.native_coefficients(setting, WORDS, panel.shapes)
    return phases, keys


def doubles(wire):
    return any(a == b for a, b in zip(wire, wire[1:]))


def read_eyes():
    raw = json.loads(JSON.read_bytes())["messages"]
    csv_rows = {name: [] for name in NAMES}
    for row in csv.DictReader(io.StringIO(CSV.read_text(encoding="utf-8"))):
        named = csv_rows[row["message"]]
        digits = row["digits_base5"]
        value = int(row["value"])
        assert len(digits) == 3 and int(digits, 5) == value
        assert int(row["index"]) == len(named)
        named.append((int(row["row_pair"]), row["type"], tuple(map(int, digits)), value))
    panels = []
    for name in NAMES:
        panel = raw[name]
        shapes = physical.native_triangles(panel)
        assert [
            (cell["row_pair"], cell["type"], tuple(cell["digits"]), cell["value"])
            for cell in shapes
        ] == csv_rows[name]
        wire = [cell[-1] for cell in csv_rows[name]]
        tags = [cell[0] for cell in csv_rows[name]]
        assert len(wire) > PROTECTED and tags[:2] == [0, 0]
        assert wire[1] == INDICATOR and not doubles(wire[1:])
        panels.append(Panel(name, wire, panel["rows"], tags, shapes))
    assert sorted({rank for panel in panels for rank in panel.wire[1:]}) == list(range(83))
    return panels


def exact_body_replay(panel, wire, text, keys, expected_rows):
    ranks = [ALPHABET.index(letter) for letter in text]
    independent_ranks = [CHART.index(letter) for letter in text]
    assert ranks == independent_ranks and len(ranks) == len(keys)
    ordinary = wire[:RAW_PAYLOAD] + [scalar(rank, *key) for rank, key in zip(ranks, keys)]
    reference = wire[:RAW_PAYLOAD] + [
        physical.FORWARD[key][rank] for rank, key in zip(independent_ranks, keys)
    ]
    assert ordinary == reference == wire
    assert physical.scatter(reference, panel.shapes, panel.widths) == expected_rows


def evaluate_body(panel, wire, schedule, expected_rows):
    phases, keys = schedule
    tail = wire[RAW_PAYLOAD:]
    assert len(tail) == len(keys)
    ranks = [scalar(rank, *key, inverse=True) for rank, key in zip(tail, keys)]
    assert ranks == [physical.INVERSE[key][rank] for rank, key in zip(tail, keys)]
    record = {"bad_ranks": sum(rank >= 83 for rank in ranks)}
    if record["bad_ranks"] == 0:
        text = "".join(ALPHABET[rank] for rank in ranks)
        exact_body_replay(panel, wire, text, keys, expected_rows)
        record["text"] = text
    else:
        for label, floor in (("first_bad", RAW_PAYLOAD), ("first_bad_tail", PROTECTED)):
            start = floor - RAW_PAYLOAD
            i = next((i for i in range(start, len(ranks)) if ranks[i] >= 83), None)
            if i is not None:
                raw_index = i + RAW_PAYLOAD
                shape = panel.shapes[raw_index]
                record[label] = {
                    "raw_index": raw_index,
                    "body_index": raw_index - 1,
                    "payload_index": i,
                    "native_pair": shape["row_pair"],
                    "coordinates": shape["coordinates"],
                    "clock": phases[i],
                    "coefficients": list(keys[i][1:]),
                    "cipher_rank": wire[raw_index],
                    "inverse_rank": ranks[i],
                }
    return record


def cutoff_probe(panel, schedule):
    phases, keys = schedule
    boundary = next(
        ((raw_i, invalid, image)
         for raw_i in range(PROTECTED, len(panel.wire))
         for invalid in range(83, 125)
         for image in (physical.FORWARD[keys[raw_i - RAW_PAYLOAD]][invalid],)
         if image < 83),
        None,
    )
    if boundary is None:
        image = physical.FORWARD[keys[PROTECTED - RAW_PAYLOAD]][83]
        boundary = PROTECTED, 83, image
    raw_i, invalid, replacement = boundary
    wire = panel.wire.copy()
    wire[raw_i] = replacement
    rows = physical.scatter(wire, panel.shapes, panel.widths)
    assert [cell["value"] for cell in physical.triangles(rows)] == wire
    result = evaluate_body(panel, wire, (phases, keys), rows)
    assert "text" not in result and result["bad_ranks"] == 1
    witness = result["first_bad"]
    assert witness["raw_index"] == raw_i and witness["inverse_rank"] == invalid
    assert witness["coordinates"] == panel.shapes[raw_i]["coordinates"]
    return {"in_wire_chart": replacement < 83, "witness": witness}


def preflight():
    assert CHART == ALPHABET and len(set(ALPHABET)) == 83
    assert ALPHABET.startswith(LANGUAGE_HEAD)
    assert len(DECLARED) == 32 and len(MENU) == 25
    permutations_checked = 0
    for key, mapping in physical.FORWARD.items():
        reverse = physical.INVERSE[key]
        for rank, image in enumerate(mapping):
            assert scalar(rank, *key) == image and scalar(image, *key, inverse=True) == rank
            assert reverse[image] == rank
            permutations_checked += 1
    signatures = set()
    for setting in MENU:
        action = b"".join(physical.FORWARD[coeff(setting, j)] for j in range(306))
        signatures.add((setting.reset if setting.arm != "zero" else "identity", action))
    assert len(signatures) == len(MENU)

    controls, cutoff = [], []
    for language, text in PLANTS.items():
        ranks = [ALPHABET.index(letter) for letter in text]
        shapes, lengths = physical.synthetic_geometry(len(text) + RAW_PAYLOAD)
        tags = [cell["row_pair"] for cell in shapes]
        assert len(set(tags)) > 2 and lengths[-1] < max(lengths)
        assert any(a != b for a, b in zip(lengths[::2], lengths[1::2]))
        for setting in MENU:
            keys = physical.native_coefficients(setting, WORDS, shapes)
            wire = [41, INDICATOR] + [physical.FORWARD[key][rank] for rank, key in zip(ranks, keys)]
            rows = physical.scatter(wire, shapes, lengths)
            retraced = physical.triangles(rows)
            assert [cell["value"] for cell in retraced] == wire
            panel = Panel(language, wire, rows, tags, retraced)
            schedule = agenda(panel, setting)
            result = evaluate_body(panel, wire, schedule, rows)
            assert result["text"] == text and result["bad_ranks"] == 0
            controls.append({
                "input": language,
                "setting": setting.label,
                "characters": len(text),
                "physical_row_lengths": lengths,
                "out_of_cipher_chart": sum(value >= 83 for value in wire[RAW_PAYLOAD:]),
                "wire_doubles": sum(a == b for a, b in zip(wire[1:], wire[2:])),
            })
            if language == "FI_no_doubles":
                cutoff.append({"setting": setting.label, **cutoff_probe(panel, schedule)})
    assert any(row["input"] == "FI_no_doubles" and row["setting"] != "identity"
               and row["out_of_cipher_chart"] == row["wire_doubles"] == 0 for row in controls)
    return {
        "exhaustive_triple_agreements": permutations_checked,
        "round_trips": controls,
        "cutoff_probes": cutoff,
        "euler_tiny": euler_preflight(),
    }


def edges(wire):
    return Counter(zip(wire, wire[1:]))


def euler_preflight():
    """Compare sampled support against independent exhaustive orderings."""
    known_wires = ([0, 1, 0, 2, 0, 3], [0, 1, 0, 1, 0, 2, 0],
                   [0, 1, 2, 0, 2, 1, 0, 3], [0, 1, 2, 3, 0])
    from itertools import permutations

    rng = random.Random(SEED)
    results = []
    for wire in known_wires:
        exact = set()
        for middle in set(permutations(wire[1:-1])):
            candidate = wire[0], *middle, wire[-1]
            if edges(candidate) == edges(wire):
                exact.add(candidate)
        observed = {tuple(euler_draw(wire, rng)) for _ in range(256)}
        assert observed == exact
        results.append({"wire": wire, "distinct_trails": len(exact), "draws": 256})
    return results


def shuffled_tail(wire, rng):
    tail = wire[PROTECTED:]
    for attempt in range(1, SHUFFLE_LIMIT + 1):
        rng.shuffle(tail)
        if not doubles(tail) and tail[0] != wire[PROTECTED - 1]:
            return wire[:PROTECTED] + tail, attempt
    raise RuntimeError("Fixed histogram-null budget exceeded")


def null_packet(panels, family, seed):
    rng = random.Random(seed)
    wires, attempts = [], []
    for panel in panels:
        original = panel.wire
        if family == "histogram":
            wire, tries = shuffled_tail(original, rng)
            attempts.append(tries)
        else:
            wire = original[:PROTECTED - 1] + euler_draw(original[PROTECTED - 1:], rng)
            assert wire[-1] == original[-1] and edges(wire[1:]) == edges(original[1:])
        assert wire[:PROTECTED] == original[:PROTECTED] and len(wire) == len(original)
        assert Counter(wire[1:]) == Counter(original[1:]) and not doubles(wire[1:])
        wires.append(wire)
    return wires, attempts


def evaluate_packet(panels, wires, schedules, *, eye=False):
    rows = [panel.rows if eye else physical.scatter(wire, panel.shapes, panel.widths)
            for panel, wire in zip(panels, wires)]
    return [
        [evaluate_body(panel, wire, schedule, physical_rows)
         for panel, wire, schedule, physical_rows in zip(panels, wires, setting_keys, rows)]
        for setting_keys in schedules
    ]


def spans(text):
    current = ""
    for ch in text:
        if ch.isalpha() or ch in PROSE_PUNCTUATION:
            current += ch
        elif current:
            yield current
            current = ""
    if current:
        yield current


def selected_nulls(nulls):
    """Freeze review selection without treating prose spans as evidence."""
    review = {}
    for family, packets in nulls.items():
        ranking = []
        flagged = []
        for p, packet in enumerate(packets):
            for m, bodies in enumerate(packet["menu"]):
                offers = [(i, body["text"]) for i, body in enumerate(bodies) if "text" in body]
                shape = [list(spans(text)) for _, text in offers]
                rank = (len(offers), sum(max(map(len, group), default=0) for group in shape))
                ranking.append((-rank[0], -rank[1], p, m))
                for (i, _), group in zip(offers, shape):
                    if any(len(part) >= 20 and part.count(" ") >= 2 for part in group):
                        flagged.append((p, m, i))
        top = sorted(ranking)[:3]
        review[family] = {
            "top": [{"draw": p + 1, "setting": MENU[m].label,
                     "legal_bodies": -legal, "span_sum": -span_sum,
                     "texts": {name: body["text"] for name, body in zip(NAMES, packets[p]["menu"][m])
                               if "text" in body}}
                    for legal, span_sum, p, m in top],
            "span_flags": [{"draw": p + 1, "setting": MENU[m].label, "body": NAMES[i],
                            "text": packets[p]["menu"][m][i]["text"]} for p, m, i in flagged],
        }
    return review


def packet_digest(wires):
    return sha256(b"\xff".join(map(bytes, wires))).hexdigest()


def run():
    start = utc()
    begin = perf_counter()
    commitment = protocol_hash()
    plants = preflight()
    panels = read_eyes()
    schedules = [[agenda(panel, setting) for panel in panels] for setting in MENU]
    original = [panel.wire for panel in panels]
    eyes = evaluate_packet(panels, original, schedules, eye=True)
    rng = random.Random(SEED)
    nulls = {}
    for family in ("histogram", "euler"):
        packets = []
        for replicate in range(1, NULL_COUNT + 1):
            seed = rng.getrandbits(64)
            wires, attempts = null_packet(panels, family, seed)
            packets.append({
                "draw": replicate,
                "seed": seed,
                "histogram_shuffle_attempts": attempts,
                "digest": packet_digest(wires),
                "changed_cells": sum(a != b for raw, wire in zip(original, wires)
                                     for a, b in zip(raw, wire)),
                "menu": evaluate_packet(panels, wires, schedules),
            })
        nulls[family] = packets
    selected = selected_nulls(nulls)
    bulk = write_json(GENERATED / "controls.json", nulls)
    compact_nulls = {}
    for family, packets in nulls.items():
        counts = [[sum("text" in body for body in setting) for setting in packet["menu"]]
                  for packet in packets]
        compact_nulls[family] = {
            "packets": [{k: v for k, v in packet.items() if k != "menu"} for packet in packets],
            "legal_bodies_per_setting": dict(zip([setting.label for setting in MENU], map(sum, zip(*counts)))),
            "complete_legal_settings": sum(n == len(panels) for count in counts for n in count),
            "legal_bodies": sum(map(sum, counts)),
            "inverse_cells": len(MENU) * len(packets) * sum(len(panel.wire) - RAW_PAYLOAD for panel in panels),
        }
    receipt = {
        "start": start,
        "end": utc(),
        "elapsed_seconds": perf_counter() - begin,
        "python": sys.version.split()[0],
        "protocol_sha256": commitment,
        "input": [pin(CSV), pin(JSON)],
        "code": [pin(Path(__file__).resolve()), pin(Path(physical.__file__).resolve())],
        "alphabet": ALPHABET,
        "words": WORDS,
        "streams": STREAMS,
        "panels": [{
            "name": panel.name,
            "external_cells": panel.wire[:RAW_PAYLOAD],
            "native_row_lengths": panel.widths,
            "payload_length": len(panel.wire) - RAW_PAYLOAD,
        } for panel in panels],
        "plants": plants,
        "seed": SEED,
        "menu": [setting.label for setting in MENU],
        "eye": eyes,
        "eye_legal_bodies": sum("text" in body for setting in eyes for body in setting),
        "eye_inverse_cells": len(MENU) * sum(len(panel.wire) - RAW_PAYLOAD for panel in panels),
        "nulls": compact_nulls,
        "reviews": write_json(GENERATED / "null_review.json", selected),
        "bulk": bulk,
    }
    assert protocol_hash() == commitment
    write_json(RESULTS / "trial.json", receipt)
    print(json.dumps({key: receipt[key] for key in
                      ("start", "end", "elapsed_seconds", "eye_legal_bodies", "eye_inverse_cells")}))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("preflight", "run"))
    if parser.parse_args().command == "preflight":
        record = preflight()
        write_json(GENERATED / "preflight.json", record)
        print(json.dumps({
            "triple_agreements": record["exhaustive_triple_agreements"],
            "round_trips": len(record["round_trips"]),
            "cutoff_probes": len(record["cutoff_probes"]),
            "in_wire_chart_probes": sum(probe["in_wire_chart"] for probe in record["cutoff_probes"]),
        }))
    else:
        run()
