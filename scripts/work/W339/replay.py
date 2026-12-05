"""Independent W339 replay from CSV digits on the doubled-x pupil lattice."""

import argparse
import csv
import hashlib
import itertools
import json
import random
import subprocess
import time
from collections import Counter, defaultdict
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "results/work/W339"
NAMES = dict(zip(("east1", "west1", "east2", "west2", "east3", "west3", "east4", "west4", "east5"),
                 ("E1", "W1", "E2", "W2", "E3", "W3", "E4", "W4", "E5")))
OFFSETS = tuple(range(-6, 7))


def now():
    return subprocess.check_output(["date", "-u", "+%Y-%m-%dT%H:%M:%SZ"], text=True).strip()


def load(path):
    return json.loads((ROOT / path).read_text())


def json_form(value):
    return json.loads(json.dumps(value))


def build_lattices():
    atlas = load("results/eye_passage_context_atlas_20261029/ATLAS.json")
    assert len(atlas["rows"]) == 18
    covered = {name: set() for name in NAMES.values()}
    for passage in atlas["rows"]:
        for name, (start, end) in zip(passage["bodies"], passage["coordinates"]):
            covered[name].update(range(start, end))
    assert {name: len(indices) for name, indices in covered.items()} == atlas["overlap"]["unique_endpoint_coverage"]
    json_messages = load("data/derived/messages.json")["messages"]
    lattice = {name: {} for name in NAMES.values()}
    masked = {name: set() for name in NAMES.values()}
    within_pair = Counter()
    triangle_count = Counter()
    with (ROOT / "data/derived/trigrams.csv").open(newline="") as handle:
        for item in csv.DictReader(handle):
            source = item["message"]
            name = NAMES[source]
            index = int(item["index"])
            pair = int(item["row_pair"])
            position = within_pair[name, pair]
            within_pair[name, pair] += 1
            y, x = 2 * pair, 6 * (position // 2)
            if position % 2 == 0:
                assert item["type"] == "up"
                sites = [(y, x), (y, x + 2), (y + 1, x + 1)]
            else:
                assert item["type"] == "down"
                sites = [(y + 1, x + 5), (y + 1, x + 3), (y, x + 4)]
            orientations = list(map(int, item["digits_base5"]))
            assert len(orientations) == 3 and all(0 <= digit < 5 for digit in orientations)
            assert int(item["digits_base5"], 5) == int(item["value"])
            assert index == triangle_count[name]
            triangle_count[name] += 1
            original = json_messages[source]["trigrams"][index]
            assert original == {"index": index, "row_pair": pair, "type": item["type"],
                                "coordinates": [[row, col // 2] for row, col in sites],
                                "digits": orientations, "value": int(item["value"])}
            assert not lattice[name].keys() & set(sites)
            lattice[name].update(zip(sites, orientations))
            if index == 0 or index - 1 < 24 or index - 1 in covered[name]:
                masked[name].update(sites)

    metadata = {}
    for source, name in NAMES.items():
        original = json_messages[source]
        rows = original["rows"]
        assert triangle_count[name] == len(original["trigrams"]) == len(original["values"])
        assert lattice[name] == {(r, 2 * c + r % 2): pupil for r, row in enumerate(rows)
                                 for c, pupil in enumerate(row)}
        assert lattice[name] == {(glyph["row"], glyph["x2"]): glyph["orientation"]
                                 for glyph in original["glyphs"]}
        assert all(glyph["col"] == glyph["x2"] // 2 for glyph in original["glyphs"])
        assert lattice[name].keys() >= masked[name]
        for site in masked[name]:
            del lattice[name][site]
        coordinates = [[(r, 2 * c + r % 2) in lattice[name] for c in range(len(row))]
                       for r, row in enumerate(rows)]
        metadata[name] = {"row_lengths": list(map(len, rows)), "unmasked_per_row": list(map(sum, coordinates)),
                          "atlas_body_indices": sorted(covered[name]), "masked_pupils": len(masked[name]),
                          "mask_sha256": hashlib.sha256(json.dumps(coordinates).encode()).hexdigest()}
    return lattice, metadata, dict(triangle_count)


def locations(row, start, width=12):
    return {(r, 2 * c + r % 2) for r in (row, row + 1) for c in range(start, start + width)}


def move(sites, d):
    return {(row, x + 2 * d) for row, x in sites}


def index_bands(source, target):
    bands = {}
    for row, x in sorted(source):
        start = x // 2
        train = locations(row, start)
        test = locations(row + 2, start)
        combined = train | test
        if not combined <= source.keys() or not combined <= target.keys():
            continue
        offsets = {d for d in OFFSETS if move(combined, d) <= target.keys() and
                   move(combined, -d) <= target.keys()}
        bands[row, start] = (train, test, offsets)
    return bands


def opportunity(bands):
    pairs = assignments = 0
    for (_, a, a_shifts), (_, b, b_shifts) in itertools.combinations(bands.values(), 2):
        if a & b:
            continue
        admitted = [(d, e) for d in a_shifts - {0} for e in b_shifts - {0}
                    if d != e and not move(a, d) & move(b, e)]
        pairs += len(admitted) > 0
        assignments += len(admitted)
    return {
        "bands": len(bands),
        "bands_with_nonzero": sum(bool(offsets - {0}) for _, _, offsets in bands.values()),
        "shifts_per_offset": {str(d): sum(d in offsets for _, _, offsets in bands.values()) for d in OFFSETS},
        "disjoint_band_pairs": pairs, "disjoint_band_shift_assignments": assignments,
    }


def evaluate(source, target, bands):
    regions, footprints = [], []

    def agreement(sites, d):
        return sum(source[r, x] == target[r, x + 2 * d] for r, x in sites)

    for (row, col), (train, test, shifts) in bands.items():
        scores = {d: agreement(train, d) for d in shifts}
        d = min(shifts, key=lambda offset: (-scores[offset], abs(offset), offset))
        same = agreement(test, d)
        aligned = agreement(test, 0)
        reverse = agreement(test, -d)
        margin = min(same - 16, same - aligned - 4, same - reverse - 4)
        regions.append([row, col, d, scores[d], same, aligned, reverse, margin])
        footprints.append((test, move(test, d)))

    rankings = []
    choices = [i for i, region in enumerate(regions) if region[2] != 0]
    for i, j in itertools.combinations(choices, 2):
        a, b = regions[i], regions[j]
        ai, ao = footprints[i]
        bi, bo = footprints[j]
        if a[2] != b[2] and not ai & bi and not ao & bo:
            rankings.append((-min(a[7], b[7]), -max(a[7], b[7]), -a[4] - b[4], i, j))
    if rankings:
        negated, _, _, i, j = min(rankings)
        score, selection = -negated, [regions[i], regions[j]]
    else:
        score, selection = None, None
    return {"score": score, "best_two": selection, "pairs_after_training": len(rankings),
            "qualifying_pairs": sum(row[0] <= 0 for row in rankings), "regions": regions}


def lattice_from_rows(rows):
    return {(row, 2 * col + row % 2): pupil for row, line in enumerate(rows)
            for col, pupil in enumerate(line) if pupil is not None}


def replay_controls():
    receipt = load("results/work/W339/controls.json")
    packets = load("generated/work_W339/control_packets.json")
    verified = Counter()
    recovery = 0
    for packet, expected in zip(packets, receipt["cases"]):
        assert packet["case"] == expected["case"] and packet["truth"] == expected["truth"]
        source = lattice_from_rows(packet["left"])
        for arm, raw in packet["alternatives"].items():
            target = lattice_from_rows(raw)
            assert target.keys() == lattice_from_rows(packet["alternatives"]["two_disparity"]).keys()
            bands = index_bands(source, target)
            report = evaluate(source, target, bands)
            report.pop("regions")
            assert report == expected["arms"][arm]
            if arm == "two_disparity":
                correct = bool(report["qualifying_pairs"])
                for region, (row, col, shift) in zip(report["best_two"] or [], packet["truth"]):
                    train = locations(row, col)
                    test = locations(row + 2, col)
                    assert all(source[r, x] == target[r, x + 2 * shift] for r, x in train)
                    assert sum(source[r, x] != target[r, x + 2 * shift] for r, x in test) == expected[
                        "holdout_substitutions_per_zone"]
                    intersection = test & locations(region[0] + 2, region[1])
                    correct &= region[2] == shift and len(intersection) >= 18 and all(
                        sum(r == y for r, _ in intersection) >= 9 for y in (row + 2, row + 3))
                assert correct == expected["recovered"]
                recovery += correct
            verified[arm] += 1
    assert recovery == receipt["true_recoveries"]
    assert len(packets) == len(receipt["cases"]) == 24 and all(count == 24 for count in verified.values())
    return {"verified": dict(verified), "recoveries": recovery}


def shuffled_lattice(lattice, generator, row_count):
    rows = defaultdict(list)
    for (r, x), value in sorted(lattice.items()):
        rows[r].append((x, value))
    result = {}
    for r in range(row_count):
        sites = rows[r]
        values = [value for _, value in sites]
        generator.shuffle(values)
        assert Counter(values) == Counter(value for _, value in sites)
        result.update(((r, x), value) for (x, _), value in zip(sites, values))
    return result


def replay_eyes():
    expected = load("results/work/W339/eye.json")
    source, metadata, triangle_counts = build_lattices()
    assert metadata == expected["panel_metadata"]
    menu = [(right, left) for left, right in itertools.combinations(("E1", "E2", "E3", "E4", "E5"), 2)]
    assert json_form(menu) == expected["pair_menu"]
    geometry = {pair: index_bands(source[pair[0]], source[pair[1]]) for pair in menu}
    for a, b in menu:
        bands = geometry[a, b]
        published = expected["pairs"][f"{a}/{b}"]
        assert published["geometry"] == opportunity(bands)
        assert published["bands"] == [[row, start, sorted(shifts, key=lambda d: (abs(d), d))]
                                      for (row, start), (_, _, shifts) in bands.items()]
        assert published["observed"] == evaluate(source[a], source[b], bands)
    rng = random.Random(339120501)
    assert expected["seed"] == 339120501
    assert len(expected["null_pair_scores"]) == len(expected["null_maxima"]) == 399
    for expected_scores, expected_max in zip(expected["null_pair_scores"], expected["null_maxima"]):
        shuffled = {name: shuffled_lattice(source[name], rng, len(metadata[name]["row_lengths"]))
                    for name in NAMES.values() if name.startswith("E")}
        scores = [evaluate(shuffled[a], shuffled[b], geometry[a, b])["score"] for a, b in menu]
        assert scores == expected_scores
        finite_scores = [score for score in scores if score is not None]
        assert max(finite_scores, default=None) == expected_max
    for report in expected["pairs"].values():
        score = report["observed"]["score"]
        exceed = sum(score is None or value is not None and value >= score for value in expected["null_maxima"])
        assert exceed == report["null_menu_exceedances"] and (1 + exceed) / 400 == report["tail"]
    return {"verified_triangles": triangle_counts, "verified_pupils": 3 * sum(triangle_counts.values()),
            "verified_pairs": len(menu), "verified_null_pair_scores": 399 * len(menu),
            "verified_held_out_bands": sum(map(len, geometry.values()))}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("controls", "eye"))
    args = parser.parse_args()
    started, tick = now(), time.monotonic()
    result = (replay_controls if args.stage == "controls" else replay_eyes)()
    (OUT / f"replay_{args.stage}.json").write_text(json.dumps({
        "start_utc": started, "end_utc": now(), "seconds": time.monotonic() - tick, **result,
    }, indent=2) + "\n")
