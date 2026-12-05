"""Reconstruct the physical row clock and verify it with deck emissions."""

import csv
from hashlib import sha256
from itertools import groupby
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts/work/W293"))

from framing import csv_frame, json_frame, w251

NAMES = ("east1", "west1", "east2", "west2", "east3", "west3", "east4", "west4", "east5")
HOLD = 66
PARTITION = (2, 2, 2, 2, 2, 35, 37)
LAWS = ("full", "clock")
PINS = {
    "data/derived/messages.json":
        "b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08",
    "data/derived/trigrams.csv":
        "5b29cbef844adecf90b8c77ee9f9a47b125c26d78c91017bce0d432a6d38a466",
    "results/work/W315/nine.json":
        "71a2cfe5e36f1da218eea542ddd1b68ec67d5b7f2804653f5347e05b90be8569",
}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def pinned(name):
    raw = (ROOT / name).read_bytes()
    require(sha256(raw).hexdigest() == PINS[name], f"Input pin changed: {name}")
    return raw


def hex_digest(value):
    return sha256(json.dumps(value, separators=(",", ":"), sort_keys=True).encode()).hexdigest()


def wire_from_coordinates(message):
    """Extract native triangle digits directly from the staggered x2 lattice."""
    pupils = {}
    for cell in message["glyphs"]:
        row, x2 = cell["row"], cell["x2"]
        require(x2 == 2 * cell["col"] + row % 2, "Wrong staggered coordinate")
        key = (row // 2, x2 // 6, x2 % 6)
        require(key not in pupils, "Duplicate pupil")
        pupils[key] = (row, cell["col"], cell["orientation"])
    result = []
    for row_pair, column_group in sorted({key[:2] for key in pupils}):
        for kind, offsets in (("up", (0, 2, 1)), ("down", (5, 3, 4))):
            coordinates = [pupils.pop((row_pair, column_group, i), None) for i in offsets]
            if all(p is None for p in coordinates):
                continue
            require(all(p is not None for p in coordinates), "Incomplete geometric cell")
            digits = [p[2] for p in coordinates]
            result.append({
                "index": len(result), "row_pair": row_pair, "type": kind,
                "coordinates": [list(p[:2]) for p in coordinates], "digits": digits,
                "value": int("".join(map(str, digits)), 5),
            })
    require(not pupils and result == message["trigrams"], "Physical coordinates changed")
    return result


def row_wire(records):
    rows = tuple(tuple(record["value"] for record in group)
                 for _, group in groupby(records[2:], key=lambda row: row["row_pair"]))
    require(all(rows), "Empty native retained row")
    return rows


def read_eyes():
    raw_json = pinned("data/derived/messages.json")
    raw_csv = pinned("data/derived/trigrams.csv")
    prior = json.loads(pinned("results/work/W315/nine.json"))
    require((prior["floor"], prior["upper"]) == (57, 61), "Wrong archived W315 bounds")

    messages = json.loads(raw_json)["messages"]
    csv_rows = {name: [] for name in NAMES}
    for record in csv.DictReader(raw_csv.decode().splitlines()):
        group = csv_rows[record["message"]]
        index, pair = int(record["index"]), int(record["row_pair"])
        digits = list(map(int, record["digits_base5"]))
        value = int(record["value"])
        require(index == len(group) and value == int(record["digits_base5"], 5), "CSV encoding")
        group.append(dict(index=index, row_pair=pair, type=record["type"], digits=digits, value=value))

    literal_rows, coordinate_rows, records = [], [], []
    for name in NAMES:
        message = messages[name]
        primary = []
        for pair, start in enumerate(range(0, len(message["rows"]), 2)):
            for value in w251.triangles(message["rows"][start:start + 2]):
                primary.append({"row_pair": pair, "value": value})
        coordinates = wire_from_coordinates(message)
        require(primary == [{key: row[key] for key in ("row_pair", "value")} for row in coordinates],
                f"Row pair reconstructed differently: {name}")
        require([{k: v for k, v in row.items() if k != "coordinates"} for row in coordinates]
                == csv_rows[name], f"CSV physical coordinates differ: {name}")
        glyphs = [row["value"] for row in coordinates]
        require(glyphs == message["values"] and glyphs[1] == HOLD and all(0 <= g < 83 for g in glyphs),
                f"Wrong frame and alphabet: {name}")
        literal_rows.append(row_wire(primary))
        coordinate_rows.append(row_wire(csv_rows[name]))
        records.append(coordinates[2:])
    require(literal_rows == coordinate_rows, "Physical row tapes disagree")

    archived_left = json_frame(raw_json)
    archived_right = csv_frame(raw_csv)
    body = tuple((tuple(g for row in panel for g in row),) for panel in literal_rows)
    body_demands, traces, bad = demand_literal(body, "clock", HOLD, 83)
    require(not bad and archived_left == archived_right
            and archived_left[1] == [[label for label in panel[0]] for panel in traces[:8]]
            and w251.prior.prior.times_digest(body_demands) == prior["demand_sha256"],
            "W315 unchanged body tape did not replay")
    require([sum(map(len, panel)) for panel in literal_rows] == [97, 101, 116, 100, 135, 122, 117, 118, 112],
            "Wrong retained panel lengths")
    return tuple(literal_rows), tuple(coordinate_rows), records


def demand_literal(panels, law, hold, size):
    """The deck is expressed in the coordinates before applying the row phase."""
    demands = {label: set() for label in range(size) if label != hold}
    traces, conflicts = [], []
    for panel_index, panel in enumerate(panels):
        deck = list(range(size))
        panel_trace = []
        for pair, row in enumerate(panel):
            if law == "full":
                deck = list(range(size))
            trace = []
            for tick, card in enumerate(row):
                site = deck.index(card)
                if site == hold:
                    conflicts.append((panel_index, pair, tick, card))
                    break
                demands[site].add(tick)
                trace.append(site)
                deck[hold], deck[site] = deck[site], deck[hold]
            panel_trace.append(tuple(trace))
            if law == "clock" and len(trace) < len(row):
                break
        traces.append(tuple(panel_trace))
    return demands, tuple(traces), conflicts


def demand_inverse(panels, law, hold, size):
    """Independent inversion of the fixed-address exchanges."""
    demands = {label: set() for label in range(size) if label != hold}
    traces, conflicts = [], []
    for panel_index, panel in enumerate(panels):
        locations = list(range(size))
        previous = hold
        panel_trace = []
        for pair, row in enumerate(panel):
            if law == "full":
                locations = list(range(size))
                previous = hold
            trace = []
            for tick, card in enumerate(row):
                if card == previous:
                    conflicts.append((panel_index, pair, tick, card))
                    break
                site = locations[card]
                require(site != hold and locations[previous] == hold, "Hold-card inverse slipped")
                demands[site].add(tick)
                trace.append(site)
                locations[card], locations[previous] = hold, site
                previous = card
            panel_trace.append(tuple(trace))
            if law == "clock" and len(trace) < len(row):
                break
        traces.append(tuple(panel_trace))
    return demands, tuple(traces), conflicts


def selector_tape(cycles, traces):
    placement = {label: (cycle, offset) for cycle in cycles for offset, label in enumerate(cycle)}
    return tuple(tuple(tuple(cycle[(origin + tick) % len(cycle)]
                             for tick, label in enumerate(row)
                             for cycle, origin in (placement[label],))
                       for row in panel) for panel in traces)


def sites_used(tape, cycles):
    used = {value for panel in tape for row in panel for value in row}
    return tuple(len(used.intersection(cycle)) for cycle in cycles)


def permutation(cycles, hold):
    size = 1 + sum(map(len, cycles))
    require(sorted([hold, *[x for cycle in cycles for x in cycle]]) == list(range(size)),
            "Cycles do not partition the deck")
    forward = list(range(size))
    backward = forward[:]
    for cycle in cycles:
        for current, following in zip(cycle, cycle[1:] + cycle[:1], strict=True):
            forward[current] = following
            backward[following] = current
    return forward, backward


def emit(tape, cycles, law, hold):
    """Literal physical deck: gather destinations, then undo row phase at a seam."""
    _, previous = permutation(cycles, hold)
    identity = list(range(len(previous)))
    output = []
    for panel in tape:
        deck = identity[:]
        rows = []
        for pair, selectors in enumerate(panel):
            if law == "full":
                deck = identity[:]
            row = []
            for site in selectors:
                require(site != hold and 0 <= site < len(deck), "Illegal physical selector")
                row.append(deck[site])
                deck[site], deck[hold] = deck[hold], deck[site]
                deck = [deck[j] for j in previous]
            if law == "clock" and pair + 1 < len(panel):
                for cycle in cycles:
                    cards = [deck[site] for site in cycle]
                    for j, site in enumerate(cycle):
                        deck[site] = cards[(j + len(selectors)) % len(cycle)]
            rows.append(tuple(row))
        output.append(tuple(rows))
    return tuple(output)


def invert_physical(wire, cycles, law, hold):
    """Invert with glyph locations and repeated inverse moves at a clock reset."""
    advance, retreat = permutation(cycles, hold)
    identity = list(range(len(advance)))
    output = []
    for panel in wire:
        locations = identity[:]
        held = hold
        rows = []
        for pair, stream in enumerate(panel):
            if law == "full":
                locations, held = identity[:], hold
            row = []
            for glyph in stream:
                address = locations[glyph]
                if address == hold:
                    return None
                row.append(address)
                locations[glyph], locations[held] = hold, address
                locations = [advance[site] for site in locations]
                held = glyph
            if law == "clock" and pair + 1 < len(panel):
                for _ in stream:
                    locations = [retreat[site] for site in locations]
            rows.append(tuple(row))
        output.append(tuple(rows))
    return tuple(output)


def verify_witness(wire, traces, cycles, law, hold, cap):
    selectors = selector_tape(cycles, traces)
    require(emit(selectors, cycles, law, hold) == wire, "Direct emission failed")
    require(invert_physical(wire, cycles, law, hold) == selectors, "Inverse physical replay failed")
    counts = sites_used(selectors, cycles)
    require(sum(counts) <= cap, "Witness exceeds the shared support ceiling")
    return {
        "cycle_orders": cycles, "sites_by_cycle": counts, "total": sum(counts),
        "events": sum(len(row) for panel in wire for row in panel), "selector_sha256": hex_digest(selectors),
    }


def coordinate_replay(records, ciphertext):
    for panel, rows in zip(records, ciphertext, strict=True):
        cells = ((pair, glyph) for pair, row in enumerate(rows) for glyph in row)
        for (pair, glyph), record in zip(cells, panel, strict=True):
            value = int("".join(map(str, record["digits"])), 5)
            require((pair, glyph) == (record["row_pair"], value), "Re-emission disagrees on the lattice")
