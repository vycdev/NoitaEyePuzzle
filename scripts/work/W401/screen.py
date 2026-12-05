"""W401 shared additive pad census and supplied-key controls."""

import argparse
import hashlib
import json
import random
from collections import Counter, defaultdict
from time import perf_counter

from geometry import load_geometry, source_components, split, write_json
from linear import Basis, add_scaled, system


PERIODS = range(1, 37)
CLOCKS = ("body", "row")
PLANT_PERIODS = (1, 2, 5, 11, 23, 36)
FIELD = 83


def time_at(site, clock):
    return site.time if clock == "body" else site.row_time


def equation_rows(geometry, clock, period):
    sites = geometry.sites
    rows = []
    for c in geometry.columns:
        a, b = sites[c.left], sites[c.right]
        row = {}
        add_scaled(row, {time_at(a, clock) % period: 1}, -1, FIELD)
        add_scaled(row, {time_at(b, clock) % period: 1}, 1, FIELD)
        add_scaled(row, {period + a.row_id: 1}, -1, FIELD)
        add_scaled(row, {period + b.row_id: 1}, 1, FIELD)
        rows.append(row)
    return rows


def transfer(geometry, rows, values, odd, held):
    basis = system(rows, values, odd)
    forced_rows = Basis()
    independent_rows = Basis()
    used_endpoints = set()
    forced = []
    matches = []
    mismatches = []
    independent = []
    for index in held:
        residual, proof, rhs = basis.reduce(rows[index])
        if residual:
            continue
        forced_rows.feed(rows[index], 0, index)
        forced.append(index)
        if basis.conflict is not None:
            continue
        forecast = {"index": index, "rhs": rhs, "weights": sorted(proof.items())}
        if rhs != values[index]:
            mismatches.append(forecast)
            continue
        matches.append(forecast)
        column = geometry.columns[index]
        endpoints = {column.left, column.right}
        if not endpoints & used_endpoints and independent_rows.reduce(rows[index])[0]:
            independent_rows.feed(rows[index], 0, index)
            independent.append(index)
            used_endpoints.update(endpoints)
    return {
        "training_rank": basis.rank,
        "training_conflict": basis.conflict,
        "forced": forced,
        "forced_rank": forced_rows.rank,
        "matches": matches,
        "mismatches": mismatches,
        "independent_matches": independent,
    }


def scan(geometry, ranks, is_control=False):
    values = [(ranks[c.right] - ranks[c.left]) % FIELD for c in geometry.columns]
    odd, even, held = split(geometry)
    assert len(held) == len({(geometry.columns[i].left, geometry.columns[i].right) for i in held})
    rows_by_setting = []
    for clock in CLOCKS:
        for period in PERIODS:
            rows = equation_rows(geometry, clock, period)
            fitted = system(rows, values)
            forecast = transfer(geometry, rows, values, odd, held)
            serialized = [[sorted(row.items()), rhs] for row, rhs in zip(rows, values)]
            digest = hashlib.sha256(json.dumps(serialized, separators=(",", ":")).encode()).hexdigest()
            receipt = {"clock": clock, "period": period, "rank": fitted.rank, "equation_sha256": digest,
                       "conflict": fitted.conflict, "transfer": forecast}
            if fitted.conflict is None:
                if is_control:
                    witness = fitted.witness()
                    assert all(
                        sum(weight * witness.get(col, 0) for col, weight in row.items()) % FIELD == rhs
                        for row, rhs in zip(rows, values)
                    )
                    receipt["witness"] = sorted(witness.items())
                else:
                    receipt["consistency_proof"] = fitted.consistency_proof()
            rows_by_setting.append(receipt)
    return {
        "training_count": len(odd), "even_count": len(even), "holdout": held,
        "holdout_by_passage": dict(sorted(Counter(geometry.columns[i].passage for i in held).items())),
        "settings": rows_by_setting,
    }


def make_plant(geometry, clock, period, number, separate):
    groups, membership = source_components(geometry)
    seed = 40120261205 + 2 * number + int(separate)
    rng = random.Random(seed)
    adjacent = [[] for _ in groups]
    for indices in geometry.panel_sites.values():
        for a, b in zip(indices, indices[1:]):
            ga, gb = membership[a], membership[b]
            adjacent[ga].append((a, b, gb))
            adjacent[gb].append((b, a, ga))
    alphabet = set(range(FIELD))
    for attempt in range(1, 129):
        pads = {
            key: [rng.randrange(FIELD) for _ in range(period)]
            for key in (geometry.panel_sites if separate else ("shared",))
        }
        offsets = [rng.randrange(FIELD) for _ in range(geometry.row_count)]
        shifts = [
            (pads[s.panel if separate else "shared"][time_at(s, clock) % period] + offsets[s.row_id]) % FIELD
            for s in geometry.sites
        ]
        anchors = defaultdict(set)
        for indices in geometry.panel_sites.values():
            index = indices[0]
            anchors[membership[index]].add((66 - shifts[index]) % FIELD)
        if any(len(values) != 1 for values in anchors.values()):
            continue
        source = {g: next(iter(values)) for g, values in anchors.items()}
        for g, edges in enumerate(adjacent):
            forbidden = set()
            impossible = False
            for a, b, neighbor in edges:
                if g == neighbor:
                    impossible |= shifts[a] == shifts[b]
                elif neighbor in source:
                    forbidden.add((source[neighbor] + shifts[b] - shifts[a]) % FIELD)
            if impossible or (g in source and source[g] in forbidden):
                break
            if g not in source:
                options = sorted(alphabet - forbidden)
                if not options:
                    break
                source[g] = rng.choice(options)
        else:
            plaintext = [source[membership[i]] for i in range(len(geometry.sites))]
            ranks = [(x + shift) % FIELD for x, shift in zip(plaintext, shifts)]
            if set(ranks) != alphabet:
                continue
            return {
                "case": number, "separate": separate, "seed": seed, "attempts": attempt,
                "clock": clock, "period": period, "ranks": ranks,
                "source": plaintext, "pads": pads, "offsets": offsets,
            }
    raise RuntimeError(f"control {number}/{separate} exhausted its 128 draws")


def controls(geometry):
    for n, (clock, period) in enumerate((c, p) for c in CLOCKS for p in PLANT_PERIODS):
        for separate in (False, True):
            start = perf_counter()
            pack = make_plant(geometry, clock, period, n, separate)
            pack["census"] = scan(geometry, pack["ranks"], is_control=True)
            matching = next(row for row in pack["census"]["settings"]
                            if row["clock"] == clock and row["period"] == period)
            if not separate or period == 1:
                assert matching["conflict"] is None
                assert matching["transfer"]["training_conflict"] is None
                assert not matching["transfer"]["mismatches"]
            pack["seconds"] = round(perf_counter() - start, 6)
            path = write_json(f"control_{n:02d}_{int(separate)}.json", pack)
            full = sum(row["conflict"] is None for row in pack["census"]["settings"])
            print(path.name, clock, period, "survivors", full, "seconds", pack["seconds"], flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("controls", "eyes"))
    args = parser.parse_args()
    start = perf_counter()
    geometry = load_geometry()
    if args.stage == "controls":
        controls(geometry)
    else:
        geometry_receipt = geometry.describe() | geometry.signature()
        write_json("geometry.json", geometry_receipt)
        census = scan(geometry, [site.rank for site in geometry.sites])
        census["seconds"] = round(perf_counter() - start, 6)
        write_json("eyes.json", census)
        print("eye settings", len(census["settings"]), "seconds", census["seconds"])


if __name__ == "__main__":
    main()
