"""Drop the period bound and test flexible row corrections without decoding."""

import argparse
import random
from collections import defaultdict
from itertools import combinations
from time import perf_counter

from geometry import load_geometry, source_components, write_json
from linear import add_scaled, system


DESIGNS = "ABCDE"
FIELD = 83


def site_terms(site, design):
    row = {("offset", site.row_id): 1}
    if design != "B":
        row["body", site.time] = 1
    if design in "BC":
        row["row", site.row_time] = 1
    if design in "DE":
        row["panel_row", site.panel, site.row_time] = 1
    if design == "E" and site.row_time:
        row["slope", site.row_id] = site.row_time
    return row


def design_matrix(geometry, design):
    per_site = [site_terms(site, design) for site in geometry.sites]
    keys = sorted(set().union(*(row.keys() for row in per_site)))
    lookup = {parameter: i for i, parameter in enumerate(keys)}
    site_rows = [{lookup[key]: coefficient for key, coefficient in row.items()} for row in per_site]
    differences = []
    for c in geometry.columns:
        row = dict(site_rows[c.right])
        add_scaled(row, site_rows[c.left], -1, FIELD)
        differences.append(row)
    return keys, site_rows, differences


def scopes(geometry, design):
    by_core = {n: [] for n in range(1, 19)}
    for i, c in enumerate(geometry.columns):
        by_core[c.passage].append(i)
    groups = {f"P{n:02d}": indices for n, indices in by_core.items()}
    groups["early"] = sum((by_core[n] for n in range(1, 6)), [])
    groups["late"] = sum((by_core[n] for n in range(6, 19)), [])
    groups["all"] = groups["early"] + groups["late"]
    if design == "E":
        for a, b in combinations(by_core, 2):
            groups[f"P{a:02d}+P{b:02d}"] = by_core[a] + by_core[b]
    return groups


def anonymous_scan(symbolic, indexes, key_count):
    basis = system(symbolic, [0] * len(symbolic), indexes)
    classes = defaultdict(list)
    projections = {}
    for label in range(FIELD):
        residue, provenance, _ = basis.reduce({key_count + label: 1})
        signature = tuple(sorted(residue.items()))
        classes[signature].append(label)
        projections[label] = provenance
    collisions = sorted(members for members in classes.values() if len(members) > 1)
    proof = None
    if collisions:
        smaller, larger = collisions[0][:2]
        weights = dict(projections[smaller])
        add_scaled(weights, projections[larger], -1, FIELD)
        proof = {"glyphs": [smaller, larger], "weights": sorted(weights.items())}
    return {"rank": basis.rank, "forced_classes": collisions, "conflict": proof}


def check_design(geometry, design, ranks, full_only=False, known_chart=None):
    keys, _, differences = design_matrix(geometry, design)
    if known_chart is None:
        known_chart = list(range(FIELD))
    values = [(known_chart[ranks[c.right]] - known_chart[ranks[c.left]]) % FIELD
              for c in geometry.columns]
    symbolic = []
    for row, c in zip(differences, geometry.columns):
        extended = dict(row)
        add_scaled(extended, {len(keys) + ranks[c.left]: 1}, 1, FIELD)
        add_scaled(extended, {len(keys) + ranks[c.right]: 1}, -1, FIELD)
        symbolic.append(extended)
    selected = scopes(geometry, design)
    if full_only:
        selected = {"all": selected["all"]}
    result = {}
    for scope, indexes in selected.items():
        fixed = system(differences, values, indexes)
        result[scope] = {"occurrences": len(indexes), "rank": fixed.rank,
                         "conflict": fixed.conflict,
                         "anonymous": anonymous_scan(symbolic, indexes, len(keys))}
    return {"keys": keys, "scopes": result}


def relabel(geometry, ranks, rng):
    pinned = {66, *geometry.frames.values()}
    domain = sorted(set(range(FIELD)) - pinned)
    shuffled = domain.copy()
    rng.shuffle(shuffled)
    mapping = list(range(FIELD))
    inverse = list(range(FIELD))
    for before, after in zip(domain, shuffled):
        mapping[before] = after
        inverse[after] = before
    return mapping, inverse, [mapping[x] for x in ranks]


