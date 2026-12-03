"""Replay the April 2026 viewer and cross traversal with scanner boundaries."""

from __future__ import annotations

import argparse
import csv
import hashlib
import itertools
import json
import math
import random
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE.parent / "W160"))
from catalogues import NAMES, glyph_pattern, signature

sys.path.insert(0, str(ROOT / "scripts"))
from corpus import NAMES as CORPUS_NAMES, triangles

CAP = 40
MIN_TYPES = 2
SEED = 1902224
REPLICATES = 99
ARMS = ("S9", "S18", "A9", "A18", "A9_no_join")
EDGES = (("S9", "S18"), ("A9", "A18"), ("S9", "A9"), ("S18", "A18"))
EXPECTED = {"S9": (72, 194, "741.05"), "A18": (22, 47, "107.70")}


@dataclass(frozen=True)
class Stream:
    panel: int
    indices: tuple[int, ...]
    join: int = 0


@dataclass
class Scan:
    candidates: dict
    legal: int
    endpoints: int


def load_inputs():
    json_path = ROOT / "data/derived/messages.json"
    csv_path = ROOT / "data/derived/trigrams.csv"
    physical = json.loads(json_path.read_text())["messages"]
    groups = defaultdict(list)
    with csv_path.open(newline="") as handle:
        for row in csv.DictReader(handle):
            groups[row["message"]].append((
                int(row["index"]), int(row["row_pair"]), row["type"],
                row["digits_base5"], int(row["value"]),
            ))
    assert set(physical) == set(groups) == set(CORPUS_NAMES)
    panels = [physical[name] for name in CORPUS_NAMES]
    values, orientations, alternate = [], [], []
    for name, panel in zip(CORPUS_NAMES, panels):
        rebuilt = triangles(panel["rows"])
        assert rebuilt == panel["trigrams"]
        rows = [
            (t["index"], t["row_pair"], t["type"], "".join(map(str, t["digits"])), t["value"])
            for t in rebuilt
        ]
        assert rows == groups[name]
        assert panel["values"] == [t["value"] for t in rebuilt]
        values.append(tuple(panel["values"]))
        orientations.append(tuple(t["type"] for t in rebuilt))

        # Primary route starts from the alternating physical construction.
        down, up = [], []
        for _, row in itertools.groupby(rebuilt, key=lambda triangle: triangle["row_pair"]):
            strip = tuple(t["index"] for t in row)
            down.extend(strip[::2])
            up.extend(reversed(strip[1::2]))

        # CSV-only replay starts from orientation bins and their natural indices.
        csv_by_orientation = {"up": defaultdict(list), "down": defaultdict(list)}
        for index, row_pair, orientation, _, _ in groups[name]:
            csv_by_orientation[orientation][row_pair].append(index)
        replay_down = [index for row in sorted(csv_by_orientation["up"])
                       for index in sorted(csv_by_orientation["up"][row])]
        replay_up = [index for row in sorted(csv_by_orientation["down"])
                     for index in sorted(csv_by_orientation["down"][row], reverse=True)]
        assert (down, up) == (replay_down, replay_up)
        assert sorted(down + up) == list(range(len(rebuilt)))
        alternate.append((tuple(down), tuple(up)))
    hashes = {str(path.relative_to(ROOT)): hashlib.sha256(path.read_bytes()).hexdigest()
              for path in (json_path, csv_path)}
    return panels, tuple(values), tuple(orientations), alternate, hashes


def layout(values, alternate):
    streams = {arm: [] for arm in ARMS}
    for panel, (row, (down, up)) in enumerate(zip(values, alternate)):
        base = tuple(range(len(row)))
        cut = len(down)
        streams["S9"].append(Stream(panel, base))
        streams["S18"].extend((Stream(panel, base[:cut]), Stream(panel, base[cut:])))
        streams["A9"].append(Stream(panel, down + up))
        streams["A18"].extend((Stream(panel, down), Stream(panel, up)))
        streams["A9_no_join"].append(Stream(panel, down + up, cut))
    for arm, paths in streams.items():
        for panel, row in enumerate(values):
            assert sorted(index for path in paths if path.panel == panel
                          for index in path.indices) == list(range(len(row))), arm
    assert [len(path.indices) for path in streams["S18"]] == [
        len(path.indices) for path in streams["A18"]]
    return streams


