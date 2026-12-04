"""Screen the fixed W255 melody blocks, comparison cells, and matched controls."""

import csv
import hashlib
import json
import random
import sys
import time
from collections import Counter
from dataclasses import dataclass
from itertools import groupby, product
from pathlib import Path

import replay

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts"))
from corpus import NAMES, triangles
from latin_homophonic_search import constrained_shuffle

DATA = ROOT / "data/derived"
NOTE = ROOT / "notes/work/WORK_W255.md"
GENERATED = ROOT / "generated/work_W255"
RESULTS = ROOT / "results/work/W255"
MELODIES = ((7, 3, 7, 4, 9), (4, 0, 11, 8, 5))
HEAD = "ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ "
ALPHABET = (HEAD + "".join(chr(code) for code in range(32, 127) if chr(code) not in HEAD))[:83]
PROSE = frozenset(HEAD + ".,!?'\"-:;()")
SEED = 20261203255
NULL_COUNT = 39
PREFIX = 24
INDICATOR = 66

EN = (
    "AT DAWN MIRA TURNED THE HANDLE AND FOUND THAT THE DOOR WAS FROZEN SHUT. "
    "SHE TOOK A KETTLE FROM THE STOVE AND POURED WARM WATER ALONG THE OUTER EDGE OF THE LOCK.",
    "THE FERRY WAS TOO SMALL TO CARRY BOTH CARTS. ONE DRIVER WAITED ON THE BANK "
    "WITH HIS HORSE WHILE THE OTHER TOOK THE SACKS OF FLOUR ACROSS TO THE VILLAGE MILL.",
    "LENA COUNTED THE CANDLES BEFORE PUTTING OUT THE FIRE. BY MORNING THE WIND HAD DROPPED "
    "AND SHE COULD HEAR THE CHILDREN CALLING TO EACH OTHER ACROSS THE EMPTY GARDEN.",
    "WHEN THE ROPE WENT SLACK, THE BOAT TURNED TOWARD THE ROCKS. JON THREW HIS COAT ASIDE "
    "AND HELD THE POLE AGAINST THE SHORE UNTIL HIS SISTER HAD TIED THE SECOND LINE.",
    "WE FOUND A SHEET OF MUSIC INSIDE THE OLD ATLAS. THE PAPER HAD BEEN FOLDED AROUND "
    "A LETTER THAT TOLD US WHO HAD PLAYED AT THE WEDDING AND WHERE THEY HAD STAYED.",
    "THE GATE WILL REMAIN OPEN UNTIL THE LAST WAGON COMES THROUGH. IF THE ROAD IS "
    "WASHED OUT, LEAVE THE WOOD BESIDE THE BARN AND BRING THE TWO LANTERNS BACK HERE.",
)
FI = (
    "AAMULLA OVI OLI JÄÄTYNYT KIINNI. MAIJA KANTOI KEITTIÖSTÄ KANNULLISEN LÄMMINTÄ VETTÄ "
    "JA VALUTTI SEN VAROVASTI LUKON PÄÄLLE, KUNNES AVAIN KÄÄNTYI JÄLLEEN.",
    "LAUTTA OLI LIIAN PIENI KAHDELLE KÄRRYLLE. TOINEN AJURI ODOTTELI RANNASSA, KUN TOINEN "
    "VEI JAUHOSÄKIT JOEN TOISELLE PUOLELLE JA NOSTI NE MYLLYN PORTAILLE.",
    "AINO LASKI KYNTTILÄT ENNEN KUIN SAMMUTTI TULEN. AAMUUN MENNESSÄ TUULI "
    "OLI TYYNTYNYT, JA PIHALLA LEIKKIVIEN LASTEN ÄÄNET KUULUIVAT SISÄLLE ASTI. HEILLÄ OLI VAPAAPÄIVÄ.",
    "KUN KÖYSI LÖYSTYI, VENE KÄÄNTYI KOHTI KIVIKKOA. JUHO TYÖNSI SAUVALLA VASTEN RANTAA "
    "JA PITELI VENETTÄ PAIKALLAAN, KUNNES HÄNEN SISARENSA SAI SEN SIDOTTUA.",
    "VANHAN KARTTAKIRJAN VÄLISTÄ LÖYTYI NUOTTIPAPERI. SEN SISÄLLE OLI TAITETTU KIRJE, "
    "JOSTA KÄVI ILMI, KUKA OLI SOITTANUT HÄISSÄ JA MISSÄ VIERAAT OLIVAT YÖPYNEET.",
    "PORTTI PIDETÄÄN AUKI, KUNNES VIIMEISET VAUNUT SAAPUVAT. JOS VESI ON VIENYT TIEN, "
    "JÄTTÄKÄÄ POLTTOPUUT LADON VIEREEN JA TUOKAA MOLEMMAT LYHDYT TAKAISIN.",
)


