"""Screen the frozen MWYA/ESA menu and replay each full physical panel."""

import csv
import hashlib
import io
import json
import random
import subprocess
import sys
import time
from collections import Counter
from dataclasses import asdict, dataclass, replace
from itertools import product
from pathlib import Path

import replay

ROOT = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT / "scripts"), str(ROOT / "scripts/work/W306")]
from corpus import NAMES
from latin_homophonic_search import constrained_shuffle
from sampling import euler_reorder


NOTE = ROOT / "notes/work/WORK_W342.md"
GENERATED = ROOT / "generated/work_W342"
RESULTS = ROOT / "results/work/W342"
HEAD = "ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ "
ALPHABET = (HEAD + "".join(chr(code) for code in range(32, 127) if chr(code) not in HEAD))[:83]
MASTER_SEED = 20261203342
CONTROL_COUNT = 39
INDICATOR = 66
MARKER = 124
ENGLISH = (
    "THE OLD FERRY LEFT BEFORE DAWN. WE CARRIED TWO BOXES TO THE FAR BANK "
    "AND SET THEM UNDER THE ROOF. WHEN THE RAIN STOPPED, THE CHILDREN "
    "WENT BACK TO LOOK FOR THE DOG. THEY FOUND IT ASLEEP BY THE GATE."
)
FINNISH = (
    "VANHA LAUTTA LÄHTI ENNEN AAMUNKOITTOA. KANNOIMME KAKSI LAATIKKOA "
    "VASTARANNALLE JA PANIMME NE KATOKSEN ALLE. KUN SADE LAKKASI, LAPSET "
    "PALASIVAT ETSIMÄÄN KOIRAA. HE LÖYSIVÄT SEN NUKKUMASTA PORTIN VIERELTÄ."
)


@dataclass(frozen=True)
class Setting:
    keyword: str
    external: bool
    sign: int
    clock: str


MENU = tuple(Setting(*values) for values in product(
    ("MWYAESA", "ESAMWYA"), (False, True), (1, -1), ("feedback", "open", "exchanged")
))


class Clock:
    def __init__(self, setting, inventory):
        prefix = tuple(dict.fromkeys(ALPHABET.index(letter) for letter in setting.keyword))
        order = prefix + tuple(rank for rank in range(83) if rank not in prefix)
        self.chart = tuple(inventory[rank] for rank in order)
        self.inverse = {glyph: rank for rank, glyph in enumerate(self.chart)}
        self.setting = setting
        words = ("ESA", "MWYA") if setting.clock == "exchanged" else ("MWYA", "ESA")
        self.words = tuple(tuple(ALPHABET.index(letter) for letter in word) for word in words)
        self.ranks = {letter: rank for rank, letter in enumerate(ALPHABET)}

    def advance(self, q, t, p):
        regular, driven = self.words
        selector = t if self.setting.clock == "open" else t + p
        return (q + self.setting.sign * (
            regular[t % len(regular)] + driven[selector % len(driven)]
        )) % 83

    def decode(self, body, q=0):
        if self.setting.external:
            assert body[0] == INDICATOR
            body = body[1:]
        plaintext = []
        for t, glyph in enumerate(body):
            p = (self.inverse[glyph] - q) % 83
            plaintext.append(ALPHABET[p])
            q = self.advance(q, t, p)
        return "".join(plaintext)

    def encode(self, plaintext):
        encoded = [INDICATOR] if self.setting.external else []
        q = 0
        for t, letter in enumerate(plaintext):
            p = self.ranks[letter]
            encoded.append(self.chart[(p + q) % 83])
            q = self.advance(q, t, p)
        return tuple(encoded)


def dated():
    return subprocess.check_output(["date", "-u", "+%Y-%m-%dT%H:%M:%SZ"], text=True).strip()


def pin(path, payload):
    return {
        "path": str(path.relative_to(ROOT)),
        "bytes": len(payload),
        "sha256": hashlib.sha256(payload).hexdigest(),
    }


def write_json(path, data):
    payload = (json.dumps(data, ensure_ascii=False, indent=2) + "\n").encode()
    path.write_bytes(payload)
    return pin(path, payload)


def read_eye(csv_bytes):
    raw = {name: [] for name in NAMES}
    for cell in csv.DictReader(io.StringIO(csv_bytes.decode("utf-8"))):
        body = raw[cell["message"]]
        assert int(cell["index"]) == len(body)
        body.append(int(cell["value"]))
    assert all(body[1] == INDICATOR for body in raw.values())
    return {name: tuple(body) for name, body in raw.items()}


