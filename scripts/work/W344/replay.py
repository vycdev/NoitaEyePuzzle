"""Rebuild Eye cells, maps, interval closure and selectors independently."""

import csv
import hashlib
import json
import random
import time
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import combinations

from plants import CUTS, make_case
from screen import (
    ATLAS_JSON, CSV, EAST, FULL_NAMES, JSON, NAMES, PREFIX, RESULTS, Passage, read_atlas, write_result,
)


def physical_bodies():
    archived = json.loads(JSON.read_text())["messages"]
    values, cuts, framed = {}, {}, {}
    for name, short in zip(FULL_NAMES, NAMES):
        body = archived[name]
        rows = body["rows"]
        digit_tape = []
        seen = set()
        for r in range(0, len(rows), 2):
            for col in range(max(len(rows[r]), len(rows[r + 1]))):
                if col % 3 == 1:
                    continue
                if col % 3 == 0:
                    sites = [(r, col), (r, col + 1), (r + 1, col)]
                else:
                    sites = [(r + 1, col), (r + 1, col - 1), (r, col)]
                assert all(c < len(rows[i]) and (i, c) not in seen for i, c in sites)
                seen.update(sites)
                digits = "".join(str(rows[i][c]) for i, c in sites)
                orientation = "up" if col % 3 == 0 else "down"
                digit_tape.append((r // 2, orientation, digits, int(digits, 5)))
        assert len(seen) == sum(map(len, rows))
        assert [(t["row_pair"], t["type"], "".join(map(str, t["digits"])), t["value"])
                for t in body["trigrams"]] == digit_tape
        decoded = [val for _, _, _, val in digit_tape]
        assert decoded == body["values"] and decoded[1] == 66
        values[short] = decoded[1:]
        cuts[short] = [i - 1 for i in range(1, len(digit_tape))
                       if digit_tape[i - 1][0] != digit_tape[i][0]]
        framed[name] = digit_tape
    with CSV.open(newline="") as stream:
        rows = list(csv.DictReader(stream))
    expected = [(p, i, *row) for p in FULL_NAMES for i, row in enumerate(framed[p])]
    actual = [(r["message"], int(r["index"]), int(r["row_pair"]), r["type"],
               r["digits_base5"], int(r["value"])) for r in rows]
    assert actual == expected
    return values, cuts, len(actual)


def archived_passages():
    atlas_rows = json.loads(ATLAS_JSON.read_text())["rows"]
    passages = [Passage(r["id"], r["bodies"][0], r["coordinates"][0][0],
                        r["bodies"][1], r["coordinates"][1][0], r["length"])
                for r in atlas_rows]
    return passages, atlas_rows


def replay_graph(values, passages):
    focal = {p: {} for p in NAMES}
    repeat_maps, maps = {}, {}
    for passage in passages:
        rows = [
            (i, passage.start + i, passage.other + i)
            for i in range(passage.length)
            if min(passage.start + i, passage.other + i) >= PREFIX
        ]
        left, right = values[passage.left], values[passage.right]
        checked_pairs = [(k, left[a], right[b]) for k, a, b in rows]
        maps[passage.name] = sorted({(x, y) for _, x, y in checked_pairs})
        repeated = defaultdict(set)
        for (i, x1, y1), (j, x2, y2) in combinations(checked_pairs, 2):
            assert (x1 == x2) == (y1 == y2)
            if x1 == x2:
                repeated[x1, y1].update((i, j))
        repeat_maps[passage.name] = [[x, y, sorted(positions)]
                                     for (x, y), positions in sorted(repeated.items())]
        if not repeated:
            continue
        offsets = set.union(*repeated.values())
        xy = [(a, b) for k, a, b in rows if k in offsets]
        focal[passage.left][passage.name] = ({a for _, a, _ in rows}, passage.right, xy)
        focal[passage.right][passage.name] = ({b for _, _, b in rows}, passage.left,
                                              [(b, a) for a, b in xy])

    receipt = {}
    for panel, legs in focal.items():
        remaining = set(legs)
        groups = []
        while remaining:
            chosen = {min(remaining)}
            occupied = set()
            while True:
                occupied.update(set.union(*(legs[row][0] for row in chosen)))
                reachable = {row for row in remaining if occupied & legs[row][0]}
                if reachable == chosen:
                    break
                chosen = reachable
            remaining -= chosen
            cells = defaultdict(set)
            for row in chosen:
                _, donor, pairs = legs[row]
                cells[donor].update(pairs)
            groups.append({
                "span": [min(occupied), max(occupied) + 1],
                "rows": sorted(chosen),
                "donors": {donor: [list(pair) for pair in sorted(xy)] for donor, xy in cells.items()},
                "strength": sum(map(len, cells.values())),
            })
        receipt[panel] = sorted(groups, key=lambda group: group["span"])
    return receipt, repeat_maps, maps


def replay_votes(groups, assignment):
    output = []
    for group in groups:
        signs = [assignment[donor] for donor in group["donors"]]
        output.append(signs[0] if all(sign == signs[0] for sign in signs) else 0)
    return output


def tally(groups, votes, cut, omit=None):
    surviving = [i for i in range(len(groups)) if i != omit]
    before = [i for i in surviving if groups[i]["span"][1] <= cut]
    after = [i for i in surviving if groups[i]["span"][0] >= cut]
    counts, donors, means, qualifiers = [], [], [], []
    for flank in (before, after):
        directional = [[i for i in flank if votes[i] == sign] for sign in (-1, 1)]
        counts.append([len(indices) for indices in directional])
        donors.append([sorted({p for i in indices for p in groups[i]["donors"]})
                       for indices in directional])
        west, east = counts[-1]
        mean = Fraction(east - west, east + west) if east + west else Fraction()
        means.append(mean)
        idx = int(mean > 0)
        qualifiers.append(mean != 0 and counts[-1][idx] >= 2 and len(donors[-1][idx]) >= 2)
    score = means[1] - means[0] if all(qualifiers) and means[0] * means[1] < 0 else Fraction()
    return score, {"counts_W_E": counts, "donors_W_E": donors, "means": list(map(str, means)),
                   "score": str(score)}


def replay_panel(groups, cuts, assignment, traces=None):
    votes = replay_votes(groups, assignment)
    # Components are ordered by nonoverlapping focal hull, hence index breaks strength ties.
    omitted = next(iter(sorted(range(len(groups)), key=lambda i: -groups[i]["strength"])), None)
    train = {cut: tally(groups, votes, cut, omitted) for cut in cuts}
    if traces is not None:
        assert traces["withheld"] == omitted and traces["signs"] == votes
        assert traces["training"] == [[cut, train[cut][1]] for cut in cuts]
        assert traces["full_menu"] == [[cut, tally(groups, votes, cut)[1]] for cut in cuts]
    passing = [(-abs(score), cut) for cut, (score, _) in train.items() if score]
    if not passing:
        return Fraction(), None, None, "no_training_cut"
    _, cut = min(passing)
    trained, trace = train[cut]
    full = [tally(groups, votes, cut, dropped) for dropped in (None, *range(len(groups)))]
    if traces is not None:
        assert traces["reruns"] == [detail for _, detail in full]
    lo, hi = groups[omitted]["span"]
    left_agrees = hi <= cut and votes[omitted] * Fraction(trace["means"][0]) > 0
    right_agrees = lo >= cut and votes[omitted] * Fraction(trace["means"][1]) > 0
    if not (left_agrees or right_agrees):
        return Fraction(), None, cut, "forecast_missed"
    scores = [score for score, _ in full]
    if not all(score > 0 for score in scores) and not all(score < 0 for score in scores):
        return Fraction(), None, cut, "full_or_deletion_rule"
    assert trained * scores[0] > 0
    return min(map(abs, scores)), cut, cut, "pass"


def replay_menu(components, cuts, ranking=None, traces=None):
    best = None
    findings = {}
    for panel in NAMES:
        assignment = EAST
        if ranking is not None:
            filtered = [p for p in ranking if p != panel]
            count = sum(p != panel and EAST[p] == 1 for p in NAMES)
            assignment = {p: (1 if p in filtered[:count] else -1) for p in filtered}
        score, cut, train, status = replay_panel(components[panel], cuts[panel], assignment,
                                                  traces[panel] if traces is not None else None)
        findings[panel] = (train, status)
        if score and (best is None or score > best[0]):
            best = (score, panel, cut)
    if best is None:
        best = (Fraction(), None, None)
    return best, findings


def replay():
    begin = time.perf_counter()
    observed = json.loads((RESULTS / "eye.json").read_text())
    values, cuts, framed = physical_bodies()
    passages, archived = archived_passages()
    assert passages == read_atlas()
    assert cuts == observed["cuts"]
    groups, arrows, mappings = replay_graph(values, passages)
    for row in archived:
        assert [list(pair) for pair in mappings[row["id"]]] == row["forward_map"]
    assert groups == observed["components"] and arrows == observed["arrows"]
    (score, panel, cut), findings = replay_menu(groups, cuts, traces=observed["detail"])
    assert [str(score), panel, cut] == observed["eye"]
    assert findings == {
        p: (trace["training_cut"], trace["why"]) for p, trace in observed["detail"].items()
    }

    for panel in NAMES:
        for item in observed["exposure"][panel]:
            cut = item["cut"]
            left = [group for group in groups[panel] if max(range(*group["span"])) < cut]
            right = [group for group in groups[panel] if min(range(*group["span"])) >= cut]
            assert item["components"] == [len(left), len(right)]
            assert item["straddling"] == len(groups[panel]) - len(left) - len(right)
            assert item["donors"] == [sorted({peer for group in flank for peer in group["donors"]})
                                      for flank in (left, right)]

    tail = 1
    rng = random.Random(344399)
    for ranking, expected, target, at in observed["conditional_null"]:
        assert ranking == rng.sample(NAMES, 9)
        (replayed, picked, boundary), _ = replay_menu(groups, cuts, ranking=ranking)
        assert [str(replayed), picked, boundary] == [expected, target, at]
        tail += replayed >= score
    assert tail == observed["tail_count_inclusive"]

    cases = json.loads((RESULTS / "calibration.json").read_text())["cases"]
    metrics = Counter()
    for index, result in enumerate(cases):
        focal, truth, pos, neg = make_case(index)
        assert (focal, truth) == (result["panel"], result["cut"])
        assert all(pos[0][p][:PREFIX] == neg[0][p][:PREFIX] == pos[0][focal][:PREFIX] for p in NAMES)
        assert Counter((row.right, row.other, row.length) for row in pos[1]) == Counter(
            (row.right, row.other, row.length) for row in neg[1])
        assert [(row.start, row.length) for row in pos[1]] == [
            (row.start, row.length) for row in neg[1]]
        for (values, rows), arm in zip((pos, neg), ("positive", "no_switch")):
            graph, repeats, _ = replay_graph(values, rows)
            (score, picked, cut), findings = replay_menu(graph, dict.fromkeys(NAMES, CUTS))
            stored = result[arm]
            assert [str(score), picked, cut] == [
                stored["score"], stored["selected_panel"], stored["selected_cut"]]
            assert findings[focal] == (stored["focal_training_cut"], stored["focal_status"])
            expected = [[r.start, r.right, r.other, r.length, len(repeats[r.name])] for r in rows]
            assert stored["registered_windows"] == expected
            assert all(all(a != b for a, b in zip(body, body[1:])) for body in values.values())
            metrics["plant_or_control_cuts"] += len(NAMES) * len(CUTS)
            metrics["plant_or_control_packets"] += 1
            if arm == "positive":
                assert result["correct"] == (picked == focal and
                                             abs(CUTS.index(cut) - CUTS.index(truth)) <= 1)
                metrics["correct"] += result["correct"]
            else:
                metrics["false_switch"] += picked is not None
        assert [row[-1] for row in result["positive"]["registered_windows"]] == [
            row[-1] for row in result["no_switch"]["registered_windows"]]
    write_result("replay", {
        "input_sha256": {str(p.relative_to(JSON.parents[2])): hashlib.sha256(p.read_bytes()).hexdigest()
                         for p in (JSON, CSV, ATLAS_JSON)},
        "framed_trigrams": framed, "physical_eyes": framed * 3, "passages": len(archived),
        "registered_legs": 2 * len(archived),
        "registered_repeat_arrows": sum(map(len, arrows.values())),
        "eye_cuts_including_nulls": sum(map(len, cuts.values())) * 400,
        "tail_count_inclusive": tail, "calibration": dict(metrics),
    }, begin)


if __name__ == "__main__":
    replay()