@dataclass(frozen=True)
class Setting:
    route: bool
    sign: int
    west_b: bool
    indicator: bool

    @property
    def label(self):
        family = "block" if self.route else "mask"
        if self.sign == 0:
            family = "route"
        schedule = "eastA-westB" if self.west_b else "allA"
        frame = "indicator" if self.indicator else "cell0"
        return f"{family}/{self.sign:+d}/{schedule}/{frame}"


PRIMARY = tuple(Setting(True, sign, west_b, indicator)
                for sign, west_b, indicator in product((1, -1), (False, True), (False, True)))
MASK_ONLY = tuple(Setting(False, cell.sign, cell.west_b, cell.indicator) for cell in PRIMARY)
ROUTE_ONLY = tuple(Setting(True, 0, west_b, indicator)
                   for west_b, indicator in product((False, True), repeat=2))
MENU = PRIMARY + MASK_ONLY + ROUTE_ONLY


def order(pitches, present):
    return sorted(range(present), key=lambda index: (pitches[index], index))


def decode(raw, name, setting, chart):
    """Unsort each ciphertext block, then subtract its source-position mask."""
    first = 2 if setting.indicator else 1
    assert not setting.indicator or raw[1] == INDICATOR
    ranks = {glyph: rank for rank, glyph in enumerate(chart)}
    decoded = []
    phase = int(setting.west_b and name.startswith("west"))
    for start in range(first, len(raw), 5):
        block = raw[start:start + 5]
        pitches = MELODIES[phase]
        route = order(pitches, len(block)) if setting.route else range(len(block))
        plain = [""] * len(block)
        for glyph, index in zip(block, route):
            rank = (ranks[glyph] - setting.sign * pitches[index]) % 83
            plain[index] = ALPHABET[rank]
        decoded.extend(plain)
        phase = 1 - phase
    return "".join(decoded)


def run_body(raw, reference, name, setting, chart):
    plain = decode(raw, name, setting, chart)
    encoded = replay.encode(plain, reference[:2], name, setting, chart, ALPHABET, MELODIES)
    assert encoded == reference, (name, setting)
    return plain