def ordered_values(values, paths):
    return tuple(tuple(values[path.panel][index] for index in path.indices) for path in paths)


def count_windows(rows, joins):
    found = defaultdict(list)
    legal = endpoints = 0
    for width in range(2, CAP + 1):
        for stream, row in enumerate(rows):
            cut = joins[stream]
            for start in range(len(row) - width + 1):
                stop = start + width
                if cut and start < cut < stop:
                    continue
                legal += 1
                window = row[start:stop]
                if window[0] != window[-1]:
                    internal = window[1:-1]
                    if window[0] not in internal or window[-1] not in internal:
                        continue
                endpoints += 1
                key = signature(window)
                if "B" in key:
                    found[key].append((stream, start))
    return Scan(dict(found), legal, endpoints)


def count_windows_by_gap(rows, joins):
    found = defaultdict(list)
    legal = endpoints = 0
    for stream, row in enumerate(rows):
        cut = joins[stream]
        for start, first in enumerate(row):
            previous = {first: start}
            repeat_types = set()
            distances = [0]
            stop = min(start + CAP, len(row))
            if cut and start < cut:
                stop = min(stop, cut)
            for end in range(start + 1, stop):
                legal += 1
                value = row[end]
                last = previous.get(value)
                distances.append(0 if last is None else end - last)
                previous[value] = end
                if last is None:
                    continue
                repeat_types.add(value)
                if first not in repeat_types:
                    continue
                endpoints += 1
                if len(repeat_types) >= MIN_TYPES:
                    found[tuple(distances)].append((stream, start))
    return Scan({glyph_pattern(key): sites for key, sites in found.items()}, legal, endpoints)


def select(candidates, rows, shared_sections=False, remove_overlaps=False):
    result = {}
    for key, sites in candidates.items():
        if len(sites) < 2:
            continue
        width = len(key)
        if not shared_sections and len({rows[s][i:i + width] for s, i in sites}) < 2:
            continue
        if remove_overlaps:
            next_start = {}
            disjoint = []
            for stream, start in sites:
                if start >= next_start.get(stream, 0):
                    disjoint.append((stream, start))
                    next_start[stream] = start + width
            sites = disjoint
        if len(sites) >= 2:
            result[key] = sites
    return result


@lru_cache(maxsize=16384)
def source_score(width, repeats, count, alphabet, total, streams):
    # This reproduces the viewer's legacy display score on the historical arms.
    # In particular the trial count omits the terminal scan start in each stream.
    trials = total - streams * width
    if trials < count:
        raise ValueError("viewer binomial trial count below occurrence count")
    probability = alphabet ** -repeats
    logs = [
        math.log(math.comb(trials, k)) + (trials - k) * math.log1p(-probability)
        + k * math.log(probability)
        for k in range(count, min(trials + 1, count + 30))
    ]
    peak = max(logs)
    return -(peak + math.log(sum(math.exp(value - peak) for value in logs))) / math.log(10)


def viewer_totals(selected, candidates, rows):
    alphabet = len(set(itertools.chain.from_iterable(rows)))
    total = sum(map(len, rows))
    score = 0.0
    for key in selected:
        distinct = set(key) - {"."}
        repeats = len(key) - key.count(".") - len(distinct)
        score += source_score(len(key), repeats, len(candidates[key]), alphabet, total, len(rows))
    return len(selected), sum(map(len, selected.values())), f"{score:.2f}"


