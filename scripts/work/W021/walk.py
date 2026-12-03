"""Score the frozen W021 walk screen from the repository root."""

import csv
import hashlib
import json
import random
import re
import sys
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path
from time import perf_counter

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts"))
from corpus import NAMES, triangles  # Pure extraction, without corpus.normalize writes.

PUPIL_CSV = ROOT / "data/derived/trigrams.csv"
PANEL_JSON = ROOT / "data/derived/messages.json"
MASK_NOTE = ROOT / "notes/COPY_CORES_20261105.md"
REPORT = ROOT / "notes/work/WORK_W021.md"
OUTPUT = ROOT / "results/work/W021/walk.json"
PANELS = tuple(name[0].upper() + name[-1] for name in NAMES)
STEPS = ((0, 0), (0, 1), (1, 0), (0, -1), (-1, 0))
ARMS = ("fixed", "pinned", "raw_center")
WIDTH = 12
NULLS = 199
SEED = 20261203021


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def load_bodies():
    csv_bytes = PUPIL_CSV.read_bytes()
    json_bytes = PANEL_JSON.read_bytes()
    packet = json.loads(json_bytes)
    assert packet["orientation_labels"] == ["center", "up", "right", "down", "left"]
    panels = {name: [] for name in NAMES}
    for row in csv.DictReader(csv_bytes.decode("utf-8-sig").splitlines()):
        panels[row["message"]].append(row)

    bodies = []
    for name in NAMES:
        rows = panels[name]
        canonical = packet["messages"][name]
        physical = triangles(canonical["rows"])
        assert physical == canonical["trigrams"]
        assert len(rows) == len(physical) == len(canonical["values"])
        trigrams = []
        for index, (row, glyph, value) in enumerate(zip(rows, physical, canonical["values"])):
            digits = row["digits_base5"]
            assert index == int(row["index"]) == glyph["index"]
            assert int(row["row_pair"]) == glyph["row_pair"] and row["type"] == glyph["type"]
            assert list(map(int, digits)) == glyph["digits"]
            assert int(digits, 5) == int(row["value"]) == glyph["value"] == value
            trigrams.append(digits)
        assert int(trigrams[1], 5) == 66
        bodies.append(tuple(trigrams[1:]))
    return bodies, {str(path.relative_to(ROOT)): sha256(data) for path, data in
                    ((PUPIL_CSV, csv_bytes), (PANEL_JSON, json_bytes))}


def copy_intervals(mask_bytes):
    table = mask_bytes.decode().split("|Passage|Original window|Frozen result|", 1)[1]
    rows = re.findall(r"^\|(\d+)\|([EW]\d)\[(\d+):(\d+)\] → ([EW]\d)\[(\d+):(\d+)\]\|",
                      table.split("\n\n", 1)[0], re.MULTILINE)
    assert [int(row[0]) for row in rows] == list(range(18))
    intervals = {panel: [(0, 24)] for panel in PANELS}
    for _, left, start_left, end_left, right, start_right, end_right in rows:
        assert int(end_left) - int(start_left) == int(end_right) - int(start_right)
        intervals[left].append((int(start_left), int(end_left)))
        intervals[right].append((int(start_right), int(end_right)))
    return [intervals[panel] for panel in PANELS]


def unmasked_cells(length, intervals):
    masked = set()
    for start, end in intervals:
        assert 0 <= start < end <= length
        masked.update(range(start, end))
    return tuple(index for index in range(length) if index not in masked)


def eligible_starts(cells):
    pupils = {3 * cell + digit for cell in cells for digit in range(3)}
    return tuple(start for start in sorted(pupils)
                 if all(i in pupils for i in range(start, start + WIDTH)))


def walk(pupils, arm):
    if arm == "fixed":
        return pupils
    steps = []
    rotation = offset = 0
    for raw in map(int, pupils):
        step = (raw + offset) % 5
        steps.append(str(step))
        if arm == "pinned" and step == 0:
            rotation = (rotation + 1) % 5
            offset = (offset + rotation) % 5
        elif arm == "raw_center" and raw == 0:
            offset = (offset + 1) % 5
    return "".join(steps)


