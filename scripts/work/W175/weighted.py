"""Screen the source-qualified distances and the directed-bigram matched controls."""

from itertools import product
import json
import random

import screen
import source
from euler_controls import calibration, draw


DRAW_SEED = screen.SEED + 201
PLANT_SEED = screen.SEED + 200
SOURCE_RECEIPT = screen.RESULTS / "historical_closure.json"
MENU = tuple(product((None, "I"), (None, "J", " ")))
SOURCE_SETTING = ("zero", -1, "after")


def run():
    start, tick = screen.START(), screen.STOP()
    note = screen.NOTE.read_bytes().split(b"### Follow-up 4 protocol", 1)[1]
    protocol = note.split(b"\n### ", 1)[0].split(b"\n## ", 1)[0].strip()
    receipt = SOURCE_RECEIPT.read_bytes()
    facts = json.loads(receipt)
    assert facts["qualifies"] and len(facts["candidates"]) == 1
    schedule = tuple(facts["candidates"][0]["schedule"])
    weights = source.fine_weights(schedule)
    trace = screen.check_trace(schedule, weights)
    plants = [
        screen.plants((SOURCE_SETTING,), PLANT_SEED + k, schedule, weights, separator, alignment)
        for k, (alignment, separator) in enumerate(MENU)
    ]
    tiny_support = calibration()
    eyes, panels, glyphs, registrations, inputs = screen.read_inputs()
    rng = random.Random(DRAW_SEED)
    seeds = [rng.getrandbits(64) for _ in range(screen.NULL_COUNT)]
    controls = [draw(eyes, seed) for seed in seeds]
    assert len({tuple(map(tuple, packet)) for packet in controls}) == screen.NULL_COUNT

    main_path = screen.RESULTS / "literal.json"
    initial_screen = json.loads(main_path.read_bytes())
    original_nulls, literal_packets = [], []
    for setting, main in zip(screen.MENU, initial_screen["settings"]):
        assert tuple(main["setting"]) == setting
        packets, selection = screen.grade_nulls(controls, setting, glyphs, screen.gaps(screen.SCREWS))
        literal_packets.append({"setting": setting, "outputs": packets})
        original_nulls.append({"setting": setting, "eye": main["eye"], "eye_letters": main["eye_letters"],
                               **selection})

    review, tooth_packets = [], []
    for alignment, separator in MENU:
        motion = {"notch_weights": weights, "skip_after": separator, "align_to": alignment}
        outputs, encoded = screen.evaluate(eyes, SOURCE_SETTING, glyphs, schedule, **motion)
        physical = screen.physical_replay(encoded, glyphs, eyes, panels)
        copies = screen.copy_checks(outputs, eyes, registrations)
        texts = [body.text for body in outputs]
        packets, selection = screen.grade_nulls(controls, SOURCE_SETTING, glyphs, schedule, **motion)
        setting = {"frame_alignment": alignment, "extra_stop_after": separator}
        tooth_packets.append({"setting": setting, "outputs": packets})
        review.append({"setting": setting, "eye": texts, "eye_letters": screen.precedent.letter_count(texts),
                       "physical_replay": physical, "copies": copies, **selection})
    bulk = screen.precedent.write_json(screen.BULK / "euler_outputs.json",
                                       {"literal": literal_packets, "tooth_distances": tooth_packets})
    result = {
        "command": "python3 -B scripts/work/W175/weighted.py",
        "start": start, "end": screen.START(), "elapsed_seconds": screen.STOP() - tick,
        "protocol": screen.precedent.pin(protocol), "inputs": inputs,
        "source_receipt": screen.precedent.pin(receipt), "bulk": bulk,
        "schedule": schedule, "one_equivalent_notch_refinement": weights, "trace": trace,
        "screw_trace_convention": SOURCE_SETTING, "panels": screen.PANELS,
        "plant_master_seed": PLANT_SEED, "plants": plants, "tiny_euler_support": tiny_support,
        "null_seeds": seeds,
        "null_changed_body_cells": [
            sum(x != y for a, b in zip(eyes, packet) for x, y in zip(a[1:], b[1:]))
            for packet in controls
        ],
        "eye_replays": len(MENU) * len(screen.PANELS),
        "null_replays": (len(screen.MENU) + len(MENU)) * screen.NULL_COUNT * len(screen.PANELS),
        "settings": review,
    }
    pin = screen.precedent.write_json(screen.RESULTS / "weighted_eye.json", result)
    euler_pin = screen.precedent.write_json(screen.RESULTS / "literal_euler.json", {
        "same_controls_as": pin, "panels": screen.PANELS, "settings": original_nulls})
    print(json.dumps({"receipts": [pin, euler_pin], "seconds": result["elapsed_seconds"]}))


if __name__ == "__main__":
    run()