def scan_paths(values, paths, *, independent=False):
    rows = ordered_values(values, paths)
    joins = tuple(path.join for path in paths)
    scan = count_windows(rows, joins)
    if independent:
        replay = count_windows_by_gap(rows, joins)
        assert scan == replay
        assert all(len(set(key) - {"."}) >= MIN_TYPES for key in scan.candidates)
    return rows, scan


PUBLIC_FIRST_ROW = {
    (0, 0): (50, 5, 62, 75, 24, 42, 66, 32, 81, 15, 2, 13, 1),
    (0, 1): (80, 49, 29, 78, 8, 14, 62, 70, 61, 29, 13, 48, 66),
    (1, 0): (80, 5, 62, 75, 24, 42, 66, 32, 81, 15, 2, 13, 1),
    (1, 1): (29, 49, 29, 78, 8, 14, 62, 70, 61, 29, 13, 48, 66),
}
PUBLIC_SLICES = (
    (0, 0, 22, (19, 13, 19, 72, 5, 3, 59)),
    (0, 0, 36, (4, 19, 4, 41, 80, 54, 79)),
    (0, 1, 37, (43, 24, 43, 13, 57, 12, 31)),
    (1, 0, 22, (19, 13, 19, 44, 59, 64, 79)),
    (1, 0, 37, (13, 21, 13, 46, 57, 62, 15)),
    (1, 1, 0, (29, 49, 29, 78, 8, 14, 62)),
    (2, 0, 42, (23, 65, 23, 72, 5, 26, 8)),
    (3, 1, 26, (23, 31, 23, 70, 17, 13, 66)),
    (4, 0, 6, (60, 67, 60, 65, 47, 45, 59)),
    (4, 0, 32, (58, 70, 58, 63, 25, 7, 19)),
    (4, 1, 48, (30, 16, 30, 66, 46, 1, 78)),
    (5, 0, 39, (37, 38, 37, 40, 9, 11, 5)),
    (5, 1, 30, (43, 39, 43, 6, 70, 10, 34)),
    (6, 0, 3, (2, 29, 2, 9, 59, 68, 36)),
    (6, 1, 19, (54, 75, 54, 80, 63, 34, 76)),
    (6, 1, 26, (60, 75, 60, 56, 57, 26, 45)),
    (7, 0, 3, (2, 29, 2, 9, 59, 68, 36)),
    (7, 0, 18, (39, 74, 39, 78, 25, 43, 64)),
    (7, 0, 38, (66, 53, 66, 73, 54, 77, 11)),
    (7, 1, 42, (21, 69, 21, 6, 63, 67, 38)),
    (8, 0, 3, (2, 29, 2, 9, 59, 68, 36)),
    (8, 0, 37, (25, 42, 25, 22, 20, 62, 40)),
    (8, 1, 19, (54, 49, 54, 27, 63, 34, 76)),
    (8, 1, 43, (73, 33, 73, 10, 9, 21, 51)),
)


def historical_replay(values, streams):
    reordered = ordered_values(values, streams["A18"])
    starts = [reordered[2 * panel + half][:len(expected)] == expected
              for (panel, half), expected in PUBLIC_FIRST_ROW.items()]
    slices = [reordered[2 * panel + half][start:start + 7] == expected
              for panel, half, start, expected in PUBLIC_SLICES]
    modes = {}
    for arm in EXPECTED:
        rows, scan = scan_paths(values, streams[arm], independent=True)
        modes[arm] = {
            f"shared_{shared}_overlaps_removed_{overlap}":
                viewer_totals(select(scan.candidates, rows, shared, overlap), scan.candidates, rows)
            for shared, overlap in itertools.product((False, True), repeat=2)
        }
    return {
        "expected": EXPECTED,
        "first_row_examples_matched": sum(starts),
        "slice_examples_matched": sum(slices),
        "viewer_menu": modes,
        "matched": all(starts) and all(slices) and all(
            modes[arm]["shared_False_overlaps_removed_False"] == EXPECTED[arm]
            for arm in EXPECTED),
    }


