"""Rebuild the pinned overlap ladder and enumerate the labelled panel splits."""

import argparse
import json
import random
from collections import Counter
from fractions import Fraction
from itertools import combinations
from math import lcm
from pathlib import Path
from time import perf_counter


ROOT = Path(__file__).resolve().parents[3]
INPUT = ROOT / "data/derived/messages.json"
RESULT = ROOT / "results/work/W187/primary.json"
PLANTS = ROOT / "generated/work_W187/plants.json"
NAMES = ("east1", "west1", "east2", "west2", "east3", "west3", "east4", "west4", "east5")
EAST = tuple(range(0, 9, 2))
BANDS = (6, 7, 8, 9, 10)
SCALE = lcm(*range(1, 10))
RAW_8 = "0 0 0 0 .200 .250 0 .250 0 0 0 .333 0 0 0"
GLOBAL_8 = ".333 .333 .667 0 .333 .333 .500 .500 .667 1 0 .500 1 .333 .667"
COLUMN_8 = ".667 0 .667 .333 .667 .500 .667 .500 .667 0 0 .500 .667 .667 .667"


def header_end(values):
    for start in range(len(values)):
        for header in ((5, 49, 75, 54), (62, 13)):
            if tuple(values[start:start + len(header)]) == header:
                return start + len(header)
    return None


def extract(messages, bands=BANDS):
    """Use stored trigram vertices to find surviving physical column pairs."""
    columns = {band: [] for band in bands}
    sequences = {band: [] for band in bands}
    header_ends = []
    for name in NAMES:
        message = messages[name]
        start = header_end(message["values"])
        header_ends.append(start)
        body = message["trigrams"][start:] if start is not None else ()
        vertices = {
            tuple(coord)
            for triangle in body for coord in triangle["coordinates"]
        }
        for band in bands:
            rows = message["rows"][band:band + 2]
            common = []
            if band % 2 == 0 and len(rows) == 2:
                common = [col for col in range(min(map(len, rows)))
                          if (band, col) in vertices and (band + 1, col) in vertices]
            columns[band].append(common)
            sequences[band].append([5 * rows[0][col] + rows[1][col] for col in common])
    return columns, sequences, header_ends


def values_at(sequences, col):
    return [sequence[col] for sequence in sequences if col < len(sequence)]


