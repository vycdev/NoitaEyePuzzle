"""Screen the ten fixed W340 settings after qualifying the public and planted examples."""

import argparse
import csv
import hashlib
import json
import random
import subprocess
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path
from typing import NamedTuple

import replay

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts"))
from corpus import NAMES, triangles
from latin_homophonic_search import constrained_shuffle

BULK = ROOT / "generated/work_W340"
RESULTS = ROOT / "results/work/W340"
NOTE = ROOT / "notes/work/WORK_W340.md"
CSV = ROOT / "data/derived/trigrams.csv"
JSON = ROOT / "data/derived/messages.json"
PRIOR = ROOT / "results/developer_prior_puzzles_20261025/CONTROLS.json"
PUBLIC = BULK / "cessation_public.txt"
PINS = "110011110100111100101001010110"
HEAD = "ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ "
ALPHABET = (HEAD + "".join(chr(i) for i in range(32, 127) if chr(i) not in HEAD))[:83]
MASTER = 20261203340
NULL_COUNT = 39
PREFIX = 24
ARMS = ("histogram", "euler")


class Setting(NamedTuple):
    route: str
    bits: str
    shared: bool
    start: int

    def label(self):
        state = "shared" if self.shared else "separate"
        lead = "retained" if self.start == 1 else "external"
        return f"{self.route}/{state}/{lead}"


MENU = tuple(Setting(route, bits, shared, start)
             for route, bits in (("printed", PINS), ("reversed", PINS[::-1]))
             for shared in (False, True) for start in (1, 2)) + (
    Setting("alternating", "01", False, 1),
    Setting("alternating", "01", False, 2),
)

PLANT_TEXT = (
    "THE ENGINEER OPENED THE SMALL SLUICE BEFORE DAWN. BY NOON THE RIVER HAD FALLEN "
    "ENOUGH FOR THE CHILDREN TO CROSS THE BRIDGE ON FOOT.",
    "KUN TUULI TYYNTYI, KALASTAJA TYÖNSI VENEENSÄ VETEEN. HÄN NÄKI RANNALLA "
    "KAKSI LASTA, JOTKA ODOTTIVAT LAUTTAA.",
    "WE LEFT THE LIBRARY AFTER THE LAST BELL AND FOLLOWED THE FOOTPATH HOME. "
    "THERE WAS STILL ENOUGH LIGHT TO READ THE NAMES ON THE OLD GATE.",
    "KIRJASTON OVI SULJETTIIN ILLALLA. LAHJAN TUONUT NAINEN JÄTTI KIRJEEN "
    "PORTAALLE JA PYYSI VAHTIMESTARIA KERTOMAAN SIITÄ AAMULLA.",
    "THE WALK TO THE STATION TOOK TWICE AS LONG IN THE RAIN. AT THE FAR END "
    "OF THE STREET WE STOPPED TO BUY BREAD FOR THE MORNING.",
    "KUN YÖJUNA SAAPUI, ASEMALLA OLI VAIN YKSI VALO. MATKUSTAJAT SIIRTYIVÄT "
    "KATOKSEN ALLE, KOSKA SATOI LUNTA.",
    "ON THE OTHER SIDE OF THE VALLEY A LIGHT WAS STILL BURNING. THE FARMER "
    "CALLED HIS DOG AND CLOSED THE DOOR AFTER THE LAST GUEST.",
    "AAMUN KOITTAESSA RANNALTA KUULUI YKSI HUILUN SÄVEL. KALASTAJA LASKI "
    "AIROT VETEEN JA SUUNTASI KOHTI SAARTA.",
    "THE RIVER ROSE BEFORE SUNRISE.",
)


def utc():
    return subprocess.check_output(["date", "-u", "+%Y-%m-%dT%H:%M:%SZ"], text=True).strip()


def pin(path):
    data = path.read_bytes()
    return {
        "path": str(path.relative_to(ROOT)),
        "bytes": len(data),
        "sha256": hashlib.sha256(data).hexdigest(),
    }


