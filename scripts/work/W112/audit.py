"""Verify the stored capacity witnesses and the task's compact receipts."""

from collections import Counter
import csv
import json
from pathlib import Path
import time

from run import NAMES, OUT, ROOT, cpu, pins, receipt, sha, utc
from shorter import PRIMARY_EYE_RUNS, prior_budget


def canonical_csv():
    bodies = {name: [] for name in NAMES}
    pairs = {name: [] for name in NAMES}
    with (ROOT / "data/derived/trigrams.csv").open(newline="", encoding="utf-8") as file:
        for cell in csv.DictReader(file):
            name, number = cell["message"], int(cell["index"])
            assert number == len(bodies[name])
            value = int(cell["digits_base5"], 5)
            assert value == int(cell["value"])
            bodies[name].append(value)
            pairs[name].append(int(cell["row_pair"]))
    packet = [values[1:] for values in bodies.values()]
    seams = [tuple(i - 1 for i in range(1, len(row)) if row[i - 1] != row[i])
             for row in pairs.values()]
    return packet, seams


def phase_slices(packet, period, origins, seams):
    support = [set() for _ in range(period)]
    assert len(packet) == len(origins) == len(seams) and origins[0] == 0
    for body, origin, seam in zip(packet, origins, seams):
        assert 0 <= origin < period and 0 <= seam < len(body)
        for phase in range(period):
            if seam:
                prefix, suffix = body[:seam], body[seam:]
                support[phase].update(prefix[(phase - origin) % period::period])
                support[phase].update(suffix[(phase - origin + 1 - seam) % period::period])
            else:
                support[phase].update(body[(phase - origin) % period::period])
    return [sorted(lane) for lane in support]


def assert_witness(packet, period, origins, seams, sets, cap):
    computed = phase_slices(packet, period, origins, seams)
    assert computed == sets and max(map(len, computed)) <= cap


def audit_controls(data):
    base = data["controls"]["full_size"]
    done = data["completion"]["synthetic"]
    checks = Counter()
    assert len(base) == len(done) == 16
    assert len({row["packet_sha256"] for row in base}) == 16
    for start, finish in zip(base, done):
        assert start["packet_sha256"] == finish["case"]["packet_sha256"]
        counts = Counter((body["body"], seam, row["status"]) for body in start["bodies"]
                         for seam, row in zip(body["seams"], body["cells"]))
        for body in finish["replays"]:
            assert not body["unknown"]
            for record in body["completed"]:
                assert counts.pop((body["body"], record["seam"], "unknown")) == 1
                counts[body["body"], record["seam"], record["status"]] += 1
        outcome = Counter()
        for (_, _, status), value in counts.items():
            outcome[status] += value
        assert sum(outcome.values()) == 34 and not outcome["unknown"]
        if start["arm"] == "plant":
            seam = start["generating_option"][0]
            assert counts[start["affected"], seam, "feasible"] == 1
        checks[start["arm"], "packets_compatible"] += outcome["feasible"] > 0
        checks[start["arm"], "seams_compatible"] += outcome["feasible"]
    return {f"{arm}_{metric}": count for (arm, metric), count in checks.items()}


