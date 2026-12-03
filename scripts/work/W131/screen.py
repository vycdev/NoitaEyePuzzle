"""Read the four registered passages and run the fixed W131 affine screen."""
import argparse
import base64
import hashlib
import itertools
import json
import os
import random
import resource
import subprocess
import sys
import tempfile
import time
import zlib
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
RESULTS = ROOT / "results/work/W131"
GENERATED = ROOT / "generated/work_W131"
sys.path.extend(str(HERE.parent / name) for name in ("W005", "W063"))
from monic_blocks import PASSAGES, load_bodies
from replay import extract as extract_csv

P = 83
FAMILIES = ("AGL", "QR")
SQUARES = {x * x % P for x in range(1, P)}
SEEDS = {"square": 202612031311, "affine": 202612031312, "permutation": 202612031313}
CPU_LIMIT = 1800
IDS = tuple(passage[0] for passage in PASSAGES)
PAIRS = tuple(itertools.combinations(IDS, 2))


def save(name, value):
    path = RESULTS / (name + ".json")
    payload = (json.dumps(value, indent=2, sort_keys=True) + "\n").encode()
    assert len(payload) < 1024**2, (path, len(payload))
    path.write_bytes(payload)


def load(name):
    return json.loads((RESULTS / (name + ".json")).read_text())


def sha(data):
    return hashlib.sha256(data).hexdigest()


def cpu_seconds():
    children = resource.getrusage(resource.RUSAGE_CHILDREN)
    return time.process_time() + children.ru_utime + children.ru_stime


def fields(order, family):
    square = {x * x % order for x in range(1, order)}
    return tuple(range(1, order)) if family == "AGL" else tuple(sorted(square))


def slope_menu(order):
    return tuple(itertools.product(fields(order, "AGL"), repeat=2))


@dataclass(frozen=True)
class Case:
    name: str
    maps: tuple
    physical: tuple
    p: int = P
    slopes: tuple = ()
    oracle: int = -1

    def numbers(self):
        yield self.name, self.p, len(self.maps), len(self.slopes), self.oracle
        for maps in (self.maps, self.physical):
            for arrows in maps:
                yield (len(arrows), *itertools.chain.from_iterable(arrows))
        yield from self.slopes

    def replay(self, witness):
        chart, slopes = witness["chart"], witness["slopes"]
        keys = sorted(chart)
        assert [chart[key] for key in keys[:2]] == [0, 1]
        assert len(set(chart.values())) == len(chart) and set(chart.values()) <= set(range(self.p))
        intercepts = []
        for map_index, rows in enumerate(self.physical):
            a = slopes[map_index]
            assert 0 < a < self.p
            shifts = {(chart[y] - a * chart[x]) % self.p for x, y in rows}
            assert len(shifts) <= 1
            intercepts.append(next(iter(shifts), 0))
        witness["intercepts"] = intercepts
        witness["rows_replayed"] = sum(map(len, self.physical))
        return witness


class Native:
    def __init__(self, path, prior_cpu=0, ceiling=CPU_LIMIT):
        self.binary = path / "solver"
        self.prior_cpu = prior_cpu
        self.ceiling = ceiling
        self.start_cpu = cpu_seconds()
        self.start_wall = time.monotonic()
        compiler = os.environ.get("CXX", "clang++")
        subprocess.run(
            [compiler, "-std=c++17", "-O3", "-Wall", "-Wextra",
             str(HERE / "solve.cpp"), "-o", str(self.binary)],
            check=True, env={**os.environ, "TMPDIR": str(path)},
        )

    @property
    def cpu(self):
        return self.prior_cpu + cpu_seconds() - self.start_cpu

    @property
    def wall(self):
        return time.monotonic() - self.start_wall

    def run(self, cases, witnesses=True, stop_at_witness=False):
        cases = tuple(cases)
        by_name = {case.name: case for case in cases}
        assert len(by_name) == len(cases)
        packet = "\n".join(" ".join(map(str, row)) for case in cases for row in case.numbers())
        remaining = max(0, self.ceiling - self.cpu - 2)
        command = [str(self.binary), str(remaining)]
        if stop_at_witness:
            command.append("witness-stop")
        child = subprocess.run(command, input=packet, text=True, capture_output=True, check=False)
        if child.returncode:
            raise RuntimeError(child.stderr)
        results = {}
        for line in child.stdout.splitlines():
            kind, key, *rest = line.split()
            if kind == "C":
                a, b, left, right = rest
                results[key] = {"routes": (left, right), "branch_attempts": [int(a), int(b)],
                                "witnesses": {}}
                continue
            assert kind == "W"
            if not witnesses:
                continue
            case = by_name[key]
            family, route, *numbers = rest
            width = len(case.maps)
            numbers = list(map(int, numbers))
            slopes = numbers[:width]
            size = numbers[width]
            labels = numbers[width + 1::2]
            coords = numbers[width + 2::2]
            assert size == len(labels) == len(coords)
            witness = {"route": route, "slopes": slopes, "chart": dict(zip(labels, coords))}
            results[case.name]["witnesses"][family] = case.replay(witness)

        assert set(results) == set(by_name)
        for key, result in results.items():
            case = by_name[key]
            slopes = case.slopes or slope_menu(case.p)
            left, right = result["routes"]
            assert len(left) == len(right) == len(slopes)
            counts = {family: Counter() for family in FAMILIES}
            squares = set(fields(case.p, "QR"))
            for aa, bb, multipliers in zip(left, right, slopes):
                status = settle(aa, bb)
                counts["AGL"][status] += 1
                if all(a in squares for a in multipliers):
                    counts["QR"][status] += 1
            result["counts"] = counts
            if witnesses:
                assert set(result["witnesses"]) == {family for family in FAMILIES if counts[family]["S"]}
        return results


