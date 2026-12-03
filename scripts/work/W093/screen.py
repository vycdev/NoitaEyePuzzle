"""W093 calibration and physical Eye support census, with explicit access stages."""

import argparse
import csv
import hashlib
from itertools import product
import json
from pathlib import Path
import random
import sys
import time

from phase import bit_search, census, checked_pair, literal_support, period_screen, set_search

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts/work/W062"))
from variable_clock import body_masks, popcount
from finnish_transfer import poem as read_finnish
from phase_lag import (
    BODY_CAP, LENGTHS, N, SIGNS, Unavailable, autokey_encode, chart_book, new_window,
    no_doubles, read_runes, rng_for, utc, verify_body,
)

sys.path.insert(0, str(ROOT / "scripts"))
from corpus import NAMES, triangles

NOTE = ROOT / "notes/work/WORK_W093.md"
OUT = ROOT / "results/work/W093"
PERIODS = range(2, 17)
CAPS = (32, 30, 26)
START = "## Test as fixed before running"
END = "## What was run"
SOURCES = {
    "english": ROOT / "data/reference_texts/kalevala_english_pg5186.txt",
    "finnish": ROOT / "data/reference_texts/kalevala_finnish_pg7000.txt",
}
EYE_JSON = ROOT / "data/derived/messages.json"
EYE_CSV = ROOT / "data/derived/trigrams.csv"


def sha(data):
    return hashlib.sha256(data).hexdigest()


def pins():
    protocol = NOTE.read_text().split(START, 1)[1].split(END, 1)[0].strip()
    scripts = (
        Path(__file__), Path(__file__).with_name("phase.py"),
        ROOT / "scripts/work/W062/variable_clock.py",
        ROOT / "scripts/work/W062/phase_lag.py",
        ROOT / "scripts/work/W062/finnish_transfer.py",
        ROOT / "scripts/work/W044/conditional_lag.py",
        ROOT / "scripts/corpus.py",
    )
    return {
        "protocol_sha256": sha(protocol.encode()),
        "script_sha256": {str(path.relative_to(ROOT)): sha(path.read_bytes()) for path in scripts},
    }


def record(path, data, start, clock):
    data.update(start_utc=start, end_utc=utc(), wall_seconds=time.perf_counter() - clock)
    raw = json.dumps(data, separators=(",", ":"), sort_keys=True) + "\n"
    assert len(raw.encode()) < 2**20
    path.write_text(raw)
    print(path.relative_to(ROOT), data["start_utc"], data["end_utc"],
          round(data["wall_seconds"], 3), flush=True)


def fixture(poems, language, period, number):
    namespace = f"W093-{language}"
    origin_rng = rng_for("origin", period, number, namespace)
    choices = (0,) * len(LENGTHS)
    while not any(choices):
        choices = (0, *(origin_rng.randrange(period) for _ in LENGTHS[1:]))
    arms = ("phase", "feedback")
    charts = {arm: chart_book(arm, period, number, namespace) for arm in arms}
    rng = rng_for("windows", period, number, namespace)
    history_rng = rng_for("history", period, number, namespace)
    packets = {arm: [] for arm in arms}
    rows = {arm: [] for arm in arms}
    forbidden = []
    for index, length in enumerate(LENGTHS):
        used, accepted = set(), []
        pending = list(arms)
        for attempt in range(1, BODY_CAP + 1):
            try:
                window = new_window(poems, tuple(poems), length, forbidden, used, rng)
            except Unavailable:
                for arm in pending:
                    rows[arm].append({"body": index, "status": "source cap", "attempts": attempt - 1})
                pending.clear()
                break
            used.add(window)
            name, low, high = window
            source = poems[name][low:high]
            assert len(source) == length and all(0 <= item < 26 for item in source)
            for arm in pending.copy():
                book = charts[arm]
                if arm == "phase":
                    offset = choices[index]
                    encoded = bytes(book[(t + offset) % period][letter]
                                    for t, letter in enumerate(source))
                    replay_book = book[offset:] + book[:offset]
                    history = ()
                else:
                    history = tuple(history_rng.randrange(N) for _ in range(period))
                    encoded = bytes(autokey_encode(source, book, history))
                    replay_book = book
                if no_doubles(encoded):
                    verify_body(arm, source, encoded, replay_book, period, history)
                    rows[arm].append({"body": index, "status": "complete", "attempts": attempt,
                                      "window": window, "history": history})
                    packets[arm].append(encoded)
                    pending.remove(arm)
                    accepted.append(window)
            if not pending:
                break
        for arm in pending:
            rows[arm].append({"body": index, "status": "encoder cap", "attempts": BODY_CAP})
        forbidden.extend(accepted)
    return packets, choices, rows


