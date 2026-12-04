"""Fixed W307 orientation-primer trial, supplied-key controls, and matched nulls."""

import csv
import hashlib
import json
import random
import sys
import time
import unicodedata
from collections import Counter, defaultdict
from dataclasses import dataclass
from itertools import groupby, product
from pathlib import Path

import replay

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts"))
from corpus import NAMES

CSV_PATH = ROOT / "data/derived/trigrams.csv"
JSON_PATH = ROOT / "data/derived/messages.json"
NOTE = ROOT / "notes/work/WORK_W307.md"
RESULTS = ROOT / "results/work/W307"
GENERATED = ROOT / "generated/work_W307/scratch"
SCRIPT = Path(__file__).resolve()
PALETTE = "ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ "
ALPHABET = (PALETTE + "".join(chr(n) for n in range(32, 127) if chr(n) not in PALETTE))[:83]
LETTER_RANK = {letter: i for i, letter in enumerate(ALPHABET)}
PANEL = dict(zip(NAMES, ("E1", "W1", "E2", "W2", "E3", "W3", "E4", "W4", "E5")))
SOURCE = ("VALKUAINEN VALUI LÄNTEEN", "KUORESTA MUODOSTUIVAT MAAT JA VUORET")
PRIMERS = tuple("".join(c for c in unicodedata.normalize("NFC", line.upper()) if c.isalpha())
                for line in SOURCE)
MASTER_SEED = 20261203307
NULL_COUNT = 39
PREFIX = 24
PLANT_TEXT = (
    (
        "THE RAIN STOPPED JUST BEFORE DAWN. WE CARRIED THE LANTERNS TO THE END OF "
        "THE PIER AND WATCHED A HERON LAND ON A POST. WHEN THE WIND DROPPED, WE "
        "COULD HEAR THE FIRST FERRY CROSSING THE BAY.",
        "SADE LAKKASI JUURI ENNEN AAMUNKOITTOA. KANNOIMME LYHDYT LAITURIN PÄÄHÄN JA "
        "NÄIMME HARMAAHAIKARAN ISTUVAN PAALUN PÄÄSSÄ. KUN TUULI TYYNTYI, KUULIMME "
        "AAMUN ENSIMMÄISEN LAUTAN.",
    ),
    (
        "THE OLD MAP ENDED AT THE EDGE OF THE FOREST. A NARROW PATH CONTINUED "
        "PAST A STONE WALL AND LED US TO A SMALL HOUSE. THE WOMAN AT THE DOOR "
        "TOLD US THE BRIDGE HAD WASHED AWAY DURING THE STORM.",
        "VANHA KARTTA PÄÄTTYI METSÄN REUNAAN. KAPEA POLKU JATKUI KIVIMUURIN OHI JA "
        "JOHDATTI MEIDÄT PIENELLE TALOLLE. OVELLA SEISOVA NAINEN KERTOI, ETTÄ "
        "SILTA OLI SORTUNUT MYRSKYSSÄ.",
    ),
    (
        "BY THE TIME WE REACHED THE STATION, THE SNOW HAD COVERED THE TRACKS. "
        "THE PORTER BROUGHT US HOT TEA AND POINTED TO A BENCH BESIDE THE STOVE. "
        "THE FIRST TRAIN WOULD ARRIVE AFTER SUNRISE IF THE TRACK WAS CLEAR.",
        "KUN SAAVUIMME ASEMALLE, LUMI OLI PEITTÄNYT RAITEET. ASEMANHOITAJA TOI "
        "MEILLE KUUMAA TEETÄ JA OSOITTI PENKKIÄ UUNIN VIERESSÄ. ENSIMMÄINEN JUNA "
        "TULISI AURINGON NOUSTUA, JOS RATA SAATAISIIN AUKI.",
    ),
)


@dataclass(frozen=True)
class Setting:
    mechanism: str
    assignment: str
    sign: int
    frame: str

    @property
    def start(self):
        return 2 if self.frame == "clear" else 1

    @property
    def code(self):
        sign = "plus" if self.sign == 1 else "minus"
        return f"{self.mechanism}/{self.assignment}/{sign}/{self.frame}"

    @property
    def primers(self):
        first, second = PRIMERS if self.assignment == "AB" else PRIMERS[::-1]
        if self.mechanism == "single":
            return {"all": first + second}
        return {"up": first, "down": second}


