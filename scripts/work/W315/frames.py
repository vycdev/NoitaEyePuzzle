"""Build the two fixed-hold tapes and independently replay physical placements."""

import csv
from hashlib import sha256
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[3]
RESULTS = ROOT / "results/work/W315"
BULK = ROOT / "generated/work_W315"
SOURCE = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "scripts/work/W293"))

from framing import (HOLD, FRAME_PIN, csv_frame, json_frame, physical, read_pinned,
                     read_sites, w251)

NAMES = ("E1", "W1", "E2", "W2", "E3", "W3", "E4", "W4", "E5")
LENGTHS = (97, 101, 116, 100, 135, 122, 117, 118, 112)
PARTITION = (2, 2, 2, 2, 2, 35, 37)
PINS = {
    "results/work/W293/decision.json":
        "800a158f32c45bfb5ca30b575d99b95e219d7b3302ab214c5d3a895ffff44211",
    "results/work/W293/relaxations.json":
        "f0dd67433c9a6bda8b5d1df9a50ec5d5ba1e7d8987c3902628f697f3f8b0ab4c",
    "results/work/W271/decision_worker1.json":
        "0b30a024274515a36e377f84077d49acaa87039bf55dfcf96747f105ae29b801",
    "data/derived/messages.json":
        "b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08",
    "data/derived/trigrams.csv":
        "5b29cbef844adecf90b8c77ee9f9a47b125c26d78c91017bce0d432a6d38a466",
}


def digest(raw):
    return sha256(raw).hexdigest()


def demand_digest(times):
    return w251.prior.prior.times_digest(times)


def check_inheritance():
    decision_path, relaxed_path, old_path = list(PINS)[:3]
    decision, relaxed, old = [
        json.loads(read_pinned(ROOT / name, PINS[name]))
        for name in (decision_path, relaxed_path, old_path)
    ]
    if (decision["floor"], decision["length35_marginal_floor"],
            decision["length37_marginal_floor"]) != (49, 20, 19):
        raise ValueError("Wrong W293 floor")
    if any(row["frame_sha256"] != FRAME_PIN for row in (decision, relaxed, old)):
        raise ValueError("Wrong inherited frame")
    for name, pin in decision["local_source_pins"].items():
        read_pinned(ROOT / "scripts/work/W293" / name, pin["sha256"])
    for name, pin in decision["w271_source_sha256"].items():
        read_pinned(ROOT / "scripts/work/W271" / name, pin)
    if old["independent_long_cycle_floors"] != {"35": 19, "37": 19}:
        raise ValueError("Wrong W271 inherited marginal floor")
    if relaxed["survivors"]["enough_distinct_labels"] != 0:
        raise ValueError("Wrong W293 relaxed capacity replay")


def inverse_trace(panels, hold, card_count):
    times = {label: set() for label in range(card_count) if label != hold}
    traces = []
    for panel in panels:
        location = list(range(card_count))
        held_card = hold
        trace = []
        for tick, emitted in enumerate(panel):
            address = location[emitted]
            if address == hold:
                raise ValueError("A suffix selected the held site")
            times[address].add(tick)
            trace.append(address)
            location[held_card], location[emitted] = address, hold
            held_card = emitted
        traces.append(trace)
    return times, traces, panels


def drop_frame(values):
    if values[1] != HOLD:
        raise ValueError("Expected hold 66 at raw index 1")
    return values[2:]


def ninth_frames(raw_json, raw_csv):
    message = json.loads(raw_json)["messages"]["E5"]
    from_rows = list(w251.triangles(message["rows"]))
    if from_rows != message["values"]:
        raise ValueError("E5 JSON triangle reconstruction disagrees")
    from_csv = []
    for row in csv.DictReader(raw_csv.decode().splitlines()):
        if row["message"] == "E5":
            value = int(row["digits_base5"], 5)
            if int(row["index"]) != len(from_csv) or value != int(row["value"]):
                raise ValueError("E5 CSV reconstruction disagrees")
            from_csv.append(value)
    first = [drop_frame(from_rows)]
    second = [drop_frame(from_csv)]
    return (*w251.literal_trace(first, HOLD, 83), first), inverse_trace(second, HOLD, 83)


def combine(first, second):
    old_t, old_s, old_p = first
    new_t, new_s, new_p = second
    return {label: old_t[label] | new_t[label] for label in old_t}, old_s + new_s, old_p + new_p


def eye_frames(ninth=False):
    check_inheritance()
    jpath, cpath = list(PINS)[-2:]
    raw_json, raw_csv = [read_pinned(ROOT / path, PINS[path]) for path in (jpath, cpath)]
    east, west = json_frame(raw_json), csv_frame(raw_csv)
    if (east != west or demand_digest(east[0]) != FRAME_PIN
            or tuple(map(len, east[2])) != LENGTHS[:8]
            or not all(any(tick % 2 for tick in ticks) for ticks in east[0].values())):
        raise ValueError("First-eight frame or two-cycle occupancy premise differs")
    if not ninth:
        return east, west
    last_east, last_west = ninth_frames(raw_json, raw_csv)
    if last_east != last_west or tuple(map(len, last_east[2])) != LENGTHS[8:]:
        raise ValueError("E5 frame differs between reconstructions")
    return combine(east, last_east), combine(west, last_west)


def make_cycles(order, lengths, labels):
    remaining = sorted(set(labels) - set(order))
    short_count = sum(lengths[:-2])
    if len(remaining) != short_count or any(period != 2 for period in lengths[:-2]):
        raise ValueError("Unmatched labels do not fill the short cycles")
    p, q = lengths[-2:]
    if len(order) != p + q:
        raise ValueError("Two long cycles have the wrong size")
    return [remaining[i:i + 2] for i in range(0, short_count, 2)] + [order[:p], order[p:]]


def full_cycles(labels, lengths):
    sequence = sorted(labels)
    return make_cycles(sequence[sum(lengths[:-2]):], lengths, labels)


def placement_report(cycles, first, second, hold=HOLD):
    report = physical(cycles, first, second, list(map(len, cycles)), hold)
    site_sets = [set() for _ in cycles]
    sites = read_sites(cycles, second[1])
    index = {label: i for i, cycle in enumerate(cycles) for label in cycle}
    for panel in sites:
        for site in panel:
            site_sets[index[site]].add(site)
    if list(map(len, site_sets)) != report["site_counts"]:
        raise ValueError("Named and counted physical selector sites differ")
    report["sites"] = [sorted(bank) for bank in site_sets]
    report["total"] = sum(report["site_counts"])
    return report


def transfer_report(cycles, first, second, hold=HOLD):
    old_left, new_left = [(frame[0], frame[1][:-1], frame[2][:-1]) for frame in (first, second)], [
        (frame[0], frame[1][-1:], frame[2][-1:]) for frame in (first, second)
    ]
    bases = placement_report(cycles, *old_left, hold)
    added = placement_report(cycles, *new_left, hold)
    joint = placement_report(cycles, first, second, hold)
    novelty = [sorted(set(last) - set(base))
               for last, base in zip(added["sites"], bases["sites"], strict=True)]
    original = set().union(*map(set, bases["sites"]))
    tape = read_sites(cycles, new_left[1][1])[0]
    known = sum(site in original for site in tape)
    if joint["total"] != bases["total"] + sum(map(len, novelty)):
        raise ValueError("Fixed-placement transfer does not reconcile")
    return {
        "base": bases, "appended": added, "joint": joint, "new_sites": novelty,
        "appended_events_using_old_sites": known, "appended_events_using_new_sites": len(tape) - known,
    }
