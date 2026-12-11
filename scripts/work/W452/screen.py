"""Compare a predeclared opening partition with exact later glyph agreements."""

from collections import Counter, defaultdict
from csv import DictReader, reader
from fractions import Fraction
from itertools import combinations, islice
import json
from math import log, log2
from pathlib import Path
from random import Random
from statistics import median
import sys
from time import perf_counter
from typing import NamedTuple

from replay import clock_counts, physical_trigrams

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts"))
from corpus import NAMES, load as load_corpus

PANELS = ("E1", "W1", "E2", "W2", "E3", "W3", "E4", "W4", "E5")
PANEL_INDEX = {name: index for index, name in enumerate(PANELS)}
MINORITY = (3, 4, 5)
ASSIGNMENTS = tuple(combinations(range(len(PANELS)), len(MINORITY)))
PAIRS = tuple(combinations(range(len(PANELS)), 2))
WINDOW = range(24, 48)
FORKS = (2, 5, 9, 20, 24)
HEAD = 66
TRANSFER_CLOCKS = (27, 31, 35, 39, 43, 47)
PACKETS = 256
CONTROL_SEED = 452010
NULLS = 999
NULL_SEED = 452066
MAX_ATTEMPTS = 50_000
RAW_PATH = ROOT / "data/raw/ngraham_trigrams.csv"
CSV_PATH = ROOT / "data/derived/trigrams.csv"
ATLAS_PATH = ROOT / "results/eye_passage_context_atlas_20261029/ATLAS.json"
OUT = ROOT / "results/work/W452"


class Score(NamedTuple):
    within_hits: int
    within_n: int
    across_hits: int
    across_n: int

    def contrast(self):
        return Fraction(self.within_hits, self.within_n) - Fraction(self.across_hits, self.across_n)

    def record(self):
        return {**self._asdict(), "contrast_exact": str(self.contrast()), "contrast": float(self.contrast())}


def pairwise(values):
    return zip(values, islice(values, 1, None))


def raw_read():
    with RAW_PATH.open(encoding="utf-8-sig", newline="") as handle:
        track = reader(handle)
        header = next(track)
        assert header[:5] == ["#", "Pos", "1", "2", "3"]
        records = {}
        for record in track:
            panel = int(record[0])
            assert record[1] == ("East " if PANELS[panel][0] == "E" else "West ") + PANELS[panel][1:]
            assert panel not in records
            values = tuple(int(value) for value in record[2:] if value)
            assert record[2:2 + len(values)] == list(map(str, values))
            records[panel] = values
        assert len(records) == len(PANELS)
    return tuple(records[i] for i in range(len(PANELS)))


def verified_bodies():
    raw_rows = raw_read()
    messages = load_corpus()
    csv_rows = defaultdict(list)
    with CSV_PATH.open(encoding="utf-8", newline="") as handle:
        for row in DictReader(handle):
            csv_rows[row["message"]].append(row)
    positions = {}
    bodies = []
    for panel, name, raw in zip(PANELS, NAMES, raw_rows):
        record = messages[name]
        replay = physical_trigrams(record["rows"])
        assert tuple(t[0] for t in replay) == tuple(record["values"]) == raw
        assert len(replay) == len(csv_rows[name]) == len(record["trigrams"])
        positions[panel] = []
        for index, ((value, coords, digits), tabular, stored) in enumerate(
                zip(replay, csv_rows[name], record["trigrams"])):
            assert int(tabular["index"]) == stored["index"] == index
            assert int(tabular["value"]) == stored["value"] == value
            assert tabular["digits_base5"] == digits == "".join(map(str, stored["digits"]))
            assert tuple(tuple(x) for x in stored["coordinates"]) == coords
            assert int(tabular["row_pair"]) == coords[0][0] // 2 == stored["row_pair"]
            assert tabular["type"] == stored["type"] == ("down" if coords[0][0] % 2 else "up")
            if index < 4:
                positions[panel].append({"raw_csv_field_1based": index + 3, "raw_numeric_label": index + 1,
                                         "written_body_position": index if index else None,
                                         "full_index": index, "body_clock": index - 1 if index else None,
                                         "value": value, "digits": digits, "coordinates": coords})
        assert raw[1] == HEAD
        assert all(a != b for a, b in pairwise(raw))
        bodies.append(raw[1:])
    assert set(csv_rows) == set(NAMES)
    return tuple(bodies), positions