def settle(a, b):
    if "S" in (a, b):
        return "S"
    if a == b:
        return a
    return "U"


def decision(result, family):
    counts = result["counts"][family]
    if counts.get("S"):
        return "compatible"
    if counts.get("U") or counts.get("N"):
        return "unknown"
    if sum(counts.values()):
        return "excluded"
    return "unsearched"


def compact(result, include_traces=False):
    left, right = result["routes"]
    raw = (left + "\n" + right).encode()
    receipt = {key: value for key, value in result.items() if key != "routes"}
    receipt["route_counts"] = [Counter(left), Counter(right)]
    receipt["route_disagreements"] = sum(a != b for a, b in zip(left, right))
    receipt["trace_sha256"] = sha(raw)
    if include_traces:
        receipt["trace_base64_zlib"] = base64.b64encode(zlib.compress(raw)).decode()
    return receipt


def read_eye():
    bodies, _, audit = load_bodies()
    chart = audit["chart_in_rank_order"]
    csv_unique, csv_rows, csv_sha = extract_csv(chart)
    primary = tuple(tuple((chart[x], chart[y]) for x, y in row) for row in csv_rows)
    physical = tuple(
        tuple(zip(bodies[left][start:stop], bodies[right][dest:dest_stop]))
        for _, left, start, stop, right, dest, dest_stop in PASSAGES
    )
    assert primary == physical
    assert tuple(tuple((chart[x], chart[y]) for x, y in maps) for maps in csv_unique) == tuple(
        tuple(dict.fromkeys(row)) for row in primary
    )
    assert tuple(map(len, primary)) == (26, 25, 25, 25)
    for row in primary:
        assert len(set(row)) == len({x for x, _ in row}) == len({y for _, y in row})
    data = {
        "json": audit, "csv_sha256": csv_sha, "registered_passages": PASSAGES,
        "rows": dict(zip(IDS, physical)), "matched_physical_cells": sum(map(len, physical)),
    }
    return tuple(chart), dict(zip(IDS, primary)), dict(zip(IDS, physical)), data


def arrow_menu(rows, ids):
    repeated = {}
    singles = []
    for passage in ids:
        counts = Counter(rows[passage])
        repeated[passage] = {arrow for arrow, count in counts.items() if count >= 2}
        singles.extend((offset, passage, arrow) for offset, arrow in enumerate(rows[passage])
                       if counts[arrow] == 1)
    return repeated, tuple(sorted(singles))


def packet_case(name, rows, physical, ids, n_singletons, slopes=()):
    retained, singles = arrow_menu(rows, ids)
    for _, passage, arrow in singles[:n_singletons]:
        retained[passage].add(arrow)
    primary = tuple(tuple(dict.fromkeys(a for a in rows[i] if a in retained[i])) for i in ids)
    replay = tuple(tuple(a for a in physical[i] if a in retained[i]) for i in ids)
    return Case(name, primary, replay, slopes=slopes)


def standard_cases(prefix, rows, physical):
    for ids in PAIRS:
        for premise, count in (("R", 0), ("W", None)):
            name = ".".join((prefix, *(str(i) for i in ids), premise))
            yield packet_case(name, rows, physical, ids, count)


def all_partial(order):
    for size in range(order + 1):
        for support in itertools.combinations(range(order), size):
            for image in itertools.permutations(range(order), size):
                yield tuple(zip(support, image))