def save(path, data):
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return pin(path)


def decrypt(values, setting, chart):
    assert values[1] == 66
    previous = [0, 0]
    clocks = [0, 0]
    plain = []
    for t, glyph in enumerate(values[setting.start:]):
        rail = int(setting.bits[t % len(setting.bits)])
        history = 0 if setting.shared else rail
        rank = chart[glyph]
        plain.append(ALPHABET[(rank - previous[history] - (1 + 2 * rail) * clocks[rail]) % 83])
        clocks[rail] += 1
        previous[history] = rank
    return "".join(plain)


def source_control():
    old = json.loads(PRIOR.read_text(encoding="utf-8"))
    assert old["status"] == "PASS"
    assert (old["printed_key_bits"], old["effective_key"], old["effective_key_bits"]) == (31, PINS, 30)
    assert (old["published_events"], old["published_bits"], old["max_zero_based_key_index"]) == (482, 456, 29)
    assert old["published_text_exact"] and old["published_numeric_reencryption_exact"]
    if not PUBLIC.is_file():
        return {"receipt": pin(PRIOR), "fresh_replay": "public export unavailable"}
    source = PUBLIC.read_text(encoding="utf-8")
    printed = source.split("* key=")[1].splitlines()[0].strip()
    assert len(printed) == 31 and printed[:-1] == PINS
    actual = source.split("Full (Merged messages + pillar message)")[-1].split("Split Runs")[0].strip()
    assert len(actual) == 482 and actual[0] == "2" and set(actual) == set("012345")
    corrected = "3" + actual[1:]
    positions = [0] * len(PINS)
    emitted = []
    reencoded = []
    for run in corrected.split("0"):
        distance = 0
        prior = -1
        for token in run:
            distance += int(token)
            at = distance - 1
            assert 0 <= at < len(PINS)
            positions[at] += 1
            bit = PINS[at]
            emitted.append(bit)
            nearest = PINS.index(bit, prior + 1)
            reencoded.append(str(nearest - prior))
            prior = nearest
        reencoded.append("0")
    assert "".join(reencoded[:-1]) == corrected
    assert all(positions)
    binary = "".join(emitted)
    phrase = int(binary, base=2).to_bytes(57, "big").decode("ascii")
    assert len(binary) == 456 and len(phrase) == 57
    assert phrase == "SEEKING TRUTH, THE WISE FIND INSTEAD ITS PROFOUND ABSENCE"
    return {
        "receipt": pin(PRIOR), "fresh_replay": "pass", "source": pin(PUBLIC),
        "printed_schedule": printed, "effective_schedule": PINS,
        "decoded_bytes": len(phrase), "events": len(corrected),
        "emissions_by_index": positions, "non_emitting_resets": corrected.count("0"),
        "min_max_consumed_index": [0, 29], "first_symbol_correction": [2, 3],
    }


def csv_values(path):
    data = {name: [] for name in NAMES}
    with path.open(newline="", encoding="utf-8") as file:
        for item in csv.DictReader(file):
            seq = data[item["message"]]
            assert int(item["index"]) == len(seq)
            seq.append(int(item["value"]))
    return data