def tiny():
    counts = {"exhaustive_cells": 0, "exhaustive_feasible": 0,
              "random_cells": 0, "random_feasible": 0}
    vectors = list(product(range(3), repeat=3))
    rng = random.Random("W093|tiny")

    def grade(packet, period, bounds, key):
        masks = body_masks(packet, period)
        exact_min = min(
            max(literal_support(packet, period, (0, *suffix)))
            for suffix in product(range(period), repeat=len(packet) - 1)
        )
        for bound in bounds:
            primary = bit_search(masks, bound, float("inf"), popcount)
            replay = set_search(packet, period, bound, float("inf"))
            output = checked_pair(packet, period, bound, primary, replay)
            assert output["status"] == ("feasible" if exact_min <= bound else "absent")
            counts[f"{key}_cells"] += 1
            counts[f"{key}_feasible"] += exact_min <= bound

    for first, second in product(vectors, repeat=2):
        for period in (2, 3):
            grade((first, second), period, (1, 2, 3), "exhaustive")
    for period in (2, 3, 4):
        for _ in range(48):
            packet = [tuple(rng.randrange(5) for _ in range(rng.randrange(3, 9))) for _ in range(4)]
            grade(packet, period, (2, 3, 4), "random")
    return counts


def calibration():
    start, clock = utc(), time.perf_counter()
    data = {"pins": pins(), "tiny": tiny(), "pairs": [], "source_sha256": {}}
    plant_pass = 0
    for language, path in SOURCES.items():
        raw = path.read_bytes()
        data["source_sha256"][language] = sha(raw)
        poems = read_runes(raw) if language == "english" else read_finnish(raw)
        assert len(poems) == 50
        for period, number in product((3, 5, 11), (1, 2)):
            packets, origins, proposals = fixture(poems, language, period, number)
            row = {"language": language, "period_or_lag": period, "number": number,
                   "phase_origins": origins, "proposals": proposals, "arms": {}}
            for arm, packet in packets.items():
                detail = row["arms"][arm] = {"complete": len(packet) == len(LENGTHS)}
                if not detail["complete"]:
                    continue
                assert tuple(map(len, packet)) == LENGTHS
                detail["cipher_sha256"] = sha(b"".join(packet))
                membership = []
                for hypothesis in PERIODS:
                    true_phase = arm == "phase" and hypothesis == period
                    results = period_screen(packet, hypothesis, CAPS, body_masks, popcount,
                                            cpu_per_route=45 if true_phase else 1)
                    membership.append({
                        "period": hypothesis,
                        "common_max": max(results["common_support"]),
                        "common": results["common"],
                        "independent": {
                            cap: cell["status"] for cap, cell in results["independent"].items()
                        },
                        "cpu_seconds": results["total_cpu_seconds"],
                    })
                    if true_phase:
                        detail["supplied_support"] = literal_support(packet, period, origins)
                        assert max(detail["supplied_support"]) <= 26
                        detail["true_period"] = results["independent"][26]
                        assert detail["true_period"]["status"] == "feasible"
                        plant_pass += 1
                detail["menu"] = membership
            data["pairs"].append(row)
            print(language, period, number, {arm: len(packet) for arm, packet in packets.items()},
                  flush=True)
    data["phase_passes"] = plant_pass
    record(OUT / "controls.json", data, start, clock)
    assert plant_pass == 12


def load_eyes():
    raw_json = EYE_JSON.read_bytes()
    raw_csv = EYE_CSV.read_bytes()
    messages = json.loads(raw_json)["messages"]
    csv_packets = {name: [] for name in NAMES}
    for row in csv.DictReader(raw_csv.decode().splitlines()):
        values = csv_packets[row["message"]]
        assert int(row["index"]) == len(values)
        label = int(row["value"])
        assert int(row["digits_base5"], 5) == label
        values.append(label)

    assert tuple(messages) == tuple(NAMES)
    packet = []
    for index, name in enumerate(NAMES):
        message = messages[name]
        assert message["engine_id"] == index
        values = message["values"]
        assert [row["value"] for row in triangles(message["rows"])] == values == csv_packets[name]
        assert no_doubles(values) and values[1] == 66
        packet.append(tuple(values[1:]))
    assert tuple(map(len, packet)) == LENGTHS
    assert set().union(*map(set, packet)) == set(SIGNS)
    return tuple(packet), {"messages.json": sha(raw_json), "trigrams.csv": sha(raw_csv)}


def eye():
    start, clock = utc(), time.perf_counter()
    controls = json.loads((OUT / "controls.json").read_text())
    assert controls["phase_passes"] == 12 and controls["pins"] == pins()
    packet, inputs = load_eyes()
    rows = []
    for period in PERIODS:
        row = period_screen(packet, period, CAPS, body_masks, popcount)
        rows.append(row)
        print(period, max(row["common_support"]), {cap: cell["status"]
                                                   for cap, cell in row["independent"].items()},
              round(row["total_cpu_seconds"], 4), flush=True)
    data = {"pins": pins(), "inputs_sha256": inputs, "names": NAMES, "lengths": LENGTHS,
            "rows": rows, "census": census(rows)}
    record(OUT / "eyes.json", data, start, clock)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("calibration", "eyes"))
    stage = parser.parse_args().stage
    if stage == "calibration":
        calibration()
    else:
        eye()


if __name__ == "__main__":
    main()
