"""Run the frozen W356 block-key trial on plants, Eyes and matched packets."""

import csv
import hashlib
import json
import random
import sys
import time
import unicodedata
from collections import Counter
from dataclasses import asdict, dataclass
from functools import lru_cache
from itertools import groupby, product
from pathlib import Path

import replay

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "scripts/work"))
from corpus import NAMES
from W159.replay import read_physical
from W222.replay import layout
from W279.replay import pupil_sites, read_pupils, render_pupils

CSV = ROOT / "data/derived/trigrams.csv"
JSON = ROOT / "data/derived/messages.json"
KALEVALA = ROOT / "data/reference_texts/kalevala_finnish_pg7000.txt"
NOTE = ROOT / "notes/work/WORK_W356.md"
RESULTS = ROOT / "results/work/W356"
GENERATED = ROOT / "generated/work_W356"
LOCKS = "YHEKSÄNLUKONTAAKSI"
DEPTH = "YHEKSÄNSYLENSYVÄHÄN"
SEED = 20261203356
NULL_COUNT = 39
PREFIX = 24
HEAD = "ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ "
ALPHABET = (HEAD + "".join(chr(n) for n in range(32, 127) if chr(n) not in HEAD))[:83]
RANK = {letter: rank for rank, letter in enumerate(ALPHABET)}
PLANT_CHART = tuple(n for n in range(125) if n % 3 != 1)[:83]


@dataclass(frozen=True)
class Setting:
    assignment: str
    sort_key: str
    add_key: str
    reset: str
    mode: str

    @property
    def label(self):
        return f"{self.assignment}/{self.reset}/{self.mode}"


@dataclass(frozen=True)
class Panel:
    name: str
    raw: tuple
    pairs: tuple
    rows: list

    @property
    def raw_widths(self):
        return replay.physical_widths(self.rows)


KEY_ROLES = (("locks_then_depth", LOCKS, DEPTH), ("depth_then_locks", DEPTH, LOCKS))
MENU = tuple(Setting(*keys, reset, mode) for keys, reset, mode in product(
    KEY_ROLES, ("body", "row_pair"), ("primary", "identity", "zero")
))


def no_doubles(values):
    return all(a != b for a, b in zip(values, values[1:]))


def verify_source():
    lines = KALEVALA.read_text(encoding="utf-8-sig").splitlines()
    assert lines[3683].strip() == "Kymmenes runo"
    expected = ((4113, "yheksän lukon ta'aksi.", LOCKS),
                (4115, "yheksän sylen syvähän:", DEPTH))
    for line, spelling, key in expected:
        assert lines[line - 1].strip() == spelling
        upper = unicodedata.normalize("NFC", lines[line - 1]).upper()
        assert "".join(letter for letter in upper if letter.isalpha()) == key
    return expected


def read_eyes():
    physical = read_physical(JSON, CSV, NAMES)
    eye_rows = json.loads(JSON.read_text(encoding="utf-8"))["messages"]
    values, pairs = ({name: [] for name in NAMES} for _ in range(2))
    with CSV.open(encoding="utf-8", newline="") as stream:
        for data in csv.DictReader(stream):
            name = data["message"]
            assert len(values[name]) == int(data["index"])
            values[name].append(int(data["value"]))
            pairs[name].append(int(data["row_pair"]))
    panels = []
    for name, reference in zip(NAMES, physical):
        rows = eye_rows[name]["rows"]
        panel = Panel(name, tuple(values[name]), tuple(pairs[name]), rows)
        assert reference == values[name] == read_pupils(rows, pupil_sites(rows))
        assert tuple(pairs[name]) == tuple(
            pair for pair, width in enumerate(panel.raw_widths) for _ in range(width)
        )
        assert panel.raw[1] == 66 and no_doubles(panel.raw[1:])
        panels.append(panel)
    chart = tuple(sorted({glyph for panel in panels for glyph in panel.raw[1:]}))
    assert len(chart) == 83
    return panels, chart


