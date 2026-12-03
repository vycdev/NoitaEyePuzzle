#!/usr/bin/env python3
"""Read the physical panels and independently audit W116's saved evidence."""

from collections import Counter, defaultdict
import csv
from functools import lru_cache
import gzip
from hashlib import sha256
from itertools import combinations, product
import json
from pathlib import Path
import re
from time import process_time


ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "results/work/W116"
NAMES = ("E1", "W1", "E2", "W2", "E3", "W3", "E4", "W4", "E5")
N = 83
FULL = 32767


def load(name):
    return json.loads((OUT / (name + ".json")).read_bytes())


def linked(value, filename):
    if "path" not in value:
        return value
    assert value["path"] == f"generated/work_W116/{filename}"
    data = (ROOT / value["path"]).read_bytes()
    assert len(data) == value["bytes"] and sha256(data).hexdigest() == value["sha256"]
    return json.loads(data)


def panels():
    data = json.loads((ROOT / "data/derived/messages.json").read_bytes())["messages"]
    direct = defaultdict(list)
    with (ROOT / "data/derived/trigrams.csv").open(newline="") as handle:
        for row in csv.DictReader(handle):
            column = direct[row["message"]]
            assert int(row["index"]) == len(column)
            column.append((int(row["row_pair"]), row["type"], row["digits_base5"], int(row["value"])))
    output = []
    for tag in NAMES:
        name = ("east" if tag[0] == "E" else "west") + tag[1:]
        panel = data[name]["rows"]
        physical, eyes = [], 0
        for k, (up, down) in enumerate(zip(panel[::2], panel[1::2])):
            for i in range(0, len(up), 3):
                for part, values in (("up", (up[i:i + 2], down[i:i + 1])),
                                     ("down", (down[i + 1:i + 3][::-1], up[i + 2:i + 3]))):
                    triple = values[0] + values[1]
                    if not triple:
                        continue
                    assert len(triple) == 3
                    letter = 25 * triple[0] + 5 * triple[1] + triple[2]
                    physical.append((k, part, "".join(map(str, triple)), letter))
                    eyes += 3
        assert eyes == sum(map(len, panel)) and physical == direct[name]
        output.append(tuple(row[-1] for row in physical[1:]))
    assert sum(map(len, output)) == 1027
    return tuple(output)


def registry():
    entries = {}
    source = (ROOT / "notes/EYE_PASSAGE_CONTEXT_ATLAS_20261029.md").read_text()
    for line in source.splitlines():
        prefix = line.split("|")[1:3]
        if len(prefix) != 2 or not re.fullmatch(r" P(?:0[1-9]|1[0-8]) ", prefix[0]):
            continue
        spans = re.findall(r"([EW][1-5]) \[(\d+),(\d+)\)", prefix[1])
        if not spans:
            continue
        a, b = [tuple((NAMES.index(name), t) for t in range(int(lo), int(hi))) for name, lo, hi in spans]
        assert len(a) == len(b)
        for u, v in zip(a, b):
            existing = entries.setdefault(tuple(sorted((u, v))), [u, v, []])
            existing[2].append(prefix[0].strip())
    assert len(entries) == 365 and sum(len(r[2]) for r in entries.values()) == 515
    cells = {point for endpoints in entries for point in endpoints}
    groups = {point: {point} for point in cells}
    for a, b in entries:
        union = groups[a] | groups[b]
        for point in union:
            groups[point] = union
    closure = {p for group in groups.values() for p in combinations(sorted(group), 2)}
    assert len(closure) == 482
    return tuple(entries.values()), closure


def section(offset, t):
    return ((t + offset) % 15) // 5


def coordinates(blocks):
    return {r: i for i, block in enumerate(blocks) for r in range(15) if (block >> r) & 1}


def bit_ids(mask):
    result = []
    while mask:
        bit = mask & -mask
        result.append(bit.bit_length() - 1)
        mask ^= bit
    return result


def scalar(proof, pairs, bodies, admit):
    node, total = proof["start"], 0
    for edge_id, sign in proof["steps"]:
        a, b, _ = pairs[edge_id]
        assert admit(edge_id, a, b) and abs(sign) == 1
        if sign == -1:
            a, b = b, a
        assert node == bodies[a[0]][a[1]]
        node = bodies[b[0]][b[1]]
        total += b[1] - a[1]
    assert node == proof["end"] and total == proof["sum"]
    if proof["kind"] == "CYCLE":
        assert node == proof["start"] and total % N
    else:
        assert proof["kind"] == "COLLISION" and node != proof["start"] and total % N == 0


