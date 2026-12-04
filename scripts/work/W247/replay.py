"""Physical, pairwise and proposal-by-proposal replay of W247."""

import argparse
import base64
import csv
import json
import sys
from collections import Counter
from hashlib import sha256
from itertools import combinations
from pathlib import Path
from random import Random
from time import perf_counter

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts"))
import corpus

OUT = ROOT / "results/work/W247"
ATLAS = ROOT / "notes/EYE_PASSAGE_CONTEXT_ATLAS_20261029.md"
NAMES = ("E1", "W1", "E2", "W2", "E3", "W3", "E4", "W4", "E5")
LENGTHS = (98, 102, 117, 101, 136, 123, 118, 119, 113)


def physical():
    messages = corpus.load()
    trigrams_csv = ROOT / "data/derived/trigrams.csv"
    with trigrams_csv.open(newline="", encoding="utf-8") as source:
        csv_rows = {(row["message"], int(row["index"])): row for row in csv.DictReader(source)}
    bodies, body_triangles = [], []
    for key, n in zip(corpus.NAMES, LENGTHS):
        rows = messages[key]["rows"]
        triangles = corpus.triangles(rows)
        assert len(triangles) == n + 1 and len(rows) % 2 == 0
        values = []
        for triangle, serialized in zip(triangles, messages[key]["trigrams"]):
            record = csv_rows.pop((key, triangle["index"]))
            digits = tuple(rows[r][c] for r, c in triangle["coordinates"])
            value = int("".join(map(str, digits)), 5)
            assert value == triangle["value"] == int(record["value"])
            assert "".join(map(str, digits)) == record["digits_base5"]
            assert triangle["row_pair"] == int(record["row_pair"])
            assert triangle["type"] == record["type"] and triangle == serialized
            values.append(value)
        assert len(values) == n + 1 and values == messages[key]["values"]
        bodies.append(values[1:])
        body_triangles.append(triangles[1:])
    assert not csv_rows
    return bodies, body_triangles


def atlas_geometry():
    covered = {name: set() for name in NAMES}
    rows = {}
    for line in ATLAS.read_text(encoding="utf-8").splitlines():
        if not line.startswith("| P") or not line[3:5].isdigit():
            continue
        columns = line.split("|")
        ident = columns[1].strip()
        if ident in rows:
            continue
        pair = []
        for half in columns[2].split(" / "):
            name, interval = half.strip().split(" [")
            lo, hi = map(int, interval[:-1].split(","))
            covered[name] |= set(range(lo, hi))
            pair.append([name, lo, hi])
        rows[ident] = pair
    assert set(rows) == {f"P{i:02}" for i in range(1, 19)}
    masks, menus, plans = [], [], []
    for name, length in zip(NAMES, LENGTHS):
        mask = covered[name]
        menus.append([w for w in range(12, 35) if not any(j >= length - w for j in mask)])
        available, runs = [], []
        for cell in range(24, length + 1):
            if cell == length or cell in mask:
                if available:
                    runs.append([available[-34], cell] if len(available) >= 34 else [available[0], cell])
                    available = []
            else:
                available.append(cell)
        masks.append(mask)
        plans.append(runs)
    return rows, masks, menus, plans


def equality_set(window):
    equal = set()
    for i, j in combinations(range(len(window)), 2):
        if window[i] == window[j]:
            equal.add((i, j))
    return equal


def repeated_metrics(window, equal):
    revisit_slots = {right for _, right in equal}
    repeated_glyphs = {window[right] for right in revisit_slots}
    return [len(revisit_slots), len(repeated_glyphs)]


def audit_profile(body, widths, stop=None):
    end = len(body) if stop is None else stop
    measurements = []
    for width in widths:
        head, tail = body[:width], body[end - width:end]
        head_links, tail_links = equality_set(head), equality_set(tail)
        head_repeats = repeated_metrics(head, head_links)
        tail_repeats = repeated_metrics(tail, tail_links)
        exact = head_links == tail_links
        qualifies = exact and head_repeats[0] >= 3 and head_repeats[1] >= 2
        measurements.append(dict(width=width, head_repeats=head_repeats, tail_repeats=tail_repeats,
                                 exact=exact, qualifies=qualifies))
    return measurements


def no_double(body):
    return all(body[i - 1] != body[i] for i in range(1, len(body)))


