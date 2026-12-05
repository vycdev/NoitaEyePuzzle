"""Independent digital/physical framing and equality-matrix replay for W365."""

import csv
import json
import random
from collections import Counter, defaultdict
from itertools import combinations, zip_longest
from pathlib import Path
from statistics import median
from time import perf_counter

from screen import EulerSampler, planted_packet, shuffles

ROOT = Path(__file__).resolve().parents[3]
RESULTS = ROOT / "results/work/W365"
PANEL_ORDER = ("E1", "W1", "E2", "W2", "E3", "W3", "E4", "W4", "E5")
FILES_ORDER = ("east1", "west1", "east2", "west2", "east3", "west3", "east4", "west4", "east5")
COUNT_FIELDS = (
    "menu", "first_pair", "common_shape", "shape_with_repeat", "shape_ties_ge_2",
    "shape_ties_ge_3", "eligible", "forward_conflict", "inverse_conflict", "pass",
    "components", "panel_calls",
)


def physical_input():
    messages = json.loads((ROOT / "data/derived/messages.json").read_text())["messages"]
    csv_rows = defaultdict(list)
    with (ROOT / "data/derived/trigrams.csv").open(newline="", encoding="utf-8") as handle:
        for record in csv.DictReader(handle):
            name = record["message"]
            assert name in FILES_ORDER
            assert int(record["index"]) == len(csv_rows[name])
            digits = tuple(map(int, record["digits_base5"]))
            assert len(digits) == 3 and all(0 <= x < 5 for x in digits)
            value = int(record["digits_base5"], 5)
            assert value == int(record["value"])
            csv_rows[name].append((int(record["row_pair"]), record["type"], digits, value))

    bodies = []
    sizes = []
    for name in FILES_ORDER:
        message = messages[name]
        rows = message["rows"]
        assert len(rows) % 2 == 0
        assert "".join("".join(map(str, row)) + "5" for row in rows) == message["rendered_stream"]
        records = []
        main_rows = zip(rows[::2], rows[1::2])
        for pair, (upper, lower) in enumerate(main_rows):
            groups = zip(*(iter(upper),) * 3)
            groups = list(groups)
            top_rest = upper[3 * len(groups):]
            bottom_groups = [tuple(lower[i:i + 3]) for i in range(0, len(lower), 3)]
            top_groups = groups + ([tuple(top_rest)] if top_rest else [])
            for top, bottom in zip_longest(top_groups, bottom_groups, fillvalue=()):
                assert (len(top), len(bottom)) in ((3, 3), (2, 1))
                up = (top[0], top[1], bottom[0])
                records.append((pair, "up", up, int("".join(map(str, up)), 5)))
                if len(bottom) == 3:
                    down = (bottom[2], bottom[1], top[2])
                    records.append((pair, "down", down, int("".join(map(str, down)), 5)))
        assert len(records) * 3 == sum(map(len, rows))
        assert records == csv_rows[name]
        values = tuple(record[-1] for record in records)
        assert values == tuple(message["values"])
        for i, trigram in enumerate(message["trigrams"]):
            pair, orientation, digits, value = records[i]
            assert (trigram["index"], trigram["row_pair"], trigram["type"]) == (i, pair, orientation)
            assert tuple(trigram["digits"]) == digits
            assert trigram["value"] == value
        assert len(message["trigrams"]) == len(records)
        assert values[1] == 66
        assert all(x != y for x, y in zip(values, values[1:]))
        bodies.append(values[1:])
        sizes.append(len(values))
    return tuple(bodies), sizes


def equality_matrix(values):
    return {(i, j) for i, j in combinations(range(len(values)), 2) if values[i] == values[j]}


