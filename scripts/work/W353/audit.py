"""Rebuild physical cells, registries, graph closure and cut witnesses independently."""

import csv
import hashlib
import json
import sys
import time
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
RESULTS = ROOT / "results/work/W353"
GENERATED = ROOT / "generated/work_W353"
NAMES = ("east1", "west1", "east2", "west2", "east3", "west3", "east4", "west4", "east5")
SHORT_NAMES = tuple(p[0].upper() + p[-1] for p in NAMES)
WIDTHS = (8, 12)

sys.path.insert(0, str(ROOT / "scripts"))
from corpus import triangles


def read_physical():
    raw = ROOT / "data/derived/messages.json"
    csv_path = ROOT / "data/derived/trigrams.csv"
    atlas_path = ROOT / "results/eye_passage_context_atlas_20261029/ATLAS.json"
    messages = json.loads(raw.read_text())["messages"]
    expected, tapes, cuts = [], [], []
    for name in NAMES:
        entry = messages[name]
        cells = triangles(entry["rows"])
        assert cells == entry["trigrams"]
        stream = [cell["value"] for cell in cells]
        assert stream == entry["values"] and stream[1] == 66
        tapes.append(stream[1:])
        cuts.append([i - 1 for i in range(1, len(cells)) if cells[i]["type"] == "up"
                     and cells[i]["row_pair"] != cells[i - 1]["row_pair"]])
        expected.extend((name, t["index"], t["row_pair"], t["type"],
                         "".join(map(str, t["digits"])), t["value"]) for t in cells)
    with csv_path.open(newline="") as stream:
        actual = [(r["message"], int(r["index"]), int(r["row_pair"]), r["type"],
                   r["digits_base5"], int(r["value"])) for r in csv.DictReader(stream)]
    assert actual == expected
    atlas = json.loads(atlas_path.read_text())["rows"]
    assert len(atlas) == 18
    masks = [set(range(24)) for _ in NAMES]
    for row in atlas:
        for p, (lo, hi) in zip(row["bodies"], row["coordinates"]):
            masks[SHORT_NAMES.index(p)].update(range(lo, hi))
    inputs = {path.name: hashlib.sha256(path.read_bytes()).hexdigest()
              for path in (raw, csv_path, atlas_path)}
    return tapes, cuts, masks, inputs


def allowed(masks, lengths, width):
    return [tuple(i for i in range(n - width + 1) if not mask.intersection(range(i, i + width)))
            for mask, n in zip(masks, lengths)]


def preceding_offsets(word):
    return tuple(next((j for j in range(i - 1, -1, -1) if x == word[j]), -1)
                 for i, x in enumerate(word))


def validated_edges(tapes, starts):
    edges, counts = [], {}
    for width, menus in starts.items():
        training = width - 2
        eligible = []
        windows = [[(i, tuple(tape[i:i + width])) for i in menu] for tape, menu in zip(tapes, menus)]
        for panel in windows:
            index = defaultdict(list)
            for i, word in panel:
                kernel = preceding_offsets(word[:training])
                if sum(x >= 0 for x in kernel) >= 2:
                    index[kernel].append((i, word))
            eligible.append(index)
        pair_menu = sum(len(x) * len(y) for x, y in combinations(windows, 2))
        prefix_hits, forecast_pairs, hits = 0, 0, 0
        for a, b in combinations(range(len(tapes)), 2):
            for fingerprint, sources in eligible[a].items():
                targets = eligible[b].get(fingerprint, ())
                prefix_hits += len(sources) * len(targets)
                if not targets:
                    continue
                for i, source in sources:
                    training_labels = source[:training]
                    if any(x not in training_labels for x in source[training:]):
                        continue
                    first, last = map(training_labels.index, source[training:])
                    forecast_pairs += len(targets)
                    for j, target in targets:
                        if target[first] == target[-2] and target[last] == target[-1]:
                            # Replay injectivity on every accepted alignment.
                            assert all((source[u] == source[v]) == (target[u] == target[v])
                                       for u, v in combinations(range(width), 2))
                            edges.append((a, i, b, j, width))
                            hits += 1
        counts[str(width)] = {"start_counts": list(map(len, menus)), "start_pairs": pair_menu,
                              "repeat_prefix_starts": [sum(map(len, index.values())) for index in eligible],
                              "prefix_aligned": prefix_hits, "forced_opportunities": forecast_pairs,
                              "registered": hits}
    return sorted(edges), counts