def plant_audit(menus, masks):
    receipt = json.loads((OUT / "plants.json").read_text(encoding="utf-8"))
    detected = false = pair_checks = 0
    assert len(receipt["cases"]) == 24
    for case in receipt["cases"]:
        panel = NAMES.index(case["panel"])
        w = case["width"]
        head = case["stem"][:w]
        end = case["ending"]
        moved = case["moved_ending"]
        chart = dict(case["chart"])
        assert len(set(chart.values())) == len(chart) and set(chart) == set(head)
        assert list(map(chart.__getitem__, head)) == end != head
        assert Counter(end) == Counter(moved) and equality_set(end).isdisjoint(equality_set(moved))
        planted, proxy = case["stem"] + end, case["stem"] + moved
        assert len(planted) == LENGTHS[panel]
        assert all(planted[cell] == proxy[cell] for cell in masks[panel] | set(range(24)))
        assert no_double(planted) and no_double(proxy)
        yes = [x["width"] for x in audit_profile(planted, menus[panel]) if x["qualifies"]]
        no = [x["width"] for x in audit_profile(proxy, menus[panel]) if x["qualifies"]]
        assert yes == case["detections"] and no == case["false_detections"]
        detected += w in yes
        false += bool(no)
        pair_checks += 4 * sum(x * (x - 1) // 2 for x in menus[panel])
    assert (detected, false) == (receipt["positive_detected"], receipt["matched_detected"])
    assert receipt["passed"] == (detected >= 18 and false <= 2)
    return dict(positive_detected=detected, moved_link_detected=false, endpoint_pair_checks=pair_checks)


def sample_replay(rng, body, start, stop):
    split = len(body) - 34
    cut = split - start if start < split < stop else stop - start
    left_order = list(range(start, start + cut))
    right_order = list(range(start + cut, stop))
    for proposal_count in range(1, 10_001):
        rng.shuffle(left_order)
        rng.shuffle(right_order)
        trial = [body[cell] for cells in (left_order, right_order) for cell in cells]
        lo = max(0, start - 1)
        hi = min(len(body), stop + 1)
        if no_double(body[lo:start] + trial + body[stop:hi]):
            return bytes(trial), proposal_count
    raise RuntimeError("replay exceeded proposal cap")


def replay_eyes(menus, masks, plans, atlas):
    receipt = json.loads((OUT / "eyes.json").read_text(encoding="utf-8"))
    bodies, triangles = physical()
    assert receipt["atlas"] == atlas and receipt["widths"] == menus and receipt["slices"] == plans
    assert receipt["mask_sizes"] == list(map(len, masks))
    assert receipt["cap"] is None and len(receipt["nulls"]) == 399

    observed = [audit_profile(body, menu) for body, menu in zip(bodies, menus)]
    assert observed == receipt["profiles"]
    physical_windows = {}
    for name, tiles, menu in zip(NAMES, triangles, menus):
        physical_windows[name] = []
        for width in menu:
            head, tail = tiles[:width], tiles[-width:]
            for window in (head, tail):
                assert [tile["index"] for tile in window] == list(range(window[0]["index"], window[-1]["index"] + 1))
            endpoints = [head[0], head[-1], tail[0], tail[-1]]
            physical_windows[name].append([width, *[[tile["index"], tile["coordinates"]] for tile in endpoints]])

    def longest(entries):
        return max([entry["width"] for entry in entries if entry["qualifies"]], default=0)

    observed_best = list(map(longest, observed))
    observed_score = [len([w for w in observed_best if w]), sum(observed_best)]
    assert observed_best == receipt["longest"] and observed_score == receipt["score"]
    null_histogram = Counter()
    rng = Random(24702)
    all_attempts = []
    exceedances = 0
    for draw in receipt["nulls"]:
        moved = base64.b64decode(draw["moves"], validate=True)
        cursor = 0
        maxima = []
        for body, spans, attempts, mask, menu in zip(bodies, plans, draw["proposals"], masks, menus):
            assert len(spans) == len(attempts)
            surrogate = body.copy()
            for (start, stop), attempt in zip(spans, attempts):
                sample = moved[cursor:cursor + stop - start]
                cursor += stop - start
                assert (sample, attempt) == sample_replay(rng, body, start, stop)
                assert Counter(body[start:stop]) == Counter(sample)
                surrogate[start:stop] = sample
                all_attempts.append(attempt)
            assert all(surrogate[index] == body[index] for index in mask | set(range(24)))
            assert no_double(surrogate) and Counter(body[-34:]) == Counter(surrogate[-34:])
            maxima.append(longest(audit_profile(surrogate, menu)))
        assert cursor == len(moved) and maxima == draw["longest"]
        score = [len([w for w in maxima if w]), sum(maxima)]
        assert score == draw["score"]
        null_histogram[tuple(score)] += 1
        exceedances += score >= observed_score
    assert exceedances == receipt["inclusive_count"] and (1 + exceedances) / 400 == receipt["tail"]
    return dict(inclusive_count=exceedances, physical_window_endpoints=physical_windows,
                score_histogram=[[*score, count] for score, count in sorted(null_histogram.items())],
                endpoint_pair_checks=2 * 400 * sum(width * (width - 1) // 2 for menu in menus for width in menu),
                accepted_slices=len(all_attempts), proposals=sum(all_attempts), max_proposals=max(all_attempts),
                input_hashes={filename: sha256((ROOT / filename).read_bytes()).hexdigest()
                              for filename in ("data/derived/trigrams.csv", "data/derived/messages.json",
                                               "notes/EYE_PASSAGE_CONTEXT_ATLAS_20261029.md")})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("plants", "eyes"))
    stage = parser.parse_args().stage
    start = perf_counter()
    atlas, masks, menus, plans = atlas_geometry()
    result = plant_audit(menus, masks) if stage == "plants" else replay_eyes(menus, masks, plans, atlas)
    result.update(seconds=perf_counter() - start, status="passed")
    (OUT / f"replay_{stage}.json").write_text(json.dumps(result, separators=(",", ":")) + "\n", encoding="utf-8")
    print({key: value for key, value in result.items() if isinstance(value, (int, float, str))})


if __name__ == "__main__":
    main()