def tiny_cases():
    order = 5
    charts = tuple(itertools.permutations(range(order)))
    arrows = tuple(all_partial(order))
    masks = {}
    for arrow in arrows:
        menu = []
        for a in range(1, order):
            mask = 0
            for index, chart in enumerate(charts):
                if len({(chart[y] - a * chart[x]) % order for x, y in arrow}) <= 1:
                    mask |= 1 << index
            menu.append(mask)
        masks[arrow] = menu
    unseen = set(arrows)
    orbits = {}
    for arrow in arrows:
        if arrow not in unseen:
            continue
        images = {tuple(sorted((chart[x], chart[y]) for x, y in arrow)) for chart in charts}
        unseen.difference_update(images)
        orbits[arrow] = len(images)
    assert not unseen and sum(orbits.values()) == len(arrows)
    for i, representative in enumerate(orbits):
        for j, arrow in enumerate(arrows):
            maps = representative, arrow
            expected = sum(1 << bit for bit, (a, b) in enumerate(
                itertools.product(masks[representative], masks[arrow])) if a & b)
            yield Case(f"tiny.{i}.{j}", maps, maps, order, oracle=expected), orbits[representative]


def validate_tiny(native):
    controls = tuple(tiny_cases())
    checked = native.run((case for case, _ in controls), witnesses=False)
    totals = Counter()
    route_totals = [Counter(), Counter()]
    n_pairs = 0
    for case, weight in controls:
        outcome = checked[case.name]
        n_pairs += weight
        for family in FAMILIES:
            totals[family] += weight * (decision(outcome, family) == "compatible")
        for total, route in zip(route_totals, outcome["routes"]):
            total.update(route)
    assert n_pairs == 1546**2
    assert all(not (set(total) & {"U", "N"}) for total in route_totals)
    return {"first_map_orbits": len(controls) // 1546, "representative_pairs": len(controls),
            "all_ordered_pairs": n_pairs, "representative_cells": 16 * len(controls),
            "implied_cells": 16 * n_pairs, "compatible_pairs": totals,
            "representative_route_totals": route_totals}


def support_controls(chart, rows):
    for cohort, seed in SEEDS.items():
        rng = random.Random(seed)
        for index in range(8):
            labeling = dict(zip(chart, rng.sample(range(P), P)))
            name_at = {coordinate: label for label, coordinate in labeling.items()}
            packet, truth = {}, {}
            for passage in IDS:
                if cohort == "permutation":
                    permutation = dict(zip(chart, rng.sample(chart, P)))
                else:
                    family = "QR" if cohort == "square" else "AGL"
                    a = rng.choice(fields(P, family))
                    b = rng.randrange(P)
                    permutation = {x: name_at[(a * labeling[x] + b) % P] for x in chart}
                    truth[passage] = a, b
                packet[passage] = tuple((x, permutation[x]) for x, _ in rows[passage])
                assert len(set(packet[passage])) == len(set(rows[passage]))
            yield f"{cohort}{index}", packet, truth, labeling


def scores(outcomes, prefix):
    scores = {}
    for family in FAMILIES:
        lower = upper = 0
        for first, second in PAIRS:
            key = f"{prefix}.{first}.{second}"
            r = decision(outcomes[key + ".R"], family)
            w = decision(outcomes[key + ".W"], family)
            lower += r == "compatible" and w == "excluded"
            upper += r != "excluded" and w != "compatible"
        scores[family] = [lower, upper]
    return scores


def validate_known(case, packet, truth, labeling, outcome, column):
    a, b = map(int, case.name.split(".")[1:3])
    slopes = truth[a][0], truth[b][0]
    labels = sorted({x for group in case.maps for edge in group for x in edge})
    root1, root2 = labels[:2]
    origin = labeling[root1]
    scale = pow((labeling[root2] - origin) % P, -1, P)
    coords = {x: (value - origin) * scale % P for x, value in labeling.items()}
    case.replay({"chart": {x: coords[x] for x in labels}, "slopes": slopes})
    assert set(coords.values()) == set(range(P))
    for group in (a, b):
        m = truth[group][0]
        assert len({(coords[y] - m * coords[x]) % P for x, y in packet[group]}) == 1
    status = tuple(route[column] for route in outcome["routes"])
    assert not set(status) & set("ICX"), (case.name, slopes, status)
    return {"slopes": slopes, "routes": status, "supplied_chart_replays": True}


def supplied_controls(native, chart, rows):
    known = {}
    for name, packet, truth, labeling in support_controls(chart, rows):
        if not truth:
            continue
        batch = []
        for pair in PAIRS:
            slopes = (tuple(truth[p][0] for p in pair),)
            for level, count in (("R", 0), ("W", None)):
                key = ".".join((name, *(str(i) for i in pair), level))
                batch.append(packet_case(key, packet, packet, pair, count, slopes))
        solved = native.run(batch)
        for case in batch:
            known[case.name] = validate_known(case, packet, truth, labeling, solved[case.name], 0)
    return known


