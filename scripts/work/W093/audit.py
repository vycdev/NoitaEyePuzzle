"""Recheck W093's physical framing, support witnesses and certificate receipts."""

from collections import Counter
import csv
import json
from pathlib import Path
import time

from frontier import protocol
from matched_replay import eligible
from screen import EYE_CSV, EYE_JSON, NOTE, OUT, ROOT, NAMES, pins, record, sha, utc


STAGES = {
    "controls": "screen.py",
    "eyes": "screen.py",
    "pooling": "pooling.py",
    "extension": "frontier.py",
    "minimum": "minimum.py",
    "rotor": "rotor.py",
    "two_books": "two_books.py",
    "packed": "packed.py",
    "matched_null": "matched_null.py",
    "omission": "bundled.py",
    "block_null": "block_null.py",
    "chart_count": "chart_count.py",
    "block_extension": "block_extension.py",
    "matched_replay": "matched_replay.py",
    "clocks": "clocks.py",
}


def source():
    csv_text = EYE_CSV.read_bytes()
    json_text = EYE_JSON.read_bytes()
    stored = json.loads(json_text)["messages"]
    flat = list(csv.DictReader(csv_text.decode().splitlines()))
    packets = []
    position = 0
    for name in NAMES:
        body = stored[name]
        rows = [list(map(int, row)) for row in body["rendered_stream"].rstrip("5").split("5")]
        assert rows == body["rows"]
        sequence, used = [], set()
        for index, cell in enumerate(body["trigrams"]):
            observed = flat[position]
            position += 1
            r, c = cell["coordinates"][0]
            if cell["type"] == "up":
                assert cell["coordinates"] == [[r, c], [r, c + 1], [r + 1, c]]
                assert r % 2 == 0 and c % 3 == 0
            else:
                assert cell["type"] == "down"
                assert cell["coordinates"] == [[r, c], [r, c - 1], [r - 1, c]]
                assert r % 2 == 1 and c % 3 == 2
            assert observed["message"] == name and int(observed["index"]) == index
            coords = [tuple(coord) for coord in cell["coordinates"]]
            assert not used.intersection(coords)
            used.update(coords)
            digits = "".join(str(rows[y][x]) for y, x in coords)
            assert digits == observed["digits_base5"] == "".join(map(str, cell["digits"]))
            value = int(digits, 5)
            assert value == int(observed["value"]) == cell["value"]
            sequence.append(value)
        assert len(used) == sum(map(len, rows))
        assert sequence == body["values"]
        packets.append(sequence[1:])
    assert position == len(flat) == 1036
    assert sum(map(len, packets)) == 1027
    return packets, {"messages.json": sha(json_text), "trigrams.csv": sha(csv_text)}


def support(packet, period, origins):
    assert len(packet) == len(origins) and origins[0] == 0
    assert all(0 <= offset < period for offset in origins)
    return [len({glyph for body, offset in zip(packet, origins)
                 for glyph in body[(phase - offset) % period::period]})
            for phase in range(period)]


def witness(packet, period, details, bound=None):
    observed = support(packet, period, details["origins"])
    assert details["support"] == observed
    if bound is not None:
        assert max(observed) <= bound


