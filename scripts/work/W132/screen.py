"""Reconstruct the passage maps and run W132's fixed controls and topology test."""

import argparse
from collections import defaultdict
import csv
import hashlib
from itertools import combinations, permutations, product
import json
from pathlib import Path
import random
import re
import resource
import subprocess
import sys
from time import process_time

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "W106"))
from run import DOMAIN_SIZES, load_maps, pair_certificate, planted, utc, verify_witness

GENERATED = Path("generated/work_W132")
RESULTS = Path("results/work/W132")
ATLAS = Path("notes/EYE_PASSAGE_CONTEXT_ATLAS_20261029.md")
CSV = Path("data/derived/trigrams.csv")
MESSAGES = Path("data/derived/messages.json")
LOWER = Path("results/work/W106/lower15_wide_eye.json")
TOTAL_LIMIT = 2400
ROWS_RE = re.compile(
    r"^\| P(\d{2}) \| ([EW]\d) \[(\d+),(\d+)\) / ([EW]\d) \[(\d+),(\d+)\)"
)
NAMES = ("east1", "west1", "east2", "west2", "east3", "west3", "east4", "west4", "east5")


def digest_path(path):
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def usage():
    children = resource.getrusage(resource.RUSAGE_CHILDREN)
    return process_time() + children.ru_utime + children.ru_stime


def write_json(name, data):
    path = RESULTS / f"{name}.json"
    temporary = path.with_suffix(".json.tmp")
    temporary.write_text(json.dumps(data, indent=2, sort_keys=True) + "\n")
    temporary.replace(path)


def graph(rows):
    return tuple(
        (row, column)
        for row in range(rows)
        for column in range(rows, 2 * rows + 1)
        if column != rows + 1 + row
    )


def orient(arrows, choice):
    return tuple((y, x) for x, y in arrows) if choice & 1 else arrows


def edge_placement(rows, count, anchor, columns):
    locations = [(rows, anchor)] + [(rows + 1 + i, col) for i, col in enumerate(columns)]
    pairs = [(-1, -1)] * count
    for column, choices in locations:
        for row, choice in enumerate(choices):
            if choice < 0:
                continue
            index = choice // 2
            assert pairs[index] == (-1, -1)
            pairs[index] = (column, row) if choice & 1 else (row, column)
    return pairs


def re_gauge(charts):
    colors = {value: label for label, value in enumerate(charts[0])}
    return [[colors[value] for value in chart] for chart in charts]


def replay(size, rows, maps, outcome, transposed=False, proper=False):
    pairs = edge_placement(rows, len(maps), outcome["anchor"], outcome["columns"])
    charts = outcome["charts"]
    if transposed:
        mirror = [rows + 1 + row for row in range(rows)] + list(range(rows + 1))
        charts = [charts[mirror[i]] for i in range(len(charts))]
    assert charts[rows] == list(range(size))
    witness = {"pairs": pairs, "charts": re_gauge(charts)}
    edges = tuple(edge for edge in graph(rows) if not proper or edge != (0, 6))
    return verify_witness(size, rows, rows + 1, edges, maps, witness)


def canonical_column(rows, witness):
    by_row = {}
    for map_id, (a, b) in enumerate(witness["pairs"]):
        if a == rows:
            by_row[b] = 2 * map_id + 1
        elif b == rows:
            by_row[a] = 2 * map_id
    assert set(by_row) == set(range(rows))
    return sorted(by_row.values())


