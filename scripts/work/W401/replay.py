"""Independently rebuild W401 from CSV digits and the atlas's printed table."""

import argparse
import csv
import hashlib
import json
import re
from collections import Counter
from pathlib import Path
from time import perf_counter


ROOT = Path(__file__).resolve().parents[3]
OUTPUT = ROOT / "results/work/W401"
PANELS = ("E1", "W1", "E2", "W2", "E3", "W3", "E4", "W4", "E5")
FIELD = 83


def load_csv_geometry():
    with (ROOT / "data/derived/trigrams.csv").open(newline="") as handle:
        csv_rows = list(csv.DictReader(handle))
    by_panel = {panel: [] for panel in PANELS}
    for row in csv_rows:
        panel = row["message"][0].upper() + row["message"][-1]
        native, raw_index = int(row["row_pair"]), int(row["index"])
        digits = row["digits_base5"]
        value = int(digits, 5)
        assert len(digits) == 3 and value == int(row["value"])
        by_panel[panel].append((raw_index, native, value))
    alphabet = sorted({value for rows in by_panel.values() for _, _, value in rows})
    assert alphabet == list(range(FIELD))
    names = {value: rank for rank, value in enumerate(alphabet)}
    rows = sorted({(panel, native) for panel in PANELS for _, native, _ in by_panel[panel][1:]},
                  key=lambda p: (PANELS.index(p[0]), p[1]))
    row_ids = {row: i for i, row in enumerate(rows)}
    sites, frames, lookup = [], {}, {}
    for panel, records in by_panel.items():
        assert [i for i, _, _ in records] == list(range(len(records)))
        frames[panel] = names[records[0][2]]
        local = Counter()
        for raw_index, native, value in records[1:]:
            body_index = raw_index - 1
            lookup[panel, body_index] = len(sites)
            sites.append([panel, body_index, row_ids[panel, native], local[native], names[value]])
            local[native] += 1
    table = (ROOT / "notes/EYE_PASSAGE_CONTEXT_ATLAS_20261029.md").read_text()
    pattern = r"^\| P(\d{2}) \| ([EW]\d) \[(\d+),(\d+)\) / ([EW]\d) \[(\d+),(\d+)\) \| (-?\d+) \| (\d+) \|"
    columns = []
    for core, left, a, end_a, right, b, end_b, displacement, length in re.findall(pattern, table, re.M):
        core, a, end_a, b, end_b, displacement, length = map(
            int, (core, a, end_a, b, end_b, displacement, length)
        )
        assert end_a - a == end_b - b == length and b - a == displacement
        for offset in range(length):
            columns.append([core, offset, lookup[left, a + offset], lookup[right, b + offset]])
    assert len({c[0] for c in columns}) == 18
    assert len(sites) == 1027
    return sites, columns, by_panel, frames, len(rows)


def dense_rows(sites, columns, clock, period, nrows, ranks):
    index = {"body": 1, "row": 3}[clock]
    vectors = []
    for _, _, left, right in columns:
        a, b = sites[left], sites[right]
        terms = [0] * (period + nrows + 1)
        terms[a[index] % period] -= 1
        terms[b[index] % period] += 1
        terms[period + a[2]] -= 1
        terms[period + b[2]] += 1
        terms[-1] = ranks[right] - ranks[left]
        vectors.append([value % FIELD for value in terms])
    return vectors


def subtract_pivots(row, pivots, order):
    working = row.copy()
    for col in order:
        factor = working[col]
        if factor:
            for k, value in pivots[col]:
                working[k] = (working[k] - factor * value) % FIELD
    return working


def echelon(vectors, indexes):
    # Right-to-left dense elimination on reversed physical occurrence order.
    # Keep the RHS separate from the coefficient pivot order.
    pivots, order = {}, []
    inconsistent = False
    for i in reversed(indexes):
        reduced = subtract_pivots(vectors[i], pivots, order)
        pivot = next((j for j in range(len(reduced) - 2, -1, -1) if reduced[j]), None)
        if pivot is None:
            inconsistent |= reduced[-1] != 0
        else:
            inverse = pow(reduced[pivot], -1, FIELD)
            pivots[pivot] = [(j, x * inverse % FIELD) for j, x in enumerate(reduced) if x]
            order = sorted(pivots, reverse=True)
    return pivots, order, int(inconsistent)


def weighed_sum(vectors, weights, permitted):
    total = [0] * len(vectors[0])
    assert len({i for i, _ in weights}) == len(weights)
    for index, coefficient in weights:
        assert index in permitted and 0 < coefficient < FIELD
        total = [a + coefficient * b for a, b in zip(total, vectors[index])]
    return [value % FIELD for value in total]


def confirm_conflict(vectors, proof, permitted):
    assert proof["at"] in permitted
    total = weighed_sum(vectors, proof["weights"], permitted)
    assert not any(total[:-1]) and total[-1] == proof["rhs"] != 0


def confirm_consistency(vectors, item, all_ids):
    if "witness" in item:
        solution = dict(item["witness"])
        for vector in vectors:
            assert sum(coefficient * vector[col] for col, coefficient in solution.items()) % FIELD == vector[-1]
        return
    proof = item["consistency_proof"]
    assert [row["pivot"] for row in proof] == sorted({row["pivot"] for row in proof})
    assert len(proof) == item["rank"]
    for row in proof:
        combination = weighed_sum(vectors, row["weights"], all_ids)
        assert combination[-1] == row["rhs"]
        assert [[j, x] for j, x in enumerate(combination[:-1]) if x] == row["terms"]
        assert row["terms"][0] == [row["pivot"], 1]


