"""Qualify, replay and continue W220's registered affine repair census."""

import argparse
from collections import Counter, defaultdict
from itertools import combinations, permutations, product
import hashlib
import json
import os
from pathlib import Path
import random
import resource
import subprocess
from time import monotonic
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
RESULTS = ROOT / "results/work/W233"
GENERATED = ROOT / "generated/work_W233"
BINARY = GENERATED / "shared"
sys.path.insert(0, str(HERE.parent / "W220"))
from augmented import audit_augmented
from batch import justified_inferences
from certificates import omission_menu, validate_chart
from inputs import IDS, Packet, RESULTS as PRIOR, input_csv, input_json, overlap_plant
from repair import Budget, Native

MENU = 82 ** 3


def read(path):
    return json.loads(path.read_text())


def save(name, value):
    data = (json.dumps(value, separators=(",", ":"), sort_keys=True) + "\n").encode()
    assert len(data) < 1024 * 1024
    path = RESULTS / (name + ".json")
    temporary = GENERATED / (name + ".json.tmp")
    temporary.write_bytes(data)
    temporary.replace(path)


def menu_slopes(ordinal, field, triangle=False):
    radix = field - 1
    code, d = divmod(ordinal, radix)
    code, c = divmod(code, radix)
    if triangle:
        a, c = code + 1, c + 1
        return a, a * c % field, c, d + 1
    a, b = divmod(code, radix)
    return a + 1, b + 1, c + 1, d + 1


def slope_ordinal(slopes, field, triangle=False):
    radix = field - 1
    a, b, c, d = slopes
    if triangle:
        assert b == a * c % field
        return ((a - 1) * radix + c - 1) * radix + d - 1
    return (((a - 1) * radix + b - 1) * radix + c - 1) * radix + d - 1


def trial(name, packet, base, choices, begin, end, *, triangle=False, points=(),
          trace=False, direct=False, reverse=False):
    retained = [j for j in range(len(packet.types)) if j not in base]
    result = [(name, packet.p, len(retained), len(choices), int(triangle), int(trace),
               int(direct), begin, end, len(points), int(reverse))]
    result.extend((x, y, IDS.index(i), j) for j in retained for i, x, y in (packet.types[j],))
    result.extend((cut, int(inferred), left, right) for cut, (inferred, left, right) in choices.items())
    if points:
        result.append(points)
    return "\n".join(" ".join(map(str, row)) for row in result) + "\n"


def decode(output, cases):
    records = {}
    for line in output.splitlines():
        kind, tag, *bits = line.split()
        if kind == "B":
            keys = ("processed", "next", "profiles", "row_sums", "zero_rows", "new_directions")
            assert len(bits) == len(keys)
            records[tag] = {**dict(zip(keys, map(int, bits))), "choices": {}}
            continue
        name, raw = tag.rsplit("_", 1)
        cut = int(raw)
        packet, base = cases[name]
        omitted = tuple(sorted((*base, cut))) if cut >= 0 else base
        if kind == "R":
            rows, closed, capped, witnesses, first, *caps = map(int, bits)
            assert capped == len(caps) and bool(witnesses) == (first >= 0)
            assert sorted(set(caps)) == caps
            records[name]["choices"][cut] = {
                "omitted": omitted, "row_cells": rows, "literal_cells": closed,
                "caps": caps, "positive_cells": witnesses, "first_positive": first,
            }
        elif kind == "T":
            records[name]["choices"][cut]["trace"] = bits[0] if bits else ""
        else:
            assert kind == "W" and bits[0] == "AGL"
            slopes, size = list(map(int, bits[2:6])), int(bits[6])
            labels, positions = list(map(int, bits[7::2])), list(map(int, bits[8::2]))
            assert len(labels) == len(positions) == size
            known = dict(zip(labels, positions))
            unused = iter(sorted(set(range(packet.p)) - set(positions)))
            chart = [known[x] if x in known else next(unused) for x in range(packet.p)]
            intercepts = {}
            for i, a in zip(IDS, slopes):
                rows = [(x, y) for j, (m, x, y) in enumerate(packet.types)
                        if m == i and j not in omitted]
                b = (chart[rows[0][1]] - a * chart[rows[0][0]]) % packet.p if rows else 0
                intercepts[i] = (a, b)
            witness = {"chart": chart, "params": intercepts}
            replay = validate_chart(packet, set(omitted), witness)
            records[name]["choices"][cut].update(witness=witness, physical_replay=replay)
    assert records.keys() == cases.keys()
    for group in records.values():
        for branch in group["choices"].values():
            assert bool(branch["positive_cells"]) == ("witness" in branch)
    return records