def planted_controls():
    # Two disjoint relabellings of ABCDABCD, with the final match at stream end.
    expected = "ABCDABCD"
    corpus = ((0, 1, 2, 3, 0, 1, 2, 3), (4, 5, 6, 7, 4, 5, 6, 7))
    results = []
    for index in range(8):
        start = index % 4
        left = (10,) * start
        rows = (left + corpus[0] + (11,), corpus[1])
        cuts = (start + 2 + index % 5, 2 + (3 * index) % 5)
        whole = count_windows(rows, (0, 0))
        blocked = count_windows(rows, cuts)
        assert whole == count_windows_by_gap(rows, (0, 0))
        assert blocked == count_windows_by_gap(rows, cuts)
        assert select(whole.candidates, rows)[expected] == [(0, start), (1, 0)]
        assert expected not in blocked.candidates
        results.append({"case": 1 + index, "cuts": cuts, "joined_starts": [(0, start), (1, 0)]})
    return results


def physical_window(paths, site, width):
    stream, start = site
    path = paths[stream]
    return path.panel, path.indices[start:start + width]


def physical_families(paths, candidates):
    return {key: {physical_window(paths, site, len(key)) for site in sites}
            for key, sites in candidates.items()}


def explain_families(panels, paths, candidates, unique_keys):
    replayed = {}
    for key in sorted(unique_keys):
        observations = []
        for panel, indices in sorted(candidates[key]):
            assert len(indices) == len(set(indices)) == len(key)
            assert any(path.panel == panel and indices[0] in path.indices and
                       path.indices[path.indices.index(indices[0]):][:len(indices)] == indices
                       for path in paths)
            row = []
            for index in indices:
                tri = panels[panel]["trigrams"][index]
                a, b, c = (panels[panel]["rows"][r][col] for r, col in tri["coordinates"])
                row.append(25 * a + 5 * b + c)
            for left, right in itertools.combinations(range(len(key)), 2):
                observed = row[left] == row[right]
                expected = key[left] != "." and key[left] == key[right]
                assert observed == expected
            observations.append((NAMES[panel], indices))
        replayed[key] = observations
    return replayed


def body_pairs(values, families):
    panel_pairs = set()
    window_pairs = set()
    for occurrences in families.values():
        for a, b in itertools.combinations(sorted(occurrences), 2):
            p, x = a
            q, y = b
            if p == q or 0 in x or 0 in y:
                continue
            if tuple(values[p][i] for i in x) == tuple(values[q][i] for i in y):
                continue
            panel_pairs.add((NAMES[p], NAMES[q]))
            window_pairs.add((a, b))
    return sorted(panel_pairs), len(window_pairs)


def check_join(scans, families):
    assert scans["A9_no_join"].legal == scans["A18"].legal
    assert scans["A9_no_join"].endpoints == scans["A18"].endpoints
    assert families["A9_no_join"] == families["A18"]


def measure(values, streams, *, independent=False, held=None):
    scans, retained, families = {}, {}, {}
    for arm, paths in streams.items():
        rows, scan = scan_paths(values, paths, independent=independent)
        scans[arm] = scan
        retained[arm] = select(scan.candidates, rows)
        families[arm] = physical_families(paths, retained[arm])
    check_join(scans, families)
    summary = {}
    for arm in ARMS:
        scan = scans[arm]
        panel_pairs, window_pairs = body_pairs(values, families[arm])
        summary[arm] = {
            "families": len(families[arm]), "occurrences": sum(map(len, retained[arm].values())),
            "panel_pairs": panel_pairs, "body_window_pairs": window_pairs,
            "legal_windows": scan.legal, "endpoint_windows": scan.endpoints,
            "two_type_windows": sum(map(len, scan.candidates.values())),
        }
    counts = {arm: item["families"] for arm, item in summary.items()}
    effects = {
        "removed_by_cutting_standard": counts["S9"] - counts["S18"],
        "removed_by_cutting_alternate": counts["A9"] - counts["A18"],
        "traversal_deficit_joined": counts["S9"] - counts["A9"],
        "traversal_deficit_split": counts["S18"] - counts["A18"],
        "interaction": (counts["S9"] - counts["S18"]) - (counts["A9"] - counts["A18"]),
    }
    if held is not None:
        held.update(families)
    return summary, effects


