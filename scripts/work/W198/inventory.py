"""Inventory bounds with no assignments of Eye ranks to plaintext characters."""

import json
import random
from collections import Counter, defaultdict
from functools import reduce
from itertools import chain, combinations
from operator import or_
from time import perf_counter

import copies
import trial

CAPACITIES = (30, 39, 54)
SEED = 2026120319802
RECEIPT = trial.ROOT / "results/work/W198/inventory.json"
PAIRS = tuple(combinations(trial.PANELS, 2))


def raw_sites(panels, sign, mode):
    sites = {}
    for name, cells in copies.cells_by_body(panels, mode).items():
        groups = defaultdict(list)
        for cell in cells:
            if cell is not None:
                groups[cell.site].append((cell.glyph - sign * cell.indicator) % 83)
        sites[name] = tuple(tuple(values) for values in groups.values())
    return sites


def literal_sites(candidates, keyword, sign, mode):
    ranks = {char: i for i, char in enumerate(trial.replay.disk(keyword))}
    result = {}
    for name, panel in candidates[f"{keyword}/{sign:+d}/{mode}"]["panels"].items():
        body = tuple(ranks[char] for char in panel["text"])
        if mode == "body":
            result[name] = (body,)
        else:
            offset = 0
            fragments = []
            for width in panel["row_lengths"]:
                fragments.append(body[offset:offset + width])
                offset += width
            assert offset == len(body)
            result[name] = tuple(fragments)
    return result


def count_bounds(values, capacities=CAPACITIES):
    counts = Counter(values)
    maximum = sum(counts.values())
    return {"length": maximum, "distinct": len(counts), "outside": [
        maximum - sum(count for _, count in counts.most_common(k)) for k in capacities
    ]}


def minimum_ignored(sites, capacity):
    masks = [sum(1 << value for value in set(site)) for site in sites]
    for retain in range(len(masks), -1, -1):
        for selected in combinations(masks, retain):
            if bin(reduce(or_, selected, 0)).count("1") <= capacity:
                return len(masks) - retain
    raise AssertionError("the empty retained set is always feasible")


def independent_audit(sites, raw_metrics, omission_metrics):
    counts = Counter(chain.from_iterable(sites))
    cumulative = sorted(counts.values())
    assert raw_metrics["length"] == sum(cumulative)
    assert raw_metrics["distinct"] == len(cumulative)
    assert raw_metrics["outside"] == [sum(cumulative[:max(0, len(cumulative) - k)]) for k in CAPACITIES]
    if omission_metrics is None:
        return
    sets = [set(site) for site in sites]
    for cap, minimum in zip(CAPACITIES[1:], omission_metrics):
        allowed = False
        for omitted in combinations(range(len(sets)), minimum):
            support = set().union(*(group for index, group in enumerate(sets) if index not in omitted))
            if len(support) <= cap:
                allowed = True
                break
        assert allowed
        if minimum:
            assert all(len(set().union(*(group for index, group in enumerate(sets) if index not in omitted))) > cap
                       for omitted in combinations(range(len(sets)), minimum - 1))


def measure(sites, replay_sites=None):
    packet = tuple(chain.from_iterable(sites.values()))
    result = {"packet": count_bounds(chain.from_iterable(packet)), "panels": {}, "pairs": {}}
    if replay_sites:
        independent_audit(tuple(chain.from_iterable(replay_sites.values())), result["packet"], None)
    for name, rows in sites.items():
        stats = count_bounds(chain.from_iterable(rows))
        if replay_sites:
            independent_audit(replay_sites[name], stats, None)
        result["panels"][name] = stats
    for a, b in PAIRS:
        retained = sites[a] + sites[b]
        stats = count_bounds(chain.from_iterable(retained))
        costs = [minimum_ignored(retained, k) for k in CAPACITIES[1:]]
        if replay_sites:
            independent_audit(replay_sites[a] + replay_sites[b], stats, costs)
        result["pairs"][f"{a}/{b}"] = {**stats, "site_omissions": costs}
    return result


