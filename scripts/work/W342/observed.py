"""Screen the fixed alternative in which the displayed rank advances the clock."""

import hashlib
import json
import random
import time
from dataclasses import asdict, replace
from itertools import product

import replay
from trial import (
    ALPHABET, ENGLISH, FINNISH, GENERATED, INDICATOR, MASTER_SEED, NAMES, NOTE,
    RESULTS, ROOT, Clock, Setting, change_counts, dated, euler_reorder,
    histogram_packet, pin, read_eye, run_menu, select_top, write_json,
)


MENU = tuple(Setting(*values, "observed") for values in product(
    ("MWYAESA", "ESAMWYA"), (False, True), (1, -1)
))
ALTERNATIVE_SEED = 2026120334203


class ObservedClock(Clock):
    def __init__(self, setting, inventory):
        super().__init__(setting, inventory)
        self.observed_rank = {glyph: rank for rank, glyph in enumerate(inventory)}

    def advance(self, q, t, p):
        a, b = self.words
        glyph = self.chart[(p + q) % 83]
        rank = self.observed_rank[glyph]
        return (q + self.setting.sign * (a[t % 4] + b[(t + rank) % 3])) % 83


class ObservedRotation(replay.Rotation):
    def __init__(self, setting, inventory):
        super().__init__(setting, inventory)
        self.inventory = inventory

    def advance(self, chart, t, letter):
        signal = chart[replay.ALPHABET.index(letter)]
        rank = self.inventory.index(signal)
        step = (12, 22, 24, 0)[t % 4] + (4, 18, 0)[(t + rank) % 3]
        chart.rotate(-self.setting.sign * step)

    def cumulative_decode(self, body):
        q = 0
        payload = body[1:] if self.setting.external else body
        text = []
        for t, glyph in enumerate(payload):
            slot = self.initial_chart.index(glyph)
            text.append(replay.ALPHABET[(slot - q) % 83])
            rank = self.inventory.index(glyph)
            q += self.setting.sign * ((12, 22, 24, 0)[t % 4] + (4, 18, 0)[(t + rank) % 3])
        return "".join(text)


def models_for(inventory):
    return [(ObservedClock(setting, inventory), ObservedRotation(setting, inventory)) for setting in MENU]


def qualify(plant_seed):
    inventory = tuple(glyph for glyph in range(125) if glyph % 3 != 1)[:83]
    rng = random.Random(plant_seed)
    stress = ["".join(rng.sample(ALPHABET, 83)) for _ in range(24)]
    for fast, reference in models_for(inventory):
        setting = fast.setting
        wrong_driver = Clock(replace(setting, clock="feedback"), inventory)
        first_letter = ALPHABET[reference.initial_chart.index(INDICATOR)]
        passages = [text if setting.external else first_letter + text for text in (ENGLISH, FINNISH)]
        for plain in passages:
            ciphertext = reference.encode(plain)
            assert ciphertext[0] == INDICATOR
            assert len(plain) >= 24
            assert {inventory.index(glyph) % 3 for glyph in ciphertext[int(setting.external):]} == {0, 1, 2}
            assert fast.decode(ciphertext, q=1) != plain
            assert wrong_driver.decode(ciphertext) != plain
        support = set()
        for index, plain in enumerate(passages + stress):
            ciphertext = reference.encode(plain)
            assert fast.decode(ciphertext) == reference.decode(ciphertext) == reference.cumulative_decode(ciphertext) == plain
            assert fast.encode(plain) == ciphertext
            if index >= len(passages):
                support.update(ciphertext[int(setting.external):])
        assert support == set(inventory)
    return {
        "known_answers": len(MENU) * (2 + len(stress)),
        "wrong_driver_rejections": 2 * len(MENU),
        "wrong_primer_rejections": 2 * len(MENU),
        "settings_exercising_all_ciphertext_ranks": len(MENU),
    }


def control_packets(primary, eyes):
    rng = random.Random(MASTER_SEED)
    assert rng.getrandbits(64) == primary["plant_seed"]
    for arm, receipts in primary["control_packets"].items():
        for record in receipts:
            if arm == "histogram":
                packet, seeds, tail_attempts = histogram_packet(eyes, rng)
                assert (seeds, tail_attempts) == (record["seed_attempts"], record["tail_attempts"])
            else:
                seed = rng.getrandbits(64)
                assert seed == record["seed"]
                packet_rng = random.Random(seed)
                packet = {name: euler_reorder(eyes[name], packet_rng, protected=23) for name in NAMES}
            assert change_counts(eyes, packet, preserve_edges=(arm == "euler")) == record["changed_cells"]
            yield arm, packet


def verified_menu(packet, markers, panels, models, unmodified=False):
    outputs = run_menu(packet, markers, panels, models, unmodified=unmodified)
    for texts, (_, reference) in zip(outputs, models):
        for name, body in packet.items():
            assert reference.cumulative_decode(body) == texts[name]
    return outputs


def main():
    start = dated()
    begin = time.perf_counter()
    protocol = NOTE.read_text().split("### Follow-up 3", 1)[1]
    protocol = protocol.split("### Follow-up 4", 1)[0].split("\n## Results\n", 1)[0].strip()
    plant_seed = random.Random(ALTERNATIVE_SEED).getrandbits(64)
    qualification = qualify(plant_seed)
    print(f"Qualified {qualification['known_answers']} observed-glyph plants.", flush=True)

    primary = json.loads((RESULTS / "receipt.json").read_bytes())
    csv_path = ROOT / "data/derived/trigrams.csv"
    json_path = ROOT / "data/derived/messages.json"
    csv_bytes, json_bytes = csv_path.read_bytes(), json_path.read_bytes()
    assert [pin(csv_path, csv_bytes), pin(json_path, json_bytes)] == primary["inputs"]
    raw = read_eye(csv_bytes)
    panels = replay.panels_from_native(json_bytes, csv_bytes, NAMES)
    markers = {name: row[0] for name, row in raw.items()}
    bodies = {name: row[1:] for name, row in raw.items()}
    inventory = tuple(sorted({glyph for row in bodies.values() for glyph in row}))
    assert list(inventory) == primary["inventory"]
    models = models_for(inventory)
    output = {"eyes": verified_menu(bodies, markers, panels, models, unmodified=True),
              "histogram": [], "euler": []}
    for arm, packet in control_packets(primary, bodies):
        output[arm].append(verified_menu(packet, markers, panels, models))
    selection = {
        arm: [select_top(output[arm], index) for index in range(len(MENU))]
        for arm in ("histogram", "euler")
    }
    outputs_pin = write_json(GENERATED / "observed_outputs.json", output)
    receipt = {
        "command": "python3 -B scripts/work/W342/observed.py", "start_utc": start, "end_utc": dated(),
        "elapsed_seconds": time.perf_counter() - begin, "inputs": primary["inputs"],
        "protocol_sha256": hashlib.sha256(protocol.encode()).hexdigest(),
        "menu": [asdict(setting) for setting in MENU], "plant_seed_master": ALTERNATIVE_SEED,
        "plant_seed": plant_seed, "plant_qualification": qualification,
        "control_source": "results/work/W342/receipt.json",
        "packet_controls": {arm: len(output[arm]) for arm in selection},
        "primary_replays": len(NAMES) * len(MENU) * (
            1 + sum(len(output[arm]) for arm in selection)
        ),
        "output": outputs_pin, "null_reading_selection": selection,
    }
    write_json(RESULTS / "observed.json", receipt)
    print(f"Replayed {receipt['primary_replays']} panels; output digest {outputs_pin['sha256']}.", flush=True)


if __name__ == "__main__":
    main()