def equality_prefixes(body, first, widths):
    """Cumulative bit matrix. Bit j*(j-1)/2+i encodes equality of i,j."""
    result = {}
    for start in range(first, len(body) - min(widths) + 1):
        previous = defaultdict(list)
        row = [0]
        mask = 0
        for j, value in enumerate(body[start:start + max(widths)]):
            for i in previous[value]:
                mask |= 1 << (j * (j - 1) // 2 + i)
            row.append(mask)
            previous[value].append(j)
        result[start] = row
    return result


def compare_arrows(a, b, c):
    width = len(a)
    edges = list(zip(a + b, b + c))
    held = set()
    wrong_source = set()
    wrong_target = set()
    for i, (left_source, left_target) in enumerate(edges):
        for j in range(i + 1, len(edges)):
            right_source, right_target = edges[j]
            same_source = left_source == right_source
            same_target = left_target == right_target
            if (i < width) == (j < width):
                assert same_source == same_target
                continue
            if same_source:
                held.add((left_source, left_target, right_target))
                if not same_target:
                    wrong_source.add((left_source, left_target, right_target))
            elif same_target:
                wrong_target.add((left_target, left_source, right_source))
    passed = not (wrong_source or wrong_target)
    if passed:
        used_sources = {source for source, target in edges}
        used_targets = {target for source, target in edges}
        alphabet = set(range(83))
        witness = dict(edges + list(zip(sorted(alphabet - used_sources), sorted(alphabet - used_targets))))
        assert set(witness) == set(witness.values()) == alphabet
        assert tuple(witness[x] for x in a) == b and tuple(witness[x] for x in b) == c
    return {
        "held": sorted(map(list, held)), "forward": sorted(map(list, wrong_source)),
        "inverse": sorted(map(list, wrong_target)), "pass": passed,
    }


def interval_graph(hits):
    windows = [
        set(range(row["start"], row["start"] + 3 * row["width"]))
        for row in hits
    ]
    unseen = set(range(len(hits)))
    result = []
    while unseen:
        frontier = {unseen.pop()}
        cluster = set()
        occupied = set()
        while frontier:
            cluster.update(frontier)
            occupied.update(*(windows[i] for i in frontier))
            frontier = {i for i in unseen if occupied & windows[i]}
            unseen.difference_update(frontier)
        result.append({
            "start": min(occupied), "end": max(occupied) + 1, "eligible": len(cluster),
            "pass": sum(hits[i]["pass"] for i in cluster),
        })
    return sorted(result, key=lambda group: group["start"])


def reference(bodies, widths=range(8, 35), cutoff=24, minimum_ties=3, minimum_held=3):
    all_counts = Counter()
    panels = {}
    explicit = 0
    for panel, body in zip(PANEL_ORDER, bodies):
        prefix = equality_prefixes(body, cutoff, widths)
        counts = Counter(dict.fromkeys(COUNT_FIELDS, 0))
        shapes = []
        eligible = []
        by_width = {}
        for width in widths:
            row_counts = Counter(dict.fromkeys(COUNT_FIELDS[:10], 0))
            for start in range(cutoff, len(body) - 3 * width + 1):
                row_counts["menu"] += 1
                middle, last = start + width, start + 2 * width
                first = prefix[start][width]
                if first != prefix[middle][width]:
                    continue
                row_counts["first_pair"] += 1
                if first != prefix[last][width]:
                    continue
                row_counts["common_shape"] += 1
                if not first:
                    continue
                a, b, c = body[start:middle], body[middle:last], body[last:last + width]
                equality = equality_matrix(a)
                assert equality == equality_matrix(b) == equality_matrix(c)
                ties = len({j for i, j in equality})
                row_counts["shape_with_repeat"] += 1
                row_counts["shape_ties_ge_2"] += ties >= 2
                row_counts["shape_ties_ge_3"] += ties >= 3
                row = {"start": start, "width": width, "ties": ties, "equal_pairs": len(equality)}
                row.update(compare_arrows(a, b, c))
                shapes.append(row)
                explicit += 3 * width * (width - 1) // 2 + width * (2 * width - 1)
                if ties < minimum_ties or len(row["held"]) < minimum_held:
                    continue
                row_counts["eligible"] += 1
                row_counts["forward_conflict"] += bool(row["forward"])
                row_counts["inverse_conflict"] += bool(row["inverse"])
                row_counts["pass"] += row["pass"]
                eligible.append(row)
            counts.update(row_counts)
            by_width[str(width)] = dict(row_counts)
        components = interval_graph(eligible)
        counts["components"] = sum(group["pass"] > 0 for group in components)
        counts["panel_calls"] = int(counts["components"] > 0)
        all_counts.update(counts)
        panels[panel] = {
            "counts": dict(counts), "widths": by_width, "repeat_shapes": shapes,
            "eligible": eligible, "components": components,
        }
    return {"totals": dict(all_counts), "panels": panels, "explicit_pairs": explicit}


def same_counts(observed, expected):
    assert +Counter(observed) == +Counter(expected), (observed, expected)


def check_full(observed, expected):
    same_counts(observed["totals"], expected["totals"])
    for panel in PANEL_ORDER:
        got = observed["panels"][panel]
        want = expected["panels"][panel]
        same_counts(got["counts"], want["counts"])
        for w in want["widths"]:
            same_counts(got["widths"][w], want["widths"][w])
        for field in ("repeat_shapes", "eligible", "components"):
            assert got[field] == want[field], (panel, field)


def check_plants():
    controls = json.loads((RESULTS / "controls.json").read_text())
    details = []
    for index, expected in enumerate(controls["packets"]):
        positive, negative, targets, permutation = planted_packet(index)
        reference_pair = [reference(packet) for packet in (positive, negative)]
        for field, scored in zip(("positive", "negative"), reference_pair):
            same_counts(scored["totals"], expected[field])
        for a, b in zip(positive, negative):
            assert all(x != y for x, y in zip(a, a[1:]))
            assert all(x != y for x, y in zip(b, b[1:]))
        for target in targets:
            p, start, width = (target[k] for k in ("panel", "start", "width"))
            end = start + 3 * width
            a, b = positive[p], negative[p]
            assert a[:start] == b[:start] and a[end:] == b[end:]
            assert tuple(permutation[x] for x in a[start:end-width]) == a[start + width:end]
            for j in range(3):
                lo = start + j * width
                assert set(a[lo:lo + width]) == set(b[lo:lo + width])
                assert equality_matrix(a[lo:lo + width]) == equality_matrix(b[lo:lo + width])
                assert equality_matrix(tuple(target["template"])) == equality_matrix(a[lo:lo + width])
            errors = []
            for scored in reference_pair:
                match = next(
                    hit for hit in scored["panels"][PANEL_ORDER[p]]["eligible"]
                    if (hit["start"], hit["width"]) == (start, width)
                )
                assert match["ties"] == target["ties"] and len(match["held"]) == target["overlap"]
                errors.append(not match["pass"])
            assert not errors[0]
        details.append(sum(row["explicit_pairs"] for row in reference_pair))
    return sum(details)


def tiny_trails(source):
    start, end = source[0], source[-1]
    successors = Counter(zip(source, source[1:]))
    result = set()

    def extend(path):
        if len(path) == len(source):
            if path[-1] == end:
                result.add(tuple(path))
            return
        for edge in successors:
            if edge[0] == path[-1] and successors[edge]:
                successors[edge] -= 1
                extend(path + [edge[1]])
                successors[edge] += 1

    extend([start])
    return result


def validate_euler():
    sources = (
        (0, 1, 0, 2, 0, 1, 2, 1), (0, 1, 0, 2, 1, 2, 0),
        (0, 1, 2, 0, 2, 1, 0), (0, 1, 2, 3),
        (0, 1, 0, 1, 2, 0, 2, 1, 0, 2, 0, 2),
    )
    rng = random.Random(36530000)
    rows = []
    for source in sources:
        exact = tiny_trails(source)
        sampler = EulerSampler(source)
        samples = Counter(tuple(sampler.draw(rng)) for _ in range(12_000))
        assert set(samples) == exact
        total_variation = sum(abs(c / 12_000 - 1 / len(exact)) for c in samples.values()) / 2
        assert total_variation < .06
        rows.append({"support": len(exact), "total_variation": total_variation})
    return rows


def check_null(bodies, expected):
    checks = Counter()
    changes = []
    prefix = 24
    for packet, expected_score in zip(shuffles(bodies), expected["scores"]):
        for actual, baseline in zip(packet, bodies):
            assert actual[:prefix] == baseline[:prefix] and actual[-1] == baseline[-1]
            assert Counter(actual) == Counter(baseline)
            assert Counter(zip(actual, actual[1:])) == Counter(zip(baseline, baseline[1:]))
            checks["panel_shuffles"] += 1
        score = reference(packet)
        same_counts(score["totals"], expected_score)
        checks["scanned_windows"] += score["totals"]["menu"]
        checks["explicit_pairs"] += score["explicit_pairs"]
        changes.append(sum(x != y for a, b in zip(packet, bodies) for x, y in zip(a, b)))
    assert checks["panel_shuffles"] == 9 * expected["draws"] == 3591
    assert [min(changes), median(changes), max(changes)] == expected["changed_cells_min_median_max"]
    return dict(checks)


def main():
    before = perf_counter()
    bodies, sizes = physical_input()
    expected = json.loads((RESULTS / "eye.json").read_text())
    independent = reference(bodies)
    check_full(independent, expected["eye"])
    result = {
        "physical_trigrams": sum(sizes), "physical_eyes": 3 * sum(sizes),
        "panel_lengths_with_frame": sizes, "eye_windows": independent["totals"]["menu"],
        "eye_explicit_pairs": independent["explicit_pairs"],
        "plant_explicit_pairs": check_plants(), "euler_tiny": validate_euler(),
        "null_replay": check_null(bodies, expected["null"]),
        "seconds": perf_counter() - before,
    }
    (RESULTS / "replay.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result))


if __name__ == "__main__":
    main()
