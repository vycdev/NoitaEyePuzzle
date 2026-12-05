"""Independently verify physical context and the exhaustive cut menu."""

from collections import Counter, defaultdict
import hashlib
from itertools import permutations
import json
from time import perf_counter
import random

from framing import ROOT, load_json
from replay import read_source


OUT = ROOT / "results/work/W373/polarity_replay.json"
REGIONS = ("registered", "native_or_24", "all")
MODES = ("ordinary", "direction")


def physical():
    rows = load_json()
    bodies, types, cuts = {}, {}, {}
    for panel, raw in rows.items():
        bodies[panel] = tuple(cell.value for cell in raw[1:])
        types[panel] = tuple(cell.direction for cell in raw[1:])
        cuts[panel] = tuple(i - 1 for i in range(2, len(raw)) if raw[i].row_pair > raw[i - 1].row_pair)
    return bodies, types, cuts


def classes(tape, flags, split, oriented):
    coverage = defaultdict(list)
    type_only = {flag: defaultdict(list) for flag in ("up", "down")}
    for offset, (label, flag) in enumerate(zip(tape, flags)):
        key = (label, flag) if oriented else label
        coverage[key].append(offset)
        type_only[flag][label].append(offset)
    left = {key: tuple(i for i in positions if i < split) for key, positions in coverage.items()}
    forecasts = sorted(i for key, positions in coverage.items() if left[key] for i in positions if i >= split)
    pairs = tuple((indices[0], i) for indices in coverage.values() for i in indices[1:])
    strain = tuple(tuple((indices[0], i) for indices in type_only[flag].values() for i in indices[1:])
                   for flag in ("up", "down"))
    return coverage, forecasts, pairs, strain


def native_menus(bodies, types, cuts, units, mode):
    indexed = []
    for pair, (a, b) in units.items():
        left, right = len(a), len(b)
        for panel, tape in bodies.items():
            for i in range(len(tape) - left - right + 1):
                k = i + left
                j = k + right
                scopes = {"all"}
                if k == 24 or k in cuts[panel]:
                    scopes.add("native_or_24")
                if k == 24 or k in cuts[panel] and 9 <= k <= 48:
                    scopes.add("registered")
                encoded = classes(tape[i:j], types[panel][i:j], left, mode == "direction")
                indexed.append((pair, panel, k, i, j, scopes, encoded))
    return indexed


def lower_chart(code):
    if isinstance(code, tuple):
        label, flag = code
        return str(label * 2 + (flag == "down"))
    return str(code)


def replay_menu(indexed, units, recorded=None):
    local = {region: {pair: Counter(eligible=0, train_ok=0, type0_compatible=0, type1_compatible=0,
                                     local_possible_five=0, compatible=0, qualified=0)
                      for pair in units} for region in REGIONS}
    transfers = {region: Counter(same=0, different=0) for region in REGIONS}
    count_frames = defaultdict(Counter)
    accepted = []
    local_witnesses, edges = [], []
    spellings = {pair: lines[0] + lines[1] for pair, lines in units.items()}
    lengths = {pair: len(lines[0]) for pair, lines in units.items()}
    for pair, panel, cut, start, end, scopes, encoded in indexed:
        coverage, forecasts, pairs, type_pairs = encoded
        plain = spellings[pair]
        exact = all(plain[a] == plain[b] for a, b in pairs)
        enough = len(forecasts) >= 5
        if recorded is not None:
            split = lengths[pair]
            for scope in scopes:
                count_frames[(scope, panel)][pair] += 1
                row = local[scope][pair]
                row["eligible"] += 1
                row["train_ok"] += all(plain[a] == plain[b] for a, b in pairs if b < split)
                for i, constraints in enumerate(type_pairs):
                    row[f"type{i}_compatible"] += all(plain[a] == plain[b] for a, b in constraints)
                row["local_possible_five"] += enough
        if not exact:
            continue
        for scope in scopes:
            local[scope][pair]["compatible"] += 1
            local[scope][pair]["qualified"] += enough
        if enough:
            accepted.append((pair, panel, cut, scopes, coverage))
        if recorded is not None:
            local_witnesses.append(dict(pair=pair, panel=panel, cut=cut, start=start, stop=end,
                                        forecasts=forecasts, chart={lower_chart(code): plain[indices[0]]
                                                                   for code, indices in coverage.items()}))
    for (a, panel_a, cut_a, reg_a, keys_a), (b, panel_b, cut_b, reg_b, keys_b) in permutations(accepted, 2):
        if panel_a == panel_b:
            continue
        common = keys_a.keys() & keys_b.keys()
        cross = sum(i >= lengths[b] for code in common for i in keys_b[code])
        if cross < 5:
            continue
        if any(spellings[a][keys_a[code][0]] != spellings[b][keys_b[code][0]] for code in common):
            continue
        for region in reg_a & reg_b:
            transfers[region]["same" if a == b else "different"] += 1
        if recorded is not None:
            edges.append(dict(origin=[a, panel_a, cut_a], target=[b, panel_b, cut_b], cross=cross))
    if recorded is not None:
        menu = {}
        for region in REGIONS:
            panels = [counts for (scope, _), counts in count_frames.items() if scope == region]
            menu[region] = {"same": sum(a["A"] * b["A"] + a["B"] * b["B"] for a, b in permutations(panels, 2)),
                            "different": sum(a["A"] * b["B"] + a["B"] * b["A"] for a, b in permutations(panels, 2))}
        assert recorded["local"] == local
        assert recorded["transfer"] == transfers
        assert recorded["local_witnesses"] == local_witnesses
        assert recorded["transfers"] == edges
        assert recorded["eligible_edges"] == menu
    return [[local[region][pair][metric] for pair in "AB" for metric in ("compatible", "qualified")] +
            [transfers[region][label] for label in ("same", "different")] for region in REGIONS]