def eye_maps():
    csv_text = CSV.read_text()
    json_text = MESSAGES.read_text()
    atlas_text = ATLAS.read_text()
    values = {name: [] for name in NAMES}
    for row in csv.DictReader(csv_text.splitlines()):
        message, index, value = row["message"], int(row["index"]), int(row["value"])
        assert index == len(values[message])
        assert int(row["digits_base5"], 5) == value
        values[message].append(value)
    messages = json.loads(json_text)["messages"]
    assert sorted(messages, key=lambda name: messages[name]["engine_id"]) == list(NAMES)
    assert all(values[name] == messages[name]["values"] for name in NAMES)
    assert set().union(*map(set, values.values())) == set(range(83))

    def name(short):
        return ("east" if short[0] == "E" else "west") + short[1:]

    maps, windows = [], []
    for line in atlas_text.splitlines():
        match = ROWS_RE.match(line)
        if not match:
            continue
        passage, a, lo, hi, b, start, stop = match.groups()
        assert int(passage) == len(maps) + 1
        assert NAMES.index(name(a)) < NAMES.index(name(b))
        x = values[name(a)][int(lo) + 1:int(hi) + 1]
        y = values[name(b)][int(start) + 1:int(stop) + 1]
        assert len(x) == len(y) == int(hi) - int(lo) == int(stop) - int(start)
        assert all((u == v) == (s == t) for (u, s), (v, t) in combinations(zip(x, y), 2))
        rows = tuple(sorted(set(zip(x, y))))
        assert len(dict(rows)) == len({v for _, v in rows}) == len(rows)
        maps.append(rows)
        windows.append({"id": int(passage), "source": [a, int(lo), int(hi)],
                        "target": [b, int(start), int(stop)], "arrows": len(rows)})
    baseline, hashes = load_maps()
    assert maps == baseline
    assert tuple(map(len, maps)) == DOMAIN_SIZES
    return maps, {
        "inputs_sha256": {str(CSV): digest_path(CSV), str(MESSAGES): digest_path(MESSAGES),
                          str(ATLAS): digest_path(ATLAS), **hashes},
        "trigrams": sum(map(len, values.values())),
        "message_lengths": {name: len(row) for name, row in values.items()},
        "aligned_pairs": sum(item["source"][2] - item["source"][1] for item in windows),
        "distinct_arrows": sum(map(len, maps)),
        "windows": windows,
    }