def plant_shape(length):
    # Full chunks of eight triangles and a first chunk of seven exercise
    # transitions across odd row-pair sizes without resetting the route.
    rows = []
    chunk = 7
    while length:
        size = min(length, chunk)
        width = 3 * (size // 2)
        rows.extend(([0] * (width + 2 * (size % 2)), [0] * (width + size % 2)))
        length -= size
        chunk = 8
    return rows


def synthetic_rows(packet):
    panels = {}
    csv_path = BULK / "plant_trigrams.csv"
    with csv_path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file, lineterminator="\n")
        writer.writerow(("message", "index", "row_pair", "type", "digits_base5", "value"))
        for name, values in packet.items():
            rows = plant_shape(len(values))
            for value, item in zip(values, triangles(rows)):
                for (row, col), digit in zip(item["coordinates"], replay.digits_for(value)):
                    rows[row][col] = digit
            items = triangles(rows)
            for item in items:
                writer.writerow((name, item["index"], item["row_pair"], item["type"],
                                 "".join(map(str, item["digits"])), item["value"]))
            panels[name] = {
                "rows": rows,
                "rendered_stream": "".join("".join(map(str, row)) + "5" for row in rows),
                "values": values,
                "trigrams": items,
                "glyphs": [
                    {"row": row, "col": col, "x2": 2 * col + row % 2, "orientation": value}
                    for row, digits in enumerate(rows) for col, value in enumerate(digits)
                ],
            }
    return replay.verify_input(csv_path, panels, NAMES)


def iterative_encode(text, setting, chart, header):
    """Direct plant encoder separate from the cumulative-sum replay."""
    last = [0, 0]
    count = [0, 0]
    output = list(header)
    for i, char in enumerate(text, start=setting.start):
        j = int(setting.bits[(i - setting.start) % len(setting.bits)])
        h = 0 if setting.shared else j
        last[h] = (ALPHABET.index(char) + last[h] + (1 + 2 * j) * count[j]) % 83
        output.append(chart[last[h]])
        count[j] += 1
    return output


def checked_decode(raw, layout, setting, chart, lookup):
    decoded = decrypt(raw, setting, lookup)
    encoded = replay.encode(decoded, setting.bits, setting.shared, setting.start,
                            chart, ALPHABET, raw[:setting.start])
    assert encoded == raw, setting.label()
    assert not replay.mismatches(encoded, layout), setting.label()
    return decoded


def plant_controls():
    chart = [*range(8, 66, 2), 66, *range(67, 120)]
    lookup = {value: rank for rank, value in enumerate(chart)}
    assert len(chart) == len(set(ALPHABET)) == 83 and chart[29] == 66
    trials = []
    for setting in MENU:
        text = list(PLANT_TEXT)
        if setting.route == "alternating":
            text[-1] = "WE." if setting.start == 2 else "WE"
        else:
            text[-1] += " " * (31 - (setting.start == 1) - len(text[-1]))
        if setting.start == 1:
            text = [" " + body for body in text]
        assert len(text[-1]) == len(setting.bits) + 1
        assert min(map(len, text[:-1])) > 2 * len(setting.bits)
        packet = {}
        gapped = [0, 0]
        negative_steps = 0
        for i, (name, plain) in enumerate(zip(NAMES, text)):
            header = [i] if setting.start == 1 else [i, 66]
            packet[name] = iterative_encode(plain, setting, chart, header)
            lanes = replay.rail_indices(len(plain), setting.bits)
            assert sorted(lanes[0] + lanes[1]) == list(range(len(plain)))
            for j, indices in enumerate(lanes):
                gapped[j] += sum(b > a + 1 for a, b in zip(indices, indices[1:]))
            histories = (range(len(plain)),) if setting.shared else lanes
            ranks = [lookup[g] for g in packet[name][setting.start:]]
            negative_steps += sum(ranks[b] < ranks[a] for rail in histories
                                  for a, b in zip(rail, rail[1:]))
        assert all(gapped) and negative_steps
        layout = synthetic_rows(packet)
        decoded = [checked_decode(packet[n], layout[n], setting, chart, lookup) for n in NAMES]
        assert decoded == text
        unchanged = [decrypt(packet[n].copy(), setting, lookup) for n in NAMES]
        assert unchanged == decoded
        changed_counts = {}
        for other in MENU:
            if other == setting:
                continue
            other_text = [decrypt(packet[n], other, lookup) for n in NAMES]
            count = sum(x != y for x, y in zip(other_text, text))
            assert count, (setting.label(), other.label())
            changed_counts[other.label()] = count
        altered = packet[NAMES[0]].copy()
        i = setting.start + 8
        altered[i] = chart[(lookup[altered[i]] + 1) % 83]
        altered_rows = replay.rendered_rows(altered, layout[NAMES[0]])
        altered_layout = replay.physical_layout(altered_rows)
        changed = checked_decode(altered, altered_layout, setting, chart, lookup)
        assert changed != text[0]
        assert replay.mismatches(altered, layout[NAMES[0]])
        trials.append({
            "setting": setting.label(), "bodies_exact": len(decoded), "lengths": list(map(len, text)),
            "rails_on_short_body": list(map(len, replay.rail_indices(len(text[-1]), setting.bits))),
            "gapped_transitions_by_rail": gapped, "negative_rank_steps": negative_steps,
            "wrong_setting_changed_bodies": changed_counts, "mutated_physical_rejected": True,
            "same_input_verified": True,
        })
    return trials


