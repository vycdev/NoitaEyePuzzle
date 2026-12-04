"""Test the supplied Abandoned Hut keys without fitting any Eye parameters."""

import argparse
from collections import Counter
import csv
from dataclasses import dataclass
from functools import lru_cache
from hashlib import sha256
import json
from pathlib import Path
from random import Random
import signal
import subprocess
import sys
from time import perf_counter, process_time

import replay

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from scripts.work.W159.replay import read_physical

NOTE = ROOT / "notes/work/WORK_W261.md"
CSV_PATH = ROOT / "data/derived/trigrams.csv"
JSON_PATH = ROOT / "data/derived/messages.json"
BULK = ROOT / "generated/work_W261"
RESULT = ROOT / "results/work/W261"
NAMES = ("east1", "west1", "east2", "west2", "east3", "west3", "east4", "west4", "east5")
PANELS = ("E1", "W1", "E2", "W2", "E3", "W3", "E4", "W4", "E5")
LENGTHS = (98, 102, 117, 101, 136, 123, 118, 119, 113)
KEYS = ("LOCKEDMYRESEARCH", "REALUNDERSTANDING")
PROSE = "ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ "
ALPHABET = (PROSE + "".join(chr(code) for code in range(32, 127) if chr(code) not in PROSE))[:83]
PREFIX = 24
SEED = 20261203261
NULL_COUNT = 39
SHUFFLE_CAP = 10_000
RUN_CAP = 120

PASSAGES = (
    (
        "THE RAIN STOPPED JUST AS WE REACHED THE OLD MILL. THE DOOR WAS OPEN, BUT ALL THE LAMPS INSIDE HAD GONE OUT.",
        "SADE LAKKASI JUURI KUN SAAVUIMME VANHALLE MYLLYLLE. OVI OLI AUKI, MUTTA KAIKKI LAMPUT OLIVAT SAMMUNEET.",
    ),
    (
        "A HERON STOOD IN THE SHALLOWS BESIDE THE BRIDGE. IT HARDLY MOVED UNTIL A BOAT CAME AROUND THE BEND.",
        "HARMAA HAIKARA SEISOI MATALASSA VEDESSÄ SILLAN VIERESSÄ. SE LIIKAHTI VASTA KUN VENE KIERSI MUTKAN.",
    ),
    (
        "THE LIBRARIAN FOUND THE MISSING LETTER INSIDE AN ATLAS. SHE BROUGHT IT DOWNSTAIRS AND HANDED IT TO THE VISITOR.",
        "KIRJASTONHOITAJA LÖYSI KADONNEEN KIRJEEN KARTTAKIRJASTA. HÄN TOI SEN ALAS JA ANTOI SEN VIERAALLE.",
    ),
    (
        "WE SPENT THE AFTERNOON FIXING THE ROOF. WHEN THE WIND ROSE AGAIN, ONLY THE OLD GATE RATTLED IN THE YARD.",
        "KORJASIMME KATTOA KOKO ILTAPÄIVÄN. KUN TUULI JÄLLEEN VOIMISTUI, VAIN VANHA PORTTI KOLISI PIHALLA.",
    ),
    (
        "THE FERRY WAS LATE BECAUSE A ROPE HAD BROKEN. WE WATCHED THE CREW FROM THE PIER AND SHARED A BAG OF APPLES.",
        "LAUTTA MYÖHÄSTYI, KOSKA KÖYSI OLI KATKENNUT. KATSOIMME MIEHISTÖÄ LAITURILTA JA JAOIMME PUSSILLISEN OMENOITA.",
    ),
    (
        "THE BREAD WAS STILL WARM WHEN I CARRIED IT HOME. MY NEIGHBOR HAD ALREADY SET TWO CUPS OF TEA BESIDE THE WINDOW.",
        "LEIPÄ OLI VIELÄ LÄMMINTÄ, KUN KANNOIN SEN KOTIIN. NAAPURINI OLI JO KATTANUT KAKSI TEEKUPPIA IKKUNAN VIEREEN.",
    ),
    (
        "THE SOUND CAME FROM A LOOSE BOARD UNDER THE STAIRS. WE FOUND IT AFTER WE SENT THE CHILDREN OUT TO THE GARDEN.",
        "ÄÄNI KUULUI IRTONAISESTA LAUDASTA PORTAIDEN ALLA. LÖYSIMME SEN, KUN OLIMME LÄHETTÄNEET LAPSET PUUTARHAAN.",
    ),
    (
        "ONE OF THE HIKERS HAD LEFT A BLUE SCARF ON THE ROCK. I TIED IT TO THE SIGN WHERE THEY WOULD SEE IT ON THE WAY BACK.",
        "YKSI RETKEILIJÖISTÄ OLI JÄTTÄNYT SINISEN HUIVIN KIVELLE. SIDOIN SEN KYLTTIIN, JOTTA HE NÄKISIVÄT SEN PALATESSAAN.",
    ),
    (
        "THE FIRST BUS LEFT WHILE WE WERE BUYING TICKETS. WE WAITED INSIDE THE STATION UNTIL THE NEXT ONE ARRIVED.",
        "ENSIMMÄINEN BUSSI LÄHTI, KUN OSTIMME LIPPUJA. ODOTIMME ASEMAN SISÄLLÄ, KUNNES SEURAAVA BUSSI SAAPUI.",
    ),
)
ENDING_PARTS = (
    (
        ("IN THE MORNING", "THAT EVENING", "BEFORE DARK", "THE FOLLOWING AFTERNOON",
         "SOON", "LATER", "AFTER LUNCH", "THE NEXT MORNING"),
        ("WE CHECKED", "WE CAREFULLY COPIED", "WE TOOK ANOTHER LOOK AT", "WE WENT BACK TO EXAMINE"),
        ("THE MAP", "THE NOTES", "THE WHOLE ROUTE", "THE LAST MARK"),
    ),
    (
        ("AAMULLA", "ILLALLA", "ENNEN PIMEÄÄ", "SEURAAVANA PÄIVÄNÄ",
         "HETI", "PIAN", "MYÖHEMMIN", "SEURAAVANA AAMUNA", "JO SAMANA ILTANA"),
        ("TARKISTIMME VIELÄ", "MERKITSIMME MUISTIIN", "TUTKIMME HUOLELLISESTI", "KÄVIMME LÄPI"),
        ("KARTAN", "MUISTIINPANOT", "KOKO REITIN", "VIIMEISEN MERKIN"),
    ),
)


