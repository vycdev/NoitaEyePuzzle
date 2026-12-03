"""Audit support failures under body omission and separate East/West charts."""

from collections import Counter
import itertools
import json
from pathlib import Path
import time

from phase import bit_search, checked_pair, literal_support, normalize, set_search
from screen import NOTE, OUT, PERIODS, body_masks, load_eyes, popcount, record, sha, utc

ALL = frozenset(range(9))
EAST = tuple(range(0, 9, 2))
WEST = tuple(range(1, 9, 2))
EIGHTS = tuple(itertools.combinations(range(9), 8))
SEVENS = tuple(itertools.combinations(range(9), 7))


def membership(packet, retained, period, bound, deadline, per_route):
    local = [packet[index] for index in retained]
    start = time.process_time()
    masks = body_masks(local, period)
    primary = bit_search(masks, bound, min(deadline, start + per_route), popcount)
    start = time.process_time()
    replay = set_search(local, period, bound, min(deadline, start + per_route))
    return checked_pair(local, period, bound, primary, replay)


def direct(packet, retained, period, bound, deadline):
    result = membership(packet, retained, period, bound, deadline, 0.30)
    return {
        "status": result["status"],
        "route_statuses": (result["bit_search"]["status"], result["set_search"]["status"]),
        "attempts": (result["bit_search"]["attempts"], result["set_search"]["attempts"]),
        "witness": next(iter(result["witnesses"]), None),
        "method": "two searches",
    }


def restrict(packet, subset, period, bound, superset, origins):
    offsets = dict(zip(superset, origins))
    restricted = normalize([offsets[index] for index in subset], period)
    supports = literal_support([packet[index] for index in subset], period, restricted)
    assert max(supports) <= bound
    return {"origins": restricted, "support": supports}


def grade(packet, period):
    start = time.process_time()
    deadline = start + 20
    geography = {}
    for cap, group in itertools.product((30, 32), (EAST, WEST)):
        geography[f"{cap}/{'E' if group == EAST else 'W'}"] = direct(packet, group, period, cap,
                                                                   deadline)
    eights = {subset: direct(packet, subset, period, 32, deadline) for subset in EIGHTS}
    sevens = {}
    for subset in SEVENS:
        parents = [parent for parent, result in eights.items()
                   if result["status"] == "feasible" and set(subset).issubset(parent)]
        if parents:
            parent = parents[0]
            witness = restrict(packet, subset, period, 32, parent, eights[parent]["witness"]["origins"])
            sevens[subset] = {"status": "feasible", "method": "witness restriction",
                              "parent": parent, "witness": witness}
        else:
            sevens[subset] = direct(packet, subset, period, 32, deadline)
    for subset, result in eights.items():
        children = [child for child, lower in sevens.items()
                    if lower["status"] == "absent" and set(child).issubset(subset)]
        if children:
            assert result["status"] != "feasible"
            if result["status"] == "unknown":
                result.update(status="absent", method="absent subset", child=children[0])
    rows = []
    for subset, result in (list(eights.items()) + list(sevens.items())):
        omitted = tuple(sorted(ALL.difference(subset)))
        rows.append({"omitted": omitted, **result})
    return {"period": period, "subsets": rows, "geography": geography,
            "cpu_seconds": time.process_time() - start}


def controls():
    qualified = []
    for period, distinct in itertools.product((3, 5, 11), ((8,), (7, 8), WEST)):
        packet = tuple(tuple((row + phase + index) % 32 + 32 * (index in distinct)
                             for row in range(32) for phase in range(period))
                       for index in range(9))
        expected = 0
        for group in (tuple(range(9)), *EIGHTS, *SEVENS, EAST, WEST):
            mixed = bool(set(group).intersection(distinct)) and bool(set(group).difference(distinct))
            target = "absent" if mixed else "feasible"
            result = membership(packet, group, period, 32, float("inf"), float("inf"))
            assert result["status"] == target
            expected += 1
        joined = grade(packet, period)
        for row in joined["subsets"]:
            retained = ALL.difference(row["omitted"])
            mixed = retained.intersection(distinct) and retained.difference(distinct)
            assert row["status"] == ("absent" if mixed else "feasible")
        for label, group in (("32/E", EAST), ("32/W", WEST)):
            mixed = set(group).intersection(distinct) and set(group).difference(distinct)
            assert joined["geography"][label]["status"] == ("absent" if mixed else "feasible")
        qualified.append({"period": period, "separate": distinct, "direct_checks": expected})
    return qualified


def main():
    start, clock = utc(), time.perf_counter()
    section = NOTE.read_text().split("### Follow-up B — Dependence on pooling bodies\n", 1)[1]
    protocol = section.split("\n### Follow-up", 1)[0].strip()
    calibration = controls()
    baseline = json.loads((OUT / "eyes.json").read_text())
    packet, inputs = load_eyes()
    assert baseline["inputs_sha256"] == inputs
    rows = []
    for period in PERIODS:
        row = grade(packet, period)
        rows.append(row)
        counts = Counter((len(cell["omitted"]), cell["status"]) for cell in row["subsets"])
        print(period, dict(counts), {k: v["status"] for k, v in row["geography"].items()},
              round(row["cpu_seconds"], 3), flush=True)
    data = {"inputs_sha256": inputs, "controls": calibration, "rows": rows,
            "protocol_sha256": sha(protocol.encode()),
            "script_sha256": sha(Path(__file__).read_bytes())}
    record(OUT / "pooling.json", data, start, clock)


if __name__ == "__main__":
    main()
