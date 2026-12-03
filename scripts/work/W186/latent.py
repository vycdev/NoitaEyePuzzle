"""Audit the information in additional registered, nonliteral additive copies."""

import argparse
from collections import Counter
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
from time import perf_counter

from replay import primitive
from primary import MODULUS, OUT, PERIODS, Donors, file_hash, keys, seed, utc, write


ROOT_SEED = "W186|latent-v1"
WIDTH = 7
PLAN = OUT / "latent_plan.json"


def block_edges(period, distance):
    return [(i, (distance + i) % period) for i in range(WIDTH)]


def span_edges(period, start):
    return [((start + j) % period, (start + j + 1) % period) for j in range(WIDTH)]


def connected(period, edges):
    parents = list(range(period))

    def find(vertex):
        while parents[vertex] != vertex:
            vertex = parents[vertex]
        return vertex

    components = period
    for a, b in edges:
        x, y = find(a), find(b)
        if x != y:
            parents[x] = y
            components -= 1
    return components == 1


def topology(period, distance):
    started = perf_counter()
    bound = (period - 8 + WIDTH - 1) // WIDTH
    base = block_edges(period, distance)
    span_cache = [span_edges(period, a) for a in range(period)]
    for count, starts in enumerate(combinations(range(period), bound), 1):
        if perf_counter() - started >= 30:
            return {"status": "UNKNOWN", "bound": bound, "examined": count - 1}
        extensions = [edge for a in starts for edge in span_cache[a]]
        if connected(period, base + extensions):
            return {"status": "connected", "bound": bound, "examined": count, "starts": starts}
    return {"status": "no_witness_at_lower_bound", "bound": bound, "examined": count}


def freeze():
    before, clock = utc(), perf_counter()
    layouts = {f"{period}/{distance}": topology(period, distance)
               for period in PERIODS for distance in range(8, period - 7)}
    cohorts = []
    for period in PERIODS:
        for index in range(32):
            block, key, _ = keys(period, index, ROOT_SEED)
            distance = (block[1] - block[0]) % period
            layout = layouts[f"{period}/{distance}"]
            if layout["status"] != "connected":
                cohorts.append({"period": period, "index": index, "status": layout["status"]})
                continue
            starts = [(phase + block[0]) % period for phase in layout["starts"]]
            phase_pairs = [tuple(block)] + [(a, (a + 1) % period) for a in starts + starts]
            sites = [(slot * 5 * period + period + a, slot * 5 * period + 3 * period + b)
                     for slot, (a, b) in enumerate(phase_pairs)]
            cohorts.append({"period": period, "index": index, "key": key, "status": "connected",
                            "distance": distance, "block": block, "sites": sites})
    write(PLAN, {"start_utc": before, "end_utc": utc(), "seconds": perf_counter() - clock,
                 "seed_root": ROOT_SEED, "program_sha256": file_hash(Path(__file__)),
                 "layout_census": layouts, "cohort": cohorts})
    print("topologies", dict(Counter(layout["status"] for layout in layouts.values())),
          "layouts examined", sum(layout["examined"] for layout in layouts.values()))


def potentials(period, edges):
    """Solve each component by path integration, recording all contradictions."""
    neighbors = [[] for _ in range(period)]
    for a, b, delta in edges:
        neighbors[a].append((b, delta))
        neighbors[b].append((a, -delta))
    values = [None] * period
    components = []
    legal = True
    for root in range(period):
        if values[root] is not None:
            continue
        values[root] = 0
        pending = [root]
        component = []
        while pending:
            a = pending.pop()
            component.append(a)
            for b, delta in neighbors[a]:
                required = (values[a] + delta) % MODULUS
                if values[b] is None:
                    values[b] = required
                    pending.append(b)
                else:
                    legal &= values[b] == required
        components.append(sorted(component))
    return legal, values, components