@dataclass(frozen=True)
class Setting:
    key: str
    arm: str
    pass_count: int
    mixed: bool

    @property
    def label(self):
        return f"{self.key}/{self.arm}/{self.pass_count}/{'mixed' if self.mixed else 'direct'}"

    @property
    def passes(self):
        return (self.key, self.key[::-1]) if self.pass_count == 2 else (self.key,)


def menu():
    return tuple(
        Setting(key, arm, pass_count, mixed)
        for key in KEYS
        for arm in ("tied", "distinct", "identity")
        for pass_count in ((1,) if arm == "identity" else (1, 2))
        for mixed in (False, True)
    )


@lru_cache(maxsize=None)
def decode_alphabet(key, mixed):
    if not mixed:
        return ALPHABET
    letters = []
    for character in key + ALPHABET:
        if character not in letters:
            letters.append(character)
    return "".join(letters)


def number_pass(length, key, arm):
    width = len(key)
    if arm == "identity":
        return list(range(length))
    if arm == "distinct":
        order = sorted(range(width), key=key.__getitem__)
        return [index for column in order for index in range(column, length, width)]
    assert arm == "tied"
    groups = {letter: [column for column, symbol in enumerate(key) if symbol == letter]
              for letter in sorted(set(key))}
    return [
        start + column
        for columns in groups.values()
        for start in range(0, length, width)
        for column in columns
        if start + column < length
    ]


@lru_cache(maxsize=None)
def route(length, passes, arm):
    order = list(range(length))
    for key in passes:
        order = [order[index] for index in number_pass(length, key, arm)]
    assert sorted(order) == list(range(length)), (length, passes, arm)
    assert order == replay.grid_encode(list(range(length)), passes, arm), (length, passes, arm)
    return order


def decode(framed, setting, chart):
    frame, *cipher = framed
    alphabet = decode_alphabet(setting.key, setting.mixed)
    assert alphabet == replay.chart_letters(setting.key, setting.mixed)
    inverse_chart = dict(zip(chart, alphabet))
    plain = [""] * len(cipher)
    for glyph, source_position in zip(cipher, route(len(cipher), setting.passes, setting.arm)):
        plain[source_position] = inverse_chart[glyph]
    text = "".join(plain)
    assert replay.encrypt(text, chart, setting.key, setting.mixed, setting.passes, setting.arm, frame) == framed
    return text