def atlas_mask(bodies):
    atlas = json.loads(ATLAS_PATH.read_text(encoding="utf-8"))["rows"]
    intervals = [[] for _ in PANELS]
    masks = [set() for _ in PANELS]
    assert {row["id"] for row in atlas} == {f"P{i:02}" for i in range(1, 19)}
    for row in atlas:
        for panel, (start, end) in zip(row["bodies"], row["coordinates"]):
            index = PANEL_INDEX[panel]
            assert 0 <= start < end <= len(bodies[index])
            assert end - start == row["length"]
            intervals[index].append((start, end))
            masks[index].update(range(start, end))
    for row, spans, protected in zip(bodies, intervals, masks):
        assert protected == {clock for clock in range(len(row))
                             if any(lo <= clock < hi for lo, hi in spans)}
    return intervals, masks


def pair_counts(bodies, masks, clocks):
    totals = []
    for left, right in PAIRS:
        hits = opportunities = 0
        for clock in clocks:
            if clock >= min(len(bodies[left]), len(bodies[right])):
                continue
            if clock in masks[left] or clock in masks[right]:
                continue
            hits += bodies[left][clock] == bodies[right][clock]
            opportunities += 1
        totals.append((hits, opportunities))
    return totals


def score_assignments(totals, assignments=ASSIGNMENTS):
    results = {}
    hits_all = sum(hits for hits, _ in totals)
    n_all = sum(n for _, n in totals)
    for assignment in assignments:
        minority = set(assignment)
        hits_within = n_within = 0
        for (i, j), (hits, n) in zip(PAIRS, totals):
            if (i in minority) == (j in minority):
                hits_within += hits
                n_within += n
        results[assignment] = Score(hits_within, n_within, hits_all - hits_within, n_all - n_within)
    return results


def transfer_call(scores, minority=MINORITY):
    observed = scores[minority]
    contrast = observed.contrast()
    rank = sum(score.contrast() >= contrast for score in scores.values())
    eligible = min(observed.within_n, observed.across_n) >= 12
    return {"upper_rank": rank, "menu": len(scores), "eligible": eligible,
            "flag": eligible and contrast > 0 and rank <= 4, **observed.record()}


def to_panels(assignment):
    return tuple(PANELS[i] for i in assignment)


def replay_assignments(bodies, intervals, scores):
    for assignment, score in scores.items():
        assert score == clock_counts(bodies, intervals, WINDOW, set(assignment))


def opening_check(bodies):
    projected = [(5, 48) if panel in MINORITY else (5, 49) for panel in range(len(PANELS))]
    raw_2_3 = [row[:2] for row in bodies]
    pairs = [row[1:3] for row in bodies]
    first = next(i for i, column in enumerate(zip(*bodies)) if len(set(column)) > 1)
    by_label = defaultdict(list)
    for panel, row in zip(PANELS, bodies):
        by_label[row[first]].append(panel)
    return {"pair_prediction_replayed": pairs == projected,
            "raw_labels_2_3_by_panel": dict(zip(PANELS, raw_2_3)),
            "body_positions_2_3_by_panel": dict(zip(PANELS, pairs)),
            "first_nonshared_body_clock": first, "first_nonshared_body_position": first + 1,
            "first_nonshared_raw_label": first + 2,
            "first_nonshared_values": [{"value": value, "panels": panels, "count": len(panels)}
                                        for value, panels in sorted(by_label.items())]}


def entropy(counts):
    n = sum(counts.values())
    return -sum((count / n) * log2(count / n) for count in counts.values())


def fork_entropy(bodies):
    rows = []
    for depth in FORKS:
        cohort_by_head = defaultdict(list)
        for panel, body in enumerate(bodies):
            cohort_by_head[body[:depth]].append(panel)
        cohorts = []
        weighted_entropy = 0.0
        for head, members in cohort_by_head.items():
            counts = Counter(bodies[panel][depth] for panel in members)
            h = entropy(counts)
            weighted_entropy += len(members) * h
            counts_ahead = [Counter(bodies[panel][clock] for panel in members)
                            for clock in range(depth + 1, depth + 5)]
            h_ahead = tuple(entropy(cnt) for cnt in counts_ahead)
            cohorts.append({"prefix": head, "panels": to_panels(members), "successors": counts,
                            "entropy_bits": h, "branching": len(counts) > 1,
                            "next_four_entropy_bits": h_ahead,
                            "strict_peak": all(h > other + 1e-12 for other in h_ahead),
                            "at_least_tied_peak": all(h >= other - 1e-12 for other in h_ahead)})
        rows.append({"body_clock": depth, "written_body_position": depth + 1, "raw_numeric_label": depth + 2,
                     "conditional_entropy_bits": weighted_entropy / len(PANELS), "cohorts": cohorts})
    return rows