def verify_plant(plan, plant, types, units):
    specimens = []
    a, b = units["A"], units[plan["target_pair"]]
    splits = (len(a[0]), len(b[0]))
    spellings = (a[0] + a[1], b[0] + b[1])
    for name in ("origin", "target"):
        row = plan[name]
        panel = row["panel"]
        tape = plant["bodies"][panel]
        assert all(glyph != tape[index - 1] for index, glyph in enumerate(tape) if index)
        absolute = slice(row["start"], row["stop"])
        specimens.append((tape[absolute], types[panel][absolute]))
    for (glyphs, flags), text in zip(specimens, spellings):
        for glyph, flag, letter in zip(glyphs, flags, text):
            assert glyph in plant["charts"][flag == "down"][letter]
    for mode, expected in plan["tests"].items():
        decoded = []
        for i, ((glyphs, local_types), split) in enumerate(zip(specimens, splits)):
            flags = local_types if not (i == 1 and mode == "inverted_target") else tuple(
                "down" if kind == "up" else "up" for kind in local_types)
            decoded.append(classes(glyphs, flags, split, mode != "ordinary"))
        a_keys, a_forecast, *_ = decoded[0]
        b_keys, b_forecast, *_ = decoded[1]
        cross = sum(i >= splits[1] for code in a_keys.keys() & b_keys.keys() for i in b_keys[code])
        merged = defaultdict(set)
        for (partition, *_), plain in zip(decoded, spellings):
            for key, indices in partition.items():
                merged[key].update(plain[i] for i in indices)
        joint = all(len(names) == 1 for names in merged.values())
        assert expected == dict(local_forecasts=[len(a_forecast), len(b_forecast)], cross_forecasts=cross,
                                exact_joint=joint, qualified=joint and min(len(a_forecast), len(b_forecast), cross) >= 5)


def run():
    start = perf_counter()
    saved = json.loads((ROOT / "results/work/W373/polarity.json").read_text(encoding="utf-8"))
    bulk = (ROOT / "generated/work_W373/polarity_plants.json").read_bytes()
    packets = json.loads(bulk)
    units = read_source()["letter"]
    bodies, types, cuts = physical()
    indexed = {mode: native_menus(bodies, types, cuts, units, mode) for mode in MODES}
    for mode in MODES:
        replay_menu(indexed[mode], units, saved["eye"][mode])
    assert len(packets) == len(saved["plants"])
    for plan, packet in zip(saved["plants"], packets):
        verify_plant(plan, packet, types, units)
    rng = random.Random(saved["null"]["seed"])
    for expected in saved["null"]["draw_counts"]:
        permuted = {}
        for pair in "AB":
            new = []
            for line in units[pair]:
                mutable = list(line)
                rng.shuffle(mutable)
                new.append(tuple(mutable))
            permuted[pair] = tuple(new)
        assert [replay_menu(indexed[mode], permuted) for mode in MODES] == expected
    receipt = {"eye_windows": sum(map(len, indexed.values())), "plants": len(packets), "plant_arms": 3 * len(packets),
               "plant_bulk_sha256": hashlib.sha256(bulk).hexdigest(), "plant_bulk_bytes": len(bulk),
               "null_draws": len(saved["null"]["draw_counts"]), "runtime_seconds": perf_counter() - start}
    OUT.write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(receipt))


if __name__ == "__main__":
    run()