@dataclass
class Panel:
    values: list
    rails: list
    triangles: list
    rows: list

    @property
    def widths(self):
        return list(map(len, self.rows))


MENU = [Setting(*fields) for fields in product(
    ("feedback", "repeat", "single"), ("AB", "BA"), (1, -1), ("arithmetic", "clear")
)]


def read_eye():
    csv_rows = defaultdict(list)
    with CSV_PATH.open(encoding="utf-8", newline="") as handle:
        for item in csv.DictReader(handle):
            csv_rows[item["message"]].append(item)
    physical = json.loads(JSON_PATH.read_text(encoding="utf-8"))["messages"]
    assert list(csv_rows) == list(physical) == NAMES
    panels = {}
    for name in NAMES:
        rows = physical[name]["rows"]
        triangles = replay.physical_triangles(rows)
        values = [int(item["value"]) for item in csv_rows[name]]
        rails = [item["type"] for item in csv_rows[name]]
        assert len(values) == len(triangles) == len(physical[name]["trigrams"])
        assert values == physical[name]["values"] == [t.value for t in triangles]
        assert rails == [t.rail for t in triangles] and values[1] == 66
        assert no_doubles(values)
        for i, (item, triangle, stored) in enumerate(zip(csv_rows[name], triangles, physical[name]["trigrams"])):
            digits = "".join(map(str, triangle.digits))
            assert int(item["index"]) == stored["index"] == i
            assert int(item["row_pair"]) == stored["row_pair"] == triangle.coordinates[0][0] // 2
            assert item["digits_base5"] == digits and tuple(stored["digits"]) == triangle.digits
            assert tuple(map(tuple, stored["coordinates"])) == triangle.coordinates
            assert stored["value"] == triangle.value and stored["type"] == triangle.rail
        panels[PANEL[name]] = Panel(values, rails, triangles, rows)
    return panels


def clocks(panel, setting):
    """Use canonical CSV order and actual orientation visits."""
    rails = panel.rails[setting.start:]
    if setting.mechanism == "single":
        return ["all"] * len(rails)
    return rails


def decrypt(panel, setting, chart):
    ranks = {glyph: i for i, glyph in enumerate(chart)}
    primers = {rail: [LETTER_RANK[letter] for letter in primer] for rail, primer in setting.primers.items()}
    histories = {rail: [] for rail in primers}
    plain = []
    for glyph, rail in zip(panel.values[setting.start:], clocks(panel, setting)):
        primer, history = primers[rail], histories[rail]
        t, length = len(history), len(primer)
        if setting.mechanism == "repeat":
            key_rank = primer[t % length]
        elif t < length:
            key_rank = primer[t]
        else:
            key_rank = history[t - length]
        rank = (ranks[glyph] - setting.sign * key_rank) % len(chart)
        history.append(rank)
        plain.append(ALPHABET[rank])
    return "".join(plain)


def checked_decode(panel, setting, chart):
    plain = decrypt(panel, setting, chart)
    args = (setting.primers, setting.sign, setting.mechanism, setting.frame, ALPHABET, chart)
    assert plain == replay.invert(panel.values, panel.triangles, *args)
    wire = replay.encode(plain, panel.triangles, panel.values[:setting.start], *args)
    assert wire == panel.values
    assert replay.render(wire, panel.triangles, panel.widths) == panel.rows
    return plain