def synthetic_panel(size):
    """Provide one row pair of the necessary size for the mutation check."""
    coordinates = []
    for start in range(0, 3 * ((size + 1) // 2), 3):
        coordinates.append(((0, start), (0, start + 1), (1, start)))
        if len(coordinates) < size:
            coordinates.append(((1, start + 2), (1, start + 1), (0, start + 2)))
    complete, remainder = divmod(size, 2)
    top, bottom = 3 * complete + 2 * remainder, 3 * complete + remainder
    return replay.Panel(tuple(coordinates), (), ((0,) * top, (0,) * bottom))


def qualify(plant_seed):
    assert len(ALPHABET) == len(set(ALPHABET)) == 83 and ALPHABET == replay.ALPHABET
    inventory = tuple(glyph for glyph in range(125) if glyph % 3 != 1)[:83]
    assert len(inventory) == 83 and INDICATOR in inventory
    rng = random.Random(plant_seed)
    stress = ["".join(rng.sample(ALPHABET, 83)) for _ in range(24)]
    template = {"positives": 0, "wrong_primer": 0, "wrong_setting": 0, "physical_mutation": 0}
    details = []
    for setting in MENU:
        counts = dict(template)
        reference = replay.Rotation(setting, inventory)
        fast = Clock(setting, inventory)
        flipped = Clock(replace(setting, sign=-setting.sign), inventory)
        first_letter = ALPHABET[reference.initial_chart.index(INDICATOR)]
        passages = [text if setting.external else first_letter + text for text in (ENGLISH, FINNISH)]
        for plain in passages:
            ranks = [ALPHABET.index(letter) for letter in plain]
            assert len(plain) >= 24 and {p % 3 for p in ranks} == {0, 1, 2}
            driven_period = len(fast.words[1])
            assert {
                (t if setting.clock == "open" else t + p) % driven_period for t, p in enumerate(ranks)
            } == set(range(driven_period))
            original = reference.encode(plain)
            assert original[0] == INDICATOR
            assert fast.decode(original, q=1) != plain
            assert flipped.decode(original) != plain
            counts["wrong_primer"] += 1
            counts["wrong_setting"] += 1
            raw_index = 2 if setting.external else 1
            changed = list(original)
            changed[raw_index - 1] = inventory[(inventory.index(changed[raw_index - 1]) + 1) % 83]
            changed_plain = fast.decode(tuple(changed))
            encoded = reference.encode(changed_plain)
            assert encoded == tuple(changed) and changed_plain != plain
            physical = synthetic_panel(len(original) + 1)
            assert physical.paint((MARKER,) + encoded) != physical.paint((MARKER,) + original)
            counts["physical_mutation"] += 1
        emitted = set()
        for plain in passages + stress:
            original = reference.encode(plain)
            decoded = fast.decode(original)
            assert decoded == reference.decode(original) == plain
            assert fast.encode(decoded) == reference.encode(decoded) == original
            counts["positives"] += 1
            if plain in stress:
                emitted.update(original[int(setting.external):])
        assert emitted == set(inventory), setting
        details.append(dict(counts, emitted_ranks=len(emitted), prose_lengths=list(map(len, passages))))
    return details


def histogram_packet(body, rng):
    seeds = []
    for _ in range(100):
        seeds.append(rng.getrandbits(64))
        tails, attempts = constrained_shuffle([body[name][1:] for name in NAMES], seeds[-1])
        if all(tail[0] != INDICATOR for tail in tails):
            return {name: (INDICATOR, *tail) for name, tail in zip(NAMES, tails)}, seeds, attempts
    raise RuntimeError("Histogram packet redraw budget exhausted")


def change_counts(bodies, control, preserve_edges):
    changes = {}
    for name in NAMES:
        row, alternative = bodies[name], control[name]
        assert (len(row), row[0], Counter(row)) == (len(alternative), alternative[0], Counter(alternative))
        assert all(a != b for a, b in zip(alternative, alternative[1:]))
        if preserve_edges:
            assert alternative[:24] == row[:24] and alternative[-1] == row[-1]
            assert Counter(zip(row, row[1:])) == Counter(zip(alternative, alternative[1:]))
        changes[name] = sum(a != b for a, b in zip(row, alternative))
    return changes


def run_menu(body, raw_skips, panels, models, unmodified=False):
    targets = {
        name: panels[name].paint((raw_skips[name],) + body[name])
        for name in NAMES
    }
    if unmodified:
        assert all(targets[name] == panels[name].rows for name in NAMES)
    outputs = []
    for fast, reference in models:
        texts = {}
        for name in NAMES:
            plain = fast.decode(body[name])
            if unmodified:
                assert plain == reference.decode(body[name])
            reencoded = reference.encode(plain)
            assert reencoded == fast.encode(plain) == body[name]
            assert panels[name].paint((raw_skips[name],) + reencoded) == targets[name]
            texts[name] = plain
        outputs.append(texts)
    return outputs


def select_top(arm, setting_index):
    scores = []
    for serial, packet in enumerate(arm, 1):
        plaintext = "".join(packet[setting_index].values())
        scores.append((sum(letter in HEAD for letter in plaintext), serial))
    return [
        {"serial": serial, "letter_space_cells": score}
        for score, serial in sorted(scores, key=lambda pair: (-pair[0], pair[1]))[:2]
    ]


def main():
    start = dated()
    begin = time.perf_counter()
    protocol = NOTE.read_text().split("## Test as fixed before running\n", 1)[1]
    protocol = protocol.split("## What was run\n", 1)[0].strip()
    rng = random.Random(MASTER_SEED)
    plant_seed = rng.getrandbits(64)
    qualification = qualify(plant_seed)
    qualified_seconds = time.perf_counter() - begin
    print(f"Qualified {sum(row['positives'] for row in qualification)} plants.", flush=True)

    csv_path = ROOT / "data/derived/trigrams.csv"
    json_path = ROOT / "data/derived/messages.json"
    csv_bytes, json_bytes = csv_path.read_bytes(), json_path.read_bytes()
    raw = read_eye(csv_bytes)
    panels = replay.panels_from_native(json_bytes, csv_bytes, NAMES)
    raw_skips = {name: row[0] for name, row in raw.items()}
    bodies = {name: row[1:] for name, row in raw.items()}
    inventory = tuple(sorted({glyph for row in bodies.values() for glyph in row}))
    assert len(inventory) == 83
    assert all(a != b for row in bodies.values() for a, b in zip(row, row[1:]))
    models = [(Clock(setting, inventory), replay.Rotation(setting, inventory)) for setting in MENU]

    output = {"eyes": run_menu(bodies, raw_skips, panels, models, unmodified=True)}
    controls = {"histogram": [], "euler": []}
    for arm, receipts in controls.items():
        output[arm] = []
        for serial in range(1, CONTROL_COUNT + 1):
            if arm == "histogram":
                packet, seeds, attempts = histogram_packet(bodies, rng)
                receipt = {"seed_attempts": seeds, "tail_attempts": attempts}
            else:
                seed = rng.getrandbits(64)
                packet_rng = random.Random(seed)
                packet = {name: euler_reorder(bodies[name], packet_rng, protected=23) for name in NAMES}
                receipt = {"seed": seed}
            changes = change_counts(bodies, packet, preserve_edges=(arm == "euler"))
            receipts.append(dict(receipt, serial=serial, changed_cells=changes))
            output[arm].append(run_menu(packet, raw_skips, panels, models))
        print(f"Replayed {CONTROL_COUNT} full {arm} packets.", flush=True)

    selection = {
        arm: [select_top(output[arm], index) for index in range(len(MENU))]
        for arm in controls
    }
    outputs_pin = write_json(GENERATED / "outputs.json", output)
    report = {
        "command": "python3 -B scripts/work/W342/trial.py",
        "start_utc": start, "end_utc": dated(), "python": sys.version.split()[0],
        "elapsed_seconds": time.perf_counter() - begin,
        "qualification_seconds": qualified_seconds,
        "frozen_protocol_sha256": hashlib.sha256(protocol.encode()).hexdigest(),
        "scripts": [pin(Path(__file__), Path(__file__).read_bytes()),
                    pin(Path(replay.__file__), Path(replay.__file__).read_bytes())],
        "inputs": [pin(csv_path, csv_bytes), pin(json_path, json_bytes)],
        "alphabet": ALPHABET, "inventory": inventory, "menu": [asdict(setting) for setting in MENU],
        "raw_skips": raw_skips, "canonical_lengths": {name: len(row) for name, row in bodies.items()},
        "native_rows": {name: len(panel.rows) for name, panel in panels.items()},
        "primary_replays": len(MENU) * len(NAMES) * (1 + 2 * CONTROL_COUNT),
        "unmodified_inverse_agreements": len(MENU) * len(NAMES),
        "master_seed": MASTER_SEED, "plant_seed": plant_seed, "plant_qualification": qualification,
        "control_packets": controls, "null_reading_selection": selection, "output": outputs_pin,
    }
    write_json(RESULTS / "receipt.json", report)
    print(f"Replayed {report['primary_replays']} panels; output digest {outputs_pin['sha256']}.", flush=True)


if __name__ == "__main__":
    main()