def plant_controls():
    tails = {0: set(), 1: set()}
    for melody in MELODIES:
        for present in range(1, 6):
            primary_route = order(melody, present)
            for position in range(present):
                assert primary_route[replay.direct_rank(melody, position, present)] == position
    assert order(MELODIES[0], 5) == [1, 3, 0, 2, 4]
    assert order(MELODIES[1], 5) == [1, 0, 4, 3, 2]
    known_ranks = (78, 0, 79, 80, 81, 1, 2, 3)
    known_plain = "".join(ALPHABET[value] for value in known_ranks)
    known_raw = [117, 3, 1, 2, 3, 7, 2, 5, 14]
    assert run_body(known_raw, known_raw, "east1", PRIMARY[0], list(range(83))) == known_plain
    assert len(ALPHABET) == len(set(ALPHABET)) == 83
    sparse = [glyph for glyph in range(125) if glyph % 3 != 1][:83]
    assert len(sparse) == 83 and 66 in sparse
    for setting in MENU:
        encoded = replay.encode(ALPHABET, (117, INDICATOR), "west1",
                                setting, sparse, ALPHABET, MELODIES)
        assert run_body(encoded, encoded, "west1", setting, sparse) == ALPHABET

    plant_receipts = []
    for j, setting in enumerate(PRIMARY + ROUTE_ONLY):
        lengths, languages = [], []
        for i, name in enumerate(NAMES):
            length = 100 + 10 * (i % 5) + (3 * i + j) % 10
            language = (i + j // 2) % 2
            source = (EN, FI)[language][j % 6]
            assert length <= len(source), (j, i, length, len(source))
            plain = source[:length]
            ciphertext = replay.encode(plain, (117, INDICATOR), name,
                                       setting, sparse, ALPHABET, MELODIES)
            assert run_body(ciphertext, ciphertext, name, setting, sparse) == plain
            start = int(setting.west_b and name.startswith("west"))
            complete, partial = divmod(length, 5)
            tails[(start + complete) % 2].add(partial)
            lengths.append(length)
            languages.append(("EN", "FI")[language])
        plant_receipts.append({"cell": setting.label, "lengths": lengths, "languages": languages})
    assert tails == {0: set(range(5)), 1: set(range(5))}
    return plant_receipts


def load_eyes():
    """Decode from numeric CSV and independently reconstruct the physical reference."""
    messages = json.loads((DATA / "messages.json").read_text(encoding="utf-8"))["messages"]
    first, physical = {}, {}
    with (DATA / "trigrams.csv").open(newline="", encoding="utf-8") as handle:
        source = list(csv.DictReader(handle))
    for panel_index, name in enumerate(NAMES):
        message = messages[name]
        assert message["engine_id"] == panel_index
        fresh = triangles(message["rows"])
        assert fresh == message["trigrams"]
        rows = [row for row in source if row["message"] == name]
        assert len(rows) == len(fresh)
        for row, tri in zip(rows, fresh):
            assert int(row["index"]) == tri["index"]
            assert int(row["row_pair"]) == tri["row_pair"]
            assert row["type"] == tri["type"] and int(row["digits_base5"], 5) == tri["value"]
        first[name] = [int(row["value"]) for row in rows]
        physical[name] = [tri["value"] for tri in fresh]
        assert first[name] == physical[name] == message["values"]
        assert first[name][1] == INDICATOR and no_doubles(first[name][1:])
    assert sum(map(len, first.values())) == len(source) == 1036
    chart = sorted({glyph for raw in first.values() for glyph in raw[1:]})
    assert len(chart) == 83
    return first, physical, chart


def no_doubles(body):
    return all(a != b for a, b in zip(body, body[1:]))


def check_null(eyes, null, clock):
    for name in NAMES:
        original, candidate = eyes[name], null[name]
        assert original[:PREFIX + 1] == candidate[:PREFIX + 1]
        assert Counter(original) == Counter(candidate)
        assert no_doubles(candidate[1:])
        if clock:
            assert original[-5:] == candidate[-5:]
            for first in range(10):
                assert Counter(original[1 + first::10]) == Counter(candidate[1 + first::10])


def prefix_null(eyes, rng):
    suffixes = [eyes[name][PREFIX + 1:] for name in NAMES]
    draws = []
    for _ in range(100):
        draws.append(rng.getrandbits(64))
        shuffled, attempts = constrained_shuffle(suffixes, draws[-1])
        if all(eyes[name][PREFIX] != tail[0] for name, tail in zip(NAMES, shuffled)):
            null = {name: eyes[name][:PREFIX + 1] + tail for name, tail in zip(NAMES, shuffled)}
            check_null(eyes, null, False)
            return null, {"seeds": draws, "attempts": attempts}
    raise RuntimeError("Prefix-shuffle packet budget exceeded")


def clock_null(eyes, seed):
    rng = random.Random(seed)
    null, attempts = {}, []
    for name in NAMES:
        original = eyes[name]
        slots = [range(PREFIX + 1 + phase, len(original) - 5, 10) for phase in range(10)]
        for attempt in range(1, 10_001):
            candidate = original.copy()
            for phase in slots:
                values = [original[slot] for slot in phase]
                rng.shuffle(values)
                for slot, value in zip(phase, values):
                    candidate[slot] = value
            if no_doubles(candidate[1:]):
                null[name] = candidate
                attempts.append(attempt)
                break
        else:
            raise RuntimeError(f"Clock shuffle exceeded budget for {name}, seed {seed}")
    check_null(eyes, null, True)
    return null, {"seeds": [seed], "attempts": attempts}


def run_menu(raw, reference, chart):
    return {setting.label: {name: run_body(raw[name], reference[name], name, setting, chart)
                            for name in NAMES} for setting in MENU}


def longest_prose(text):
    return max((sum(1 for _ in run) for allowed, run in groupby(ch in PROSE for ch in text)
                if allowed), default=0)


def strict_count(text):
    return sum(ch in HEAD for ch in text)


def digest(path):
    data = path.read_bytes()
    return {"path": str(path.relative_to(ROOT)), "bytes": len(data),
            "sha256": hashlib.sha256(data).hexdigest()}


def write(path, content):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
    return digest(path)


def write_json(path, obj):
    return write(path, json.dumps(obj, ensure_ascii=False, indent=2) + "\n")


def display(candidates):
    sections = []
    for setting, bodies in candidates.items():
        sections.append(f"### {setting}")
        sections.extend(f"{name} ({len(plain)} cells)\n{plain}" for name, plain in bodies.items())
    return "\n\n".join(sections) + "\n"


def inspect_controls(eyes, nulls):
    selections, summary = [], []
    for setting in MENU:
        label = setting.label
        entry = {"cell": label, "eye": {
            "strict": sum(strict_count(text) for text in eyes[label].values()),
            "longest_prose": max(map(longest_prose, eyes[label].values()))}}
        for arm, packets in nulls.items():
            texts = [(rep, i, packet[label][name]) for rep, packet in enumerate(packets, 1)
                     for i, name in enumerate(NAMES)]
            ranked = sorted(texts, key=lambda row: (-longest_prose(row[2]), row[0], row[1]))
            chosen = [row for i, row in enumerate(ranked) if i < 2 or longest_prose(row[2]) >= 45]
            counts = [sum(strict_count(text) for text in packet[label].values()) for packet in packets]
            entry[arm] = {"strict_min_max": [min(counts), max(counts)],
                          "longest_prose": longest_prose(ranked[0][2]),
                          "selected": [[rep, NAMES[i], longest_prose(plain)] for rep, i, plain in chosen]}
            selections.extend(f"{label} {arm}#{rep} {NAMES[i]} ({len(plain)} cells)\n{plain}"
                              for rep, i, plain in chosen)
        summary.append(entry)
    return "\n\n".join(selections) + "\n", summary


def protocol_hash():
    note = NOTE.read_text(encoding="utf-8")
    protocol = note.split("## Test as fixed before running\n", 1)[1]
    protocol = protocol.split("## What was run\n", 1)[0].strip()
    return hashlib.sha256(protocol.encode("utf-8")).hexdigest()


def main():
    start = time.perf_counter()
    protocol = protocol_hash()
    plants = plant_controls()
    raw, physical, chart = load_eyes()
    eye = run_menu(raw, physical, chart)
    nulls, receipts = {}, {}
    rng = random.Random(SEED)
    for arm in ("prefix24", "prefix24_clock10"):
        nulls[arm], receipts[arm] = [], []
        for _ in range(NULL_COUNT):
            null, receipt = prefix_null(raw, rng) if arm == "prefix24" else clock_null(raw, rng.getrandbits(64))
            receipt["changed_cells"] = sum(a != b for name in NAMES for a, b in zip(raw[name], null[name]))
            outputs = run_menu(null, null, chart)
            if arm == "prefix24_clock10":
                for label in outputs:
                    for name in NAMES:
                        assert Counter(outputs[label][name]) == Counter(eye[label][name])
            nulls[arm].append(outputs)
            receipts[arm].append(receipt)
    selected, summary = inspect_controls(eye, nulls)
    artifacts = [
        write(GENERATED / "eye.txt", display(eye)),
        write(GENERATED / "selected_controls.txt", selected),
        write_json(GENERATED / "all_outputs.json", {"eye": eye, "nulls": nulls}),
    ]
    receipt = {
        "command": "python3 -B scripts/work/W255/screen.py",
        "python": sys.version.split()[0], "protocol_sha256": protocol,
        "inputs": [digest(DATA / filename) for filename in ("messages.json", "trigrams.csv")],
        "scripts": [digest(Path(__file__).resolve()), digest(Path(replay.__file__).resolve())],
        "alphabet": ALPHABET, "chart": chart, "pitch_rows": MELODIES,
        "raw_frames": [raw[name][0] for name in NAMES],
        "body_lengths": [len(raw[name]) - 1 for name in NAMES],
        "known_vector_checks": 1, "direct_rank_slot_checks": 30, "whole_chart_checks": len(MENU),
        "plants": plants, "plant_body_replays": len(plants) * len(NAMES),
        "eye_replays": len(MENU) * len(NAMES),
        "null_replays": len(MENU) * len(NAMES) * len(nulls) * NULL_COUNT,
        "null_master_seed": SEED, "null_draws": receipts,
        "diagnostics": summary, "artifacts": artifacts, "seconds": time.perf_counter() - start,
    }
    write_json(RESULTS / "literal.json", receipt)
    print("Literal settings", len(MENU), "plant bodies", receipt["plant_body_replays"],
          "Eye replays", receipt["eye_replays"], "null replays", receipt["null_replays"],
          "runtime seconds", round(receipt["seconds"], 3))


if __name__ == "__main__":
    main()
