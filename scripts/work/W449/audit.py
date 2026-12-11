"""Independent W449 physical, scoring, and Euler checks."""

import csv
import json
import random
import subprocess
import sys
import time
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import product
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
RESULTS = ROOT / "results/work/W449"
BULK = ROOT / "generated/work_W449"
NAMES = ("E1", "W1", "E2", "W2", "E3", "W3", "E4", "W4", "E5")
MENU = ("up", "down", "unit25", "unit50", "unit75")
sys.path.insert(0, str(ROOT / "scripts/work/W060"))
from gate import euler_draw as w060_draw


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def utc():
    return subprocess.check_output(["date", "-u", "+%Y-%m-%dT%H:%M:%SZ"], text=True).strip()


def adjacent(word):
    return Counter(zip(word[:-1], word[1:]))


def physical_geometry():
    inputs = ROOT / "data/derived"
    full = load(inputs / "messages.json")["messages"]
    atlas = load(ROOT / "results/eye_passage_context_atlas_20261029/ATLAS.json")["rows"]
    protected = {name: set(range(24)) for name in NAMES}
    for leg in atlas:
        for i in (0, 1):
            start, end = leg["coordinates"][i]
            protected[leg["bodies"][i]].update(range(start, end))
    csv_words, csv_rows = defaultdict(list), defaultdict(list)
    with (inputs / "trigrams.csv").open(newline="", encoding="utf-8") as handle:
        reader = csv.reader(handle)
        assert next(reader) == ["message", "index", "row_pair", "type", "digits_base5", "value"]
        for name, raw, row, _, digits, value in reader:
            assert int(raw) == len(csv_words[name])
            csv_words[name].append(int(digits, 5))
            csv_rows[name].append(int(row))
            assert int(digits, 5) == int(value)
    output = []
    for short in NAMES:
        name = ("east" if short[0] == "E" else "west") + short[1]
        detail = full[name]
        visible = detail["rendered_stream"].split("5")
        assert visible.pop() == ""
        assert [list(map(int, row)) for row in visible] == detail["rows"]
        wire, rows, used = [], [], set()
        for row in range(0, len(visible), 2):
            upper, lower = visible[row:row+2]
            width = (len(upper) + len(lower)) // 3
            assert len(upper) + len(lower) == 3 * width
            for i in range(width):
                col = 3 * (i // 2)
                if i % 2:
                    coords = ((row+1, col+2), (row+1, col+1), (row, col+2))
                else:
                    coords = ((row, col), (row, col+1), (row+1, col))
                assert not (set(coords) & used)
                used.update(coords)
                digits = "".join(visible[r][c] for r, c in coords)
                wire.append(int(digits, 5))
                rows.append(row // 2)
        assert len(used) == sum(map(len, visible))
        assert wire == detail["values"] == csv_words[name] and rows == csv_rows[name]
        assert adjacent(wire) == adjacent(csv_words[name])
        output.append(dict(name=short, wire=wire, word=wire[1:], row_ids=rows[1:],
                           protected=protected[short], raw_pairs=adjacent(wire),
                           body_pairs=adjacent(wire[1:])))
    return output


def eligible(panel, offset=0, include_atlas=False):
    locked = set(range(24)) if include_atlas else panel["protected"]
    physical = panel["row_ids"]
    seams = [i + offset for i in range(1, len(physical)) if physical[i] != physical[i-1]]
    seams = set(seams)
    result = []
    for right in range(25, len(physical)):
        if {right - 1, right}.isdisjoint(locked):
            result.append((right, int(right in seams)))
    return result


def events(a, b):
    source = sum(a >= cutoff for cutoff in (25, 50, 75))
    dest = sum(b >= cutoff for cutoff in (25, 50, 75))
    pair = (min(a, b), max(a, b))
    return source, (dest > source, dest < source, pair == (24, 25), pair == (49, 50), pair == (74, 75))


EVENTS = tuple(tuple(events(a, b) for b in range(83)) for a in range(83))


def exact_scores(words, positions):
    """Count from right endpoints. Rank by sign(z) * z² to avoid roundoff."""
    halves = [Counter(), Counter()]
    for idx, (word, edges) in enumerate(zip(words, positions)):
        count = halves[idx >= 6]
        for right, join in edges:
            shelf, hits = EVENTS[word[right - 1]][word[right]]
            count[join, shelf, -1] += 1
            for item, hit in enumerate(hits):
                if hit:
                    count[join, shelf, item] += 1
    all_stats = []
    for half in halves:
        stats = []
        for i in range(5):
            strata, ex, v, observed, crossings = [], Fraction(0), Fraction(0), 0, 0
            for s in range(4):
                rate_n = half[0, s, -1]
                rate_k = half[0, s, i]
                n, k = half[1, s, -1], half[1, s, i]
                strata.append([rate_n, rate_k, n, k])
                if rate_n:
                    ex += Fraction(n * rate_k, rate_n)
                    v += Fraction(n * rate_k * (rate_n - rate_k), rate_n ** 2)
                    observed += k
                    crossings += rate_k + k
            delta = observed - ex
            order = ((delta > 0) - (delta < 0)) * delta**2 / v if v else None
            stats.append(dict(strata=strata, expected=ex, variance=v, observed=observed,
                              events=crossings, order=order))
        all_stats.append(stats)
    return all_stats


def select(stats):
    train, held = stats
    candidates = [(abs(s["order"]), -i) for i, s in enumerate(train) if s["order"] is not None]
    if not candidates:
        return None, 0, None, False
    i = -max(candidates)[1]
    order = train[i]["order"]
    sign = (order > 0) - (order < 0)
    transfer = None if sign == 0 or held[i]["order"] is None else sign * held[i]["order"]
    adequate = transfer is not None and all(
        score[i]["expected"] >= 1 and score[i]["events"] >= 5 for score in stats)
    return MENU[i], sign, transfer, adequate


def compare_selection(exact, stored):
    event, sign, transfer, adequate = exact
    assert (stored["event"], stored["sign"], stored["sufficient"]) == (event, sign, adequate)
    actual = stored["transfer"]
    if transfer is None:
        assert actual is None
    else:
        z = ((transfer > 0) - (transfer < 0)) * float(abs(transfer)) ** .5
        assert abs(actual - z) < 1e-11


def brute_trails(word):
    """Enumerate all trails over labeled edges independently of the sampler."""
    edges = list(zip(word, word[1:]))
    histogram = Counter()

    def visit(path, used):
        if len(used) == len(edges):
            if path[-1] == word[-1]:
                histogram[path] += 1
            return
        for i, (src, dest) in enumerate(edges):
            if i not in used and path[-1] == src:
                visit(path + (dest,), used | {i})

    visit((word[0],), set())
    return histogram


def tiny_check():
    # Literal and duplicate loops are helpful checks even though the Eye graph has no loops.
    examples = ((0, 1, 0, 2, 0, 3), (0, 1, 0, 1, 0, 2, 0),
                (0, 1, 2, 0, 2, 1, 0, 3), (0, 0, 1, 0, 0, 2, 1),
                (0, 1, 0, 2, 1, 0, 1, 2), (0, 1, 2, 3, 0))
    sys.path.insert(0, str(ROOT / "scripts/work/W449"))
    from screen import Trail
    rows = []
    for i, word in enumerate(examples):
        exact = brute_trails(word)
        assert len(set(exact.values())) == 1
        fast_rng, existing_rng = random.Random(44921 + i), random.Random(44921 + i)
        trail = Trail(word)
        tally = Counter()
        for _ in range(4096):
            result = trail.draw(fast_rng)
            assert result == tuple(w060_draw(list(word), existing_rng))
            tally[result] += 1
        assert set(tally) == set(exact)
        variation = sum(abs(tally[w] / 4096 - 1 / len(exact)) for w in exact) / 2
        assert variation <= .07
        rows.append(dict(word=word, visible_trails=len(exact), labeled_trails=sum(exact.values()),
                         draws=sum(tally.values()), total_variation=variation))
    return rows


def independent_plant(panel, seed):
    rng = random.Random(seed)
    affected, control = [], []
    for geometry in panel:
        raw = [66]
        # Draw abstract one-step offsets once. Apply them cumulatively in both mechanisms.
        steps = [rng.randrange(1, 83) for _ in range(len(geometry["word"]) - 1)]
        for step in steps:
            raw.append((raw[-1] + step) % 83)
        affected_word = raw[:24]
        joins = {right for right in range(1, len(raw))
                 if geometry["row_ids"][right] != geometry["row_ids"][right - 1]}
        for right, step in enumerate(steps[23:], 24):
            before = affected_word[-1]
            if right in joins:
                leading, remainder = divmod(before, 25)
                target = (0, 25, 50, 75)[(leading + 1) % 4]
                after = target + remainder % min(25, 83 - target)
            else:
                after = (before + step) % 83
            affected_word.append(after)
        affected.append(affected_word)
        control.append(raw)
    return affected, control


def calibration_replay(geometry, positions, receipt):
    calls = defaultdict(int)
    replayed = []
    for row in receipt["cases"]:
        words = independent_plant(geometry, row["seed"])
        for arm, packet in zip(("adjusted", "random_phase"), words):
            result = row[arm]
            exact = select(exact_scores(packet, positions))
            compare_selection(exact, result["observed"])
            if row["index"] == 1 or .035 <= result["inclusive_p"] <= .065:
                rng = random.Random(result["seed"])
                ge = 0
                fixed_pairs = [adjacent(w) for w in packet]
                for _ in range(1999):
                    trial = [w[:23] + w060_draw(w[23:], rng) for w in packet]
                    assert [adjacent(w) for w in trial] == fixed_pairs
                    t = select(exact_scores(trial, positions))[2]
                    target = exact[2]
                    ge += target is None or (t is not None and t >= target)
                assert ge == result["null_at_least"]
                replayed.append(dict(index=row["index"], arm=arm, ge=ge))
            calls[arm] += (result["null_at_least"] + 1) / 2000 <= .05 and exact[3] and exact[2] > 0
    assert list(calls.values()) == receipt["call_counts"]
    return dict(observed_plant_packets=2 * len(receipt["cases"]), calibration_banks=replayed,
                replayed_calls=calls)


def local_exact_replay(geometry, positions, receipt):
    observed = [panel["word"] for panel in geometry]
    target = select(exact_scores(observed, positions))
    available = []
    for physical in geometry[6:]:
        word = physical["word"]
        fixed = sorted(physical["protected"] | {len(word) - 1})
        moving = []
        for left, right in zip(fixed, fixed[1:]):
            if right - left > 1:
                options = brute_trails(word[left:right+1])
                if len(options) > 1:
                    moving.append([(left, right, path) for path in options])
        supported = []
        for choices in product(*moving):
            trial = word.copy()
            for left, right, path in choices:
                trial[left:right+1] = path
            assert adjacent(trial) == physical["body_pairs"]
            assert all(trial[i] == word[i] for i in fixed)
            supported.append(trial)
        available.append(supported)
    tails = []
    rank_pairs = {(geometry[i]["name"], right): set()
                  for i in range(6, 9) for right, at_join in positions[i] if at_join}
    for held in product(*available):
        trial = observed[:6] + list(held)
        event, sign, t, _ = select(exact_scores(trial, positions))
        assert (event, sign) == target[:2]
        tails.append(t)
        for i in range(6, 9):
            for right, at_join in positions[i]:
                if at_join:
                    rank_pairs[geometry[i]["name"], right].add(tuple(trial[i][right-1:right+1]))
    ge = sum(x is not None and x >= target[2] for x in tails)
    ties = tails.count(target[2])
    assert (ge, ties, len(tails)) == (receipt["ge"], receipt["ties"], receipt["total"])
    return dict(ge=ge, ties=ties, support=len(tails), panel_word_counts=list(map(len, available)),
                independently_replayed_join_pairs={f"{p}:{i}": len(out)
                                                   for (p, i), out in rank_pairs.items()})


def main():
    start, tick = utc(), time.monotonic()
    tiny = tiny_check()
    geometry = physical_geometry()
    observed = load(RESULTS / "eye.json")
    positions = [eligible(panel) for panel in geometry]
    words = [panel["word"] for panel in geometry]
    for physical, saved, edges in zip(geometry, observed["geometry"], positions):
        word, rows = physical["word"], physical["row_ids"]
        joins = [right for right, join in edges if join]
        assert joins == saved["join_right_body_indices"]
        assert [[word[i - 1], word[i]] for i in joins] == saved["join_rank_pairs"]
        assert len(edges) - len(joins) == saved["within_edges"]
        assert [i for i in range(1, len(rows)) if rows[i] != rows[i-1]] == saved["row_starts"]
        assert sum(physical["raw_pairs"].values()) == saved["raw_edges"]
        assert sum(physical["body_pairs"].values()) == saved["body_edges"]
    pair = exact_scores(words, positions)
    exact = select(pair)
    primary = observed["primary"]
    compare_selection(exact, primary["observed"])
    for split, scores in zip(("selection", "transfer"), pair):
        for event, exact_score in zip(MENU, scores):
            stored = primary["scores"][split][event]
            assert exact_score["strata"] == stored["strata_w_y_n_c"]
            for field in ("expected", "variance", "observed", "events"):
                assert abs(float(exact_score[field]) - stored[field]) < 1e-11
    ge = ties = 0
    bank = load(BULK / "eye_euler.json")
    for row in bank:
        for original, draw, panel in zip(words, row["words"], geometry):
            assert adjacent(draw) == panel["body_pairs"] and Counter(draw) == Counter(original)
            assert draw[-1] == original[-1] and draw[:24] == original[:24]
        drawn = select(exact_scores(row["words"], positions))
        compare_selection(drawn, row["selection"])
        ge += exact[2] is None or (drawn[2] is not None and drawn[2] >= exact[2])
        ties += drawn[2] == exact[2]
    assert (ge, ties) == (primary["null_at_least"], primary["null_ties"])
    results = dict(start_utc=start, tiny=tiny, raw_edges=sum(len(p["wire"]) - 1 for p in geometry),
                   body_edges=sum(len(p["word"]) - 1 for p in geometry),
                   scored_edges=sum(map(len, positions)), euler_packets=len(bank), ge=ge, ties=ties,
                   checked_panel_counts=len(geometry), checked_stratum_rows=40)
    path = RESULTS / "calibrate.json"
    if path.exists():
        calibration = load(path)
        if "cap" not in calibration:
            results["calibration"] = calibration_replay(geometry, positions, calibration)
    local = RESULTS / "local_exact.json"
    if local.exists():
        results["local_exact"] = local_exact_replay(geometry, positions,
                                                    load(local)["exact_conditional"])
    results.update(end_utc=utc(), wall_seconds=time.monotonic() - tick)
    (RESULTS / "audit.json").write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")
    print(f"Audited {len(bank)} Eye Euler packets and {len(tiny)} tiny graphs in {results['wall_seconds']:.2f}s")


if __name__ == "__main__":
    main()