def overlaps(edge_rows):
    """Build the panel-local overlap graph by connecting all legs touching each cell."""
    incident = [[] for _ in NAMES]
    for a, i, b, j, w in edge_rows:
        incident[a].append((b, i, j, w))
        incident[b].append((a, j, i, w))
    groups = []
    for legs in incident:
        by_cell = defaultdict(set)
        for k, (_, start, _, width) in enumerate(legs):
            for cell in range(start, start + width):
                by_cell[cell].add(k)
        active = set(range(len(legs)))
        panel_groups = []
        while active:
            pending = [active.pop()]
            reached = []
            cells = set()
            while pending:
                k = pending.pop()
                leg = legs[k]
                reached.append(leg)
                for cell in range(leg[1], leg[1] + leg[3]):
                    new = active & by_cell[cell]
                    pending.extend(new)
                    active -= new
                    cells.add(cell)
            panel_groups.append({"span": [min(cells), max(cells) + 1],
                                 "donors": sorted({leg[0] for leg in reached}),
                                 "legs": sorted(reached, key=lambda a: (a[1], a[3], a[0], a[2]))})
        groups.append(sorted(panel_groups, key=lambda g: g["span"]))
    return groups


def diverse(group_ids, groups):
    return any(a != b for i, j in combinations(group_ids, 2)
               for a in groups[i]["donors"] for b in groups[j]["donors"])


def observed(tapes, panel, leg):
    donor, start, other, width = leg
    return tuple(zip(tapes[panel][start:start + width], tapes[donor][other:other + width]))


def forced(train, test):
    sources, targets = zip(*train)
    right = []
    reverse_obstruction = False
    for i, (x, y) in enumerate(test):
        if x in sources:
            right.append((i, x, targets[sources.index(x)], y))
        if y in targets and x != sources[targets.index(y)]:
            reverse_obstruction = True
    distinct = len({row[1] for row in right})
    return distinct, right, reverse_obstruction


def separated(legs):
    occupied = [set(range(leg[2], leg[2] + leg[3])) for leg in legs]
    return not any(x & y for x, y in combinations(occupied, 2))


def retained(flanks, groups, used):
    for flank in flanks:
        for removed in set(flank) - set(used):
            if not diverse([gid for gid in flank if gid != removed], groups):
                return False
    return True


def find_cut(tapes, p, groups, flanks):
    staged = [False, False, False]
    found, aligned = False, False
    for side in range(2):
        here = [(i, leg) for i in flanks[side] for leg in groups[i]["legs"]]
        there = [(i, leg) for i in flanks[1 - side] for leg in groups[i]["legs"]]
        for (i, first), (j, second), (k, third) in combinations(here, 3):
            donor = first[0]
            if len({i, j, k}) != 3 or second[0] != donor or third[0] != donor:
                continue
            opposite = [(z, leg) for z, leg in there if leg[0] == donor]
            if not opposite:
                continue
            staged[0] = True
            same_flank = (first, second, third)
            if not separated(same_flank):
                continue
            for teacher, train in enumerate(same_flank):
                sealed = observed(tapes, p, train)[:-2]
                checks = [forced(sealed, observed(tapes, p, leg))
                          for place, leg in enumerate(same_flank) if place != teacher]
                if not all(n >= 2 and not inverse and all(y == actual for _, _, y, actual in preds)
                           for n, preds, inverse in checks):
                    continue
                staged[1] = True
                for z, across in opposite:
                    four = (*same_flank, across)
                    if not separated(four):
                        continue
                    n, pairs, _ = forced(sealed, observed(tapes, p, across))
                    if n >= 2 and any(y != actual for _, _, y, actual in pairs):
                        staged[2] = True
                        if retained(flanks, groups, (i, j, k, z)):
                            found = True
                            aligned |= len({leg[2] - leg[1] for leg in four}) == 1
    return found, aligned, staged


def search(tapes, cuts, groups_by_panel):
    out = []
    for p, boundaries in enumerate(cuts):
        groups = groups_by_panel[p]
        for cut in boundaries:
            flanks = [[i for i, g in enumerate(groups) if g["span"][1] <= cut],
                      [i for i, g in enumerate(groups) if g["span"][0] >= cut]]
            counts = list(map(len, flanks))
            donors = [Counter(d for g in flank for d in groups[g]["donors"]) for flank in flanks]
            floor = min(counts) >= 3 and all(diverse(x, groups) for x in flanks)
            witness, aligned, staged = find_cut(tapes, p, groups, flanks) if floor else (
                False, False, [False] * 3)
            out.append({"panel": p, "cut": cut, "counts": counts, "donors": [sorted(x) for x in donors],
                        "donor_component_counts": [[list(item) for item in sorted(x.items())] for x in donors],
                        "exposure": floor, "witness": witness, "common_offset": aligned, "stages": staged})
    return out