def make_plant(plain, setting, chart):
    # The odd-width interior pair makes raw position parity differ from orientation.
    raw_length = len(plain) + setting.start
    lengths = [26, 25, 26, 26]
    assert raw_length > sum(lengths)
    lengths.append(raw_length - sum(lengths))
    widths = []
    for triangles in lengths:
        pairs, odd = divmod(triangles, 2)
        widths.extend((3 * pairs + 2 * odd, 3 * pairs + odd))
    geometry = replay.physical_triangles([[0] * width for width in widths])
    assert any((i % 2 == 0) != (t.rail == "up") for i, t in enumerate(geometry))
    prefix = [chart[-1]] if setting.frame == "arithmetic" else [chart[-1], 66]
    args = (setting.primers, setting.sign, setting.mechanism, setting.frame, ALPHABET, chart)
    wire = replay.encode(plain, geometry, prefix, *args)
    rows = replay.render(wire, geometry, widths)
    triangles = replay.physical_triangles(rows)
    panel = Panel(wire, [t.rail for t in triangles], triangles, rows)
    assert [t.value for t in triangles] == wire
    assert all(n > max(map(len, PRIMERS)) for n in Counter(panel.rails[setting.start:]).values())
    assert len(plain) > sum(map(len, PRIMERS))
    return panel


def plant_controls(menu=MENU):
    chart = [glyph for glyph in range(125) if glyph % 3 != 1][:83]
    assert len(chart) == len(set(ALPHABET)) == 83 and 66 in chart and chart != list(range(83))
    wrong_checks = 0
    aliases = []
    lengths = []
    for index, setting in enumerate(menu):
        texts = PLANT_TEXT[index % len(PLANT_TEXT)]
        lengths.append(list(map(len, texts)))
        for plain in texts:
            plant = make_plant(plain, setting, chart)
            assert checked_decode(plant, setting, chart) == plain
            for wrong in menu:
                if wrong == setting:
                    continue
                if wrong.frame == "clear" and plant.values[1] != 66:
                    continue
                wrong_checks += 1
                if decrypt(plant, wrong, chart) == plain:
                    aliases.append([setting.code, wrong.code])
        exercise = (ALPHABET + ALPHABET[::-1])
        assert checked_decode(make_plant(exercise, setting, chart), setting, chart) == exercise
    return {"bilingual_packets": len(menu), "exact_bodies": 2 * len(menu), "all_rank_exercises": len(menu),
            "plant_lengths": lengths, "wrong_setting_checks": wrong_checks, "wrong_setting_aliases": aliases}


def no_doubles(stream):
    return all(a != b for a, b in zip(stream, stream[1:]))


def histograms(values, orientation):
    return {rail: Counter(c for c, seen in zip(values, orientation) if rail == seen) for rail in ("up", "down")}


def make_null(eyes, seed):
    rng = random.Random(seed)
    out, info = {}, {}
    for name, panel in eyes.items():
        keep = 1 + PREFIX
        groups = [[i for i in range(keep, len(panel.values)) if panel.rails[i] == rail] for rail in ("up", "down")]
        for attempt in range(1, 10001):
            values = panel.values.copy()
            for cells in groups:
                permuted = [panel.values[i] for i in cells]
                rng.shuffle(permuted)
                for i, glyph in zip(cells, permuted):
                    values[i] = glyph
            if no_doubles(values):
                break
        else:
            raise RuntimeError(f"Matched shuffle capped for {name}, packet seed {seed}")
        assert values[:keep] == panel.values[:keep]
        assert histograms(values, panel.rails) == histograms(panel.values, panel.rails)
        rows = replay.render(values, panel.triangles, panel.widths)
        triangles = replay.physical_triangles(rows)
        assert [t.value for t in triangles] == values and [t.rail for t in triangles] == panel.rails
        out[name] = Panel(values, panel.rails, triangles, rows)
        info[name] = [attempt, sum(a != b for a, b in zip(values, panel.values))]
    return out, info


def profile(panel, setting):
    groups = replay.partition(panel.triangles, setting.primers, setting.frame, setting.mechanism)
    return {
        rail: {"length": len(cells), "primer_length": len(setting.primers[rail]),
               "first_after_primer": cells[len(setting.primers[rail])] - 1
               if len(cells) > len(setting.primers[rail]) else None,
               "cells_after_primer": max(0, len(cells) - len(setting.primers[rail]))}
        for rail, cells in groups.items()
    }


def diagnostics(texts, profiles, setting):
    tails = []
    for name, text in texts.items():
        after = [item["first_after_primer"] for item in profiles[name].values()]
        bound = len(text) + setting.start - 1 if None in after else max(PREFIX, *after)
        tails.append(text[bound - (setting.start - 1):])
    longest = max((sum(1 for _ in run) for tail in tails
                   for yes, run in groupby(c in PALETTE for c in tail) if yes), default=0)
    return {"palette_cells": sum(c in PALETTE for tail in tails for c in tail),
            "graded_cells": sum(map(len, tails)), "longest_palette_run": longest}


