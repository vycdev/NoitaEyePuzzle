"""Run the frozen W224 literal tandem trial and both routes of physical replay."""

import argparse
import hashlib
import json
import random
import sys
import time
from collections import Counter
from itertools import cycle, product
from math import gcd, lcm
from pathlib import Path

import independent

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts/work/W135"))
from trial import BASE, EN, FI, SHORT, shuffle_packet, utc
from framing import extract_geometry, packet_from_inputs, rebuild_rows, verify_replay

NOTE = ROOT / "notes/work/WORK_W224.md"
RESULTS = ROOT / "results/work/W224"
GENERATED = ROOT / "generated/work_W224"
CSV = ROOT / "data/derived/trigrams.csv"
JSON = ROOT / "data/derived/messages.json"
HITT = (6, 9, 8, 10, 6, 9, 7, 8, 10, 7, 9, 8, 10, 6, 7, 9, 10, 5, 7, 6, 5, 7, 10)
KRYHA = (7, 6, 7, 5, 6, 7, 6, 8, 6, 10, 5, 6, 5, 7, 6, 5, 9)
WORDS = ("SAMPO", "KOLMISILMÄ")
TIMINGS = ("after", "before")
MODES = ("tandem", "shifted", "hitt", "kryha")
MENU = tuple(setting for mode in MODES for setting in product(
    (mode,), WORDS, (1,) if mode == "hitt" else (1, -1), TIMINGS
))
SEED = 20261203224
NULL_COUNT = 39
PREFIX = 24
WIDTH = 83
ALLOWED = frozenset(BASE[:30])