def collisions(size, rows, maps, result):
    witness = result.get("collision")
    if not witness:
        return 0
    slots = [(0, witness["anchor"]), *[(i + 1, col) for i, col in witness["columns"]]]
    arrows = set()
    for col, assignments in slots:
        for row, choice in enumerate(assignments):
            if choice < 0:
                continue
            for x, y in orient(maps[choice // 2], choice):
                a, b = (rows + 1 + row, x), (col, y)
                arrows.update(((a, b), (b, a)))
    vertices = list(map(tuple, witness["vertices"]))
    assert all(0 <= label < size for _, label in vertices)
    assert vertices[0][0] == vertices[-1][0] and vertices[0][1] != vertices[-1][1]
    assert all((a, b) in arrows for a, b in zip(vertices, vertices[1:]))
    return len(vertices) - 1


def packet(size, rows, maps, cpu, anchor=None, fixed=None):
    lines = [f"{size} {rows} {len(maps)} {cpu:.6f} {int(anchor is not None)} {int(fixed is not None)}"]
    for arrows in maps:
        lines.append(str(len(arrows)))
        lines.extend(f"{x} {y}" for x, y in arrows)
    if anchor is not None:
        lines.append(" ".join(map(str, anchor)))
    if fixed is not None:
        lines.extend(" ".join(str(choice) for choice in col if choice >= 0) for col in fixed)
    return "\n".join(lines) + "\n"


def native(mode, name, size, rows, maps, cpu, anchor=None, fixed=None, proper=False):
    coverage = GENERATED / f"{name}.jsonl"
    catalog = GENERATED / f"{name}.catalog"
    arguments = [str(GENERATED / mode)]
    if mode == "separator":
        arguments.append(str(catalog))
    arguments.append(str(coverage))
    if proper:
        assert mode == "separator"
        arguments.append("--proper")
    started = usage()
    output = subprocess.run(arguments, text=True, capture_output=True, check=True,
                            timeout=2 * cpu + 30,
                            input=packet(size, rows, maps, cpu, anchor, fixed))
    result = json.loads(output.stdout)
    result["measured_cpu_s"] = usage() - started
    if coverage.exists():
        result["coverage_sha256"] = digest_path(coverage)
        result["coverage_bytes"] = coverage.stat().st_size
    if result["status"] == "SAT":
        result["inverse_replay"] = replay(size, rows, maps, result, mode == "walk", proper)
    if mode == "walk":
        result["collision_path_edges_replayed"] = collisions(size, rows, maps, result)
    return result


def read_coverage(name):
    with (GENERATED / f"{name}.jsonl").open() as stream:
        return [json.loads(line) for line in stream]


def verify_catalog(name, size, rows, maps):
    # W106 consumes an older packet format with maps == slots.
    data = f"{size} {rows} {rows + 1} {len(maps)} 0 0\n"
    data += "0 0\n" * len(maps)
    for arrows in maps:
        data += str(len(arrows)) + "\n"
        data += "".join(f"{x} {y}\n" for x, y in arrows)
    result = subprocess.run([str(GENERATED / "cycle_audit"), str(GENERATED / f"{name}.catalog")],
                            input=data, text=True, check=True, capture_output=True, timeout=30)
    return json.loads(result.stdout)


def walk_is_injective(arrows):
    adjacency = defaultdict(set)
    for a, b in arrows:
        adjacency[a].add(b)
        adjacency[b].add(a)
    pending = set(adjacency)
    while pending:
        source = pending.pop()
        found = {source[0]}
        layer = [source]
        while layer:
            fresh = set().union(*(adjacency[v] for v in layer)) & pending
            for vertex in fresh:
                if vertex[0] in found:
                    return False
                found.add(vertex[0])
            pending.difference_update(fresh)
            layer = fresh
    return True


def literal_edges(rows, maps, assignments):
    for column, choices in assignments:
        for row, choice in enumerate(choices):
            if choice < 0:
                continue
            for x, y in orient(maps[choice // 2], choice):
                yield (row, x), (column, y)


def tiny_support(rows, maps, anchor, missing, fixed=None):
    used = {value // 2 for value in anchor}
    available = [i for i in range(len(maps)) if i not in used]
    active = [i for i in range(rows) if i != missing]
    choices = (fixed,) if fixed is not None else (
        tuple(2 * index + flip for index, flip in zip(ids, flips))
        for ids in permutations(available, rows - 1)
        for flips in product(range(2), repeat=rows - 1)
    )
    supports = []
    for short in choices:
        column = list(short)
        column.insert(missing, -1)
        assignments = [(rows, anchor), (rows + 1 + missing, column)]
        if not walk_is_injective(literal_edges(rows, maps, assignments)):
            continue
        code = 0
        for choice in column + [-1] * (4 - rows):
            code = 37 * code + choice + 1
        supports.append(code)
    return sorted(supports)


def tiny_chart_oracle(rows, maps, anchor, fixed=None):
    """Enumerate choices of labeled charts and match available map IDs directly."""
    colors = tuple(permutations(range(3)))
    identity = tuple(range(3))
    directed = [orient(arrows, bit) for arrows in maps for bit in (0, 1)]
    used = {i // 2 for i in anchor}
    opening = [[p for p in colors if all(p[x] == identity[y] for x, y in directed[choice])]
               for choice in anchor]

    def assign(charts, missing, reserved):
        if missing == rows:
            return True
        active = [i for i in range(rows) if i != missing]
        for col in colors:
            options = []
            for row in active:
                candidates = [fixed[missing][row]] if fixed is not None else range(len(directed))
                options.append({
                    j // 2 for j in candidates
                    if j // 2 not in reserved and all(charts[row][x] == col[y] for x, y in directed[j])
                })
            for maps_here in product(*options):
                if len(set(maps_here)) == len(active) and assign(charts, missing + 1, reserved.union(maps_here)):
                    return True
        return False

    return any(assign(charts, 0, used) for charts in product(*opening))


def tiny_compare(label, maps, anchor, fixed=None, global_orbits=False):
    primary = native("separator", label, 3, 3, maps, 5, anchor, fixed)
    mirror = native("walk", label + "_mirror", 3, 3, maps, 5, anchor, fixed)
    compare = {tuple(row["anchor"]): row for row in read_coverage(label + "_mirror")}
    originals = read_coverage(label)
    if global_orbits:
        validate_orbits(originals, primary, len(maps), 3, True)
        validate_orbits(list(compare.values()), mirror, len(maps), 3, False)
        explicit_count = sum(tiny_chart_oracle(3, maps, row) for row in full_anchors(len(maps), 3))
        assert (primary["status"] == "SAT") == (explicit_count > 0)
    else:
        explicit_count = int(tiny_chart_oracle(3, maps, anchor, fixed))
    assert primary["status"] == mirror["status"] == ("SAT" if explicit_count else "EXHAUSTED")
    checked = 0
    for original in originals:
        current = tuple(original["anchor"])
        if current not in compare:
            continue  # Both enumerations stop at the first positive.
        for missing in range(3):
            limited = None if fixed is None else [c for c in fixed[missing] if c >= 0]
            direct = tiny_support(3, maps, current, missing, limited)
            assert direct == sorted(original["exact_support"][missing])
            assert direct == sorted(compare[current]["exact_support"][missing])
            checked += len(direct)
    return {"case": label, "primary": primary, "transposed": mirror,
            "explicit_feasible_anchors": explicit_count, "exact_retained_supports_checked": checked}


def control_plant(size, rows, sizes, seed, decoys):
    maps, witness = planted(size, rows, rows + 1, graph(rows), sizes, seed)
    rng = random.Random(seed ^ 5963)
    records = list(zip(maps, witness["pairs"]))
    for length in decoys:
        left = rng.sample(range(size), length)
        right = rng.sample(range(size), length)
        records.append((tuple(sorted(zip(left, right))), (-1, -1)))
    rng.shuffle(records)
    packets, pairs = map(list, zip(*records))
    witness["pairs"] = pairs
    replayed = verify_witness(size, rows, rows + 1, graph(rows), packets, witness)
    return packets, canonical_column(rows, witness), replayed


def full_anchors(count, rows):
    for ids in combinations(range(count), rows):
        for flips in product(range(2), repeat=rows):
            yield tuple(2 * i + flip for i, flip in zip(ids, flips))


def run_controls():
    started = usage()
    tiny = []
    for seed in range(132101, 132107):
        rng = random.Random(seed)
        maps = [tuple(enumerate(rng.sample(range(3), 3))) for _ in range(11)]
        anchor = sorted(2 * index + rng.randrange(2) for index in rng.sample(range(11), 3))
        tiny.append(tiny_compare(f"tiny_random_{seed}", maps, anchor))
    for seed in range(132111, 132117):
        maps, anchor, _ = control_plant(3, 3, [2] * 9, seed, [2, 1])
        tiny.append(tiny_compare(f"tiny_plant_{seed}", maps, anchor))

    identity = ((0, 0), (1, 1), (2, 2))
    odd = ((0, 1), (1, 0), (2, 2))
    tiny.append(tiny_compare("tiny_one_odd", [odd] + [identity] * 8, None, global_orbits=True))
    tiny.append(tiny_compare("tiny_identity", [identity] * 9, None, global_orbits=True))
    assert tiny[-2]["primary"]["status"] == "EXHAUSTED" and tiny[-1]["primary"]["status"] == "SAT"

    tiny_palette = [
        ((0, 0), (2, 2)), ((0, 1), (2, 2)), (),
        ((1, 0), (2, 2)), ((1, 0), (2, 2)), (), (), (), (),
    ]
    fixed = [[-1, 10, 12], [14, -1, 16], [6, 8, -1]]
    tiny.append(tiny_compare("tiny_palette", tiny_palette, [0, 2, 4], fixed))
    assert tiny[-1]["primary"]["leaves"] == tiny[-1]["transposed"]["leaves"] == 1
    assert tiny[-1]["primary"]["status"] == "EXHAUSTED"

    full = []
    for seed in (132001, 132002):
        maps, anchor, known = control_plant(83, 4, DOMAIN_SIZES[:16], seed, [27, 25])
        blind = native("separator", f"plant_{seed}", 83, 4, maps, 15)
        assert blind["status"] in {"SAT", "UNKNOWN"}
        catalog_audit = verify_catalog(f"plant_{seed}", 83, 4, maps)
        supplied = native("separator", f"supplied_{seed}", 83, 4, maps, 5, anchor)
        mirror = native("walk", f"mirror_{seed}", 83, 4, maps, 5, anchor)
        original_row, mirror_row = read_coverage(f"supplied_{seed}")[0], read_coverage(f"mirror_{seed}")[0]
        assert supplied["status"] == mirror["status"] == "SAT"
        assert original_row["support"] == mirror_row["support"]
        full.append({"seed": seed, "known": known, "full_column": anchor, "blind": blind,
                     "catalog_audit": catalog_audit, "supplied": supplied, "transposed": mirror,
                     "supports": original_row["support"]})

    result = {"finished_utc": utc(), "tiny": tiny, "order_83": full, "measured_cpu_s": usage() - started}
    assert result["measured_cpu_s"] <= 100
    write_json("controls", result)
    print(json.dumps({"tiny": len(tiny), "order_83": [f["blind"]["status"] for f in full],
                      "cpu_s": result["measured_cpu_s"]}))


def validate_orbits(records, result, count, rows, lexicographic):
    expected = list(full_anchors(count, rows))
    if lexicographic:
        expected.sort()
    else:
        expected.sort(key=lambda x: (tuple(i // 2 for i in x),
                                     sum((i % 2) << j for j, i in enumerate(x))))
    seen = [tuple(record["anchor"]) for record in records]
    assert len(set(seen)) == len(seen) == result["completed"]
    assert seen == expected[:len(seen)]
    if result["status"] == "EXHAUSTED":
        assert len(seen) == len(expected)
    return len(expected)


def replay_lower_bound(maps, hashes):
    saved = json.loads(LOWER.read_text())
    assert all(saved["inputs"][name] == hashes[name] for name in saved["inputs"])
    result = next(case for case in saved["tested"] if case["status"] == "SAT")
    edges = result["template"]["edges"]
    return verify_witness(83, 4, 5, edges, maps, result["witness"])


def run_eye():
    started = usage()
    controls = json.loads((RESULTS / "controls.json").read_text())
    controls_cpu = controls["measured_cpu_s"]

    maps, data = eye_maps()
    pair = pair_certificate(maps)
    assert len(pair["conflicts"]) == 306 and len(pair["nonidentity"]) == 18
    lower = replay_lower_bound(maps, data["inputs_sha256"])
    start_utc = utc()
    primary = native("separator", "eye_primary", 83, 4, maps, 1650)
    records = read_coverage("eye_primary")
    expected = validate_orbits(records, primary, len(maps), 4, True)
    audit = verify_catalog("eye_primary", 83, 4, maps)
    assert audit["cases"] == primary["square_cases"] and audit["viable"] == primary["square_viable"]
    if primary["status"] == "SAT":
        assert records[-1]["sat"]
    else:
        assert all(not row["sat"] for row in records)
    verified = {
        "start_utc": start_utc, "inputs": data, "pair_conflicts": pair["kinds"],
        "W106_lower_bound_replay": lower, "primary": primary, "orbits_expected": expected,
        "catalog_audit": audit, "controls_cpu_s": controls_cpu,
    }
    write_json("eye", verified)

    # The required one-class transposed replay, followed by full coverage if no witness.
    checked = next((row for row in records if all(s[0] for s in row["support"])), records[0])
    selected = native("walk", "eye_one_mirror", 83, 4, maps, 15, checked["anchor"])
    exact = read_coverage("eye_one_mirror")[0]
    assert exact["support"] == checked["support"] and exact["sat"] == checked["sat"]
    assert exact["leaves"] == checked["leaves"] or exact["sat"]
    verified["one_transposed_class"] = {"record": exact, "native": selected}

    # Leave time for recording, inverse replay and per-orbit comparison.
    remaining = TOTAL_LIMIT - controls_cpu - (usage() - started) - 20
    if primary["status"] != "SAT" and remaining > 1:
        mirror = native("walk", "eye_mirror", 83, 4, maps, remaining)
        audit_rows = read_coverage("eye_mirror")
        assert expected == validate_orbits(audit_rows, mirror, len(maps), 4, False)
        by_orbit = {tuple(row["anchor"]): row for row in records}
        shared = 0
        for row in audit_rows:
            original = by_orbit.get(tuple(row["anchor"]))
            if original is not None:
                assert row["support"] == original["support"] and row["sat"] == original["sat"]
                assert row["leaves"] == original["leaves"] or row["sat"]
                shared += 1
        verified["transposed"] = mirror
        verified["matched_orbits"] = shared
    verified["finish_utc"] = utc()
    verified["aggregate_cpu_s"] = controls_cpu + usage() - started
    assert verified["aggregate_cpu_s"] <= TOTAL_LIMIT
    write_json("eye", verified)
    print(json.dumps({key: value for key, value in verified.items() if key != "inputs"}))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("controls", "eye"))
    stage = parser.parse_args().stage
    if stage == "controls":
        run_controls()
    else:
        run_eye()


if __name__ == "__main__":
    main()