def replay_witness(tapes, entry, groups):
    witness = entry["witness"]
    p, cut = entry["panel"], entry["cut"]
    flanks = [[i for i, g in enumerate(groups) if g["span"][1] <= cut],
              [i for i, g in enumerate(groups) if g["span"][0] >= cut]]
    side = witness["training_flank"]
    ids = witness["components"]
    assert len(set(ids)) == 4 and all(i in flanks[side] for i in ids[:3])
    assert ids[-1] in flanks[1 - side]
    legs = [(witness["donor"], *row) for row in witness["legs"]]
    for i, leg in zip(ids, legs):
        assert leg in groups[i]["legs"]
    assert separated(legs)
    sealed = observed(tapes, p, legs[0])[:-2]
    assert [list(pair) for pair in sorted(set(sealed))] == witness["map"]
    for i, (leg, output) in enumerate(zip(legs[1:], witness["forecasts"])):
        n, predictions, inverse = forced(sealed, observed(tapes, p, leg))
        assert n >= 2 and [list(row) for row in predictions] == output
        if i < 2:
            assert not inverse and all(x == y for _, _, x, y in predictions)
        else:
            assert any(x != y for _, _, x, y in predictions)
    assert retained(flanks, groups, ids)


def registry_hash(rows):
    return hashlib.sha256(json.dumps(rows, separators=(",", ":")).encode()).hexdigest()


def inspect_packet(tapes, cuts, starts, expected):
    rows, counts = validated_edges(tapes, starts)
    groups = overlaps(rows)
    evaluated = search(tapes, cuts, groups)
    calls = [[e["panel"], e["cut"]] for e in evaluated if e["witness"]]
    assert registry_hash(rows) == expected["registry_sha256"]
    assert sum(map(len, groups)) == sum(expected["components"])
    assert list(map(len, groups)) == expected["components"]
    assert sum(e["exposure"] for e in evaluated) == expected["floor"]
    assert calls == expected["calls"]
    assert [[e["panel"], e["cut"]] for e in evaluated if e["common_offset"]] == expected["common_offsets"]
    assert sum(min(e["counts"]) >= 1 for e in evaluated) == expected["any_component_both"]
    assert max(min(e["counts"]) for e in evaluated) == expected["max_smaller_flank"]
    return rows, counts, groups, evaluated


def read_bulk(filename, digest):
    data = (GENERATED / filename).read_bytes()
    assert hashlib.sha256(data).hexdigest() == digest
    return json.loads(data)


def max_packing(lo, hi, width, mask):
    dp = [0] * (hi + 1)
    for i in range(lo, hi):
        dp[i + 1] = max(dp[i], dp[i + 1])
        if i + width <= hi and all(k not in mask for k in range(i, i + width)):
            dp[i + width] = max(dp[i + width], dp[i] + 1)
    return dp[hi]


def audit_null(original, shuffled, masks):
    for x, y, mask in zip(original, shuffled, masks):
        assert len(x) == len(y) and Counter(x) == Counter(y) and x[0] == y[0] and x[-1] == y[-1]
        assert all(x[i] == y[i] for i in mask)
        assert Counter(zip(x, x[1:])) == Counter(zip(y, y[1:]))
        bounds = sorted({0, len(x) - 1} | mask)
        for lo, hi in zip(bounds, bounds[1:]):
            assert Counter(zip(x[lo:hi], x[lo + 1:hi + 1])) == Counter(zip(y[lo:hi], y[lo + 1:hi + 1]))


def audit_eye(tapes, cuts, masks):
    receipt = json.loads((RESULTS / "eye.json").read_text())
    starts = {w: allowed(masks, list(map(len, tapes)), w) for w in WIDTHS}
    rows, counts, groups, evaluated = inspect_packet(tapes, cuts, starts, receipt["eye"])
    assert [list(row) for row in rows] == receipt["registry"] and counts == receipt["registration_counts"]
    assert json.loads(json.dumps(groups)) == receipt["groups"]
    for given, independent in zip(receipt["cuts"], evaluated):
        if given["witness"]:
            replay_witness(tapes, given, groups[given["panel"]])
        assert dict(given, witness=bool(given["witness"])) == independent
    capacities = 0
    for tape, mask, panel in zip(tapes, masks, receipt["geometry"]):
        for row in panel["cuts"]:
            cut = row["cut"]
            for w in WIDTHS:
                flanks = row["pack"][str(w)]
                assert list(map(len, flanks)) == [
                    max_packing(0, cut, w, mask), max_packing(cut, len(tape), w, mask)]
                for positions in flanks:
                    sets = [set(range(i, i + w)) for i in positions]
                    assert not any(mask & cells for cells in sets)
                    assert not any(a & b for a, b in combinations(sets, 2))
                capacities += 2
    null = read_bulk("eye_null_tapes.json", receipt["null_sha256"])
    assert len(null) == len(receipt["null"]) == 399
    for packet, expected in zip(null, receipt["null"]):
        audit_null(tapes, packet, masks)
        inspect_packet(packet, cuts, starts, expected)
    ge = sum(len(row["calls"]) >= len(receipt["eye"]["calls"]) for row in receipt["null"])
    assert (1 + ge) / 400 == receipt["tail"]
    return {"registries": 400, "cut_counts": 400 * sum(map(len, cuts)), "packing_capacities": capacities,
            "body_bigram_audits": 399 * len(tapes), "eye_window_pairs": sum(x["start_pairs"] for x in counts.values())}