def pin(data):
    return {"bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}


def read_protocol(marker):
    section = NOTE.read_bytes().split(marker, 1)[1]
    return section.split(b"\n## What was run\n", 1)[0].split(b"\n### Follow-up ", 1)[0].strip()


def dump(path, document):
    data = (json.dumps(document, indent=2, ensure_ascii=False) + "\n").encode("utf-8")
    path.write_bytes(data)
    return {"path": str(path.relative_to(ROOT)), **pin(data)}


def inverse_deck(keyword):
    deck = list(dict.fromkeys(BASE.index(char) for char in keyword))
    deck.extend(rank for rank in range(WIDTH) if rank not in deck)
    return {rank: slot for slot, rank in enumerate(deck)}


def trace(steps, length, timing):
    shifts = []
    phase = 0
    for step, _ in zip(cycle(steps), range(length)):
        advance = (phase + step) % WIDTH
        shifts.append(phase if timing == "after" else advance)
        phase = advance
    return shifts


def step_word(mode, sign):
    if mode == "hitt":
        return HITT
    if mode == "kryha":
        return tuple(sign * move for move in KRYHA)
    offset = int(mode == "shifted")
    return tuple(HITT[t % len(HITT)] + sign * KRYHA[(t + offset) % len(KRYHA)]
                 for t in range(lcm(len(HITT), len(KRYHA))))


def decode(raw, setting, chart_ranks):
    mode, keyword, sign, timing = setting
    positions = inverse_deck(keyword)
    shifts = trace(step_word(mode, sign), len(raw) - 1, timing)
    return "".join(BASE[(positions[chart_ranks[value]] - phase) % WIDTH]
                   for value, phase in zip(raw[1:], shifts))


def walk_until_return(h_gear, k_gear, sign):
    """Use explicit wheel counters and modular displacement, without a step word."""
    h_slot = k_slot = phase = 0
    visits = {}
    for t in range(1, WIDTH * len(h_gear) * len(k_gear) + 1):
        phase = (phase + h_gear[h_slot] + sign * k_gear[k_slot]) % WIDTH
        h_slot += 1
        k_slot += 1
        if h_slot == len(h_gear):
            h_slot = 0
        if k_slot == len(k_gear):
            k_slot = 0
        if t in (17, 23, 391):
            visits[t] = [h_slot, k_slot, phase]
        if (h_slot, k_slot, phase) == (0, 0, 0):
            return t, visits
    raise AssertionError("Joint wheel failed to return within algebraic period")


def cycle_controls():
    assert (HITT, KRYHA, BASE) == (independent.HITT, independent.KRYHA, independent.ALPHABET)
    assert (len(HITT), len(KRYHA), sum(KRYHA)) == (23, 17, 111)
    assert gcd(len(HITT), len(KRYHA)) == 1
    joint = lcm(len(HITT), len(KRYHA))
    output = []
    raw_checks = 0
    for mode in MODES:
        for sign in ((1,) if mode == "hitt" else (1, -1)):
            h_weight = int(mode != "kryha")
            k_weight = 0 if mode == "hitt" else sign
            offset = int(mode == "shifted")
            word = step_word(mode, sign)
            raw, cursors = [0], ([(t % 23, (t + offset) % 17) for t in range(2 * joint + 1)])
            for i, j in cursors[:-1]:
                raw.append(raw[-1] + h_weight * HITT[i] + k_weight * KRYHA[j])
            for timing in TIMINGS:
                before = int(timing == "before")
                actual = trace(word, 2 * joint, timing)
                reference = [independent.displacement(t, h_weight, k_weight, k_origin=offset)
                             for t in range(before, 2 * joint + before)]
                assert actual == reference == [value % WIDTH for value in raw[before:2 * joint + before]]
                raw_checks += len(actual)
            if mode != "tandem":
                continue
            period, visits = walk_until_return(HITT, KRYHA, sign)
            drift = 17 * sum(HITT) + sign * 23 * sum(KRYHA)
            assert raw[joint] == sum(word) == drift
            assert period == joint * (WIDTH // gcd(WIDTH, drift))
            assert all(visits[t] == [t % 23, t % 17, raw[t] % WIDTH] for t in visits)
            for divisor in (1, 17, 23):
                assert any((word[t] - word[t % divisor]) % WIDTH for t in range(joint))
            output.append({"sign": sign, "phase_checks": visits, "raw_joint_sum": drift,
                           "joint_drift": drift % WIDTH, "counter_return": joint,
                           "full_joint_return": period})
    return {"hitt_sum": sum(HITT), "kryha_sum": sum(KRYHA), "phase_checks": raw_checks,
            "combined": output}


def row_widths(value_count):
    widths = []
    while value_count > 0:
        count = min(value_count, 20)
        pairs, tail = divmod(count, 2)
        widths.extend((3 * pairs + 2 * tail, 3 * pairs + tail))
        value_count -= count
    return widths


def plant_controls():
    chart = [glyph for glyph in range(125) if glyph % 3 != 1][:WIDTH]
    chart_ranks = {glyph: rank for rank, glyph in enumerate(chart)}
    samples = (
        EN + "WE LEFT A SECOND NOTE IN THE TOOL SHED SO THAT THE NEXT CREW COULD FIND IT. "
        "BY THE TIME WE HAD LOCKED THE DOOR, THE RAIN HAD STOPPED AND THE ROAD WAS OPEN AGAIN. "
        "AFTER LUNCH WE TOOK THE LONG WAY HOME AND CHECKED THE LEVEL AT THE OTHER BRIDGE. " + BASE,
        FI + "JÄTIMME TOISEN VIESTIN VAJAAN, JOTTA SEURAAVA RYHMÄ LÖYTÄISI SEN. "
        "KUN SULJIMME OVEN, SADE OLI JO LAANNUT JA TIE OLI JÄLLEEN AUKI. "
        "LOUNAAN JÄLKEEN PALASIMME KOTIIN PITKÄÄ REITTIÄ JA TARKISTIMME VEDENPINNAN TOISELLA SILLALLA. "
        + BASE,
    )
    cells = wrong = orientation_cells = 0
    partial_controls = 0
    for setting in MENU[:8]:
        for sample in samples:
            assert len(sample) > 391 and set(sample) == set(BASE)
            values = [124] + independent.encode(sample, setting, chart)
            widths = row_widths(len(values))
            rows = rebuild_rows(values, widths)
            row_text = ["".join(map(str, row)) for row in rows]
            extracted = extract_geometry(row_text)
            assert values == extracted and decode(extracted, setting, chart_ranks) == sample
            assert [124] + independent.encode(decode(extracted, setting, chart_ranks), setting, chart) == values
            flipped = row_text.copy()
            flipped[1] = str((int(flipped[1][0]) + 1) % 5) + flipped[1][1:]
            assert extract_geometry(flipped) != values
            for other in MENU:
                if other != setting and (other[0] == "tandem" or other[1] == setting[1]):
                    assert decode(extracted, other, chart_ranks) != sample
                    wrong += 1
            cells += len(sample)
            orientation_cells += 3 * len(extracted)
            partial_controls += int(len(extracted) % 2 == 1)
    assert 0 < partial_controls < 16
    return {"plants": 16, "sample_lengths": list(map(len, samples)), "body_cells": cells,
            "physical_glyphs": orientation_cells, "wrong_settings": wrong,
            "corruption_controls": 16, "plants_with_partial_row_pair": partial_controls}


def score(texts):
    return sum(char in ALLOWED for text in texts for char in text[PREFIX:])


def evaluate(raw_packet, chart, panels=None):
    chart_ranks = {glyph: rank for rank, glyph in enumerate(chart)}
    menu = []
    for setting in MENU:
        texts = [decode(raw, setting, chart_ranks) for raw in raw_packet]
        independent_bodies = [independent.encode(text, setting, chart) for text in texts]
        assert [[raw[0], *encoded] for raw, encoded in zip(raw_packet, independent_bodies)] == raw_packet
        if panels is not None:
            ranks = [[chart_ranks[value] for value in body] for body in independent_bodies]
            physical = verify_replay(ranks, chart, raw_packet, panels)
        menu.append({"setting": setting, "score": score(texts), "texts": texts})
    return menu, physical if panels is not None else None


def menu_maxima(scores):
    return {mode: max(value for value, setting in zip(scores, MENU) if setting[0] == mode)
            for mode in MODES}


def read_inputs():
    csv_bytes, json_bytes = CSV.read_bytes(), JSON.read_bytes()
    _, chart, raw, panels = packet_from_inputs(csv_bytes, json_bytes)
    assert all(a != b for row in raw for a, b in zip(row[1:], row[2:]))
    return chart, raw, panels, {str(path.relative_to(ROOT)): pin(data)
                                 for path, data in ((CSV, csv_bytes), (JSON, json_bytes))}


def run():
    started = utc()
    timer = time.perf_counter()
    protocol = read_protocol(b"## Test as fixed before running\n")
    cycles = cycle_controls()
    plants = plant_controls()
    chart, raw, panels, inputs = read_inputs()
    eyes, physical = evaluate(raw, chart, panels)
    rng = random.Random(SEED)
    nulls, null_info = [], []
    for rep in range(1, NULL_COUNT + 1):
        seed = rng.getrandbits(64)
        shuffled, attempts = shuffle_packet(raw, seed)
        outputs, _ = evaluate(shuffled, chart)
        assert all(Counter(parent) == Counter(child) and parent[:PREFIX + 1] == child[:PREFIX + 1]
                   for parent, child in zip(raw, shuffled))
        changed = sum(a != b for parent, child in zip(raw, shuffled) for a, b in zip(parent, child))
        nulls.append(outputs)
        null_info.append({"replicate": rep, "seed": seed, "body_attempts": attempts, "changed": changed,
                          "scores": [item["score"] for item in outputs]})
    strongest_by_group = {}
    for mode in MODES:
        index, setting_index = max(((i, j) for i in range(len(nulls)) for j, setting in enumerate(MENU)
                                    if setting[0] == mode), key=lambda point: nulls[point[0]][point[1]]["score"])
        strongest_by_group[mode] = {"replicate": index + 1, "setting_index": setting_index + 1,
                                    "score": nulls[index][setting_index]["score"]}
    bulk = dump(GENERATED / "outputs.json", {"eyes": eyes, "nulls": nulls})
    scores = [item["score"] for item in eyes]
    receipt = {"command": "python3 -B scripts/work/W224/screen.py run", "started": started, "ended": utc(),
               "seconds": time.perf_counter() - timer, "protocol": pin(protocol), "inputs": inputs,
               "alphabet": BASE, "chart": chart, "prefix": PREFIX, "prefix_shuffle_master_seed": SEED,
               "hitt": HITT, "kryha": KRYHA, "menu": MENU, "cycles": cycles, "plants": plants,
               "eye_scores": scores, "eye_group_maxima": menu_maxima(scores), "eye_full_menu_max": max(scores),
               "eye_body_replays": len(MENU) * len(raw), "eye_physical": physical,
               "null_body_replays": len(MENU) * len(raw) * len(nulls), "null_packets": null_info,
               "null_group_maxima": [menu_maxima(row["scores"]) for row in null_info],
               "null_full_menu_maxima": [max(row["scores"]) for row in null_info],
               "highest_scoring_nulls": strongest_by_group, "outputs": bulk}
    print(json.dumps(dump(RESULTS / "screen.json", receipt), indent=2))


def show(mode):
    outputs = json.loads((GENERATED / "outputs.json").read_bytes())
    receipt = json.loads((RESULTS / "screen.json").read_bytes())
    choices = [(idx, item) for idx, item in enumerate(outputs["eyes"], 1) if item["setting"][0] == mode]
    strongest = receipt["highest_scoring_nulls"][mode]
    replicate = strongest["replicate"]
    setting_index = strongest["setting_index"]
    choices.append((f"null-{replicate}:{setting_index}", outputs["nulls"][replicate - 1][setting_index - 1]))
    for index, item in choices:
        print(f"\n{index} | {item['setting']} | suffix ordinary cells {item['score']}")
        for name, body in zip(SHORT, item["texts"]):
            print(f"{name}  {body}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("run", *MODES))
    args = parser.parse_args()
    if args.action == "run":
        run()
    else:
        show(args.action)