def audit_eyes(data, packet, seams):
    primary = data["eyes"]["cells"]
    for row in primary:
        assert tuple(row["seams"]) == seams[row["body"]]
        assert all(cell["status"] == "absent" for cap in ("at_32", "at_30") for cell in row[cap])
        assert all(route["stats"]["leaves"] == 0 for route in row["routes_32"].values())

    omission_count = 0
    for row in data["omissions"]["subsets"]:
        result = row["verdict"]
        if result["status"] == "feasible":
            retained = [body for i, body in enumerate(packet) if i not in row["omitted"]]
            assert_witness(retained, row["period"], result["origins"], [0] * len(retained),
                           result["phase_sets"], row["cap"])
            omission_count += 1
    checks = {"omission_witnesses": omission_count}

    frontier_count = 0
    exact = {}
    for row in data["frontier"]["rows"]:
        options = [*row["scouts"], row["witness"]]
        for result in options:
            cuts = [0] * len(packet)
            cuts[result["body"]] = result["option"][0]
            assert_witness(packet, row["period"], result["origins"], cuts, result["phase_sets"],
                           result["maximum"])
            frontier_count += 1
        if row["lower"] == row["upper"]:
            exact[f'{row["period"]}_{row["law"]}'] = row["upper"]
    for replay in data["boundary"]["frontier_replays"]:
        assert replay["certified"] and replay["trial"]["status"] == "absent"
        exact[f'16_{replay["law"]}'] = replay["cap"] + 1
    checks.update(frontier_witnesses=frontier_count, exact_minimum=exact)

    adjacent = Counter()
    for row in data["boundary"]["nearby"]:
        for cell in row["cells"]:
            result = cell["result"]
            assert cell["physical_seam"] in seams[row["body"]]
            assert cell["position"] - cell["physical_seam"] == cell["relative_to_seam"]
            status = result["status"]
            if status == "unknown":
                supplement = data["completion"]["nearby_replay"]
                assert row["body"] == supplement["body"] and cell["position"] in supplement["positions"]
                assert supplement["certified"] and supplement["replay"]["status"] == "absent"
                status = "absent"
            if status == "feasible":
                cuts = [0] * len(packet)
                cuts[row["body"]] = cell["position"]
                assert_witness(packet, 16, result["origins"], cuts, result["phase_sets"], 40)
            adjacent[cell["relative_to_seam"], status] += 1
    checks["nearby"] = {f"{offset}_{state}": value for (offset, state), value in adjacent.items()}

    for row in data["multi"]["triples"]:
        assert row["outcome"]["status"] == "absent"
    assert len(data["multi"]["triples"]) == 336
    assert data["shorter"]["third_order"]["status"] == "absent"
    for row in data["shorter"]["direct"]:
        assert row["outcome"]["status"] == "absent"
    assert all(row["status"] == "absent" for row in data["shorter"]["transfers"])

    absent = set()
    for row in data["extended"]["rows"]:
        if row["status"] == "absent":
            absent.add((row["period"], row["cap"]))
        groups = [group["outcome"] for group in row["groups"]]
        candidates = [group["witness"] for group in groups if group["status"] == "feasible"]
        if "witness" in row:
            candidates.append(row["witness"])
        for candidate in candidates:
            assert sum(seam != 0 for seam in candidate["seams"]) == 1
            assert all(not seam or seam in physical for seam, physical in zip(candidate["seams"], seams))
            assert_witness(packet, row["period"], candidate["origins"], candidate["seams"],
                           candidate["phase_sets"], row["cap"])
    for row in data["long_bounds"]["lower_edge_replays"]:
        if row["outcome"]["status"] == "absent":
            absent.add((row["period"], row["cap"]))
    witnessed = {cap: [] for cap in (30, 32)}
    for row in data["long_bounds"]["archive_upper_checks"]:
        period = row["period"]
        maxima = []
        for body, positions in enumerate(seams):
            for position in positions:
                cuts = [0] * len(packet)
                cuts[body] = position
                maxima.append(max(map(len, phase_slices(packet, period, row["archived_origins"], cuts))))
        assert maxima == row["per_seam_maxima"]
        candidates = [row["supplied_origin_best"]]
        if "scout_best" in row:
            candidates.append(row["scout_best"])
        for item in candidates:
            cuts = [0] * len(packet)
            cuts[item["body"]] = item["option"][0]
            assert cuts[item["body"]] in seams[item["body"]]
            assert_witness(packet, period, item["origins"], cuts, item["phase_sets"], item["maximum"])
            for cap in witnessed:
                if item["maximum"] <= cap:
                    witnessed[cap].append(period)
    first = {}
    for cap, upper in data["long_bounds"]["first_witness"].items():
        cap = int(cap)
        lower = next(p for p in range(17, upper + 1) if (p, cap) not in absent)
        assert upper == min(witnessed[cap]) or upper == data["extended"]["first_witness_period"].get(str(cap))
        first[cap] = {"first_witness": upper, "lower": lower}
    checks["extension"] = first
    return checks


def main():
    start = utc(), time.perf_counter(), cpu()
    names = ("controls", *PRIMARY_EYE_RUNS, "shorter", "extended", "long_bounds")
    data = {name: json.loads((OUT / f"{name}.json").read_text()) for name in names}
    assert data["eyes"]["pins"] == data["controls"]["pins"] == pins()
    eye = cpu()
    used, inputs = prior_budget((*PRIMARY_EYE_RUNS, "shorter", "extended", "long_bounds"))
    assert all(sha((ROOT / path).read_bytes()) == digest for path, digest in inputs.items())
    packet, seams = canonical_csv()
    assert len(packet) == 9 and sum(map(len, packet)) == 1027 and sum(map(len, seams)) == 34
    result = audit_eyes(data, packet, seams)
    controls = audit_controls(data)
    sizes = {name: (OUT / f"{name}.json").stat().st_size for name in names}
    used += cpu() - eye
    assert used < 900 and max(sizes.values()) < 2**20 and sum(sizes.values()) < 5 * 2**20
    print(result, controls, "Eye CPU seconds", round(used, 3), flush=True)
    receipt("audit.json", start, {"witness_checks": result, "control_checks": controls,
                                 "preaudit_receipt_bytes": sizes, "total_eye_cpu_seconds": used,
                                 "input_sha256": inputs, "script_sha256": sha(Path(__file__).read_bytes())})


if __name__ == "__main__":
    main()