def replay_source(pupils):
    """Directly recode the mutable digit string like the pinned drawing loop."""
    order = "01234"
    steps = []
    for index in range(len(pupils)):
        step = pupils[index]
        steps.append(step)
        if step == "0":
            order = order[1:] + order[0]
            pupils = pupils.translate(str.maketrans("01234", order))
    return "".join(steps)


def displacement(steps):
    return tuple(map(sum, zip(*(STEPS[int(step)] for step in steps))))


def matches(tapes, starts):
    by_string = defaultdict(list)
    for panel, (steps, positions) in enumerate(zip(tapes, starts)):
        for start in positions:
            by_string[steps[start:start + WIDTH]].append((panel, start))

    hits = []
    for steps, locations in by_string.items():
        if len(locations) < 2 or displacement(steps) == (0, 0):
            continue
        for left, right in combinations(locations, 2):
            if left[0] != right[0]:
                hits.append((left, right, steps))
    return sorted(hits)


def enumerate_pairs(tapes, free_cells):
    """Check every pair of starts directly using different mask and delta logic."""
    windows = []
    for tape, cells in zip(tapes, free_cells):
        allowed = set(cells)
        windows.append([(start, tape[start:start + WIDTH])
                        for start in range(len(tape) - WIDTH + 1)
                        if all(cell in allowed for cell in range(start // 3,
                               (start + WIDTH - 1) // 3 + 1))])
    return sorted(((i, a), (j, b), x)
                  for (i, left), (j, right) in combinations(enumerate(windows), 2)
                  for a, x in left for b, y in right if x == y
                  and (x.count("1") != x.count("3") or x.count("2") != x.count("4")))


def controls():
    motif = "232423224232"
    raw_tapes = ["111" + motif, "011" + "".join(str(int(x) - 1) for x in motif)]
    allowed = (1, 2, 3, 4)
    starts = [eligible_starts(allowed)] * 2
    assert starts == [(3,), (3,)]
    expected = [((0, 3), (1, 3), motif)]
    for arm in ARMS:
        traces = [walk(tape, arm) for tape in raw_tapes]
        hits = expected if arm != "fixed" else []
        assert matches(traces, starts) == enumerate_pairs(traces, [allowed] * 2) == hits
        if arm != "fixed":
            assert [displacement(trace[:3]) for trace in traces] == [(0, 3), (2, 0)]
    assert displacement(motif) != (0, 0)
    assert walk("00423", "pinned") == replay_source("00423") == "01004"
    assert walk("00423", "raw_center") == "01140"
    assert not matches(["1234" * 3] * 2, [(0,)] * 2)
    assert not matches([motif * 2], [(0, WIDTH)])
    assert not matches(["111" + motif] * 2, [eligible_starts((1, 2, 4)), (3,)])
    assert eligible_starts((1, 2, 3, 4, 5)) == tuple(range(3, 7))
    return {"translated_motif": motif, "entry_points": [[0, 3], [2, 0]],
            "displacement": displacement(motif), "pairs": dict(zip(ARMS, (0, 1, 1))),
            "closed_masked_same_panel_and_non_aligned_start_checks": True,
            "different_trigger_trace": {arm: walk("00423", arm) for arm in ARMS}}


def shuffled_bodies(bodies, free_cells, rng):
    result = []
    for body, cells in zip(bodies, free_cells):
        permuted = list(body)
        drawn = [body[index] for index in cells]
        before = Counter(drawn)
        rng.shuffle(drawn)
        assert Counter(drawn) == before
        for index, trigram in zip(cells, drawn):
            permuted[index] = trigram
        result.append(permuted)
    return result


def score(bodies, starts):
    pupils = ["".join(body) for body in bodies]
    walks = {arm: [walk(tape, arm) for tape in pupils] for arm in ARMS}
    assert walks["pinned"] == [replay_source(tape) for tape in pupils]
    return {arm: matches(tapes, starts) for arm, tapes in walks.items()}, walks


def max_statistic(counts):
    return max(counts[arm] - counts["fixed"] for arm in ARMS[1:])


def main():
    started = perf_counter()
    protocol = REPORT.read_bytes().split(b"## Test as fixed before running\n")[1].split(b"## What was run\n")[0]
    control_report = controls()
    mask_bytes = MASK_NOTE.read_bytes()
    intervals = copy_intervals(mask_bytes)
    bodies, input_hashes = load_bodies()
    lengths = [len(body) for body in bodies]
    assert lengths == [98, 102, 117, 101, 136, 123, 118, 119, 113]
    free = [unmasked_cells(length, spans) for length, spans in zip(lengths, intervals)]
    starts = [eligible_starts(cells) for cells in free]
    assert sum(bool(positions) for positions in starts) >= 2
    eye_hits, eye_walks = score(bodies, starts)
    for arm, tapes in eye_walks.items():
        assert eye_hits[arm] == enumerate_pairs(tapes, free)
    eye_counts = {arm: len(hits) for arm, hits in eye_hits.items()}
    eye_deltas = {arm: eye_counts[arm] - eye_counts["fixed"] for arm in ARMS[1:]}

    rng = random.Random(SEED)
    null_counts = []
    for _ in range(NULLS):
        null_hits, _ = score(shuffled_bodies(bodies, free, rng), starts)
        null_counts.append({arm: len(hits) for arm, hits in null_hits.items()})
    null_maxima = [max_statistic(row) for row in null_counts]
    exceedances = {arm: sum(null >= delta for null in null_maxima) for arm, delta in eye_deltas.items()}
    tails = {arm: (1 + count) / (NULLS + 1) for arm, count in exceedances.items()}
    tail = min(tails.values())
    verdict = "SIGNAL" if max(eye_deltas.values()) > 0 and tail <= 0.05 else "NOTHING"

    def format_hit(left, right, steps):
        return {"pupil_starts": [[PANELS[panel], start] for panel, start in (left, right)],
                "steps": steps, "displacement": displacement(steps)}

    pairs = sum(len(left) * len(right) for left, right in combinations(starts, 2))
    result = {
        "protocol_sha256": sha256(protocol), "script_sha256": sha256(Path(__file__).read_bytes()),
        "input_sha256": {**input_hashes, str(MASK_NOTE.relative_to(ROOT)): sha256(mask_bytes)},
        "walk_labels": "0 center, 1 up, 2 right, 3 down, 4 left",
        "python": sys.version.split()[0], "seed": SEED, "nulls": NULLS,
        "controls": control_report, "panels": PANELS, "body_trigrams": lengths,
        "mask_intervals": intervals, "unmasked_trigrams": list(map(len, free)),
        "eligible_starts": list(map(len, starts)), "cross_panel_start_pairs_per_arm": pairs,
        "eye_pair_counts": eye_counts, "eye_deltas": eye_deltas,
        "eye_matches": {arm: [format_hit(*hit) for hit in hits] for arm, hits in eye_hits.items()},
        "null_pair_counts_in_draw_order": null_counts,
        "null_max_delta_histogram": dict(sorted(Counter(null_maxima).items())),
        "null_max_delta_at_least_eye_arm_delta": exceedances,
        "full_search_adjusted_arm_tails": tails, "full_search_tail": tail, "verdict": verdict,
        "independent_eye_pair_enumeration": True,
        "direct_source_replay_panels": (1 + NULLS) * len(PANELS),
        "elapsed_seconds": perf_counter() - started,
    }
    with OUTPUT.open("x", encoding="utf-8") as handle:
        json.dump(result, handle, indent=2)
        handle.write("\n")
    print(json.dumps({key: result[key] for key in (
        "verdict", "eye_pair_counts", "eye_deltas", "full_search_tail", "elapsed_seconds")}))


if __name__ == "__main__":
    main()
