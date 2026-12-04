"""W217 fixed two-lane literal trial, supplied-key controls and matched nulls."""

import csv
import hashlib
import json
import random
import re
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass
from itertools import product
from pathlib import Path
from time import perf_counter

import replay


ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts"))
from corpus import NAMES, triangles
from work.W004.replay import read_trigram_digits


NAMES_SHORT = ("E1", "W1", "E2", "W2", "E3", "W3", "E4", "W4", "E5")
CSV_PATH = ROOT / "data/derived/trigrams.csv"
ROW_PATH = ROOT / "data/derived/messages.json"
NOTE = ROOT / "notes/work/WORK_W217.md"
BULK = ROOT / "generated/work_W217/scratch"
RESULTS = ROOT / "results/work/W217"
ALPHABET_HEAD = "ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ "
ALPHABET = (ALPHABET_HEAD + "".join(
    chr(value) for value in range(32, 127) if chr(value) not in ALPHABET_HEAD
))[:83]
RANK = {letter: index for index, letter in enumerate(ALPHABET)}
PLAIN_RUN = re.compile(r"[A-ZÅÄÖ ]+")
LANES = ("up", "down")
SEED = 20261203217
PREFIX = 24
NULL_COUNT = 39
ENGLISH = (
    "THE WATCHMAN LIT THE LAMP AT THE LOCK AND SIGNALLED TO THE BOAT. "
    "THE CREW TURNED TOWARD THE BANK AND FASTENED THE LINE TO THE OLD STONE POST."
)
FINNISH = (
    "VARTIJA SYTYTTI LYHDYN SULULLA JA ANTOI MERKIN VENEELLE. "
    "MIEHISTÖ KÄÄNTYI KOHTI RANTAA JA KIINNITTI KÖYDEN VANHAAN KIVIPAALUUN."
)


@dataclass(frozen=True)
class Setting:
    rings: tuple
    clock: str
    feed: str

    @property
    def label(self):
        return f"up-{self.rings[0]}-{self.clock}-{self.feed}"


@dataclass(frozen=True)
class Panel:
    name: str
    raw: tuple
    sites: tuple
    physical: tuple


MENU = tuple(Setting(*entry) for entry in product(
    (("MGICK", "MAGICK"), ("MAGICK", "MGICK")), ("row", "body"), ("cross", "same", "zero")
))


def decode(raw, sites, chart_rank, setting):
    rings = tuple(tuple(RANK[letter] for letter in word) for word in setting.rings)
    counters = [0, 0]
    last_ranks = [0, 0]
    last_positions = [None, None]
    previous_pair = None
    clear, trace = [], []
    assert len(raw) == len(sites) + 1
    for position, ((row_pair, lane), glyph) in enumerate(zip(sites, raw[1:])):
        if setting.clock == "row" and row_pair != previous_pair:
            counters[:] = [0, 0]
        previous_pair = row_pair
        rank = chart_rank[glyph]
        tick = counters[lane]
        ring = rings[lane]
        base_rank = ring[tick % len(ring)]
        if setting.feed == "zero":
            feedback, predecessor = 0, None
        else:
            driver = 1 - lane if setting.feed == "cross" else lane
            drive_ring = rings[driver]
            feedback = drive_ring[last_ranks[driver] % len(drive_ring)]
            predecessor = last_positions[driver]
        clear.append(ALPHABET[(rank - base_rank - feedback) % len(chart_rank)])
        trace.append((lane, tick, predecessor, base_rank, feedback))
        counters[lane] += 1
        last_ranks[lane] = rank
        last_positions[lane] = position
    return "".join(clear), tuple(trace)


def load_inputs():
    csv_rows = defaultdict(list)
    with CSV_PATH.open(newline="") as stream:
        for item in csv.DictReader(stream):
            csv_rows[item["message"]].append((
                int(item["index"]), int(item["row_pair"]), LANES.index(item["type"]),
                item["digits_base5"], int(item["value"]),
            ))
    digit_values = read_trigram_digits(CSV_PATH)
    physical_inputs = json.loads(ROW_PATH.read_text())["messages"]
    assert set(csv_rows) == set(physical_inputs) == set(NAMES)
    panels = []
    for long, short in zip(NAMES, NAMES_SHORT):
        panel = physical_inputs[long]
        cells = csv_rows[long]
        physical = replay.rebuild(panel["rows"], [tri["coordinates"] for tri in panel["trigrams"]])
        reconstructed = [
            (i, tri.row_pair, tri.lane, tri.digits, tri.value) for i, tri in enumerate(physical)
        ]
        assert cells == reconstructed
        values = tuple(cell[4] for cell in cells)
        assert list(values) == panel["values"] == digit_values[long]
        assert values[1] == 66 and all(a != b for a, b in zip(values[1:], values[2:]))
        for expected, observed in zip(panel["trigrams"], physical):
            assert tuple(tuple(x) for x in expected["coordinates"]) == observed.coordinates
        sites = tuple((cell[1], cell[2]) for cell in cells[1:])
        panels.append(Panel(short, values, sites, physical))
    chart = tuple(sorted({glyph for panel in panels for glyph in panel.raw[1:]}))
    assert len(chart) == len(ALPHABET) == 83
    return tuple(panels), chart