@lru_cache(maxsize=None)
def decode_plan(setting, pairs):
    """Map received positions to their plaintext positions and subtractive shifts."""
    plan = []
    first = 0
    segment_lengths = (len(pairs),)
    if setting.reset == "row_pair":
        segment_lengths = tuple(sum(1 for _ in group) for _, group in groupby(pairs))
    for length in segment_lengths:
        for block_start in range(0, length, 9):
            clocks = list(range(block_start, min(block_start + 9, length)))
            if setting.mode != "identity":
                clocks.sort(key=lambda t: (RANK[setting.sort_key[t % len(setting.sort_key)]], t))
            for clock in clocks:
                shift = 0 if setting.mode == "zero" else RANK[
                    setting.add_key[clock % len(setting.add_key)]
                ]
                plan.append((first + clock, shift))
        first += length
    assert len(plan) == len(pairs)
    return tuple(plan)


def decode(raw, pairs, setting, chart_rank):
    if len(raw) != len(pairs) or len(raw) < 2 or raw[1] != 66:
        raise ValueError("Invalid W356 frame length or body marker")
    plain = [None] * (len(raw) - 2)
    for glyph, (source, shift) in zip(raw[2:], decode_plan(setting, pairs[2:])):
        plain[source] = ALPHABET[(chart_rank[glyph] - shift) % 83]
    return "".join(plain)


def synthetic_panel(name, raw, widths):
    blank = layout(widths)
    sites = pupil_sites(blank)
    rows = render_pupils(raw, list(map(len, blank)), sites)
    assert read_pupils(rows, pupil_sites(rows)) == list(raw)
    pairs = tuple(i for i, width in enumerate(widths) for _ in range(width))
    panel = Panel(name, tuple(raw), pairs, rows)
    assert panel.raw_widths == widths
    return panel


def exact_replay(panel, plain, setting, chart, physical=False):
    encoded = replay.encode(plain, setting, chart, panel.raw_widths, panel.raw[0])
    assert encoded == panel.raw, (panel.name, setting.label)
    if physical:
        assert render_pupils(encoded, list(map(len, panel.rows)), pupil_sites(panel.rows)) == panel.rows


def plant_controls():
    assert ALPHABET == replay.ALPHABET and len(RANK) == 83 and 66 in PLANT_CHART
    english = (
        "AT DAWN WE CROSSED THE BRIDGE TO THE MILL. THE KEEPERS HAD LEFT THE DOOR OPEN, "
        "AND THE SOUND OF RUNNING WATER CARRIED INTO THE YARD. WE WAITED UNTIL THE RAIN "
        "STOPPED, THEN TOOK THE PATH THROUGH THE BIRCHES TO THE VILLAGE."
    )
    finnish = (
        "AAMULLA KULJIMME SILLAN YLI MYLLYLLE. MYLLÄRI OLI JÄTTÄNYT OVEN AUKI, "
        "JA VIRTAAVAN VEDEN ÄÄNI KUULUI PIHALLE. ODOTIMME KUNNES SADE LAKKASI "
        "JA LÄHDIMME SITTEN KOIVIKON HALKI KYLÄÄN."
    )
    texts = [("English", english), ("Finnish", finnish)]
    texts.extend((f"alphabet_{extra}", ALPHABET + ALPHABET[:extra]) for extra in range(9))
    chart_rank = {glyph: rank for rank, glyph in enumerate(PLANT_CHART)}
    remainders = {"body": set(), "row_pair": set()}
    plants = []
    for name, plain in texts:
        leading = (1, 1, *range(1, 10)) if name == "English" else (2, *range(1, 10))
        widths = (*leading, len(plain) + 2 - sum(leading))
        remainders["body"].add(len(plain) % 9)
        remainders["row_pair"].update(width % 9 for width in widths[len(leading) - 9:])
        for setting in MENU:
            encoded = replay.encode(plain, setting, PLANT_CHART, widths, 124)
            panel = synthetic_panel(name, encoded, widths)
            decoded = decode(encoded, panel.pairs, setting, chart_rank)
            assert decoded == plain
            exact_replay(panel, decoded, setting, PLANT_CHART, physical=True)
        plants.append({"name": name, "payload_cells": len(plain), "raw_pair_widths": widths})
    assert all(remainders[reset] == set(range(9)) for reset in remainders)
    return {"panel_replays": len(texts) * len(MENU), "panels": plants,
            "terminal_remainders": {reset: sorted(ends) for reset, ends in remainders.items()}}