def available_label(rng, forbidden):
    choices = [value for value in range(83) if value not in forbidden]
    return rng.choice(choices)


def controls(bodies, masks, intervals):
    rng = Random(CONTROL_SEED)
    output = []
    for iteration in range(PACKETS):
        field = []
        trio = set()
        for panel, body in enumerate(bodies):
            row = list(body[:WINDOW.start])
            forbidden = {row[-1]}
            if panel < 3:
                forbidden.update(trio)
            row.append(available_label(rng, forbidden))
            if panel < 3:
                trio.add(row[-1])
            while len(row) < len(body):
                pick = rng.randrange(82)
                row.append(pick + (pick >= row[-1]))
            field.append(row)
        transfer = [row.copy() for row in field]
        other_side = set(range(len(PANELS))) - set(MINORITY)
        for clock in TRANSFER_CLOCKS:
            assigned = set()
            for side in (MINORITY, other_side):
                neighbors = {field[i][j] for i in side for j in (clock - 1, clock + 1)}
                label = available_label(rng, neighbors | assigned)
                assigned.add(label)
                for panel in side:
                    transfer[panel][clock] = label
        summary = []
        for rows in (field, transfer):
            assert all(len(row) == len(body) and row[:24] == list(body[:24])
                       for row, body in zip(rows, bodies))
            assert all(row[0] == HEAD and all(a != b for a, b in pairwise(row)) for row in rows)
            assert len({row[24] for row in rows[:3]}) == 3
            scores = score_assignments(pair_counts(rows, masks, WINDOW))
            if iteration < 8:
                replay_assignments(rows, intervals, scores)
            summary.append(transfer_call(scores))
        output.append(dict(zip(("field_only", "field_plus_transfer"), summary)))
    flags = {arm: sum(packet[arm]["flag"] for packet in output) for arm in output[0]}
    return {"seed": CONTROL_SEED, "transfer_clocks": TRANSFER_CLOCKS, "count_per_arm": PACKETS,
            "flags": flags, "pass": flags["field_only"] <= 32 and flags["field_plus_transfer"] >= 230,
            "independently_replayed_assignments": 8 * 2 * len(ASSIGNMENTS), "draws": output}


def successor_counts(body, source_start=1):
    after66, other = Counter(), Counter()
    for a, b in pairwise(body[source_start:]):
        if a == HEAD:
            assert b != HEAD
            after66[b] += 1
        elif b != HEAD:
            other[b] += 1
    return after66, other


def successor_deviance(after66, other):
    counts = after66 + other
    a_total, b_total = sum(after66.values()), sum(other.values())
    if not min(a_total, b_total):
        return 0.0
    total = a_total + b_total
    return 2 * sum(n * log((n * total) / (size * counts[label]))
                   for size, by_label in ((a_total, after66), (b_total, other))
                   for label, n in by_label.items())


def histogram_shuffle(rng, body, prefix_size=1):
    prefix = tuple(body[:prefix_size])
    rest = list(body[prefix_size:])
    seam = prefix[-1]
    for attempt in range(1, MAX_ATTEMPTS + 1):
        rng.shuffle(rest)
        if rest[0] != seam and all(a != b for a, b in pairwise(rest)):
            return prefix + tuple(rest), attempt
    raise TimeoutError("panel histogram draw exceeded the frozen proposal cap")