def verify_scan(sites, columns, nrows, ranks, receipt):
    all_ids = list(range(len(columns)))
    odd = [i for i, (n, _, _, _) in enumerate(columns) if n in range(1, 19, 2)]
    seen = {endpoint for i in odd for endpoint in columns[i][2:]}
    even = sorted(set(all_ids) - set(odd))
    holdout = [i for i in even if seen.isdisjoint(columns[i][2:])]
    assert (len(odd), len(even), holdout) == (receipt["training_count"], receipt["even_count"], receipt["holdout"])
    assert dict(Counter(str(columns[i][0]) for i in holdout)) == receipt["holdout_by_passage"]
    assert [(r["clock"], r["period"]) for r in receipt["settings"]] == [
        (c, p) for c in ("body", "row") for p in range(1, 37)
    ]
    tally = Counter()
    for item in receipt["settings"]:
        rows = dense_rows(sites, columns, item["clock"], item["period"], nrows, ranks)
        canonical = [[[(j, x) for j, x in enumerate(r[:-1]) if x], r[-1]] for r in rows]
        digest = hashlib.sha256(json.dumps(canonical, separators=(",", ":")).encode()).hexdigest()
        assert digest == item["equation_sha256"]
        full, _, inconsistent = echelon(rows, all_ids)
        assert len(full) == item["rank"] and inconsistent == bool(item["conflict"])
        tally["equations"] += len(rows)
        if inconsistent:
            confirm_conflict(rows, item["conflict"], all_ids)
            tally["full_conflicts"] += 1
        else:
            confirm_consistency(rows, item, all_ids)
            tally["consistent_settings"] += 1
        train, order, inconsistent = echelon(rows, odd)
        transfer = item["transfer"]
        assert len(train) == transfer["training_rank"] and inconsistent == bool(transfer["training_conflict"])
        tally["holdout_checks"] += len(holdout)
        if inconsistent:
            confirm_conflict(rows, transfer["training_conflict"], odd)
            tally["training_conflicts"] += 1
        forecasts = {}
        for i in holdout:
            remaining = subtract_pivots(rows[i], train, order)
            if not any(remaining[:-1]):
                forecasts[i] = (rows[i][-1] - remaining[-1]) % FIELD
        assert list(forecasts) == transfer["forced"]
        assert len(echelon(rows, list(forecasts))[0]) == transfer["forced_rank"]
        matched, mismatched = [], []
        if not inconsistent:
            for i, prediction in forecasts.items():
                (matched if prediction == rows[i][-1] else mismatched).append(i)
            for key, expected in (("matches", matched), ("mismatches", mismatched)):
                assert [entry["index"] for entry in transfer[key]] == expected
                for forecast in transfer[key]:
                    i = forecast["index"]
                    total = weighed_sum(rows, forecast["weights"], odd)
                    assert total[:-1] == rows[i][:-1] and total[-1] == forecast["rhs"] == forecasts[i]
                    tally["forecasts_replayed"] += 1
        else:
            assert not transfer["matches"] and not transfer["mismatches"]
        chosen, used = [], set()
        for i in matched:
            if used.isdisjoint(columns[i][2:]) and len(echelon(rows, chosen + [i])[0]) > len(chosen):
                chosen.append(i)
                used.update(columns[i][2:])
        assert chosen == transfer["independent_matches"]
    return tally


def verify_supplied_key(sites, columns, frames, pack):
    index = {"body": 1, "row": 3}[pack["clock"]]
    pads, offsets = pack["pads"], pack["offsets"]
    ciphertext = []
    per_panel = {p: [frames[p]] for p in PANELS}
    assert len(pack["source"]) == len(sites)
    for site, plaintext in zip(sites, pack["source"]):
        panel, row = site[0], site[2]
        pad = pads[panel if pack["separate"] else "shared"]
        residue = (plaintext + pad[site[index] % pack["period"]] + offsets[row]) % FIELD
        ciphertext.append(residue)
        per_panel[panel].append(residue)
    assert ciphertext == pack["ranks"] and set(ciphertext) == set(range(FIELD))
    assert all(tape[1] == 66 and all(a != b for a, b in zip(tape, tape[1:])) for tape in per_panel.values())
    assert all(pack["source"][a] == pack["source"][b] for _, _, a, b in columns)
    return len(ciphertext), len(columns)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("controls", "eyes"))
    args = parser.parse_args()
    start = perf_counter()
    sites, columns, _, frames, nrows = load_csv_geometry()
    summary = Counter()
    if args.stage == "eyes":
        geometry = json.loads((OUTPUT / "geometry.json").read_text())
        assert geometry["sites"] == sites and geometry["columns"] == columns
        assert geometry["physical_rows"] == nrows and geometry["frames"] == frames
        receipt = json.loads((OUTPUT / "eyes.json").read_text())
        summary.update(verify_scan(sites, columns, nrows, [s[-1] for s in sites], receipt))
    else:
        for case in range(12):
            for arm in range(2):
                path = OUTPUT / f"control_{case:02d}_{arm}.json"
                pack = json.loads(path.read_text())
                assert pack["case"] == case and pack["separate"] == bool(arm)
                assert pack["seed"] == 40120261205 + 2 * case + arm and 1 <= pack["attempts"] <= 128
                cells, pairs = verify_supplied_key(sites, columns, frames, pack)
                summary["supplied_cells"] += cells
                summary["supplied_copy_occurrences"] += pairs
                summary.update(verify_scan(sites, columns, nrows, pack["ranks"], pack["census"]))
                print("verified", path.name, flush=True)
    summary["seconds"] = round(perf_counter() - start, 6)
    (OUTPUT / f"replay_{args.stage}.json").write_text(json.dumps(summary, sort_keys=True) + "\n")
    print(dict(summary))


if __name__ == "__main__":
    main()