def sha256(payload):
    return hashlib.sha256(payload).hexdigest()


def pin(path):
    payload = path.read_bytes()
    return {"path": str(path.relative_to(ROOT)), "bytes": len(payload), "sha256": sha256(payload)}


def write_json(path, value, indent=None):
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = json.dumps(value, ensure_ascii=False, indent=indent) + "\n"
    path.write_text(payload, encoding="utf-8")
    return pin(path)


def launch(menu, stem, command, protocol, check_plants=plant_controls,
           decode=checked_decode, extra_code=()):
    begin = time.perf_counter()
    plants = check_plants(menu)
    eyes = read_eye()
    chart = sorted({glyph for panel in eyes.values() for glyph in panel.values[1:]})
    assert len(chart) == 83
    master = random.Random(MASTER_SEED)
    nulls, null_info = [], []
    for replicate in range(1, NULL_COUNT + 1):
        seed = master.getrandbits(64)
        packet, info = make_null(eyes, seed)
        nulls.append(packet)
        null_info.append({"id": replicate, "seed": seed, "panel_attempts_and_changes": info})
    settings, transcripts = [], []
    for setting in menu:
        profiles = {name: profile(panel, setting) for name, panel in eyes.items()}
        eye_texts = {name: decode(panel, setting, chart) for name, panel in eyes.items()}
        control_texts = [{name: decode(panel, setting, chart) for name, panel in packet.items()}
                         for packet in nulls]
        summaries = [diagnostics(texts, profiles, setting) for texts in control_texts]
        # Eligible cell counts are constant within a setting, so counts rank the shares exactly.
        assert len({row["graded_cells"] for row in summaries}) == 1
        selected = max(range(NULL_COUNT), key=lambda i: (summaries[i]["palette_cells"],
                                                        summaries[i]["longest_palette_run"], -i))
        settings.append({"setting": setting.code, "primer_profile": profiles,
                         "eye_diagnostic": diagnostics(eye_texts, profiles, setting),
                         "null_diagnostics": summaries, "read_null_id": selected + 1})
        transcripts.append({"setting": setting.code, "eyes": eye_texts, "read_null_id": selected + 1,
                            "nulls": control_texts})
    output = write_json(GENERATED / f"{stem}_outputs.json", transcripts)
    receipt = {"command": command, "python": sys.version.split()[0], "protocol_sha256": sha256(protocol.encode()),
               "inputs": [pin(path) for path in (CSV_PATH, JSON_PATH)],
               "code": [pin(path) for path in (SCRIPT, SCRIPT.with_name("replay.py"), *extra_code)],
               "alphabet": ALPHABET, "chart": chart, "primers": PRIMERS, "primer_lengths": list(map(len, PRIMERS)),
               "physical_panels": {name: {"row_lengths": panel.widths, "raw_frame": panel.values[0],
                                          "canonical_body_cells": len(panel.values) - 1}
                                   for name, panel in eyes.items()},
               "plants": plants, "eye_bodies_replayed": len(menu) * len(eyes),
               "null_bodies_replayed": len(menu) * NULL_COUNT * len(eyes),
               "null_master_seed": MASTER_SEED, "null_packets": null_info,
               "settings": settings, "output": output, "elapsed_seconds": time.perf_counter() - begin}
    path = RESULTS / f"{stem}.json"
    write_json(path, receipt, indent=2)
    print(f"{path.relative_to(ROOT)}: {len(menu)} settings, {len(eyes)} bodies, {NULL_COUNT} null packets, "
          f"{receipt['elapsed_seconds']:.2f} seconds")
    return receipt


def main():
    note = NOTE.read_text(encoding="utf-8")
    protocol = note.split("## Test as fixed before running\n", 1)[1].split("\n## What was run\n", 1)[0].strip()
    launch(MENU, "trial", "python3 -B scripts/work/W307/trial.py", protocol)


if __name__ == "__main__":
    main()