def main():
    start, clock = utc(), time.perf_counter()
    packet, inputs = source()
    files = {name: OUT / f"{name}.json" for name in STAGES}
    receipts = {name: json.loads(path.read_text()) for name, path in files.items()}
    for name, value in receipts.items():
        path = ROOT / "scripts/work/W093" / STAGES[name]
        if "script_sha256" in value:
            assert value["script_sha256"] == sha(path.read_bytes())
        if "inputs_sha256" in value:
            assert value["inputs_sha256"] == inputs
    assert receipts["eyes"]["pins"] == receipts["controls"]["pins"] == pins()
    followups = dict(zip("ACDEFGHIJKLM", ("extension", "minimum", "rotor", "two_books",
                                          "packed", "matched_null", "omission", "block_null",
                                          "chart_count", "block_extension", "matched_replay", "clocks")))
    for name, stage in followups.items():
        assert receipts[stage]["protocol_sha256"] == protocol(name)
    section = NOTE.read_text().split("### Follow-up B — Dependence on pooling bodies\n", 1)[1]
    assert receipts["pooling"]["protocol_sha256"] == sha(
        section.split("\n### Follow-up", 1)[0].strip().encode()
    )

    checks = Counter()
    for row in receipts["eyes"]["rows"]:
        period = row["period"]
        assert row["common_support"] == support(packet, period, [0] * len(packet))
        assert set(row["common"].values()) == {"absent"}
        for cell in row["independent"].values():
            assert cell["status"] == cell["bit_search"]["status"] == cell["set_search"]["status"] == "absent"
            checks["baseline_independent_absences"] += 1

    for name in ("extension", "minimum", "packed"):
        for row in receipts[name]["rows"]:
            period = row["period"]
            witness(packet, period, row["witness"], row.get("upper"))
            checks["optimum_upper_witnesses"] += 1
            for cap, grade in row.get("decisions", {}).items():
                if grade == "feasible":
                    assert max(row["witness"]["support"]) <= int(cap)
                    checks["feasible_long_period_cells"] += 1
    previous_long = {row["period"]: row for row in receipts["extension"]["rows"]}
    for row in receipts["packed"]["rows"]:
        prior = previous_long[row["period"]]
        for cap, status in row["decisions"].items():
            if prior["decisions"][cap] != "unknown":
                assert prior["decisions"][cap] == status
            elif status == "absent":
                certificates = [cell for bound, cell in row["trials"].items()
                                if int(bound) >= int(cap) and cell["status"] == "absent"]
                assert any(len(cell["prior_absences"]) + sum(
                    route["status"] == "absent" for route in cell["routes"]
                ) >= 2 for cell in certificates)
                checks["packed_long_absences"] += 1
    minimum = {row["period"]: row for row in receipts["minimum"]["rows"]}
    for period, row in minimum.items():
        lower = row["lower"]
        inherited = row.get("lower_inherited_from")
        if inherited is not None:
            assert inherited % period == 0 and minimum[inherited]["lower"] >= lower
        elif lower > 33:
            assert row["trials"][str(lower - 1)]["status"] == "absent"

    for row in receipts["two_books"]["rows"]:
        for cap, cell in row["cells"].items():
            if cell["status"] != "feasible":
                assert cell["status"] != "absent" or cell["partition_counts"].get("absent") == 255
                continue
            assert sorted(index for detail in cell["witness"] for index in detail["members"]) == list(range(9))
            for detail in cell["witness"]:
                witness([packet[index] for index in detail["members"]], row["period"], detail, int(cap))
                checks["partition_witnesses"] += 1
    for row in receipts["pooling"]["rows"]:
        for cap_side, cell in row["geography"].items():
            cap, side = cap_side.split("/")
            if cell["status"] == "feasible":
                subset = packet[::2] if side == "E" else packet[1::2]
                witness(subset, row["period"], cell["witness"], int(cap))
                checks["geographic_witnesses"] += 1
    for row in receipts["omission"]["rows"]:
        for cell in row["cells"].values():
            if cell["status"] == "feasible":
                detail = cell["witness"]
                witness([packet[index] for index in detail["retained"]], row["period"], detail, 32)
                checks["omission_witnesses"] += 1
            if cell["status"] == "absent":
                if "lower_certificate" in cell:
                    assert row["cells"][str(cell["lower_certificate"])]["status"] == "absent"
                else:
                    assert [route["status"] for route in cell["routes"]] == ["absent", "absent"]
                checks["omission_absences"] += 1
    for row in receipts["chart_count"]["rows"]:
        for cap, cell in row["cells"].items():
            if cell["upper"] > 9:
                assert not cell["witnesses"]
                if cell["lower"] > 9:
                    assert any(max(support([body], row["period"], [0])) > int(cap) for body in packet)
                continue
            assert cell["upper"] == len(cell["witnesses"])
            assert sorted(index for detail in cell["witnesses"] for index in detail["members"]) == list(range(9))
            for detail in cell["witnesses"]:
                witness([packet[index] for index in detail["members"]], row["period"], detail, int(cap))
                checks["chart_count_witnesses"] += 1
    for row in receipts["clocks"]["rows"]:
        for cell in row["cells"].values():
            for detail in cell["trials"]:
                witness(packet, row["period"], detail, detail["maximum"])
                checks["clock_policy_trials"] += 1

    for key in ("matched_null", "block_null", "block_extension"):
        info = receipts[key]
        tally = Counter(row["status"] for row in info["cells"])
        assert tally == Counter(info["counts"]) and len(info["cells"]) + 1 == info["tail_denominator"]
        assert info["whole_menu_tail_numerators"] == [1 + tally["absent"],
                                                       len(info["cells"]) + 1 - tally["feasible"]]
    assert [row["packet_sha256"] for row in receipts["block_null"]["cells"]] == [
        row["packet_sha256"] for row in receipts["block_extension"]["cells"]
    ]
    replay = receipts["matched_replay"]
    eligible_packets = [row for row in receipts["matched_null"]["cells"] if eligible(row)]
    assert replay["candidate_count"] == len(eligible_packets)
    for row, previous in zip(replay["checks"], eligible_packets):
        assert row["number"] == previous["number"] and row["packet_sha256"] == previous["packet_sha256"]
    assert replay["certified"] == sum(row["route"]["status"] == "absent" for row in replay["checks"])
    assert replay["certified_inclusive_tail_numerators"] == [1 + replay["certified"], 200]
    use_short = {row["period"]: row["combined_cpu_seconds"] for row in receipts["chart_count"]["rows"]}
    use_long = {row["period"]: row["combined_cpu_seconds"] for row in receipts["clocks"]["rows"]}
    assert max([*use_short.values(), *use_long.values()]) < 90

    sizes = {name: path.stat().st_size for name, path in files.items()}
    assert max(sizes.values()) < 2**20 and sum(sizes.values()) < 5 * 2**20
    record(OUT / "audit.json", {"inputs_sha256": inputs, "checks": dict(checks), "sizes": sizes,
                                "period_cpu_seconds": {**use_short, **use_long},
                                "script_sha256": sha(Path(__file__).read_bytes())}, start, clock)


if __name__ == "__main__":
    main()