def qualification(trial_receipt):
    rng = random.Random(SEED)
    for _ in range(192):
        universe = range(rng.randrange(3, 10))
        capacity = rng.randrange(1, len(universe))
        sites = [tuple(rng.choices(universe, k=rng.randrange(1, 13))) for _ in range(rng.randrange(1, 8))]
        packets = tuple(chain.from_iterable(sites))
        subsets = [set(group) for group in combinations(universe, capacity)]
        assert count_bounds(packets, (capacity,))["outside"][0] == min(
            sum(value not in allowed for value in packets) for allowed in subsets
        )
        assert minimum_ignored(sites, capacity) == min(
            sum(not set(site).issubset(allowed) for site in sites) for allowed in subsets
        )

    ordinary, full_alphabet = 0, 0
    for packet in trial_receipt["plant_packets"]:
        chart = trial.replay.disk(packet["keyword"])
        mode_rows = defaultdict(list)
        for source, plant in zip(trial.PLAIN, packet["panels"]):
            mode = plant["mode"]
            widths, markers = plant["raw_row_widths"], plant["indicator_by_row"]
            physical, offset = [], 0
            for j, (width, indicator) in enumerate(zip(widths, markers)):
                marker = {"row": 0, "body": None if j else 0, "late": 1}[mode]
                fragment_width = width - (j == 0) - (marker is not None)
                text = source[offset:offset + fragment_width]
                offset += fragment_width
                physical.append(trial.replay.forward_row(text, chart, packet["sign"], indicator, marker))
            assert offset == len(source)
            physical[0] = (plant["frame"],) + physical[0]
            (sites,) = raw_sites({plant["panel"]: tuple(physical)}, packet["sign"], mode).values()
            metrics = count_bounds(chain.from_iterable(sites))
            assert metrics["distinct"] == len(set(source))
            assert metrics["outside"] == count_bounds(source)["outside"]
            if set(source).issubset(trial.ALLOWED):
                mode_rows[mode].append(sites)
                ordinary += 1
            else:
                assert metrics["distinct"] == 83 and metrics["outside"][-1] >= 29
                full_alphabet += 1
        for sources in mode_rows.values():
            for a, b in combinations(sources, 2):
                assert count_bounds(chain.from_iterable(a + b))["outside"][1] == minimum_ignored(a + b, 39) == 0
    return {"tiny": 192, "ordinary_panels": ordinary, "full_alphabet_panels": full_alphabet}


def summarize(stats):
    pairs = list(stats["pairs"].values())
    return {"packet_outside": stats["packet"]["outside"],
            "least_pair_outside": [min(p["outside"][i] for p in pairs) for i in range(len(CAPACITIES))],
            "least_site_omissions": [min(p["site_omissions"][i] for p in pairs) for i in range(len(CAPACITIES) - 1)],
            "pair_omission_survivors": [[sum(p["site_omissions"][i] <= k for p in pairs) for k in range(3)]
                                        for i in range(len(CAPACITIES) - 1)]}


def main():
    started = perf_counter()
    base = json.loads(trial.RECEIPT.read_text(encoding="utf-8"))
    controls = qualification(base)
    panels = trial.load_csv(trial.CSV.read_bytes())
    candidates = json.loads(trial.OUTPUT.read_text(encoding="utf-8"))
    eyes = {}
    for mode in trial.MODES:
        for sign in trial.SIGNS:
            sites = raw_sites(panels, sign, mode)
            for keyword in trial.KEYWORDS:
                assert sites == literal_sites(candidates["eye"], keyword, sign, mode)
            eyes[f"{mode}/{sign:+d}"] = measure(sites, literal_sites(candidates["eye"], trial.KEYWORDS[0], sign, mode))
    assert eyes["body/+1"] == eyes["body/-1"]

    nulls = {}
    for arm, packets in candidates["nulls"].items():
        nulls[arm] = []
        for packet in packets:
            measurements = {}
            for mode in trial.MODES:
                for sign in trial.SIGNS:
                    key = f"{mode}/{sign:+d}"
                    sites = literal_sites(packet, trial.KEYWORDS[0], sign, mode)
                    stats = measure(sites)
                    if arm == "indicator_fixed":
                        assert stats == eyes[key]
                    measurements[key] = summarize(stats)
            assert measurements["body/+1"] == measurements["body/-1"]
            nulls[arm].append(measurements)
    receipt = {"seed": SEED, "capacities": CAPACITIES, "controls": controls, "eyes": eyes, "nulls": nulls,
               "summary": {mode: summarize(stats) for mode, stats in eyes.items()}, "seconds": perf_counter() - started}
    RECEIPT.write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"controls": controls, "summary": receipt["summary"], "seconds": receipt["seconds"]}))


if __name__ == "__main__":
    main()
