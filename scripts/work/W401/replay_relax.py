"""Replay the unwrapped-pad screens using CSV rows and dense elimination."""

import argparse
import json
from collections import Counter, defaultdict
from time import perf_counter

from replay import FIELD, OUTPUT, confirm_conflict, echelon, load_csv_geometry, subtract_pivots, weighed_sum


def response(site, kind):
    panel, tick, row, phase, _ = site
    entries = [(('offset', row), 1)]
    if kind in ('A', 'C', 'D', 'E'):
        entries.append((('body', tick), 1))
    if kind in ('B', 'C'):
        entries.append((('row', phase), 1))
    if kind in ('D', 'E'):
        entries.append((('panel_row', panel, phase), 1))
    if kind == 'E' and phase != 0:
        entries.append((('slope', row), phase))
    return entries


def rebuild(sites, columns, ranks, kind, chart):
    cells = [response(s, kind) for s in sites]
    keys = sorted({term for cell in cells for term, _ in cell})
    index = {term: len(keys) - 1 - i for i, term in enumerate(keys)}
    numeric, symbolic = [], []
    for _, _, a, b in columns:
        coefficients = [0] * len(keys)
        for i, mark in ((a, -1), (b, 1)):
            for k, weight in cells[i]:
                j = index[k]
                coefficients[j] = (coefficients[j] + mark * weight) % FIELD
        lhs = [0] * FIELD
        lhs[ranks[a]] += 1
        lhs[ranks[b]] -= 1
        numeric.append(coefficients + [(chart[ranks[b]] - chart[ranks[a]]) % FIELD])
        symbolic.append([value % FIELD for value in lhs] + coefficients + [0])
    return keys, cells, numeric, symbolic


def independent_scopes(columns, kind, full_only):
    named = {"all": list(range(len(columns)))}
    if not full_only:
        named["early"] = [i for i, c in enumerate(columns) if c[0] <= 5]
        named["late"] = [i for i, c in enumerate(columns) if c[0] > 5]
        for a in range(1, 19):
            named[f"P{a:02d}"] = [i for i, c in enumerate(columns) if c[0] == a]
            if kind == "E":
                for b in range(a + 1, 19):
                    named[f"P{a:02d}+P{b:02d}"] = [i for i, c in enumerate(columns) if c[0] in (a, b)]
    return named


def verify_one(sites, columns, design, ranks, payload, tally, chart=None, full_only=False):
    if chart is None:
        chart = list(range(FIELD))
    keys, _, fixed, symbolic = rebuild(sites, columns, ranks, design, chart)
    if "keys" in payload:
        assert payload["keys"] == [list(key) for key in keys]
    scopes = independent_scopes(columns, design, full_only)
    assert payload["scopes"].keys() == scopes.keys()
    for name, ids in scopes.items():
        row = payload["scopes"][name]
        assert len(ids) == row["occurrences"]
        fixed_pivots, _, mismatch = echelon(fixed, ids)
        assert len(fixed_pivots) == row["rank"] and mismatch == bool(row["conflict"])
        if mismatch:
            confirm_conflict(fixed, row["conflict"], ids)
            tally["fixed_certificates"] += 1
        anonymous = row["anonymous"]
        pivots, order, contradiction = echelon(symbolic, ids)
        assert not contradiction and len(pivots) == anonymous["rank"]
        named_classes = defaultdict(list)
        for k in range(FIELD):
            unit = [0] * len(symbolic[0])
            unit[k] = 1
            residue = tuple(subtract_pivots(unit, pivots, order))
            named_classes[residue].append(k)
        collision_classes = sorted(labels for labels in named_classes.values() if len(labels) > 1)
        assert collision_classes == anonymous["forced_classes"]
        assert bool(collision_classes) == bool(anonymous["conflict"])
        if collision_classes:
            proof = anonymous["conflict"]
            a, b = proof["glyphs"]
            assert a != b
            expected = [0] * len(symbolic[0])
            expected[a], expected[b] = 1, FIELD - 1
            assert weighed_sum(symbolic, proof["weights"], ids) == expected
            tally["anonymous_certificates"] += 1
        tally["scopes"] += 1
        tally["glyph_projections"] += FIELD


def check_supplied(sites, columns, frames, pack):
    design = pack["design"]
    keys, cells, _, _ = rebuild(sites, columns, pack["ranks"], design, list(range(FIELD)))
    supplied = dict(zip(keys, pack["key"]))
    assert len(supplied) == len(keys)
    tapes = {p: [frames[p]] for p in frames}
    for s, terms, source, rank, renamed in zip(sites, cells, pack["source"], pack["ranks"], pack["renamed"]):
        shift = sum(supplied[k] * weight for k, weight in terms)
        assert (source + shift) % FIELD == rank == pack["inverse"][renamed]
        tapes[s[0]].append(rank)
    assert all(tape[1] == 66 and all(a != b for a, b in zip(tape, tape[1:])) for tape in tapes.values())
    assert set(pack["ranks"]) == set(pack["renamed"]) == set(range(FIELD))
    assert all(pack["source"][a] == pack["source"][b] for _, _, a, b in columns)


def load(name):
    return json.loads((OUTPUT / name).read_text())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("controls", "eyes", "relabels"))
    args = parser.parse_args()
    start = perf_counter()
    sites, columns, _, frames, _ = load_csv_geometry()
    tally = Counter()
    if args.stage == "controls":
        packs = load("relax_controls.json")["plants"]
        assert len(packs) == 10
        for pack in packs:
            check_supplied(sites, columns, frames, pack)
            design = pack["design"]
            verify_one(sites, columns, design, pack["ranks"], pack["named"], tally, full_only=True)
            verify_one(sites, columns, design, pack["renamed"], pack["recharted"], tally,
                       chart=pack["inverse"], full_only=True)
            verify_one(sites, columns, design, pack["renamed"], pack["canonical_after_rename"], tally, full_only=True)
            tally["supplied_cells"] += 2 * len(sites)
    elif args.stage == "eyes":
        ranks = [s[-1] for s in sites]
        for design in "ABCDE":
            verify_one(sites, columns, design, ranks, load(f"relax_{design}.json"), tally)
            print("verified", design, flush=True)
    else:
        packs = load("relax_relabels.json")["controls"]
        assert len(packs) == 12
        for pack in packs:
            mapping = pack["mapping"]
            assert sorted(mapping) == list(range(FIELD))
            assert all(mapping[v] == v for v in (66, *frames.values()))
            ranks = [mapping[s[-1]] for s in sites]
            inverse = {new: old for old, new in enumerate(mapping)}
            for design, result in pack["designs"].items():
                verify_one(sites, columns, design, ranks, {"scopes": {"all": result}}, tally, full_only=True)
                original = load(f"relax_{design}.json")["scopes"]["all"]["anonymous"]["forced_classes"]
                restored = sorted(sorted(inverse[k] for k in group) for group in result["anonymous"]["forced_classes"])
                assert restored == original
    tally["seconds"] = round(perf_counter() - start, 6)
    (OUTPUT / f"replay_relax_{args.stage}.json").write_text(json.dumps(tally, sort_keys=True) + "\n")
    print(dict(tally))


if __name__ == "__main__":
    main()