def execute(payload, cases, budget, cap):
    cap = min(cap, budget.remaining - 2)
    if cap < 0.1:
        raise TimeoutError("insufficient CPU remaining for next exact chunk")
    process = subprocess.run([str(BINARY), str(cap)], input=payload, text=True, capture_output=True,
                             preexec_fn=Native.watchdog(cap + 1))
    if process.returncode:
        raise RuntimeError(f"native solver exit {process.returncode}: {process.stderr}")
    return decode(process.stdout, cases)


def new_tiny_packets():
    rng = random.Random(2026120423305)
    for i in range(64):
        chart = rng.sample(range(5), 5)
        inverse = [chart.index(x) for x in range(5)]
        packet = {}
        for passage in IDS:
            a, b = rng.randrange(1, 5), rng.randrange(5)
            perm = (rng.sample(range(5), 5) if 32 <= i < 48 else
                    [inverse[(a * f + b) % 5] for f in chart])
            width = rng.randrange(3) if i >= 48 else rng.randrange(1, 6)
            packet[passage] = [(x, perm[x]) for x in rng.sample(range(5), width)]
        if 16 <= i < 32:
            rows = packet[rng.choice(IDS)]
            j = rng.randrange(len(rows))
            x, y = rows[j]
            rows[j] = x, (y + rng.randrange(1, 5)) % 5
        if i >= 48:
            rows = next((v for v in packet.values() if v), None)
            if rows:
                rows.append(rows[0])
                if i % 2:
                    x, y = rows[0]
                    rows.append((x, (y + 1) % 5))
        yield Packet(5, packet)


def f5_oracle(packet, cut):
    """Test every chart and every slope, with intercepts from first rows."""
    maps = [[(x, y) for j, (i, x, y) in enumerate(packet.types) if i == m and j != cut]
            for m in IDS]
    good = set()
    for chart in permutations(range(5)):
        viable = []
        for rows in maps:
            accepted = []
            for a in range(1, 5):
                if len({(chart[y] - a * chart[x]) % 5 for x, y in rows}) <= 1:
                    accepted.append(a)
            viable.append(accepted)
        good.update(slope_ordinal(slopes, 5) for slopes in product(*viable))
    return "".join("S" if x in good else "X" for x in range(256))


def qualify_synthetic(budget, totals=None):
    cases = {}
    tokens = []
    for i, packet in enumerate(new_tiny_packets()):
        name = f"tiny{i}"
        choices = {cut: (False, 0, 256) for cut in (-1, *range(len(packet.types)))}
        tokens.append(trial(name, packet, (), choices, 0, 256, trace=True))
        cases[name] = (packet, ())
    raw = execute("".join(tokens), cases, budget, 90)
    metrics = Counter()
    for name, result in raw.items():
        packet, _ = cases[name]
        assert result["processed"] == 256
        for cut, info in result["choices"].items():
            expected = f5_oracle(packet, cut)
            assert expected == info["trace"], f"F5 mismatch: {name}, {cut}"
            metrics["F5_branch_cases"] += 1
            metrics["F5_slope_cells"] += len(expected)
            metrics["F5_positive_cells"] += expected.count("S")
            metrics["F5_linear_cells"] += info["row_cells"]
        for key in ("row_sums", "zero_rows", "new_directions"):
            metrics["F5_" + key] += result[key]
    rng = random.Random(2026120423383)
    cases, tokens, expected = {}, [], {}
    for i in range(12):
        physical, witness, _, _ = overlap_plant(rng)
        slopes = [witness["params"][m][0] for m in IDS]
        ordinal = slope_ordinal(slopes, 83, True)
        # Add a different target for one existing source within one map.
        passage = IDS[i % len(IDS)]
        x, y = rng.choice(physical[passage])
        bad = (x, (y + rng.randrange(1, 83)) % 83)
        corrupt = {**physical, passage: (*physical[passage], bad)}
        for mode, rows in (("clean", physical), ("clash", corrupt)):
            name = f"plant{i}_{mode}"
            packet = Packet(83, rows)
            cut = -1 if mode == "clean" else packet.by_arrow[(passage, *bad)]
            validate_chart(packet, set() if cut < 0 else {cut}, witness)
            choices = {k: (False, ordinal, ordinal + 1) for k in {-1, cut}}
            cases[name] = (packet, ())
            tokens.append(trial(name, packet, (), choices, ordinal, ordinal + 1,
                                triangle=True, trace=True))
            expected[name] = {k: "X" if mode == "clash" and k == -1 else "S" for k in choices}
    for name, result in execute("".join(tokens), cases, budget, 90).items():
        assert result["processed"] == 1
        for cut, row in result["choices"].items():
            found, truth = row["trace"], expected[name][cut]
            assert found == truth or found == "U" and truth == "S", (name, cut, found, truth)
            metrics[f"F83_{truth}_got_{found}"] += 1
    if totals is not None:
        totals.update(metrics)
    return metrics