def elimination(period, edges):
    """Independently compute coefficient rank and augmented consistency over F_83."""
    pivots = {}
    legal = True
    for a, b, delta in edges:
        row = [0] * (period + 1)
        row[a] -= 1
        row[b] += 1
        row[-1] = delta
        for col in sorted(pivots):
            weight = row[col] % MODULUS
            if weight:
                row = [(x - weight * y) % MODULUS for x, y in zip(row, pivots[col])]
        first = next((i for i in range(period) if row[i] % MODULUS), None)
        if first is None:
            legal &= row[-1] % MODULUS == 0
        else:
            inverse = pow(row[first], -1, MODULUS)
            pivots[first] = [(x * inverse) % MODULUS for x in row]
    return len(pivots), legal


def flatten(families):
    return [edge for group in families for edge in group]


def read_difference(ciphertext, sites, period):
    return [[((a + i) % period, (b + i) % period, (ciphertext[b + i] - ciphertext[a + i]) % MODULUS)
             for i in range(WIDTH)] for a, b in sites]


def check_rotations(period, families, key):
    rows = flatten(families)
    return [origin for origin in range(period)
            if all((key[(b + origin) % period] - key[(a + origin) % period]) % MODULUS == delta
                   for a, b, delta in rows)]


def check_stage(period, families):
    edges = flatten(families)
    legal, values, components = potentials(period, edges)
    rank, compatible = elimination(period, edges)
    assert legal == compatible and rank == period - len(components)
    return legal, values, components


def one_cell_faults(period, families):
    rows = flatten(families)
    detected = 0
    tested = 0
    for i in range(WIDTH, len(rows)):
        a, b, delta = rows[i]
        altered = rows.copy()
        altered[i] = (a, b, (delta + 1) % MODULUS)
        verdict = not potentials(period, altered)[0]
        assert verdict == (not elimination(period, altered)[1])
        unaffected = rows[:i] + rows[i + 1:]
        # A nonzero change is detected if the original edge still has an alternate path.
        components = potentials(period, unaffected)[2]
        bridge = not any(a in cluster and b in cluster for cluster in components)
        assert verdict == (not bridge)
        tested += 1
        detected += verdict
    return {"tested": tested, "detected": detected}


def whole_family_faults(period, full, ct, sites, key):
    half = (len(full) - 1) // 2
    minimum = full[:1 + half]
    witnesses = []
    for i in range(1, half + 1):
        intact = minimum[:i] + minimum[i + 1:]
        legal, _, components = check_stage(period, intact)
        assert legal and len(components) > 1
        changed = components[1]
        changed_mask = set(changed)
        altered_key = [(value + (phase in changed_mask)) % MODULUS for phase, value in enumerate(key)]
        target = [(a, b, (altered_key[b] - altered_key[a]) % MODULUS) for a, b, _ in minimum[i]]
        assert target != minimum[i]
        altered = minimum[:i] + [target] + minimum[i + 1:]
        ok, reconstructed, _ = check_stage(period, altered)
        assert ok and reconstructed == [(value - altered_key[0]) % MODULUS for value in altered_key]

        # Change only the selected physical receiver in one of the two independent families.
        for j in (i, i + half):
            disturbed = ct.copy()
            receiver = sites[j][1]
            for k, (_, _, d) in enumerate(target):
                disturbed[receiver + k] = (disturbed[receiver + k] + d - full[j][k][2]) % MODULUS
            observed = read_difference(disturbed, sites, period)
            assert observed[j] == target and observed[:j] == full[:j] and observed[j + 1:] == full[j + 1:]
            assert not check_stage(period, observed)[0]
        witnesses.append({"family": i, "free_component": changed,
                          "wrong_receiver_cells": sum(x != y for x, y in zip(target, minimum[i])),
                          "new_differences": [delta for _, _, delta in target]})
    return witnesses


def previous_sources(pool, primary_widths):
    removed_windows = set()
    for name in ("primary", "boundaries"):
        artifact = json.loads((OUT / f"{name}.json").read_text())
        sets = (artifact["cases"],) if name == "primary" else (
            artifact["boundary_cases"], artifact["compensation_cases"])
        for cases in sets:
            for case in cases:
                for i, (runo, window, start) in enumerate(case["sources"]):
                    if name == "primary":
                        phase_counts = primary_widths[case["period"], case["index"]]
                        width = phase_counts[i]
                    else:
                        width = case.get("width", 9)
                    removed_windows.add((runo, window))
                    pool.literals.add(pool.runes[runo][start:start + width])
    return removed_windows


