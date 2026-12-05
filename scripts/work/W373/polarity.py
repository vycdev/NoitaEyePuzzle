"""Test fixed upward/downward physical context against stationary aliases."""

from collections import Counter
from dataclasses import dataclass
from itertools import permutations
import json
import random
from time import perf_counter

from framing import PANELS, ROOT, load
from homophones import banks, place
from inscription import Placement, menu, source
from primary import fill


OUT = ROOT / "results/work/W373/polarity.json"
BULK = ROOT / "generated/work_W373/polarity_plants.json"
NULL_SEED = 20261203381
PLANT_SEED = 20261203382
MODES = ("ordinary", "direction")
REGIONS = ("registered", "native_or_24", "all")
DRAWS = 999


@dataclass(frozen=True)
class Support:
    panel: str
    cut: int
    start: int
    stop: int
    tier: int
    keys: tuple
    arcs: tuple
    forecasts: tuple
    by_type: tuple


def keys(tape, flags, mode):
    if mode == "ordinary":
        return tape
    return tuple(2 * glyph + flag for glyph, flag in zip(tape, flags))


def make_support(panel, body, flags, cut, first, second, strata, mode):
    start, stop = cut - first, cut + second
    tape = body[start:stop]
    local_types = flags[start:stop]
    labels = keys(tape, local_types, mode)
    named = {}
    named_by_type = ({}, {})
    arcs = []
    forecasts = []
    by_type = ([], [])
    for i, label in enumerate(labels):
        flag = local_types[i]
        typed = named_by_type[flag]
        if label in typed:
            by_type[flag].append((typed[label], i))
        else:
            typed[label] = i
        if label in named:
            if named[label] < first <= i:
                forecasts.append(i)
            arcs.append((named[label], i))
        else:
            named[label] = i
    return Support(panel, cut, start, stop, strata, labels, tuple(arcs), tuple(forecasts), tuple(map(tuple, by_type)))


def supports(bodies, flags, breaks, units, mode):
    grouped = {pair: [] for pair in units}
    for pair, (a, b) in units.items():
        n, m = len(a), len(b)
        for panel in PANELS:
            for cut in range(n, len(bodies[panel]) - m + 1):
                is_native = cut in breaks[panel]
                tier = 0 if cut == 24 or (is_native and 9 <= cut <= 48) else (1 if is_native else 2)
                grouped[pair].append(make_support(panel, bodies[panel], flags[panel], cut, n, m, tier, mode))
    return grouped


def all_edges(grouped):
    output = {}
    for tier, area in enumerate(REGIONS):
        counts = {pair: Counter(p.panel for p in rows if p.tier <= tier) for pair, rows in grouped.items()}
        sizes = {}
        for kind in ("same", "different"):
            sizes[kind] = sum(sum(counter.values()) * sum(other.values()) -
                              sum(counter[p] * other[p] for p in PANELS)
                              for a, counter in counts.items() for b, other in counts.items() if (a == b) == (kind == "same"))
        output[area] = sizes
    return output


def union_forecasts(a, b, origin, target, target_split):
    if a.panel == b.panel:
        return False, 0
    cross = sum(label in origin for label in b.keys[target_split:])
    legal = all(origin.get(key, token) == token for key, token in target.items())
    return legal, cross


def evaluate(grouped, units, detailed=False):
    records = {region: {pair: Counter(eligible=0, train_ok=0, type0_compatible=0, type1_compatible=0,
                                     local_possible_five=0, compatible=0, qualified=0)
                        for pair in units} for region in REGIONS}
    matched = []
    local_witnesses = []
    for pair, rows in grouped.items():
        first, second = units[pair]
        plain = first + second
        for row in rows:
            legal = all(plain[a] == plain[b] for a, b in row.arcs)
            adequate = len(row.forecasts) >= 5
            if legal and adequate:
                matched.append((pair, row, dict(zip(row.keys, plain))))
            if detailed or legal:
                for region in REGIONS[row.tier:]:
                    stats = records[region][pair]
                    stats["compatible"] += legal
                    stats["qualified"] += legal and adequate
                    if detailed:
                        stats["eligible"] += 1
                        stats["train_ok"] += all(plain[a] == plain[b] for a, b in row.arcs if b < len(first))
                        stats["type0_compatible"] += all(plain[a] == plain[b] for a, b in row.by_type[0])
                        stats["type1_compatible"] += all(plain[a] == plain[b] for a, b in row.by_type[1])
                        stats["local_possible_five"] += adequate
            if legal and detailed:
                local_witnesses.append(dict(pair=pair, panel=row.panel, cut=row.cut, start=row.start, stop=row.stop,
                                            forecasts=row.forecasts, chart=dict(zip(row.keys, plain))))
    transfers = {region: Counter(same=0, different=0) for region in REGIONS}
    witnesses = []
    for (a, origin, chart_a), (b, target, chart_b) in permutations(matched, 2):
        legal, cross = union_forecasts(origin, target, chart_a, chart_b, len(units[b][0]))
        if legal and cross >= 5:
            for region in REGIONS[max(origin.tier, target.tier):]:
                transfers[region]["same" if a == b else "different"] += 1
            if detailed:
                witnesses.append(dict(origin=(a, origin.panel, origin.cut), target=(b, target.panel, target.cut),
                                      cross=cross))
    result = {"local": records, "transfer": transfers}
    if detailed:
        result.update(eligible_edges=all_edges(grouped), local_witnesses=local_witnesses, transfers=witnesses)
    return result