def shuffle_values(values, strata, rng):
    shuffled = []
    for row, groups in zip(values, strata):
        result = list(row)
        for positions in groups:
            original = [row[index] for index in positions]
            draw = original.copy()
            rng.shuffle(draw)
            assert Counter(draw) == Counter(original)
            for at, value in zip(positions, draw):
                result[at] = value
        shuffled.append(tuple(result))
    return tuple(shuffled)


def orientation_strata(orientations):
    return tuple(tuple(tuple(index for index, face in enumerate(row) if face == direction)
                       for direction in ("up", "down")) for row in orientations)


def contrast_ranks(observed, draws):
    contrast_keys = ("removed_by_cutting_standard", "traversal_deficit_split")
    result = {}
    for key in contrast_keys:
        sampled = [draw[1][key] for draw in draws]
        exceed = sum(value >= observed[key] for value in sampled)
        result[key] = {"observed": observed[key], "min": min(sampled), "max": max(sampled),
                       "mean": sum(sampled) / len(sampled), "at_least_observed": exceed,
                       "plus_one_p": (1 + exceed) / (1 + len(sampled))}
    ordered = sorted(result.values(), key=lambda item: item["plus_one_p"])
    ceiling = 0.0
    for index, item in enumerate(ordered):
        ceiling = max(ceiling, min(1.0, item["plus_one_p"] * (len(ordered) - index)))
        item["holm_p"] = ceiling
    return result


def write_json(name, data):
    target = ROOT / "results/work/W190" / name
    target.write_text(json.dumps(data, indent=2, sort_keys=True) + "\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--historical-only", action="store_true")
    args = parser.parse_args()
    plants = planted_controls()
    panels, values, orientations, alternate, hashes = load_inputs()
    streams = layout(values, alternate)
    historical = historical_replay(values, streams)
    print(json.dumps(historical, sort_keys=True), flush=True)
    write_json("historical.json", {"historical": historical, "plants": plants, "inputs": hashes})
    if args.historical_only or not historical["matched"]:
        return

    families = {}
    observed, effects = measure(values, streams, independent=True, held=families)
    edges = {}
    for left, right in EDGES:
        replay = {}
        for a, b in ((left, right), (right, left)):
            unique = families[a].keys() - families[b].keys()
            replay[f"{a}_only"] = explain_families(panels, streams[a], families[a], unique)
        edges[f"{left}_vs_{right}"] = replay
    rng = random.Random(SEED)
    strata = orientation_strata(orientations)
    draws = [measure(shuffle_values(values, strata, rng), streams) for _ in range(REPLICATES)]
    receipt = {"observed": observed, "contrasts": effects, "null_ranks": contrast_ranks(effects, draws)}
    write_json("comparison.json", receipt)
    write_json("null.json", {"seed": SEED, "replicates": draws})
    write_json("physical.json", {
        "trigram_coordinates": [[t["coordinates"] for t in panel["trigrams"]] for panel in panels],
        "paths": {arm: [(NAMES[path.panel], path.indices, path.join) for path in paths]
                  for arm, paths in streams.items()},
        "families": {arm: {key: [(NAMES[panel], indices) for panel, indices in sorted(sites)]
                           for key, sites in sorted(catalogue.items())}
                     for arm, catalogue in families.items()},
        "exclusive_families_replayed": edges,
    })
    print(json.dumps(receipt, sort_keys=True), flush=True)


if __name__ == "__main__":
    main()