def first_legal_mutations(panel, chart, chart_rank, counts):
    mutations = []
    for index, old in enumerate(panel.raw[2:], 2):
        neighbors = panel.raw[index - 1:index] + panel.raw[index + 1:index + 2]
        for increment in range(1, 83):
            new = chart[(chart_rank[old] + increment) % 83]
            if new not in neighbors and (counts[old] > 1 or old == 66):
                mutations.append((index, new, increment))
                break
        else:
            raise AssertionError(f"No complete-chart change at {panel.name} raw {index}")
    return mutations


def perturbation_controls(panels, chart, menu):
    chart_rank = {glyph: rank for rank, glyph in enumerate(chart)}
    counts = Counter(glyph for panel in panels for glyph in panel.raw[1:])
    record = Counter()
    witnesses = {}
    for panel in panels:
        mutations = first_legal_mutations(panel, chart, chart_rank, counts)
        record["payload_sites"] += len(mutations)
        widths = panel.raw_widths
        for setting in menu:
            plain = decode(panel.raw, panel.pairs, setting, chart_rank)
            exact_replay(panel, plain, setting, chart)
            independent_slots = replay.slots(setting, widths)
            for index, new, increment in mutations:
                revised = (*panel.raw[:index], new, *panel.raw[index + 1:])
                position, shift = independent_slots[index - 2]
                expected_letter = ALPHABET[(RANK[plain[position]] + increment) % 83]
                expected = plain[:position] + expected_letter + plain[position + 1:]
                actual = decode(revised, panel.pairs, setting, chart_rank)
                assert actual == expected and actual != plain
                assert replay.encode(actual, setting, chart, widths, revised[0]) == revised
                record["payload_replays"] += 1
                record["moved_positions"] += position != index - 2
                record["increments_over_one"] += increment > 1
                if index - 2 != position:
                    witnesses.setdefault(setting.label, {
                        "panel": panel.name, "raw_index": index, "plaintext_index": position,
                        "glyphs": [panel.raw[index], new], "letter_change": [plain[position], expected_letter],
                        "shift": shift,
                    })
            frame = next((panel.raw[0] + i) % 125 for i in range(1, 125)
                         if (panel.raw[0] + i) % 125 != 66)
            frame_only = (frame, *panel.raw[1:])
            assert decode(frame_only, panel.pairs, setting, chart_rank) == plain
            assert replay.encode(plain, setting, chart, widths, frame) == frame_only
            record["external_frame_replays"] += 1
            invalid_marker = next(glyph for glyph in chart if glyph not in (66, panel.raw[2]))
            try:
                decode((panel.raw[0], invalid_marker, *panel.raw[2:]), panel.pairs, setting, chart_rank)
            except ValueError:
                record["changed_marker_rejections"] += 1
            else:
                raise AssertionError("Changed marker was accepted")
    return {"counts": dict(record), "first_relocated_witness": witnesses}


def packet_control(panels, seed):
    rng = random.Random(seed)
    result = []
    attempts = {}
    # PREFIX counts canonical body cells. Raw index zero is the external frame.
    cut = PREFIX + 1
    for panel in panels:
        prefix, pool = panel.raw[:cut], panel.raw[cut:]
        for attempt in range(1, 10001):
            suffix = list(pool)
            rng.shuffle(suffix)
            if no_doubles((prefix[-1], *suffix)):
                raw = (*prefix, *suffix)
                assert Counter(raw[1:]) == Counter(panel.raw[1:])
                attempts[panel.name] = attempt
                rows = render_pupils(raw, list(map(len, panel.rows)), pupil_sites(panel.rows))
                result.append(Panel(panel.name, raw, panel.pairs, rows))
                break
        else:
            return None, {"partial_attempts": attempts, "capped_panel": panel.name}
    return result, attempts


def run_menu(panels, chart, menu):
    chart_rank = {glyph: rank for rank, glyph in enumerate(chart)}
    result = []
    for setting in menu:
        texts = {}
        for panel in panels:
            plain = decode(panel.raw, panel.pairs, setting, chart_rank)
            exact_replay(panel, plain, setting, chart, physical=True)
            texts[panel.name] = plain
        result.append({"setting": setting.label, "plaintexts": texts})
    return result


def prefix_report(panels):
    cut = PREFIX - 1
    result = {}
    for setting in MENU:
        counts = {}
        for panel in panels:
            protected = {src for src, _ in replay.slots(setting, panel.raw_widths)[:cut]}
            counts[panel.name] = sorted(set(range(cut)) - protected)
        result[setting.label] = counts
    return result