def interior_diagnostic(bodies, seed=NULL_SEED, prefix_size=1, source_start=1):
    panel_counts = [successor_counts(body, source_start) for body in bodies]
    breakdown = {}
    for panel, (after66, other) in zip(PANELS, panel_counts):
        n, m = sum(after66.values()), sum(other.values())
        tv = 0.5 * sum(abs(after66[v] / n - other[v] / m) for v in after66.keys() | other.keys()) if n and m else None
        breakdown[panel] = {"after_66_n": n, "ordinary_n": m, "after_66": after66, "ordinary": other,
                            "total_variation": tv, "deviance": successor_deviance(after66, other)}
    observed = sum(row["deviance"] for row in breakdown.values())
    rng = Random(seed)
    stats, proposal_counts = [], []
    for _ in range(NULLS):
        try:
            drawn = [histogram_shuffle(rng, body, prefix_size) for body in bodies]
        except TimeoutError:
            break
        assert all(Counter(candidate) == Counter(body)
                   for (candidate, _), body in zip(drawn, bodies))
        stats.append(sum(successor_deviance(*successor_counts(row, source_start)) for row, _ in drawn))
        proposal_counts.extend(attempts for _, attempts in drawn)
    complete = len(stats) == NULLS
    inclusive = sum(stat >= observed - 1e-12 for stat in stats)
    return {"seed": seed, "prefix_body_clocks_retained": prefix_size, "source_start": source_start, "panels": breakdown,
            "observed_deviance": observed, "draws": len(stats), "complete": complete,
            "inclusive_null_hits": inclusive, "plus_one_upper_tail": (inclusive + 1) / (NULLS + 1) if complete else None,
            "null_median": median(stats) if stats else None, "total_attempts": sum(proposal_counts),
            "maximum_attempts_by_panel_draw": max(proposal_counts, default=0), "null_deviances": stats}


def unit_checks():
    bodies = tuple(tuple((i + t) % 83 for t in range(50)) for i in range(9))
    empty = [set() for _ in PANELS]
    scores = score_assignments(pair_counts(bodies, empty, WINDOW))
    assert set(scores.values()) == {Score(0, 18 * 24, 0, 18 * 24)}
    assert transfer_call(scores)["upper_rank"] == 84 and not transfer_call(scores)["flag"]
    masks = [{24, 47, 48} if i == 0 else set() for i in range(9)]
    observed = score_assignments(pair_counts(bodies, masks, WINDOW))[MINORITY]
    assert observed == Score(0, 18 * 24 - 10, 0, 18 * 24 - 6)
    assert observed == clock_counts(bodies, [[(24, 25), (47, 49)]] + [[]] * 8, WINDOW, set(MINORITY))


def save(name, value, indent=2):
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / name).write_text(json.dumps(value, indent=indent) + "\n", encoding="utf-8")


def main():
    start = perf_counter()
    unit_checks()
    bodies, positions = verified_bodies()
    intervals, masks = atlas_mask(bodies)
    opening = opening_check(bodies)
    synthetic = controls(bodies, masks, intervals)
    after_controls = perf_counter()
    totals = pair_counts(bodies, masks, WINDOW)
    scores = score_assignments(totals)
    replay_assignments(bodies, intervals, scores)
    target = transfer_call(scores)
    target["registered_pass"] = target["flag"] and opening["pair_prediction_replayed"] and synthetic["pass"]
    count_and_rank = {"primary": target,
                      "assignments": [{"minority": to_panels(a), **score.record()} for a, score in scores.items()],
                      "pairs": [{"panels": to_panels(pair), "hits": h, "n": n}
                                for pair, (h, n) in zip(PAIRS, totals)]}
    fork = fork_entropy(bodies)
    successor = interior_diagnostic(bodies)
    elapsed = perf_counter() - start
    receipt = {"body_lengths": dict(zip(PANELS, map(len, bodies))), "verified_trigrams": sum(map(len, bodies)) + 9,
               "opening": opening, "position_crosswalk": positions, "atlas_core_rows": 18,
               "atlas_coverage": {panel: {"total": len(mask), "window": len(mask.intersection(WINDOW)), "intervals": spans}
                                  for panel, mask, spans in zip(PANELS, masks, intervals)},
               "primary_window": [WINDOW.start, WINDOW.stop], **count_and_rank, "fork_entropy": fork,
               "independently_replayed_eye_assignments": len(scores), "seconds_through_controls": after_controls - start,
               "total_measured_seconds": elapsed}
    save("screen.json", receipt)
    save("controls.json", synthetic)
    save("interior66.json", successor)
    print(json.dumps({"primary": target, "controls": synthetic["flags"], "controls_pass": synthetic["pass"],
                      "interior_66_tail": successor["plus_one_upper_tail"], "seconds": elapsed}, indent=2))


if __name__ == "__main__":
    main()