def build_bins(values, size, alphabet=None):
    counts = Counter(values)
    inventory = counts if alphabet is None else alphabet
    by_rank = sorted(inventory, key=lambda value: (-counts[value], value))
    return {value: 2 - min(rank // size, 2) for rank, value in enumerate(by_rank)}


def scaled_jaccard(east, west):
    east, west = set(east), set(west)
    return SCALE // len(east | west) * len(east & west)


def choose_top_bins(values):
    counts = Counter(values)
    return sorted((2, 1, 0), key=lambda label: (-counts[label], -label))[:2]


def global_bins(sequences, size):
    return build_bins((value for row in sequences for value in row), size, range(25))


def score_band(sequences):
    """Accumulate column scores in integer units of 1/2520."""
    width = max(map(len, sequences))
    pooled = {size: global_bins(sequences, size) for size in (3, 4, 5, 8)}
    pooled_local = [build_bins(values_at(sequences, col), 2) for col in range(width)]
    output = []
    for east_indices in combinations(range(9), 5):
        east = [row for i, row in enumerate(sequences) if i in east_indices]
        west = [row for i, row in enumerate(sequences) if i not in east_indices]
        east_global, west_global = global_bins(east, 8), global_bins(west, 8)
        columns = []
        for col in range(width):
            e, w = values_at(east, col), values_at(west, col)
            if len(e) < 4 or len(w) < 2:
                continue
            e_local = [pooled_local[col][value] for value in e]
            w_local = [pooled_local[col][value] for value in w]
            e_bin, w_bin = build_bins(e, 2), build_bins(w, 2)
            top_e, top_w = choose_top_bins(e_local), choose_top_bins(w_local)
            columns.append({
                "column": col,
                "coverage": [len(e), len(w)],
                "raw": scaled_jaccard(e, w),
                **{f"pooled_{size}": scaled_jaccard([bins[v] for v in e], [bins[v] for v in w])
                   for size, bins in pooled.items()},
                "pooled_column": scaled_jaccard(e_local, w_local),
                "side_global": scaled_jaccard([east_global[v] for v in e], [west_global[v] for v in w]),
                "side_column": scaled_jaccard([e_bin[v] for v in e], [w_bin[v] for v in w]),
                "top_two": scaled_jaccard(top_e, top_w),
                "mode_match": int(top_e[0] == top_w[0]),
            })
        output.append((east_indices, columns))
    return pooled[8], output


def row_summary(indices, columns):
    row = {"east": list(indices), "columns": [entry["column"] for entry in columns],
           "coverage": [entry["coverage"] for entry in columns]}
    if not columns:
        return row
    fields = columns[0].keys() - {"column", "coverage", "mode_match"}
    averages = {field: Fraction(sum(col[field] for col in columns), SCALE * len(columns))
                for field in sorted(fields)}
    gains = {key: averages[key] - averages["pooled_8"] for key in ("side_global", "side_column")}
    row.update({"averages": {key: str(value) for key, value in averages.items()},
                "gains": {key: str(value) for key, value in gains.items()},
                "maximum_gain": str(max(gains.values())),
                "winner": max(gains, key=gains.get),
                "mode_matches": sum(col["mode_match"] for col in columns)})
    return row


def historical_checks(pooled_bins, scored):
    columns = dict(scored)[EAST]
    expected_means = {"raw": "0.069", "pooled_3": "0.533", "pooled_4": "0.456",
                      "pooled_5": "0.511", "pooled_8": "0.478", "pooled_column": "0.478",
                      "side_global": "0.544", "side_column": "0.567", "top_two": "0.555"}
    early_rounding = {"pooled_8", "pooled_column", "top_two"}
    checks = {}
    for key, expected in expected_means.items():
        values = [Fraction(col[key], SCALE) for col in columns]
        if key in early_rounding:
            values = [round(value, 3) for value in values]
        display = f"{float(sum(values) / len(values)):.3f}" if values else "missing"
        checks[key] = [display, expected]
    checks["mode"] = [f"{sum(c['mode_match'] for c in columns)}/{len(columns)}", "4/15"]
    checks["mode_columns"] = [[c["column"] for c in columns if c["mode_match"]], [4, 5, 7, 11]]
    for field, printed in (("raw", RAW_8), ("pooled_8", GLOBAL_8), ("pooled_column", COLUMN_8)):
        checks[f"{field}_columns"] = [[round(col[field] / SCALE, 3) for col in columns],
                                      [float(value) for value in printed.split()]]
    checks["pooled_8_labels"] = [[sorted(v for v, label in pooled_bins.items() if label == b) for b in (2, 1, 0)],
                                 [[0, 1, 2, 4, 5, 6, 10, 14], [8, 11, 12, 13, 15, 17, 21, 22],
                                  [3, 7, 9, 16, 18, 19, 20, 23, 24]]]
    return {"published_and_rebuilt": checks, "pass": all(a == b for a, b in checks.values())}


def analyze(sequences, regression=False):
    bands = {}
    for band, rows in sequences.items():
        pooled, scored = score_band(rows)
        splits = [row_summary(indices, columns) for indices, columns in scored]
        physical = next(row for row in splits if row["east"] == list(EAST))
        candidates = [Fraction(row["maximum_gain"]) for row in splits if row["columns"]]
        observed = physical.get("maximum_gain")
        bands[band] = {"lengths": list(map(len, rows)), "support": len(candidates),
                       "inclusive_rank": sum(x >= Fraction(observed) for x in candidates) if observed is not None else None,
                       "physical": physical, "splits": splits}
        if regression and band == 8:
            bands[band]["regression"] = historical_checks(pooled, scored)
            bands[band]["physical_column_scores_2520"] = dict(scored)[EAST]
    return bands


def make_plant(messages, columns, side_specific, seed):
    rng = random.Random(seed)
    chart = rng.sample(range(25), 25)
    rows = {name: [row.copy() for row in messages[name]["rows"]] for name in NAMES}
    for band in BANDS:
        order = rng.sample(range(12), 12) if side_specific else ()
        for index, name in enumerate(NAMES):
            common = columns[band][index]
            if side_specific:
                offset = 0 if index in EAST else 12
                marks = [chart[offset + order[col % 12]] for col in common]
            else:
                marks = rng.choices(chart, weights=range(25, 0, -1), k=len(common))
            for col, value in zip(common, marks):
                rows[name][band][col], rows[name][band + 1][col] = divmod(value, 5)
    return {"seed": seed, "numeric_chart": chart, "rows": rows}


def read_plant_rows(columns, plant):
    rows = plant["rows"]
    return {band: [[5 * rows[name][band][col] + rows[name][band + 1][col]
                    for col in columns[band][i]] for i, name in enumerate(NAMES)]
            for band in BANDS}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--result", type=Path, default=RESULT)
    parser.add_argument("--plants", type=Path, default=PLANTS)
    args = parser.parse_args()
    started = perf_counter()
    messages = json.loads(INPUT.read_text())["messages"]
    columns, sequences, header_ends = extract(messages)
    plants = {"side_specific": make_plant(messages, columns, True, 18701),
              "pooled": make_plant(messages, columns, False, 18702)}
    args.plants.parent.mkdir(parents=True, exist_ok=True)
    args.plants.write_text(json.dumps(plants, separators=(",", ":")) + "\n")
    result = {"names": NAMES, "header_ends_exclusive": header_ends, "columns": columns,
              "score_scale": SCALE, "eye": analyze(sequences, regression=True)}
    for name, plant in plants.items():
        result[name] = analyze(read_plant_rows(columns, plant))
    result["runtime_seconds"] = perf_counter() - started
    args.result.write_text(json.dumps(result, separators=(",", ":")) + "\n")
    for name in ("eye", *plants):
        for band, values in result[name].items():
            physical = values["physical"]
            print(name, band, "rank", values["inclusive_rank"], "support", values["support"],
                  "max-gain", physical.get("maximum_gain"), "variant", physical.get("winner"))
    print("published regression", result["eye"][8]["regression"]["pass"])


if __name__ == "__main__":
    main()