def chart_covers(chart, eligible, bodies):
    assert len(chart) == len(set(chart.values()))
    for a, b, *_ in eligible:
        assert (chart[str(bodies[b[0]][b[1]])] - chart[str(bodies[a[0]][a[1]])] - (b[1] - a[1])) % N == 0


def linear(proof, closed, bodies, eligible, terms, auxiliary=False):
    total = Counter()
    for i, c in proof["equation_terms"]:
        if i == -1:
            assert auxiliary
            a, b, law = -2, -1, {"scale": 1}
        else:
            start, end, _ = closed[i]
            assert eligible(i, start, end)
            a, b = bodies[start[0]][start[1]], bodies[end[0]][end[1]]
            law = terms(start, end)
        total[b] += c
        total[a] -= c
        for name, value in law.items():
            total[name] -= c * value
    assert {name: v % N for name, v in total.items() if v % N} == {proof["source"]: 82, proof["target"]: 1}


def time_terms(a, b, phase, body_starts):
    result = Counter()
    for (body, tick), sign in ((a, -1), (b, 1)):
        r = (tick + phase) % 15
        result["turn"] += sign * ((tick + phase - r) // 15)
        if r:
            result[f"period_{r}"] += sign
        if body_starts:
            result[f"body_{body}"] += sign
    return result


def counts(allowed, k, listing=False):
    by_first = defaultdict(list)
    for block in allowed:
        by_first[min(bit_ids(block))].append(block)

    @lru_cache(maxsize=None)
    def visit(rest, parts):
        if not rest or not parts:
            return int(rest == parts == 0)
        if parts == 1:
            return int(rest in allowed)
        first = min(bit_ids(rest))
        return sum(visit(rest - block, parts - 1) for block in by_first[first] if rest & block == block)

    def generate(rest, parts):
        if parts == 1:
            if rest in allowed:
                yield (rest,)
            return
        first = min(bit_ids(rest))
        for block in by_first[first]:
            if rest & block == block and visit(rest - block, parts - 1):
                for tail in generate(rest - block, parts - 1):
                    yield block, *tail

    return (visit(FULL, k), generate(FULL, k)) if listing else visit(FULL, k)


def source_certificate(times, roles, labels, initial, record):
    groups = [{i} for i in range(len(times))]

    def join(a, b):
        union = groups[a] | groups[b]
        for i in union:
            groups[i] = union

    def path(start, steps, phase):
        point, value = start, 0
        for arc, direction in steps:
            a, b = divmod(arc, len(times))
            if direction == -1:
                a, b = b, a
            assert a in groups[b] and roles[a] == roles[b] and labels[a] == point
            if phase is None:
                phase = roles[a]
            assert roles[a] == phase
            point, value = labels[b], value + times[b] - times[a]
        return point, value

    for a, b in initial:
        join(a, b)
    for a, b, steps in record["merges"]:
        assert roles[a] == roles[b] and a not in groups[b]
        end, weight = path(labels[a], steps, roles[a])
        assert end == labels[b] and (weight - times[b] + times[a]) % N == 0
        join(a, b)
    proof = record["obstruction"]
    if proof:
        end, weight = path(proof["start"], proof["steps"], None)
        assert end == proof["end"]
        assert ((end == proof["start"] and weight % N != 0) if proof["kind"] == "CYCLE" else
                (proof["kind"] == "COLLISION" and end != proof["start"] and weight % N == 0))


def run():
    start = process_time()
    count = Counter()
    truth = panels()
    pairs, all_closed = registry()
    eye = load("eyes")
    assert tuple([list(a), list(b), tags] for a, b, tags in pairs) == tuple(eye["pairs"])
    closed = load("closure")["closed_pairs"]
    assert {tuple(map(tuple, item[:2])) for item in closed} == all_closed
    for start_point, end, links in closed:
        current = tuple(start_point)
        for i, sign in links:
            a, b, _ = pairs[i]
            if sign < 0:
                a, b = b, a
            assert abs(sign) == 1 and current == a
            current = b
        assert current == tuple(end)
        count["registered_paths"] += 1
    for phase in eye["phases"]:
        s = phase["offset"]
        admit = lambda i, a, b: section(s, a[1]) == section(s, b[1])
        scalar(phase["proof"], pairs, truth, admit)
        count["primary"] += 1
        for c, row in enumerate(phase["components"]):
            if row.get("proof"):
                tags = set(eye["atlas_components"][c])
                scalar(row["proof"], pairs, truth, lambda i, a, b: admit(i, a, b) and tags.intersection(pairs[i][2]))
                count["primary_component"] += 1
    for phase in load("split")["phases"]:
        s = phase["offset"]
        for q, row in enumerate(phase["groups"]):
            scalar(row["proof"], pairs, truth, lambda i, a, b: section(s, a[1]) == q == section(s, b[1]))
            count["split"] += 1
    balanced = load("balanced")
    available = set()
    for block, item in balanced["single_settings"].items():
        block = int(block)
        status, _, proof = item
        if proof:
            scalar(proof, pairs, truth, lambda i, a, b: ((block >> (a[1] % 15)) & (block >> (b[1] % 15)) & 1) == 1)
            count["balanced_single"] += 1
        else:
            assert status in {"SAT", "SPARSE"}
            available.add(block)
    surviving = {tuple(sorted(row["partition"])) for row in balanced["survivors"]}
    n, partitions = counts(available, 3, listing=True)
    assert n == len(surviving) == 262 and {tuple(sorted(p)) for p in partitions} == surviving
    for row in balanced["survivors"]:
        period = coordinates(row["partition"])
        for stage, record in enumerate(row["split"]):
            chart_covers(record["coordinates"], (p for p in pairs if period[p[0][1] % 15] == stage == period[p[1][1] % 15]), truth)
        scalar(row["common"]["proof"], pairs, truth, lambda i, a, b: period[a[1] % 15] == period[b[1] % 15])
        count["balanced_shared"] += 1
    for row in load("closure")["partitions"]:
        period = coordinates(row["partition"])
        assert any(p.get("proof") for p in row["groups"])
        for stage, item in enumerate(row["groups"]):
            if "proof" in item:
                scalar(item["proof"], closed, truth, lambda i, a, b: period[a[1] % 15] == stage == period[b[1] % 15])
                count["closure"] += 1
    dwell = load("dwell")
    dwell_data = linked(dwell["details"], "dwell_detail.json")
    for block, row in dwell_data["minimal_impossible"].items():
        block = int(block)
        scalar(row["proof"], closed, truth, lambda i, a, b: ((block >> (a[1] % 15)) & (block >> (b[1] % 15)) & 1) == 1)
        count["uneven_minimal"] += 1
    allowed = {i for i, tag in enumerate(dwell_data["subsets"], 1) if tag == "A"}
    assert all(counts(allowed, k) == 0 for k in (1, 2, 3))
    n, covers = counts(allowed, 4, listing=True)
    assert n == dwell["partition_counts"]["4"]
    expected = {tuple(sorted(p)) for p in covers}
    for row in dwell_data["min_split_partitions"]:
        expected.remove(tuple(sorted(row["partition"])))
        period = coordinates(row["partition"])
        scalar(row["proof"], closed, truth, lambda i, a, b: period[a[1] % 15] == period[b[1] % 15])
        count["uneven_four_shared"] += 1
    assert not expected
    for phase in load("variable")["phases"]:
        s = phase["offset"]
        for arm, rows in phase["arms"].items():
            assert any(row["proof"] for row in rows)
            for k, row in enumerate(rows):
                if row["proof"]:
                    linear(row["proof"], closed, truth, lambda i, a, b: section(s, a[1]) == section(s, b[1]) and
                           (arm != "split_body_origins" or section(s, a[1]) == k),
                           lambda a, b: time_terms(a, b, s, arm != "shared"))
                    count["variable"] += 1
    flex = load("flex")
    data = linked(flex["details"], "flex_details.json")
    for block, row in data["minimal_obstructions"].items():
        block = int(block)
        linear(row["proof"], closed, truth, lambda i, a, b: ((block >> (a[1] % 15)) & (block >> (b[1] % 15)) & 1) == 1,
               lambda a, b: time_terms(a, b, 0, True))
        count["joint_relaxation"] += 1
    robustness = load("copy_robustness")
    for phase in robustness["phases"]:
        s = phase["offset"]
        disjoint = set()
        for footprint in phase["disjoint"]:
            proof = phase["all_certificates"][str(footprint)]
            scalar(proof, pairs, truth, lambda i, a, b: section(s, a[1]) == section(s, b[1]))
            points = {p for i, _ in proof["steps"] for p in pairs[i][:2]}
            assert points == {tuple(robustness["physical_mask_cells"][i]) for i in bit_ids(footprint)}
            assert not disjoint.intersection(points)
            disjoint.update(points)
            count["robust_disjoint"] += 1
        assert len(phase["disjoint"]) == phase["lower"]
        cut = set(map(tuple, phase["cut_cells"]))
        assert len(cut) == phase["upper"]
        chart_covers(phase["placement"]["coordinates"], (p for p in pairs if p[0] not in cut and p[1] not in cut and
                                                       section(s, p[0][1]) == section(s, p[1][1])), truth)
    for row in robustness["core_checks"]:
        for s, proof in enumerate(row["proofs"]):
            if proof:
                scalar(proof, pairs, truth, lambda i, a, b: section(s, a[1]) == section(s, b[1]) and
                       any(tag in pairs[i][2] for tag in row["cores"]))
                count["core_localization"] += 1
    for name in ("resets", "outer_origins"):
        result = load(name)
        filename = "reset_details.json" if name == "resets" else "outer_origins_detail.json"
        detail = linked(result.get("details", {}), filename)
        for group, bank in zip(result.get("local", []), detail.get("local", [])):
            geometry = group["group"] if name == "resets" else group["bodies"]
            possible = Counter()
            for lead in range(5):
                for tail in product(range(15), repeat=len(geometry) - 1):
                    shifts = dict(zip(geometry, (lead, *tail)))
                    mask = sum(1 << i for i, (a, b, _) in enumerate(closed) if a[0] in shifts and
                               section(shifts[a[0]], a[1]) == section(shifts[b[0]], b[1]))
                    possible[mask] += 1
            for mask, item in bank.items():
                mask = int(mask)
                assert mask in possible
                admit = lambda i, a, b: (mask >> i) & 1
                if name == "resets":
                    scalar(item, closed, truth, admit)
                else:
                    linear(item["proof"], closed, truth, admit, outer_terms, auxiliary=True)
                count[name + "_local"] += 1
            assert sum(possible[int(m)] for m in bank) == sum(v for k, v in group[
                "by_assignment" if name == "resets" else "assignments"].items() if k not in {"LOCAL_OK", "UNKNOWN"})
        joint = [*detail.get("joint", [])]
        if result.get("last_joint") is not None:
            joint.append(result["last_joint"])
        for row in joint:
            if row["proof"]:
                ss = row["offsets"]
                admit = lambda i, a, b: section(ss[a[0]], a[1]) == section(ss[b[0]], b[1])
                if name == "resets":
                    scalar(row["proof"], closed, truth, admit)
                else:
                    linear(row["proof"], closed, truth, admit, outer_terms, auxiliary=True)
                count[name + "_joint"] += 1
    source = load("source_closure")
    assert source["receipt"]["path"] == "generated/work_W116/source_closure_proofs.jsonl.gz"
    path = ROOT / source["receipt"]["path"]
    data = path.read_bytes()
    assert len(data) == source["receipt"]["bytes"] and sha256(data).hexdigest() == source["receipt"]["sha256"]
    points = tuple(map(tuple, source["points"]))
    assert points == tuple(sorted({p for a, b, _ in pairs for p in (a, b)}))
    initial = tuple((points.index(a), points.index(b)) for a, b, _ in pairs)
    times = tuple(t for _, t in points)
    labels = tuple(truth[b][t] for b, t in points)
    seen = Counter()
    with gzip.open(path, "rt") as stream:
        for line in stream:
            row = json.loads(line)
            mapping = coordinates(row["partition"])
            roles = tuple(mapping[t % 15] for t in times)
            source_certificate(times, roles, labels, initial, row)
            seen[row["status"]] += 1
    assert dict(seen) == source["grade_counts"]
    count["source_partition"] = sum(seen.values())
    result = {"verified": dict(count), "cpu_s": process_time() - start,
              "primary_code_sha256": eye["code_sha256"]}
    with (OUT / "audit.json").open("x", encoding="utf-8") as handle:
        json.dump(result, handle, separators=(",", ":"), sort_keys=True)
        handle.write("\n")
    print(result)


def outer_terms(a, b):
    row = Counter({"scale": b[1] - a[1]})
    row[f"body_{a[0]}"] -= 1
    row[f"body_{b[0]}"] += 1
    return row


if __name__ == "__main__":
    run()