def eye_menu():
    physical, csv_hash = input_csv()
    independent, json_hash = input_json()
    assert independent == physical
    packet = Packet(83, independent)
    prior = {name: read(PRIOR / (name + ".json"))
             for name in ("composition", "coverage", "augmented", "batch")}
    for name in ("coverage", "augmented", "batch"):
        assert prior[name]["csv_hash"] == csv_hash
    assert len(packet.types) == 94 and sum(map(len, packet.physical.values())) == 101
    arrows = {m: {} for m in IDS}
    for j, (m, x, y) in enumerate(packet.types):
        assert x not in arrows[m]
        assert (x, y) in physical[m]
        arrows[m][x] = y, j
    assert all(len({y for y, _ in rows.values()}) == len(rows) for rows in arrows.values())
    agreements, bad = [], []
    for x, (u, a) in arrows[8].items():
        if u not in arrows[14] or x not in arrows[10]:
            continue
        v, b = arrows[14][u]
        w, c = arrows[10][x]
        if v == w:
            agreements.append((a, b, c))
        else:
            bad.append((a, b, c))
    assert len(agreements) == 15 and len(set().union(*map(set, agreements))) == 45
    assert agreements == list(map(tuple, prior["composition"]["triangles"]))
    assert len(bad) == 2 and set(bad[0]).isdisjoint(bad[1])
    assert {frozenset(c) for c in bad} == {frozenset(c) for c in prior["composition"]["core_triples"]}
    eligible = [choice for choice in omission_menu(len(packet.types), 3)
                if all(set(choice).intersection(trail) for trail in bad)]
    assert Counter(map(len, eligible)) == {2: 9, 3: 810}
    # Independent three-layer check: union by sets of layer-tagged glyphs.
    layer = {8: (0, 1), 10: (0, 2), 14: (1, 2)}
    for choice in eligible:
        components = {}
        for j, (m, x, y) in enumerate(packet.types):
            if m not in layer or j in choice:
                continue
            src, dst = layer[m]
            a, b = (src, x), (dst, y)
            merged = components.get(a, {a}) | components.get(b, {b})
            assert len({panel for panel, _ in merged}) == len(merged)
            for node in merged:
                components[node] = merged
        assert len({frozenset(c) for c in components.values()}) <= 83
        assert sum(set(tri).isdisjoint(choice) for tri in agreements) >= 2
    for proof in prior["augmented"]["proofs"]:
        audit_augmented(packet, proof, native=True)
    known_bases = {tuple(c) for c in prior["coverage"]["base_exact_exclusions"]}
    known_all = {tuple(c) for c in prior["coverage"]["exact_beyond_structural"]}
    proof_bases = {tuple(sorted(set(range(94)) - set(p["core"])))
                   for p in prior["augmented"]["proofs"] if p["kind"] == "joint"}
    assert known_bases == proof_bases
    groups = {pair: {"cuts": [], "prefix": 0} for pair in sorted(x for x in eligible if len(x) == 2)}
    for triple in sorted(x for x in eligible if len(x) == 3):
        base = next(pair for pair in groups if set(pair) <= set(triple))
        extra, = set(triple) - set(base)
        groups[base]["cuts"].append(extra)
    historical = {}
    for part in prior["batch"]["groups"]:
        base = tuple(part["base"])
        assert list(groups).index(base) == part["index"] and part.get("start", 0) == 0
        assert part["eligible"] == MENU
        assert {int(k) for k in part["choices"]} == {-1, *groups[base]["cuts"]}
        for cut, row in part["choices"].items():
            cut = int(cut)
            assert tuple(row["omitted"]) == (base if cut == -1 else tuple(sorted((*base, cut))))
            assert row["capped_cells"] == 0 and row["status"] == "unknown"
            assert row["visited"] == row["literal_cells"] + row["proof_cells"] == part["visited"]
        groups[base]["prefix"] = part["visited"]
        historical[base] = part
    old_reduced = set()
    for base, group in groups.items():
        group["inferred"], _ = justified_inferences(packet, base, group["cuts"])
        assert group["inferred"] == set(group["cuts"]) & set().union(*map(set, agreements))
        if base in known_bases:
            for triple in eligible:
                if len(triple) == 3 and set(base) <= set(triple):
                    extra, = set(triple) - set(base)
                    inferred, _ = justified_inferences(packet, base, (extra,))
                    if inferred:
                        old_reduced.add(triple)
    assert known_all == old_reduced | known_bases
    unknown = {tuple(c) for c in prior["coverage"]["unknown"]}
    assert unknown == set(eligible) - known_all
    return packet, groups, historical, known_bases, known_all, unknown, {
        "csv_sha256": csv_hash, "json_sha256": json_hash,
        "registered_cells": 101, "distinct_types": 94, "composition_anchors": agreements,
        "bad_type_paths": bad, "candidate_menus": [1, 94, 4371, 134044],
        "structural_survivors": [0, 0, 9, 810],
        "prior_unknown": [0, 0, 7, 720],
    }


