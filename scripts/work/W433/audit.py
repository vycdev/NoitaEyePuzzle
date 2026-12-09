"""Audit the recorded physical witnesses, rank comparison, and synthetic tables."""

from collections import Counter, defaultdict
import csv
import hashlib
import json
import random
from time import perf_counter, process_time

from run import CARRIERS, PANELS, P, PREFIX, RESULTS, SEED, corpus, save, utc


def read(name):
    return json.loads((RESULTS / name).read_text())


def independent_evidence(data, rows, carriers):
    total = 0
    if isinstance(data, dict):
        if "from_coordinates" in data:
            panel = data["panel"]
            raw_position = data["body_index"] + 1
            for i, side in enumerate(("from", "to")):
                coordinates = data[f"{side}_coordinates"]
                digits = [rows[panel][r][c] for r, c in coordinates]
                value = int("".join(map(str, digits)), 5)
                assert digits == data[f"{side}_digits"]
                assert value == data[side] == carriers[panel][raw_position + i]
            return 1
        for row in data.values():
            total += independent_evidence(row, rows, carriers)
    elif isinstance(data, list):
        for row in data:
            total += independent_evidence(row, rows, carriers)
    return total


def min_span_counter(packet, trim, width):
    used = defaultdict(set)
    for body in packet:
        for i in range(trim + 1, len(body)):
            a, b = body[i - 1:i + 1]
            used[(b - a) % P].add(a)
    counts = {}
    for d, group in used.items():
        minimum = min(1 + max((s - start) % P for s in group) for start in group)
        counts[d] = minimum
    return sorted(d for d, minimum in counts.items() if minimum > width)


def independent_null(eye, comparisons, packet):
    run = random.Random(SEED + 1)
    screens = [eye["cells"]]
    cells = {key: (int(key.startswith("trimmed")), int(key[-2:])) for key in eye["cells"]}
    for index, row in enumerate(comparisons["histogram"]):
        draw = []
        for body, attempts in zip(packet, row["attempts"]):
            shuffle = body[PREFIX:-1]
            for i in range(1, attempts + 1):
                run.shuffle(shuffle)
                trial = body[:PREFIX] + shuffle + body[-1:]
                valid = not any(x == y for x, y in zip(trial[:-1], trial[1:]))
                assert valid == (i == attempts)
            draw.append(trial)
        assert hashlib.sha256(b"\xff".join(map(bytes, draw))).hexdigest() == row["sha256"]
        assert len(row["cells"]) == len(cells) and index < 39
        for key, (trim, width) in cells.items():
            assert row["cells"][key]["empty_d"] == min_span_counter(draw, trim, width)
        screens.append(row["cells"])
    for key, (trim, width) in cells.items():
        assert eye["cells"][key]["empty_d"] == min_span_counter(packet, trim, width)

    ranks = [dict.fromkeys(cells) for _ in screens]
    for key in cells:
        col = [len(cells_i[key]["empty_d"]) for cells_i in screens]
        count = Counter(col)
        cum = 0
        for k in sorted(count):
            cum += count[k]
            count[k] = cum
        for row, value in zip(ranks, col):
            row[key] = count[value]
    ranked = [min(values.values()) for values in ranks]
    observed = {"ranks_eye": ranks[0], "adjusted_tail_numerator": sum(x <= ranked[0] for x in ranked),
                "denominator": len(ranked)}
    assert observed == comparisons["menu_rank"]
    return observed


def reencrypt(inverse, bodies, trim, width):
    jumps = dict(zip(inverse, range(P)))
    assert len(inverse) == len(jumps) == P and set(jumps) == set(range(P))
    assert len({(d - v) % P for d, v in enumerate(inverse)}) == P
    transitions = 0
    for body in bodies:
        state = body[trim]
        for output in body[trim + 1:]:
            b = (inverse[(output - state) % P] + state) % P
            assert b < width
            state = (state + jumps[(b - state) % P]) % P
            assert state == output
            transitions += 1
    return transitions


def synthetic_replay(plants):
    replayed = Counter()
    for plant in plants["positive_cases"]:
        packet, theta = plant["packet"], plant["theta"]
        inv = [theta.index(value) for value in range(P)]
        for row in plant["cells"].values():
            assert row["exact_status"] in ("SAT", "UNSAT", "UNKNOWN")
        for label, row in plant["cells"].items():
            trim, width = int(label.startswith("trimmed")), int(label[-2:])
            if row["supplied_completion_checked"]:
                replayed["supplied_table_transitions"] += reencrypt(inv, packet, trim, width)
                replayed["supplied_cells"] += 1
            if row["exact_status"] == "SAT":
                replayed["discovered_table_transitions"] += reencrypt(row["completion"], packet, trim, width)
                replayed["discovered_cells"] += 1
            if row["exact_status"] == "UNKNOWN":
                narrow = plant["cells"][label[:-2] + "27"]
                assert width == 29 and narrow["exact_status"] == "SAT"
                replayed["nested_table_transitions"] += reencrypt(narrow["completion"], packet, trim, width)
                replayed["nested_cells"] += 1
            if row["exact_status"] == "UNSAT":
                assert row["empty_d"]
                assert min_span_counter(packet, trim, width) == row["empty_d"]
                replayed["empty_cells"] += 1
    return dict(replayed)


def main():
    start, wall, cpu = utc(), perf_counter(), process_time()
    aliases = dict(zip(corpus.NAMES, PANELS))
    carrier = {p: [] for p in PANELS}
    with CARRIERS[1].open(newline="", encoding="utf-8") as file:
        for row in csv.DictReader(file):
            this = carrier[aliases[row["message"]]]
            assert len(this) == int(row["index"])
            value = int(row["digits_base5"], 5)
            assert int(row["value"]) == value
            this.append(value)
    packet = [carrier[p][1:] for p in PANELS]
    data = json.loads(CARRIERS[0].read_text())["messages"]
    physical = {name: data[full]["rows"] for full, name in aliases.items()}
    coords = {}
    for filename in ("eye.json", "palette.json", "panels.json", "opening.json", "chart_faults.json"):
        coords[filename] = independent_evidence(read(filename), physical, carrier)
    rank = independent_null(read("eye.json"), read("controls.json"), packet)
    checked = synthetic_replay(read("plants.json"))
    assert checked["nested_cells"] == 16 and checked["supplied_cells"] == 48
    save("audit.json", {"recorded_physical_edges_checked": coords, "synthetic": checked,
                        "independent_histogram_rank": rank, "start": start, "end": utc(),
                        "seconds": perf_counter() - wall, "cpu_seconds": process_time() - cpu})
    print(coords, checked, rank)


if __name__ == "__main__":
    main()