def text_fixture(panel, language, width, remainder):
    source = PASSAGES[panel][language]
    if len(source) < 90:
        source = source + " " + source
    for when in ENDING_PARTS[language][0]:
        for action in ENDING_PARTS[language][1]:
            for subject in ENDING_PARTS[language][2]:
                candidate = f"{source} {when} {action} {subject}."
                if len(candidate) % width == remainder:
                    return candidate
    raise AssertionError(("No complete sentence for residue", panel, language, width, remainder))


def packet_fixtures():
    settings = menu()
    native_arms = [setting for setting in settings if setting.arm == "tied"]
    native_arms.extend((
        Setting(KEYS[0], "distinct", 1, False), Setting(KEYS[0], "distinct", 2, True),
        Setting(KEYS[1], "distinct", 1, True), Setting(KEYS[1], "distinct", 2, False),
    ))
    offsets = Counter()
    for packet, native in enumerate(native_arms):
        width = len(native.key)
        texts = [
            text_fixture(panel, (packet + panel) % 2, width, (offsets[width] + panel) % width)
            for panel in range(len(PANELS))
        ]
        offsets[width] += len(PANELS)
        frames = [100 + (packet * 9 + panel) % 25 for panel in range(len(PANELS))]
        yield native, texts, frames, ["EN" if (packet + panel) % 2 == 0 else "FI" for panel in range(len(PANELS))]


def qualify():
    examples = (
        (10, ("TATA",), "tied", [1, 3, 5, 7, 9, 0, 2, 4, 6, 8]),
        (10, ("TATA",), "distinct", [1, 5, 9, 3, 7, 0, 4, 8, 2, 6]),
        (10, ("TATA", "ATAT"), "tied", [1, 5, 9, 2, 6, 3, 7, 0, 4, 8]),
        (7, ("BAAC",), "tied", [1, 2, 5, 6, 0, 4, 3]),
        (7, ("BAAC",), "distinct", [1, 5, 2, 6, 0, 4, 3]),
    )
    for length, passes, arm, expected in examples:
        assert route(length, passes, arm) == expected

    route_cases = 0
    for setting in menu():
        if setting.mixed:
            continue
        for length in range(2 * len(setting.key) + 2):
            route(length, setting.passes, setting.arm)
            route_cases += 1

    chart = tuple(glyph for glyph in range(125) if glyph % 3 != 1)[:83]
    assert len(chart) == len(set(ALPHABET)) == 83
    controls, bulk = [], []
    coverage = {len(key): Counter() for key in KEYS}
    for native, texts, frames, languages in packet_fixtures():
        width = len(native.key)
        framed = [
            replay.encrypt(plain, chart, native.key, native.mixed, native.passes, native.arm, frame)
            for plain, frame in zip(texts, frames)
        ]
        assert [decode(row, native, chart) for row in framed] == texts
        assert list(map(len, framed)) == [len(text) + 1 for text in texts]
        coverage[width].update(len(text) % width for text in texts)
        wrong = {
            setting.label: [
                panel for panel, row, expected in zip(PANELS, framed, texts)
                if decode(row, setting, chart) == expected
            ]
            for setting in menu() if setting != native
        }
        controls.append({
            "setting": native.label, "lengths": list(map(len, texts)), "languages": languages,
            "frames": frames, "adjacent_doubles": [count_doubles(row[1:]) for row in framed],
            "wrong_setting_text_aliases": {key: value for key, value in wrong.items() if value},
        })
        bulk.append({"setting": native.label, "plain": texts, "framed": framed})
    for width, remainders in coverage.items():
        assert sorted(remainders) == list(range(width)), (width, remainders)
    return {
        "hand_routes": len(examples), "small_route_checks": route_cases, "packets": controls,
        "remainders": {width: dict(sorted(counts.items())) for width, counts in coverage.items()},
    }, bulk


def count_doubles(body):
    return sum(a == b for a, b in zip(body, body[1:]))


def read_eye():
    raw = {name: [] for name in NAMES}
    with CSV_PATH.open(encoding="utf-8", newline="") as stream:
        for item in csv.DictReader(stream):
            panel = raw[item["message"]]
            assert int(item["index"]) == len(panel)
            panel.append(int(item["value"]))
    framed = list(raw.values())
    assert framed == read_physical(JSON_PATH, CSV_PATH, NAMES)
    assert tuple(len(row) - 1 for row in framed) == LENGTHS
    assert all(row[1] == 66 and count_doubles(row[1:]) == 0 for row in framed)
    chart = tuple(sorted({glyph for row in framed for glyph in row[1:]}))
    assert chart == tuple(range(83))
    return framed, chart