def pin(path):
    data = path.read_bytes()
    return {"path": str(path.relative_to(ROOT)), "bytes": len(data),
            "sha256": hashlib.sha256(data).hexdigest()}


def write_json(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return pin(path)


def main():
    start = time.perf_counter()
    source_lines = verify_source()
    plants = plant_controls()
    plant_panel = synthetic_panel("no_double_alphabet", (124, 66, *PLANT_CHART, *PLANT_CHART),
                                  (2, 1, 9, 2, 11, 42, 101))
    assert no_doubles(plant_panel.raw[1:]) and set(plant_panel.raw[2:]) == set(PLANT_CHART)
    synthetic_pulses = perturbation_controls([plant_panel], PLANT_CHART, MENU)
    after_plants = time.perf_counter()
    if sys.argv[1:] == ["--plants"]:
        print(json.dumps({"plants": plants, "synthetic_perturbations": synthetic_pulses,
                          "seconds": after_plants - start}, ensure_ascii=False, indent=2))
        return
    assert not sys.argv[1:]
    panels, chart = read_eyes()
    eye = run_menu(panels, chart, MENU)
    eye_pulses = perturbation_controls(panels, chart, MENU)
    after_eye = time.perf_counter()
    null_reports, null_outputs = [], []
    master = random.Random(SEED)
    for draw in range(1, NULL_COUNT + 1):
        seed = master.getrandbits(64)
        shuffled, attempts = packet_control(panels, seed)
        record = {"draw": draw, "seed": seed, "attempts": attempts, "complete": shuffled is not None}
        if shuffled is not None:
            record["changed_payload"] = sum(a != b for p, q in zip(panels, shuffled)
                                            for a, b in zip(p.raw[2:], q.raw[2:]))
            null_outputs.append({"draw": draw, "menu": run_menu(shuffled, chart, MENU)})
        null_reports.append(record)
    after_nulls = time.perf_counter()
    output = write_json(GENERATED / "primary_outputs.json", {"eye": eye, "nulls": null_outputs})
    protocol = NOTE.read_text(encoding="utf-8").split("## Test as fixed before running\n", 1)[1]
    protocol = protocol.split("## What was run\n", 1)[0].split("\n### Follow-up", 1)[0].strip()
    receipt = {
        "command": "python3 -B scripts/work/W356/trial.py",
        "python": sys.version.split()[0],
        "protocol_sha256": hashlib.sha256(protocol.encode("utf-8")).hexdigest(),
        "input_pins": [pin(path) for path in (CSV, JSON, KALEVALA)],
        "source_pins": [pin(path) for path in (
            Path(__file__), Path(replay.__file__), ROOT / "scripts/work/W159/replay.py",
            ROOT / "scripts/work/W222/replay.py", ROOT / "scripts/work/W279/replay.py")],
        "source_lines": source_lines, "chart": chart, "alphabet": ALPHABET,
        "menu": [asdict(setting) for setting in MENU],
        "panels": [{"name": p.name, "frame": p.raw[0], "marker": p.raw[1],
                    "payload_cells": len(p.raw) - 2, "raw_pair_widths": p.raw_widths} for p in panels],
        "plants": plants, "synthetic_perturbations": synthetic_pulses, "eye_perturbations": eye_pulses,
        "eye_replays": len(panels) * len(MENU),
        "distinct_eye_packets": len({tuple(row["plaintexts"].values()) for row in eye}),
        "distinct_eye_bodies": len({plain for row in eye for plain in row["plaintexts"].values()}),
        "null_seed": SEED, "nulls": null_reports, "null_replays": len(null_outputs) * len(MENU) * len(panels),
        "unprotected_plain_before_cut": prefix_report(panels),
        "output": output, "seconds": {"plants": after_plants - start, "eye": after_eye - after_plants,
                                     "nulls": after_nulls - after_eye},
    }
    write_json(RESULTS / "trial.json", receipt)
    print(json.dumps({key: receipt[key] for key in ("eye_replays", "null_replays", "distinct_eye_packets",
                                                     "distinct_eye_bodies", "seconds")}, indent=2))


if __name__ == "__main__":
    main()