def plant(geometry, design, repeat, seed=None, lead_rank=66):
    groups, membership = source_components(geometry)
    keys, site_rows, _ = design_matrix(geometry, design)
    if seed is None:
        seed = 40120261300 + 10 * DESIGNS.index(design) + repeat
    rng = random.Random(seed)
    edges = [edge for tape in geometry.panel_sites.values() for edge in zip(tape, tape[1:])]
    constraints = defaultdict(list)
    for a, b in edges:
        constraints[membership[a]].append((a, b))
        constraints[membership[b]].append((b, a))
    for attempt in range(1, 129):
        key = [rng.randrange(FIELD) for _ in keys]
        shift = [sum(key[i] * w for i, w in row.items()) % FIELD for row in site_rows]
        sources = {}
        for tape in geometry.panel_sites.values():
            index = tape[0]
            group = membership[index]
            expected = (lead_rank - shift[index]) % FIELD
            if sources.setdefault(group, expected) != expected:
                break
        else:
            for group, _ in enumerate(groups):
                allowed = set(range(FIELD))
                for a, b in constraints[group]:
                    neighbor = membership[b]
                    if neighbor == group:
                        if shift[a] == shift[b]:
                            allowed.clear()
                    elif neighbor in sources:
                        allowed.discard((sources[neighbor] + shift[b] - shift[a]) % FIELD)
                if not allowed or (group in sources and sources[group] not in allowed):
                    break
                if group not in sources:
                    sources[group] = rng.choice(sorted(allowed))
            else:
                plaintext = [sources[membership[i]] for i in range(len(geometry.sites))]
                ranks = [(p + q) % FIELD for p, q in zip(plaintext, shift)]
                if set(ranks) == set(range(FIELD)):
                    _, inverse, renamed = relabel(geometry, ranks, rng)
                    named = check_design(geometry, design, ranks, full_only=True)
                    recharted = check_design(geometry, design, renamed, full_only=True, known_chart=inverse)
                    canonical = check_design(geometry, design, renamed, full_only=True)
                    for good in (named, recharted):
                        assert good["scopes"]["all"]["conflict"] is None
                        assert good["scopes"]["all"]["anonymous"]["conflict"] is None
                    return {"design": design, "repeat": repeat, "seed": seed, "attempts": attempt,
                            "source": plaintext, "ranks": ranks, "key": key, "named": named,
                            "inverse": inverse, "renamed": renamed, "recharted": recharted,
                            "canonical_after_rename": canonical}
    raise RuntimeError(f"control {design}/{repeat} could not meet the output constraints")


def run_eyes(geometry):
    observed = [s.rank for s in geometry.sites]
    counts = {}
    for design in DESIGNS:
        start = perf_counter()
        screen = check_design(geometry, design, observed)
        screen["seconds"] = round(perf_counter() - start, 6)
        write_json(f"relax_{design}.json", screen)
        counts[design] = (sum(r["conflict"] is not None for r in screen["scopes"].values()),
                          sum(r["anonymous"]["conflict"] is not None for r in screen["scopes"].values()))
    print("known and anonymous conflicts by design", counts)


def run_relabels(geometry):
    start = perf_counter()
    rng = random.Random(40120261400)
    eye = [s.rank for s in geometry.sites]
    baseline = {d: check_design(geometry, d, eye, full_only=True)["scopes"]["all"] for d in DESIGNS}
    results = []
    for _ in range(12):
        mapping, inverse, ranks = relabel(geometry, eye, rng)
        designs = {d: check_design(geometry, d, ranks, full_only=True)["scopes"]["all"] for d in DESIGNS}
        for d, result in designs.items():
            classes = sorted(sorted(inverse[k] for k in group) for group in result["anonymous"]["forced_classes"])
            assert classes == baseline[d]["anonymous"]["forced_classes"]
        results.append({"mapping": mapping, "designs": designs})
    write_json("relax_relabels.json", {"controls": results, "seconds": round(perf_counter() - start, 6)})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("controls", "eyes", "relabels"))
    args = parser.parse_args()
    geometry = load_geometry()
    if args.stage == "controls":
        start = perf_counter()
        packs = [plant(geometry, design, repeat) for design in DESIGNS for repeat in range(2)]
        write_json("relax_controls.json", {"plants": packs, "seconds": round(perf_counter() - start, 6)})
    elif args.stage == "eyes":
        run_eyes(geometry)
    else:
        run_relabels(geometry)


if __name__ == "__main__":
    main()