def shuffle_packet(framed, seed):
    rng = Random(seed)
    output, attempts = [], []
    for row in framed:
        fixed, tail = row[:PREFIX + 1], row[PREFIX + 1:]
        for attempt in range(1, SHUFFLE_CAP + 1):
            permutation = list(tail)
            rng.shuffle(permutation)
            if count_doubles(fixed[-1:] + permutation) == 0:
                break
        else:
            raise RuntimeError(f"No valid matched shuffle for packet seed {seed}")
        candidate = fixed + permutation
        assert candidate[:PREFIX + 1] == row[:PREFIX + 1]
        assert Counter(candidate[1:]) == Counter(row[1:]) and count_doubles(candidate[1:]) == 0
        output.append(candidate)
        attempts.append(attempt)
    return output, attempts


def decode_packet(framed, chart):
    return [[decode(row, setting, chart) for row in framed] for setting in menu()]


def allowed_count(packet):
    return sum(sum(character in PROSE for character in body) for body in packet)


def pin(path):
    content = path.read_bytes()
    return {"path": str(path.relative_to(ROOT)), "bytes": len(content), "sha256": sha256(content).hexdigest()}


def write(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return pin(path)


def protocol_digest(heading, until):
    section = NOTE.read_text(encoding="utf-8").split(heading + "\n", 1)[1]
    return sha256(section.split(until + "\n", 1)[0].strip().encode("utf-8")).hexdigest()


def utc():
    return subprocess.check_output(["date", "-u", "+%Y-%m-%dT%H:%M:%SZ"], text=True).strip()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--plants-only", action="store_true")
    args = parser.parse_args()
    started_utc, started, started_cpu = utc(), perf_counter(), process_time()
    signal.alarm(RUN_CAP)
    protocol = protocol_digest("## Test as fixed before running", "## What was run")
    controls, plant_outputs = qualify()
    summary = {
        "start_utc": started_utc, "python": sys.version.split()[0], "protocol_sha256": protocol,
        "plants": controls,
    }
    if args.plants_only:
        summary["end_utc"] = utc()
        summary["wall_seconds"] = perf_counter() - started
        evidence = write(RESULT / "plants.json", summary)
        print(json.dumps(evidence))
        return

    framed, chart = read_eye()
    outputs = {"settings": [setting.label for setting in menu()], "panels": PANELS,
               "eyes": decode_packet(framed, chart), "plants": plant_outputs, "nulls": []}
    rng = Random(SEED)
    nulls, null_scores = [], []
    for replicate in range(1, NULL_COUNT + 1):
        seed = rng.getrandbits(64)
        packet, attempts = shuffle_packet(framed, seed)
        texts = decode_packet(packet, chart)
        nulls.append({"replicate": replicate, "seed": seed, "attempts": attempts, "changed_cells": sum(
            old != new for old_row, new_row in zip(framed, packet) for old, new in zip(old_row, new_row)
        )})
        null_scores.append([allowed_count(candidate) for candidate in texts])
        outputs["nulls"].append({"replicate": replicate, "texts": texts})

    eye_counts = [allowed_count(packet) for packet in outputs["eyes"]]
    selected = [max(range(NULL_COUNT), key=lambda index: null_scores[index][setting])
                for setting in range(len(menu()))]
    summary.update({
        "command": "python3 -B scripts/work/W261/trial.py",
        "inputs_and_code": [pin(path) for path in (CSV_PATH, JSON_PATH, Path(__file__), Path(replay.__file__),
                                                   ROOT / "scripts/work/W159/replay.py")],
        "rank_chart": chart, "alphabet": ALPHABET, "frame": [row[0] for row in framed],
        "body_lengths": LENGTHS, "panels": PANELS, "null_master_seed": SEED, "null_packets": nulls,
        "settings": [
            {"id": setting.label, "alphabet": decode_alphabet(setting.key, setting.mixed),
             "eye_prose_cells": eye_counts[index],
             "null_prose_counts": [scores[index] for scores in null_scores],
             "selected_null_replicate": selected[index] + 1, "selected_null_seed": nulls[selected[index]]["seed"]}
            for index, setting in enumerate(menu())
        ],
        "eye_replays": len(menu()) * len(framed), "null_replays": NULL_COUNT * len(menu()) * len(framed),
        "numeric_physical_route_checks": route.cache_info().currsize,
        "outputs": write(BULK / "outputs.json", outputs),
        "end_utc": utc(), "wall_seconds": perf_counter() - started, "cpu_seconds": process_time() - started_cpu,
    })
    evidence = write(RESULT / "screen.json", summary)
    print(json.dumps(evidence))


if __name__ == "__main__":
    main()