def toy_geometry(widths):
    rows = []
    for width in widths:
        full, extra = divmod(width, 2)
        rows.extend(([0] * (3 * full + 2 * extra), [0] * (3 * full + extra)))
    vertices = [tri["coordinates"] for tri in triangles(rows)]
    return rows, vertices


def glyph_rows(rows, vertices, raw):
    rows = [row.copy() for row in rows]
    assert len(vertices) == len(raw)
    for triangle, glyph in zip(vertices, raw):
        digits = (glyph // 25, glyph // 5 % 5, glyph % 5)
        for (row, column), digit in zip(triangle, digits):
            rows[row][column] = digit
    return rows


def verify_plants():
    assert ALPHABET == replay.ALPHABET
    rows, vertices = toy_geometry((3, 5))
    physical = replay.rebuild(rows, vertices)
    sites = tuple(tri.site for tri in physical[1:])
    manual = {"row": (24, 25, 26, 21, 18, 7, 14), "body": (24, 25, 20, 15, 20, 23, 18)}
    for clock, expected in manual.items():
        setting = Setting(MENU[0].rings, clock, "cross")
        raw, trace = replay.forward("ABCDEFG", 117, sites, tuple(range(83)),
                                    setting.rings, clock, "cross")
        assert raw == (117, *expected)
        assert decode(raw, sites, {i: i for i in range(83)}, setting) == ("ABCDEFG", trace)

    facts = []
    for index, setting in enumerate(MENU):
        widths = (3, 25, 26, 17, 26, 22) if index % 2 == 0 else (1, 26, 25, 26, 17, 25)
        rows, vertices = toy_geometry(widths)
        blank = replay.rebuild(rows, vertices)
        sites = tuple(tri.site for tri in blank[1:])
        source = ENGLISH if index % 2 == 0 else FINNISH
        text = source[:len(sites) - 6] + " ÅÄÖ0o"
        chart = tuple(range(17 + index, 100 + index))
        chart_rank = {value: rank for rank, value in enumerate(chart)}
        raw, trace = replay.forward(text, 117, sites, chart, setting.rings, setting.clock, setting.feed)
        filled = replay.rebuild(glyph_rows(rows, vertices, raw), vertices)
        assert tuple(tri.value for tri in filled) == raw
        assert tuple(tri.site for tri in filled[1:]) == sites
        assert decode(raw, sites, chart_rank, setting) == (text, trace)
        wrong = sum(decode(raw, sites, chart_rank, other)[0] != text
                    for other in MENU if other != setting)
        assert wrong == len(MENU) - 1
        corrupted, _ = replay.forward(text[:-1] + "X", 117, sites, chart,
                                      setting.rings, setting.clock, setting.feed)
        assert corrupted[:-1] == raw[:-1] and corrupted[-1] != raw[-1]
        seams = [position for position in range(1, len(sites))
                 if sites[position][0] != sites[position - 1][0]]
        same_lane_seams = sum(sites[p][1] == sites[p - 1][1] for p in seams)
        assert same_lane_seams >= 1
        facts.append({"setting": setting.label, "body_length": len(sites), "row_widths": widths,
                      "first_lane": LANES[sites[0][1]], "same_lane_seams": same_lane_seams,
                      "wrong_settings_detected": wrong})
    return {"hand_vectors": manual, "plants": facts}


def matched_null(panels, seed):
    rng = random.Random(seed)
    raw_packet, draws = [], []
    for panel in panels:
        prefix = panel.raw[:PREFIX + 1]
        original_suffix = panel.raw[PREFIX + 1:]
        for attempt in range(1, 10001):
            suffix = list(original_suffix)
            rng.shuffle(suffix)
            candidate = (*prefix, *suffix)
            if all(a != b for a, b in zip(candidate[1:], candidate[2:])):
                break
        else:
            raise RuntimeError(f"No valid shuffle for {panel.name}, seed {seed}")
        assert candidate[1:25] == panel.raw[1:25] and candidate[0] == panel.raw[0]
        assert Counter(candidate[1:]) == Counter(panel.raw[1:])
        raw_packet.append(candidate)
        draws.append(attempt)
    return tuple(raw_packet), tuple(draws)


def plans_for(panels, menu):
    return {
        (panel.name, clock, feed): replay.build_plan(
            tuple(tri.site for tri in panel.physical[1:]), clock, feed)
        for panel in panels for clock, feed in {(setting.clock, setting.feed) for setting in menu}
    }


def run_menu(panels, packet, chart, menu, plans):
    chart_rank = {value: rank for rank, value in enumerate(chart)}
    outputs = {}
    for setting in menu:
        strings = []
        for panel, raw in zip(panels, packet):
            text, trace = decode(raw, panel.sites, chart_rank, setting)
            physical_sites = tuple(tri.site for tri in panel.physical[1:])
            forward, other_trace = replay.forward(
                text, panel.raw[0], physical_sites, chart, setting.rings, setting.clock,
                setting.feed, plans[panel.name, setting.clock, setting.feed],
            )
            assert trace == other_trace and forward == raw, (setting.label, panel.name)
            strings.append(text)
        outputs[setting.label] = strings
    return outputs


def longest_run(text):
    return max((len(run.group()) for run in PLAIN_RUN.finditer(text)), default=0)


def describe(strings, prefix=0):
    eligible = set(ALPHABET_HEAD)
    return {"filler": sum(letter not in eligible for text in strings for letter in text[prefix:]),
            "longest_run": max(longest_run(text[prefix:]) for text in strings)}


def dump(path, payload):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def identity(path):
    content = path.read_bytes()
    return {"path": str(path.relative_to(ROOT)), "bytes": len(content),
            "sha256": hashlib.sha256(content).hexdigest()}


def protocol_hash(title):
    section = NOTE.read_text().split(f"\n{title}\n", 1)[1].split("\n##", 1)[0]
    return hashlib.sha256(section.strip().encode()).hexdigest()


def as_readout(outputs):
    return "\n".join(f"{setting} {name} |{text}|" for setting, bodies in outputs.items()
                     for name, text in zip(NAMES_SHORT, bodies))


def main():
    start = perf_counter()
    control = verify_plants()
    panels, chart = load_inputs()
    plans = plans_for(panels, MENU)
    packet = tuple(panel.raw for panel in panels)
    eyes = run_menu(panels, packet, chart, MENU, plans)
    BULK.mkdir(parents=True, exist_ok=True)
    eye_path = BULK / "eye.txt"
    eye_path.write_text(as_readout(eyes) + "\n", encoding="utf-8")
    null_path = BULK / "nulls.jsonl"
    sample_path = BULK / "null_readout.txt"
    rng = random.Random(SEED)
    taken, metrics, samples = [], [], {}
    distinct = set()
    with null_path.open("w", encoding="utf-8") as nulls, sample_path.open("w", encoding="utf-8") as sample:
        for replicate in range(1, NULL_COUNT + 1):
            seed = rng.getrandbits(64)
            shuffled, attempts = matched_null(panels, seed)
            distinct.add(shuffled)
            outputs = run_menu(panels, shuffled, chart, MENU, plans)
            taken.append({"replicate": replicate, "seed": seed, "attempts": attempts,
                          "changed_body_cells": sum(a != b for orig, draw in zip(packet, shuffled)
                                                    for a, b in zip(orig[1:], draw[1:]))})
            metrics.append({name: describe(strings, PREFIX) for name, strings in outputs.items()})
            nulls.write(json.dumps({"replicate": replicate, "raw": shuffled, "outputs": outputs},
                                   ensure_ascii=False) + "\n")
            if replicate <= 3:
                sample.write(f"\nReplicate {replicate}\n{as_readout(outputs)}\n")
            else:
                for setting, bodies in outputs.items():
                    for index, text in enumerate(bodies):
                        run = longest_run(text[PREFIX:])
                        if setting not in samples or run > samples[setting]["run"]:
                            samples[setting] = {"run": run, "replicate": replicate,
                                                "body": NAMES_SHORT[index], "text": text}
        sample.write("\nLongest suffix run by setting\n")
        for setting, row in samples.items():
            sample.write(f"{setting} null{row['replicate']} {row['body']} |{row['text']}|\n")
    receipts = {
        "protocol_sha256": protocol_hash("## Test as fixed before running"),
        "files": [identity(p) for p in (CSV_PATH, ROW_PATH, Path(__file__),
                                       Path(replay.__file__), eye_path, null_path, sample_path)],
        "chart": chart, "alphabet": ALPHABET, "menu": [setting.label for setting in MENU],
        "bodies": [{"name": panel.name, "frame": panel.raw[0], "length": len(panel.sites),
                    "row_pairs": dict(Counter(pair for pair, _ in panel.sites)),
                    "lanes": {LANES[lane]: count for lane, count in
                              Counter(lane for _, lane in panel.sites).items()}}
                   for panel in panels],
        "control": control,
        "primary_null": {"master_seed": SEED, "prefix": PREFIX, "draws": taken,
                         "distinct": len(distinct), "tables": metrics,
                         "sample": {key: {k: v for k, v in row.items() if k != "text"}
                                    for key, row in samples.items()}},
        "eye_full": {name: describe(strings) for name, strings in eyes.items()},
        "eye_suffix": {name: describe(strings, PREFIX) for name, strings in eyes.items()},
        "replay": {"eye": [len(MENU) * len(panels), len(MENU) * sum(map(len, packet))],
                   "null": [NULL_COUNT * len(MENU) * len(panels),
                            NULL_COUNT * len(MENU) * sum(map(len, packet))]},
    }
    dump(RESULTS / "trial.json", receipts)
    print(json.dumps({"wall_seconds": perf_counter() - start, "replay": receipts["replay"],
                      "eye": receipts["eye_full"], "distinct_nulls": len(distinct)}))


if __name__ == "__main__":
    main()