def encode(lines, local_types, chart, rng):
    encoded = []
    for letter, flag in zip(lines[0] + lines[1], local_types):
        encoded.append(rng.choice([glyph for glyph in chart[flag][letter] if not encoded or glyph != encoded[-1]]))
    return tuple(encoded)


def check_pair(site_a, site_b, a, b):
    source = dict(zip(site_a.keys, a[0] + a[1]))
    target = dict(zip(site_b.keys, b[0] + b[1]))
    exact = all(source[code] == letter for code, letter in zip(site_a.keys, a[0] + a[1])) and all(
        target[code] == letter for code, letter in zip(site_b.keys, b[0] + b[1]))
    legal, cross = union_forecasts(site_a, site_b, source, target, len(b[0]))
    return dict(local_forecasts=[len(site_a.forecasts), len(site_b.forecasts)], cross_forecasts=cross,
                exact_joint=exact and legal, qualified=exact and legal and min(len(site_a.forecasts), len(site_b.forecasts), cross) >= 5)


def plant_trials(bodies, flags, breaks, units):
    rng = random.Random(PLANT_SEED)
    source = units["A"]
    palette = sorted({char for lines in units.values() for line in lines for char in line})
    reports, packets = [], []
    for truth in MODES:
        for trial in range(24):
            pair = "AB"[trial % 2]
            target = units[pair]
            a = rng.choice([p for p in menu(bodies, breaks, source) if p.arm == "native"])
            b = rng.choice([p for p in menu(bodies, breaks, target) if p.panel != a.panel and p.arm == "cell24"])
            up = banks(palette, 2, rng)
            down = banks(palette, 2, rng) if truth == "direction" else up
            chart = (up, down)
            plate = {p: tuple(fill(len(bodies[p]), rng)) for p in PANELS}
            for lines, placement in ((source, a), (target, b)):
                place(plate, placement, encode(lines, flags[placement.panel][placement.start:placement.stop], chart, rng), rng)
            record = {"truth": truth, "trial": trial, "target_pair": pair, "origin": vars(a), "target": vars(b), "tests": {}}
            for case in (*MODES, "inverted_target"):
                mode = "direction" if case == "inverted_target" else case
                changed = tuple(1 - flag for flag in flags[b.panel]) if case == "inverted_target" else flags[b.panel]
                left = make_support(a.panel, plate[a.panel], flags[a.panel], a.seam, *map(len, source), 0, mode)
                right = make_support(b.panel, plate[b.panel], changed, b.seam, *map(len, target), 0, mode)
                record["tests"][case] = check_pair(left, right, source, target)
            assert record["tests"][truth]["exact_joint"]
            reports.append(record)
            packets.append(dict(charts=chart, bodies=plate))
    return reports, packets


def endpoints(evaluation):
    return [[evaluation["local"][region][pair][meas] for pair in "AB" for meas in ("compatible", "qualified")] +
            [evaluation["transfer"][region][kind] for kind in ("same", "different")] for region in REGIONS]


def run():
    start = perf_counter()
    _, units, _ = source()
    units = units["letter"]
    tables, breaks = load()
    bodies = {panel: tuple(cell.value for cell in table[1:]) for panel, table in tables.items()}
    flags = {panel: tuple(int(cell.direction == "down") for cell in table[1:]) for panel, table in tables.items()}
    plants, bulk = plant_trials(bodies, flags, breaks, units)
    BULK.write_text(json.dumps(bulk, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    indexed = {mode: supports(bodies, flags, breaks, units, mode) for mode in MODES}
    actual = {mode: evaluate(indexed[mode], units, True) for mode in MODES}
    rng = random.Random(NULL_SEED)
    draws = []
    for _ in range(DRAWS):
        shuffled = {}
        for pair in "AB":
            lines = list(map(list, units[pair]))
            for line in lines:
                rng.shuffle(line)
            shuffled[pair] = tuple(map(tuple, lines))
        draws.append([endpoints(evaluate(indexed[mode], shuffled)) for mode in MODES])
    observed = any(sum(row["transfer"]["native_or_24"].values()) for row in actual.values())
    null_hits = sum(any(any(cube[2][4:]) for cube in draw) for draw in draws)
    result = {"eye": actual, "plants": plants, "plant_seed": PLANT_SEED,
              "null": {"seed": NULL_SEED, "n": DRAWS, "draw_counts": draws, "any_transfer_anywhere": null_hits,
                       "tail": [1 + (null_hits if observed else DRAWS), DRAWS + 1]},
              "runtime_seconds": perf_counter() - start}
    OUT.write_text(json.dumps(result, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    print(json.dumps({"eye": {mode: {k: v for k, v in actual[mode].items() if k not in ("local_witnesses", "transfers")}
                              for mode in MODES}, "null_transfers": null_hits, "runtime_seconds": result["runtime_seconds"]}))


if __name__ == "__main__":
    run()