def main_screen(native):
    tiny = validate_tiny(native)
    print(f"F5 control passed, {tiny['representative_pairs']} representative pairs", flush=True)
    chart, rows, physical, data = read_eye()
    known = supplied_controls(native, chart, rows)
    print(f"F83 supplied charts independently replayed for {len(known)} cases", flush=True)
    eyes = native.run(standard_cases("eye", rows, physical))
    main = {
        "time_cpu_seconds": native.cpu, "time_wall_seconds": native.wall,
        "cpu_reserved_for_interrupted_runs": native.prior_cpu,
        "tiny": tiny, "control_seeds": SEEDS, "supplied_controls": known,
        "input": data, "eye": {key: compact(result, True) for key, result in eyes.items()},
        "eye_scores": scores(eyes, "eye"),
    }
    save("main", main)
    print("Eye scores:", main["eye_scores"], flush=True)


def control_screen(native):
    chart, rows, _, _ = read_eye()
    receipts = {}
    cohort = tuple(support_controls(chart, rows))
    for name, packet, truth, labeling in sorted(cohort, key=lambda row: (bool(row[2]), row[0][-1])):
        batch = tuple(standard_cases(name, packet, packet))
        solved = native.run(batch, stop_at_witness=True)
        supported = {}
        for case in batch:
            result = solved[case.name]
            row = compact(result)
            row.pop("witnesses")
            if truth:
                a, b = map(int, case.name.split(".")[1:3])
                column = (truth[a][0] - 1) * (P - 1) + truth[b][0] - 1
                row["known"] = validate_known(case, packet, truth, labeling, result, column)
            supported[case.name] = row
        receipts[name] = {"truth": truth, "scores": scores(solved, name), "outcomes": supported}
        save("controls", {"controls": receipts, "time_cpu_seconds": native.cpu,
                          "time_wall_seconds": native.wall, "cpu_ceiling": native.ceiling})
        print(f"Fixed-support control {name}: {receipts[name]['scores']} at {native.cpu:.2f} CPU", flush=True)


def singleton_prefixes(native, main):
    _, rows, physical, _ = read_eye()
    receipt = []
    for ids in PAIRS:
        stem = f"eye.{ids[0]}.{ids[1]}"
        _, singles = arrow_menu(rows, ids)
        cached = {}
        for family in FAMILIES:
            lower, upper = main["eye"][stem + ".R"], main["eye"][stem + ".W"]
            if decision(lower, family) != "compatible" or decision(upper, family) != "excluded":
                continue
            lo, hi = 0, len(singles)
            visited = []
            while hi - lo > 1:
                mid = (lo + hi) // 2
                if mid not in cached:
                    case = packet_case(stem + f".prefix{mid}", rows, physical, ids, mid)
                    cached[mid] = native.run((case,))[case.name]
                result = cached[mid]
                state = decision(result, family)
                visited.append([mid, state])
                if state == "unknown":
                    break
                if state == "compatible":
                    lo = mid
                else:
                    hi = mid
            receipt.append({
                "pair": ids, "family": family, "prefix_count": len(singles),
                "last_compatible": lo, "first_excluded_upper_bound": hi,
                "exact": hi - lo == 1, "visited": visited,
                "singleton_at_upper_bound": singles[hi - 1],
                "compatible_witness": (cached[lo] if lo else lower)["witnesses"][family],
                "excluded_prefix": compact(cached[hi], True) if hi in cached else upper,
                "chronology": singles,
            })
    save("prefixes", {"prefixes": receipt, "time_cpu_seconds": native.cpu,
                      "time_wall_seconds": native.wall})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("main", "prefix", "controls"))
    parser.add_argument("--prior-cpu", type=float, default=0,
                        help="include CPU already spent on an interrupted preflight")
    parser.add_argument("--cpu-ceiling", type=float, default=CPU_LIMIT)
    args = parser.parse_args()
    GENERATED.mkdir(parents=True, exist_ok=True)
    RESULTS.mkdir(parents=True, exist_ok=True)
    prior = {}
    if args.stage == "prefix":
        prior = load("main")
    if args.stage == "controls":
        prior = load("main")
    with tempfile.TemporaryDirectory(dir=GENERATED) as directory:
        native = Native(Path(directory), prior.get("time_cpu_seconds", 0) + args.prior_cpu,
                        args.cpu_ceiling)
        if args.stage == "main":
            main_screen(native)
        elif args.stage == "prefix":
            singleton_prefixes(native, prior)
        else:
            control_screen(native)


if __name__ == "__main__":
    main()