def audit_carriers():
    inputs = json.loads((RESULTS / "carrier_inputs.json").read_text())
    observed = json.loads((RESULTS / "carrier_seal.json").read_text())
    packets = read_bulk("carrier_inputs.json", inputs["sha256"])
    truth = read_bulk("carrier_truth.json", inputs["truth_commitment"])
    sealed = read_bulk("carrier_scored.json", observed["sha256"])
    cuts = packets["cuts"]
    masks = list(map(set, packets["masks"]))
    planted_cells, manual_witnesses, true_calls, false_calls = 0, 0, 0, 0
    for pair, answer, scored in zip(packets["packets"], truth, sealed):
        p, cut, flag = answer["focal"], answer["cut"], answer["switch_arm"]
        positive, stationary = pair[flag], pair[1 - flag]
        assert all(Counter(x) == Counter(y) for x, y in zip(positive, stationary))
        assert all(x == y for j, (x, y) in enumerate(zip(positive, stationary)) if j != p)
        assert positive[p][:cut] == stationary[p][:cut]
        swap = dict((answer["output_swap"], answer["output_swap"][::-1]))
        assert positive[p][cut:] == [swap.get(x, x) for x in stationary[p][cut:]]
        assert all(x != y for arm in pair for tape in arm for x, y in zip(tape, tape[1:]))
        for slot, donor, j in answer["donor_plan"]:
            i = answer["starts"][slot]
            word = answer["words"][slot]
            assert stationary[p][i:i + 8] == [answer["charts"][p][x] for x in word]
            assert stationary[donor][j:j + 8] == [answer["charts"][donor][x] for x in word]
            assert set(range(i, i + 8)).isdisjoint(masks[p]) and set(range(j, j + 8)).isdisjoint(masks[donor])
            planted_cells += 8
        ranked = []
        for tapes, expected in zip(pair, scored):
            starts = {w: allowed(masks, list(map(len, tapes)), w) for w in WIDTHS}
            rows, counts, groups, evaluated = inspect_packet(tapes, cuts, starts, expected)
            assert [list(row) for row in rows] == expected["registry"]
            assert counts == expected["width_counts"]
            call = sorted((row for row in evaluated if row["witness"]),
                          key=lambda e: (min(e["counts"]), sum(e["counts"]), -e["panel"], -e["cut"]),
                          reverse=True)
            selected = expected["selected"]
            assert bool(call) == bool(selected)
            if selected:
                replay_witness(tapes, selected, groups[selected["panel"]])
                manual_witnesses += 1
                assert dict(selected, witness=True) == call[0]
            ranked.append(call)
        hit, false = ranked[flag], ranked[1 - flag]
        true_calls += bool(hit and hit[0]["panel"] == p
                           and abs(cuts[p].index(hit[0]["cut"]) - cuts[p].index(cut)) <= 1)
        false_calls += bool(false)
    graded = json.loads((RESULTS / "calibration.json").read_text())
    assert (true_calls, false_calls) == (graded["correct"], graded["false"])
    return {"registries": 48, "cut_counts": 48 * sum(map(len, cuts)), "planted_donor_cells": planted_cells,
            "selected_witnesses": manual_witnesses, "correct": true_calls, "false": false_calls}


def main():
    begin = time.perf_counter()
    tapes, cuts, masks, source_hashes = read_physical()
    eye = audit_eye(tapes, cuts, masks)
    carrier = audit_carriers()
    data = {"inputs": source_hashes, "physical_trigrams": sum(map(len, tapes)) + len(tapes),
            "eye": eye, "carrier": carrier, "seconds": time.perf_counter() - begin}
    (RESULTS / "audit.json").write_text(json.dumps(data, indent=2) + "\n")
    print(json.dumps(data))


if __name__ == "__main__":
    main()