def euler_walk(original, rng):
    outgoing = defaultdict(list)
    for u, v in zip(original, original[1:]):
        outgoing[u].append(v)
    for queue in outgoing.values():
        rng.shuffle(queue)
    walk, reverse = [original[0]], []
    while walk:
        current = walk[-1]
        if outgoing[current]:
            walk.append(outgoing[current].pop())
        else:
            reverse.append(walk.pop())
    return reverse[::-1]


def null_packet(raw, arm, rng):
    seeds = []
    for _ in range(100):
        seeds.append(rng.getrandbits(64))
        if arm == "histogram":
            tails, tries = constrained_shuffle([body[2:] for body in raw.values()], seeds[-1])
            if any(tail[0] == 66 for tail in tails):
                continue
            trial = {n: raw[n][:2] + tail for n, tail in zip(NAMES, tails)}
        else:
            engine = random.Random(seeds[-1])
            trial = {n: raw[n][:PREFIX] + euler_walk(raw[n][PREFIX:], engine) for n in NAMES}
            tries = None
        changed = []
        for n in NAMES:
            old, new = raw[n], trial[n]
            assert len(old) == len(new) and new[:2] == old[:2] and Counter(new) == Counter(old)
            assert all(a != b for a, b in zip(new[1:], new[2:]))
            if arm == "euler":
                assert new[:PREFIX+1] == old[:PREFIX+1] and new[-1] == old[-1]
                assert Counter(zip(new[1:], new[2:])) == Counter(zip(old[1:], old[2:]))
            changed.append(sum(x != y for x, y in zip(old, new)))
        if sum(changed):
            return trial, {"seeds": seeds, "histogram_attempts": tries, "changed_cells": changed}
    raise RuntimeError(f"No non-identity {arm} control in the fixed 100 packet attempts")


def run_menu(raw, layouts, chart, lookup):
    return [
        {n: checked_decode(raw[n], layouts[n], setting, chart, lookup) for n in NAMES}
        for setting in MENU
    ]


def density(texts):
    return sum(c in HEAD for body in texts.values() for c in body)


def read_eye():
    raw = csv_values(CSV)
    messages = json.loads(JSON.read_text(encoding="utf-8"))["messages"]
    layouts = replay.verify_input(CSV, messages, NAMES)
    assert len(raw) == 9 and all(raw[n][1] == 66 for n in NAMES)
    assert all(a != b for seq in raw.values() for a, b in zip(seq[1:], seq[2:]))
    chart = sorted({glyph for seq in raw.values() for glyph in seq[1:]})
    assert len(chart) == 83 and len(set(ALPHABET)) == 83
    return raw, layouts, chart


