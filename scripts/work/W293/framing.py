"""Pin W271's two independent prefixes and reconstruct the fixed suffix tape."""

import csv
from hashlib import sha256
import json
from math import comb
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[3]
OLD = ROOT / "results/work/W271"
BULK = ROOT / "generated/work_W293"
RESULTS = ROOT / "results/work/W293"
sys.path.insert(0, str(ROOT / "scripts/work/W271"))

from continue_audit import check_partial_supports, check_searches, prior
from geometry import HOLD, read_sites, replay_sites, w251
from marginal48 import ranking

PERIOD = 35
CEILING = 19
FRONTIER = list(range(39, 48))
FRAME_PIN = "9c0b2e345cf40919c688488101c7eac41ca8f77cab370a7724e5d612a2697e3e"
RECEIPT_PINS = {
    "center_supports.json": "6b866546775b08cea95cc9a89045347e6cb4cadc23c415127869d8010b1acf49",
    "partial_supports.json": "93555d0035c5696d20a5a199ee3edfcb818ed99c7b60fdcab70658d61dd96cc5",
    "decision_worker1.json": "0b30a024274515a36e377f84077d49acaa87039bf55dfcf96747f105ae29b801",
}
SOURCE_PINS = {
    "partial_supports.py": "924e24b2ebbf03aae03fffb24803a3e54fb8214cb9b4251e45e11a08a0c7073c",
    "partial_supports.cpp": "e08d14fdcce4db43df6abc3669a5be1c162ff1d57ff9ad78e1250919ca556dd4",
    "continue_audit.py": "b15536317edd533522086eae3c1137bd57a00795ef9dd2c387885f32af183d8c",
    "replay48.py": "f74ba745e644a2eda785f6a29875444437c533429f9d488bb40d619f34629274",
}
INHERITED_TERMINALS = {
    (10, 17, 21): (35, 17),
    (10, 18, 20): (35, 18),
    (10, 20, 18): (37, 18),
    (10, 21, 17): (37, 17),
}


def digest(raw):
    return sha256(raw).hexdigest()


def read_pinned(path, pin):
    raw = path.read_bytes()
    if digest(raw) != pin:
        raise ValueError(f"Pin differs for {path.name}")
    return raw


def receipts():
    for name, pin in SOURCE_PINS.items():
        read_pinned(ROOT / "scripts/work/W271" / name, pin)
    center, partial, inherited = (
        json.loads(read_pinned(OLD / name, pin)) for name, pin in RECEIPT_PINS.items()
    )
    for name, pin in inherited["input_receipt_sha256"].items():
        read_pinned(OLD / name, pin)
    if (inherited["decision"] != "FLOOR_48"
            or inherited["open_frontier"] != [[10, 19, 19]]
            or inherited["independent_long_cycle_floors"] != {"35": 19, "37": 19}
            or any(packet["frame_sha256"] != FRAME_PIN for packet in (center, partial, inherited))
            or any((packet["index"], packet["length"], packet["ceiling"], packet["status"])
                   != (2, PERIOD, CEILING, "UNKNOWN") for packet in (center, partial))):
        raise ValueError("Archived decision is outside the frozen continuation")
    allocations = {tuple(row["ceilings"]): row for row in inherited["allocations"]}
    if set(allocations) != set(INHERITED_TERMINALS) | {(10, 19, 19)}:
        raise ValueError("Five inherited allocations differ from the frozen menu")
    for caps, (length, ceiling) in INHERITED_TERMINALS.items():
        row = allocations[caps]
        terminal = row["terminal"]
        if row["status"] != "EXCLUDED_SPLIT" or any(
            key in terminal and terminal[key] != value
            for key, value in (("length", length), ("ceiling", ceiling))
        ):
            raise ValueError("Wrong pinned scope for an inherited exclusion")
    if allocations[(10, 19, 19)]["status"] != "UNKNOWN":
        raise ValueError("Center is not the unique unfinished allocation")
    return center, partial, inherited


def json_frame(raw):
    physical = json.loads(raw)["messages"]
    panels = []
    for name in w251.PANELS:
        message = physical[name]
        rebuilt = list(w251.triangles(message["rows"]))
        if rebuilt != message["values"] or rebuilt[1] != HOLD:
            raise ValueError(f"JSON framing mismatch in {name}")
        panels.append(rebuilt[2:])
    times, traces = w251.literal_trace(panels, HOLD, 83)
    return times, traces, panels