def score_case(plan, donors):
    period, index, sites, key = [plan[name] for name in ("period", "index", "sites", "key")]
    assert primitive(key) == period
    source_rng = seed(ROOT_SEED, "sources", period, index)
    draws = [donors.draw(source_rng, WIDTH) for _ in sites]
    rng = seed(ROOT_SEED, "filler", period, index)
    length = len(sites) * 5 * period
    plain = [rng.randrange(MODULUS) for _ in range(length)]
    used = set()
    for (a, b), (_, donor) in zip(sites, draws):
        for start in (a, b):
            positions = set(range(start, start + WIDTH))
            assert not used & positions and max(positions) < length
            used.update(positions)
            plain[start:start + WIDTH] = donor
    ciphertext = [(rank + key[t % period]) % MODULUS for t, rank in enumerate(plain)]
    observed = read_difference(ciphertext, sites, period)
    assert all(delta == 0 for _, _, delta in observed[0])
    assert all(delta != 0 for _, _, delta in flatten(observed[1:]))
    spans = (len(sites) + 1) // 2
    minimum = observed[:spans]
    stages = {"initial": observed[:1], "minimal": minimum, "doubled": observed}
    receipts = {}
    for name, families in stages.items():
        legal, recovered, components = check_stage(period, families)
        assert legal
        assert len(components) == (period - 7 if name == "initial" else 1)
        rotations = check_rotations(period, families, key)
        if name != "initial":
            assert rotations == [0] and recovered == [(x - key[0]) % MODULUS for x in key]
            adjusted = [(x + key[0]) % MODULUS for x in plain]
            independent = [(x + s) % MODULUS for x, s in zip(adjusted, recovered * (length // period))]
            assert independent == ciphertext
        receipts[name] = {"components": len(components), "origin_rotations": rotations,
                          "single_faults": one_cell_faults(period, families)}
    assert receipts["doubled"]["single_faults"]["detected"] == 2 * WIDTH * (spans - 1)
    return {"period": period, "index": index, "sources": [at for at, _ in draws],
            "cipher_sha256": sha256(bytes(ciphertext)).hexdigest(),
            "deltas": [[delta for _, _, delta in family] for family in observed], "stages": receipts,
            "whole_faults": whole_family_faults(period, observed, ciphertext, sites, key)}


def run():
    before, clock = utc(), perf_counter()
    plan = json.loads(PLAN.read_text())
    assert plan["program_sha256"] == file_hash(Path(__file__))
    donors = Donors(ROOT_SEED)
    primary = json.loads((OUT / "plan.json").read_text())
    primary_widths = {(case["period"], case["index"]): [site[2] for site in case["sites"]]
                      for case in primary["cases"]}
    excluded = previous_sources(donors, primary_widths)
    donors.unused = (item for item in donors.windows if item not in excluded)
    results = [score_case(case, donors) for case in plan["cohort"] if case["status"] == "connected"]
    report = {"start_utc": before, "end_utc": utc(), "seconds": perf_counter() - clock,
              "plan_sha256": file_hash(PLAN), "cases": results}
    write(OUT / "latent.json", report)
    for period in PERIODS:
        cases = [case for case in results if case["period"] == period]
        for stage in ("initial", "minimal", "doubled"):
            faults = [case["stages"][stage]["single_faults"] for case in cases]
            print(period, stage, "sheets", len(cases),
                  "rotations", dict(Counter(len(case["stages"][stage]["origin_rotations"]) for case in cases)),
                  "single faults", sum(x["detected"] for x in faults), "/", sum(x["tested"] for x in faults))
        print(period, "whole-family faults", sum(len(case["whole_faults"]) for case in cases))
    print("seconds", report["seconds"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("freeze", "run"))
    if parser.parse_args().stage == "freeze":
        freeze()
    else:
        run()