def run():
    started = utc()
    begin = time.perf_counter()
    code = [pin(ROOT / "scripts/work/W340" / name) for name in ("trial.py", "replay.py")]
    protocol = NOTE.read_text(encoding="utf-8").split("## Test as fixed before running")[1]
    protocol = protocol.split("## What was run")[0].strip()
    protocol_hash = hashlib.sha256(protocol.encode("utf-8")).hexdigest()
    source = source_control()
    plants = plant_controls()
    controls_done = utc()
    raw, layouts, chart = read_eye()
    lookup = {value: rank for rank, value in enumerate(chart)}
    eye = run_menu(raw, layouts, chart, lookup)
    assert eye == run_menu({n: seq.copy() for n, seq in raw.items()}, layouts, chart, lookup)
    rng = random.Random(MASTER)
    nulls = {}
    null_metadata = {}
    selections = {}
    for arm in ARMS:
        packets, metadata = [], []
        for case in range(1, NULL_COUNT + 1):
            nulls_raw, info = null_packet(raw, arm, rng)
            nulls_layout = {n: replay.physical_layout(replay.rendered_rows(nulls_raw[n], layouts[n]))
                            for n in NAMES}
            decoded = run_menu(nulls_raw, nulls_layout, chart, lookup)
            packets.append(decoded)
            metadata.append({"case": case, **info, "density_counts": list(map(density, decoded))})
        nulls[arm] = packets
        null_metadata[arm] = metadata
        selections[arm] = [
            [row["case"] for row in sorted(metadata, key=lambda row: (-row["density_counts"][idx], row["case"]))[:2]]
            for idx in range(len(MENU))
        ]
    output = save(BULK / "outputs.json", {"eye": eye, "nulls": nulls})
    report = {
        "started_utc": started, "controls_qualified_utc": controls_done, "finished_utc": utc(),
        "wall_seconds": time.perf_counter() - begin, "python": sys.version.split()[0],
        "command": "python3 -B scripts/work/W340/trial.py run",
        "protocol_sha256": protocol_hash, "code": code, "inputs": [pin(CSV), pin(JSON)],
        "source_check": source, "plants": plants, "chart": chart, "alphabet": ALPHABET,
        "menu": [{"label": s.label(), **s._asdict()} for s in MENU],
        "raw_lengths": {n: len(raw[n]) for n in NAMES},
        "frame_values": {n: raw[n][0] for n in NAMES},
        "native_pupil_count": 3 * sum(map(len, raw.values())),
        "eye_replayed": len(MENU) * len(NAMES), "eye_identity_repeat": True,
        "eye_density": list(map(density, eye)), "master_seed": MASTER,
        "null_receipts": null_metadata, "null_read_selections": selections,
        "null_replayed": len(ARMS) * NULL_COUNT * len(MENU) * len(NAMES),
        "bulk": output,
    }
    save(RESULTS / "trial.json", report)
    print(json.dumps({key: report[key] for key in ("started_utc", "controls_qualified_utc", "finished_utc",
                     "wall_seconds", "eye_replayed", "null_replayed", "eye_density", "null_read_selections")}))


def show(arm, first, last):
    data = json.loads((BULK / "outputs.json").read_text(encoding="utf-8"))
    receipt = json.loads((RESULTS / "trial.json").read_text(encoding="utf-8"))
    for idx in range(first - 1, last):
        print(f"\n{idx + 1}. {MENU[idx].label()}")
        if arm == "eye":
            packets = [(0, data["eye"][idx])]
        else:
            cases = receipt["null_read_selections"][arm][idx]
            packets = [(c, data["nulls"][arm][c - 1][idx]) for c in cases]
        for case, rows in packets:
            if case:
                print(f"{arm} packet {case}")
            for name, body in rows.items():
                print(f"{name:5} |{body}|")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("controls", "run", "eye", *ARMS))
    parser.add_argument("first", nargs="?", type=int, default=1)
    parser.add_argument("last", nargs="?", type=int, default=len(MENU))
    args = parser.parse_args()
    if args.mode == "controls":
        print(json.dumps({"public": source_control(), "plants": plant_controls()}))
    elif args.mode == "run":
        run()
    else:
        show(args.mode, args.first, args.last)