def qualify_history(packet, groups, historical, known_bases, budget):
    payload = []
    cases = {}
    for base, group in groups.items():
        hist = historical.get(base)
        for mode, end, cuts in (("prefix", group["prefix"], {-1, *group["cuts"]}),
                                ("complete", MENU if base in known_bases else 0, {-1})):
            if not end:
                continue
            if mode == "prefix":
                assert hist
            points = tuple(i * (end - 1) // 511 for i in range(512))
            choices = {cut: (False, 0, end) for cut in sorted(cuts)}
            for route in ("shared", "direct"):
                name = "q" + "_".join(map(str, base)) + f"_{mode}_{route}"
                payload.append(trial(name, packet, base, choices, 0, end, triangle=True,
                                     points=points, trace=True, direct=route == "direct"))
                cases[name] = packet, base
    results = execute("".join(payload), cases, budget, 240)
    totals = Counter()
    for name, result in results.items():
        for opt in result["choices"].values():
            assert opt["trace"] == "X" * 512, (name, opt["omitted"], opt["trace"][:24])
            totals["sampled_" + name.rsplit("_", 1)[-1]] += 512
        assert result["processed"] == 512
    return totals


def branch_choice(base, cut):
    return base if cut < 0 else tuple(sorted((*base, cut)))


def plan(stage, groups, known_bases, unknown):
    if stage == "history":
        for base, group in groups.items():
            end = group["prefix"]
            replay = {k: (k in group["inferred"], 0, end) for k in group["cuts"] if end}
            if base in known_bases:
                replay[-1] = (False, 0, MENU)
            elif end:
                replay[-1] = (False, 0, end)
            if replay:
                yield base, replay
    elif stage == "two":
        for base, group in groups.items():
            if base in unknown:
                yield base, {-1: (False, group["prefix"], MENU)}
    else:
        assert stage == "three"
        # Batch projections for selected branches by shared base. The ordering
        # key is the smallest registered omission set still in each batch.
        queues = []
        for base, group in groups.items():
            pending = sorted((branch_choice(base, cut), cut) for cut in group["cuts"]
                             if branch_choice(base, cut) in unknown)
            if pending:
                cuts = {cut: (cut in group["inferred"], group["prefix"], MENU)
                        for _, cut in pending}
                queues.append((pending[0][0], base, cuts))
        for _, base, cuts in sorted(queues):
            yield base, cuts


def empty_group(base, ranges):
    choices = {}
    for cut, (inferred, begin, end) in ranges.items():
        choices[str(cut)] = {
            "omitted": list(branch_choice(base, cut)), "inferred": inferred,
            "range": [begin, end], "row_cells": 0, "literal_cells": 0, "caps": [],
        }
    return {
        "base": list(base), "next": min(v[1] for v in ranges.values()), "choices": choices,
        "row_sums": 0, "zero_rows": 0, "new_directions": 0, "profiles": 0,
    }


def check_subinterval(option, interval, previous, next_profile):
    _, begin, end = interval
    covered = max(0, min(end, next_profile) - max(previous, begin))
    counts = option["row_cells"] + option["literal_cells"] + len(option["caps"])
    witness = option.get("witness")
    if witness:
        stop = option["first_positive"]
        assert max(previous, begin) <= stop < min(end, next_profile)
        assert counts + 1 == stop - max(previous, begin) + 1
    else:
        assert covered == counts, (interval, covered, counts, previous, next_profile)
    assert all(max(previous, begin) <= ordinal < min(end, next_profile) for ordinal in option["caps"])


def scan_stage(stage, packet, groups, historical, known_bases, unknown, budget, metadata,
               replay=False, chunk_size=65536):
    receipt_name = "replay_" + stage if replay else stage
    summary = {"stage": stage, "independent_row_order": replay or stage == "history",
               "input": metadata, "groups": []}
    then = budget.used
    wall = monotonic()
    stop = False
    for base, cuts in plan(stage, groups, known_bases, unknown):
        group = empty_group(base, cuts)
        summary["groups"].append(group)
        last = max(end for _, _, end in cuts.values())
        while group["next"] < last and budget.remaining > 2.2:
            start = group["next"]
            end = min(start + chunk_size, last)
            active = {cut: interval for cut, interval in cuts.items()
                      if start < interval[2] and "witness" not in group["choices"][str(cut)]}
            if not active:
                group["next"] = end
                continue
            payload = trial("part", packet, base, active, start, end, triangle=True,
                            reverse=summary["independent_row_order"])
            part = execute(payload, {"part": (packet, base)}, budget, budget.remaining - 2)["part"]
            group["next"] = part["next"]
            assert start <= part["next"] <= end and part["processed"] == part["next"] - start
            for key in ("row_sums", "zero_rows", "new_directions", "profiles"):
                group[key] += part[key]
            for cut, option in part["choices"].items():
                check_subinterval(option, cuts[cut], start, part["next"])
                branch = group["choices"][str(cut)]
                for key in ("row_cells", "literal_cells"):
                    branch[key] += option[key]
                branch["caps"].extend(option["caps"])
                if "witness" in option:
                    chart = option["witness"]
                    ordinal = option["first_positive"]
                    assert tuple(chart["params"][i][0] for i in IDS) == menu_slopes(ordinal, 83, True)
                    branch.update(witness=chart, physical_replay=option["physical_replay"],
                                  ordinal=ordinal)
                    print(receipt_name, "chart", branch["omitted"], ordinal, flush=True)
            summary["cpu_seconds"] = budget.used - then
            summary["wall_seconds"] = monotonic() - wall
            save(receipt_name, summary)
            if part["next"] < end:
                stop = True
                break
        print(receipt_name, "base", base, "next", group["next"], "of", last,
              "CPU", round(budget.used - then, 3), flush=True)
        if stop or group["next"] < last:
            break
    return summary


def recount(inputs, unknown, known_all, stages):
    scan = defaultdict(list)
    charts = {}
    totals = Counter()
    for stage in stages:
        for group in stage["groups"]:
            then = group["next"]
            for key in ("row_sums", "zero_rows", "new_directions", "profiles"):
                totals[stage["stage"] + "_" + key] += group[key]
            for branch in group["choices"].values():
                choice = tuple(branch["omitted"])
                start, end = branch["range"]
                stop = min(end, then, branch.get("ordinal", MENU) + 1)
                rejected = branch["row_cells"] + branch["literal_cells"]
                covered = max(0, stop - start)
                caps = branch["caps"]
                assert caps == sorted(set(caps)) and all(start <= i < stop for i in caps)
                assert covered == rejected + bool("witness" in branch) + len(caps)
                if covered:
                    scan[choice].append((start, stop, caps))
                totals[stage["stage"] + "_excluded_cells"] += rejected
                totals[stage["stage"] + "_capped_cells"] += len(caps)
                if "witness" in branch:
                    charts[choice] = branch["witness"]
    history_closed = set()
    for choice in known_all:
        if len(choice) == 2:
            intervals = scan[choice]
            if len(intervals) == 1 and intervals[0] == (0, MENU, []):
                history_closed.add(choice)
    triangle_types = set().union(*map(set, inputs["composition_anchors"]))
    for choice in known_all:
        if len(choice) == 3 and any(set(pair) <= set(choice) and
                                     (set(choice) - set(pair)) <= triangle_types
                                     for pair in history_closed):
            history_closed.add(choice)
    summary = {"input": inputs, "totals": totals, "choices": [], "historical_replayed": [],
               "counts": [{"excluded": x, "unknown": 0, "witness": 0}
                          for x in (1, 94, 4362, 133234)]}
    for choice in sorted(unknown | known_all, key=lambda x: (len(x), x)):
        if choice in history_closed:
            summary["counts"][len(choice)]["excluded"] += 1
            summary["historical_replayed"].append(choice)
            continue
        records = sorted(scan[choice])
        intervals = [(a, b) for a, b, _ in records]
        if len(intervals) == 2:
            assert intervals[0][1] <= intervals[1][0]
        omitted_slopes = sorted({c for _, _, caps in records for c in caps})
        unreached = MENU - sum(b - a for a, b in intervals)
        assert unreached >= 0
        witness = next((w for omitted, w in charts.items() if set(omitted) <= set(choice)), None)
        state = "witness" if witness else ("unknown" if unreached or omitted_slopes else "excluded")
        summary["counts"][len(choice)][state] += 1
        summary["choices"].append({"omitted": choice, "state": state, "visited": intervals,
                                   "unreached": unreached, "capped": omitted_slopes})
    summary["native_charts"] = [{"omitted": o, "chart": w} for o, w in sorted(charts.items())]
    for number, row in zip(inputs["candidate_menus"], summary["counts"]):
        assert sum(row.values()) == number
    return summary


def compile_binary(budget):
    GENERATED.mkdir(parents=True, exist_ok=True)
    RESULTS.mkdir(parents=True, exist_ok=True)
    subprocess.run(["clang++", "-std=c++17", "-O3", "-Wall", "-Wextra",
                    str(HERE / "shared.cpp"), "-o", str(BINARY)], check=True,
                   env={**os.environ, "TMPDIR": str(GENERATED)},
                   preexec_fn=Native.watchdog(30))
    budget.check()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("qualify", "history", "two", "three", "recount"))
    parser.add_argument("--cpu", type=float, required=True)
    parser.add_argument("--replay", action="store_true")
    args = parser.parse_args()
    budget = Budget(args.cpu)
    if args.stage == "qualify":
        compile_binary(budget)
        synthetic = qualify_synthetic(budget)
        packet, groups, history, known_bases, _, _, metadata = eye_menu()
        sample = qualify_history(packet, groups, history, known_bases, budget)
        qualification = {"synthetic": synthetic, "historical_sample": sample, "input": metadata,
                         "cpu_seconds": budget.used}
        save("qualification", qualification)
        print(qualification, flush=True)
        return
    packet, groups, history, known_bases, known, unknown, metadata = eye_menu()
    assert read(RESULTS / "qualification.json")["input"] == json.loads(json.dumps(metadata))
    if args.stage != "recount":
        scan_stage(args.stage, packet, groups, history, known_bases, unknown, budget, metadata,
                   replay=args.replay)
        rss = resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss
        print("aggregate CPU", round(budget.used, 3), "child peak RSS", rss, flush=True)
    else:
        inputs = [RESULTS / (name + ".json") for name in ("history", "two", "three")]
        artifacts = [read(path) for path in inputs if path.exists()]
        summary = recount(metadata, unknown, known, artifacts)
        summary["cpu_seconds"] = budget.used
        sources = [HERE / name for name in ("shared.cpp", "w233.py")]
        summary["sha256"] = {p.name: hashlib.sha256(p.read_bytes()).hexdigest()
                             for p in (*inputs, *sources) if p.exists()}
        save("coverage", summary)
        print(summary["counts"], summary["totals"], flush=True)


if __name__ == "__main__":
    main()