def csv_frame(raw):
    framed = {name: [] for name in w251.PANELS}
    for record in csv.DictReader(raw.decode("utf-8").splitlines()):
        name = record["message"]
        if name not in framed:
            continue
        row = framed[name]
        value = int(record["digits_base5"], 5)
        if int(record["index"]) != len(row) or value != int(record["value"]):
            raise ValueError(f"CSV framing mismatch in {name}")
        row.append(value)
    times = {label: set() for label in range(83) if label != HOLD}
    traces, panels = [], []
    for row in framed.values():
        if row[1] != HOLD:
            raise ValueError("CSV hold differs from the frozen frame")
        panels.append(row[2:])
        address_by_card = list(range(83))
        held = HOLD
        trace = []
        for tick, card in enumerate(panels[-1]):
            address = address_by_card[card]
            if address == HOLD:
                raise ValueError("CSV suffix emitted the fixed hold")
            times[address].add(tick)
            trace.append(address)
            address_by_card[card] = HOLD
            address_by_card[held] = address
            held = card
        traces.append(trace)
    return times, traces, panels


def frames():
    archived = prior.read("prepare")
    pins = archived["frame"]["input_sha256"]
    left = json_frame(read_pinned(w251.JSON_PATH, pins["data/derived/messages.json"]))
    right = csv_frame(read_pinned(w251.CSV_PATH, pins["data/derived/trigrams.csv"]))
    if left != right:
        raise ValueError("Literal and inverse-address demand tapes disagree")
    for times, traces, panels in (left, right):
        if (prior.prior.times_digest(times) != FRAME_PIN
                or {str(label): sorted(ticks) for label, ticks in times.items()} != archived["time_sets"]
                or [len(panel) for panel in panels] != [97, 101, 116, 100, 135, 122, 117, 118]
                or len(times) != 82 or len(traces) != 8
                or not all(any(tick % 2 for tick in ticks) for ticks in times.values())):
            raise ValueError("Pinned frame or two-cycle occupancy premise differs")
    floor = json.loads((ROOT / "results/work/W251/floor_audit.json").read_bytes())
    if floor["status"] != "FLOOR_48" or floor["frame_sha256"] != FRAME_PIN:
        raise ValueError("W251's lower bound is for a different frame")
    return left, right, pins


def pin_prefix(times, center, partial, inherited):
    attempts = [(mode, direction, center[mode]["anchors"], 0)
                for direction, mode in enumerate(("first", "independent"))]
    mutations = []
    check_searches(center, times, attempts, CEILING, PERIOD, mutations)
    audited = check_partial_supports(times, center, partial)
    if (audited != inherited["worker1_cover_audit"]["partial_support_coverage"]
            or audited["remaining_ranks"] != FRONTIER or audited["universal_anchors"] != 48
            or [(row["retained"], row["additional"], row["next_anchor_rank"])
                for row in audited["modes"]] != [(36, 3, 39), (38, 1, 39)]
            or len(mutations) != 3):
        raise ValueError("Archived anchor prefixes or corruption controls differ")
    labels = ranking(times, times, PERIOD)
    literal_order = sorted(times, key=lambda label: (
        -len(set(map(lambda tick: tick % PERIOD, times[label]))), label
    ))
    if (labels != literal_order or labels[39:] != audited["remaining_labels"]
            or comb(len(labels[39:]), PERIOD) != audited["remaining_length35_member_upper_bound"]):
        raise ValueError("Recorded frontier has different label order or membership pool")
    return {
        "labels_in_rank_order": labels,
        "retained": audited["modes"],
        "remaining_ranks": FRONTIER,
        "remaining_labels": audited["remaining_labels"],
        "remaining_member_upper_bound": audited["remaining_length35_member_upper_bound"],
        "archived_rank39_counts_not_reused": [partial[mode]["anchors"][-1]["rejected_supports"]
                                              for mode in ("first", "independent")],
        "corrupt_archived_receipts_rejected": len(mutations),
    }


def physical(cycles, left, right, caps, hold=HOLD):
    """Emit by literal card moves and separately by fixed inverse destinations."""
    _, trace_l, expected_l = left
    _, trace_r, expected_r = right
    sites = read_sites(cycles, trace_r)
    first, width_l = w251.physical_emit(cycles, trace_l, hold, caps, expected_l)
    second, width_r = replay_sites(cycles, sites, hold, caps, expected_r)
    if first != second or width_l != width_r:
        raise ValueError("Full physical emitters disagree")
    return {
        "cycle_orders": cycles,
        "site_counts": width_l,
        "events": sum(map(len, first)),
        "cipher_sha256": digest(json.dumps(first, separators=(",", ":")).encode()),
        "selector_sha256": digest(json.dumps(sites, separators=(",", ":")).encode()),
    }
