"""Generate qualification packets and run the fixed W230 literal screen."""

import argparse
import hashlib
import json
import re
import subprocess
import sys
from collections import Counter
from itertools import combinations
from pathlib import Path
from random import Random
from time import perf_counter

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts"))
from work.W007.delayed_parity import LENGTHS, ORDER, no_doubles
from work.W056.screen import draw_body
from work.W086.terminal import CSV_PATH, load_csv

ATLAS = ROOT / "notes/EYE_PASSAGE_CONTEXT_ATLAS_20261029.md"
MESSAGES = ROOT / "data/derived/messages.json"
OUTPUT = ROOT / "results/work/W230"
NATIVE = ROOT / "generated/work_W230/screen"
OPENING = 24
WIDTH = 25
TRACKS = len(ORDER)
DRAWS = 399
KEYS = ("pairs", "sorted_equal", "exact", "raw_near", "near", "proper_near")
ARMS = ("atlas", "absent")
ROWS = re.compile(
    r"^\| (P\d{2}) \| ([EW]\d) \[(\d+),(\d+)\) / ([EW]\d) \[(\d+),(\d+)\)"
    r" \| (-?\d+) \| (\d+) \|", re.MULTILINE
)


def atlas_rows():
    rows = []
    for pid, track1, s, end1, track2, t, end2, offset, length in ROWS.findall(ATLAS.read_text()):
        s, end1, t, end2, offset, length = map(int, (s, end1, t, end2, offset, length))
        assert t - s == offset and end1 - s == end2 - t == length
        rows.append((pid, track1, s, end1, track2, t, end2, offset))
    assert [row[0] for row in rows] == [f"P{i:02}" for i in range(1, 19)]
    assert atlas_lags(rows) == [1, 2, 3, 5, 9, 10, 12, 25, 40]
    return rows


def atlas_lags(rows):
    return sorted({abs(row[-1]) for row in rows})


def eye_bodies():
    panels = load_csv()
    bodies = tuple(tuple(cell.value for cell in panel[1:]) for panel in panels.values())
    assert tuple(map(len, bodies)) == LENGTHS
    assert all(body[0] == 66 and no_doubles(body) for body in bodies)
    assert set().union(*map(set, bodies)) == set(range(83))
    return bodies


def write_receipt(filename, receipt):
    (OUTPUT / filename).write_text(json.dumps(receipt, separators=(",", ":")) + "\n")


def synthetic_row(rng, length):
    row = [rng.randrange(83)]
    for _ in range(length - 1):
        rank = rng.randrange(82)
        row.append(rank + (rank >= row[-1]))
    return tuple(row)


def splice(background, left_rows, right_rows, s, t):
    return tuple(body[:s] + first + body[s + WIDTH:t] + second + body[t + WIDTH:]
                 for body, first, second in zip(background, left_rows, right_rows))


def permute(rows, mapping):
    result = [None] * TRACKS
    for left, right in enumerate(mapping):
        result[right] = rows[left]
    return tuple(result)


def edit(row, columns, rng):
    row = list(row)
    for col in columns:
        forbidden = set(row[max(0, col - 1):col + 2])
        row[col] = rng.choice([rank for rank in range(83) if rank not in forbidden])
    return tuple(row)


def qualification_case(case):
    rng = Random(f"W230|qualification|{case}")
    lag = (25, 40)[case % 2]
    s = rng.randrange(OPENING, min(LENGTHS) - (lag + WIDTH) + 1)
    t = s + lag
    mapping = rng.sample(range(TRACKS), TRACKS)
    while sum(i != j for i, j in enumerate(mapping)) < 3:
        mapping = rng.sample(range(TRACKS), TRACKS)
    first, second = rng.sample(range(TRACKS), 2)
    for attempt in range(1, 10_001):
        background = tuple(synthetic_row(rng, length) for length in LENGTHS)
        lhs = tuple(synthetic_row(rng, WIDTH) for _ in ORDER)
        rhs = permute(lhs, mapping)
        replaced_left, replaced_right = list(lhs), list(rhs)
        for track in (first, second):
            replaced_left[track] = synthetic_row(rng, WIDTH)
            replaced_right[mapping[track]] = synthetic_row(rng, WIDTH)
        near, over = list(rhs), list(rhs)
        dest1, dest2 = mapping[first], mapping[second]
        near[dest1] = edit(rhs[dest1], (7,) if case % 2 else (7, 17), rng)
        if case % 2:
            over[dest1] = edit(rhs[dest1], (7, 12, 17), rng)
        else:
            over[dest1] = edit(rhs[dest1], (7,), rng)
            over[dest2] = edit(rhs[dest2], (17,), rng)
        plants = (
            splice(background, lhs, rhs, s, t),
            splice(background, replaced_left, replaced_right, s, t),
            splice(background, lhs, near, s, t),
            splice(background, lhs, over, s, t),
        )
        if all(no_doubles(body) for packet in plants for body in packet):
            truth = {"case": case, "starts": [s, t], "mapping": mapping, "attempts": attempt,
                     "replaced_left_tracks": [first, second], "near_edits": 1 if case % 2 else 2}
            return truth, plants
    raise RuntimeError("Qualification packet generation reached the cap")


def run_native(packets, lags):
    chunks = [" ".join(map(str, (len(lags), *lags))), str(len(packets))]
    for packet, report_all, starts in packets:
        chunks.append(" ".join(map(str, (int(report_all), *starts))))
        chunks.extend(" ".join(map(str, (len(body), *body))) for body in packet)
    response = subprocess.run([NATIVE], input="\n".join(chunks) + "\n",
                              text=True, capture_output=True, check=True, timeout=300)
    reports = []
    hits = []
    for line in response.stdout.splitlines():
        kind, *tokens = line.split()
        values = list(map(int, tokens))
        if kind == "P":
            assert len(values) == 8 + TRACKS
            hits.append(values)
        else:
            assert kind == "S" and len(values) == len(KEYS) * len(ARMS)
            counts = {arm: dict(zip(KEYS, values[i * len(KEYS):(i + 1) * len(KEYS)]))
                      for i, arm in enumerate(ARMS)}
            reports.append({"counts": counts, "rows": hits})
            hits = []
    assert len(reports) == len(packets) and not hits
    return reports


def qualify(lags):
    start = perf_counter()
    cases = [qualification_case(case) for case in range(24)]
    reports = iter(run_native([(packet, False, truth["starts"])
                               for truth, plants in cases for packet in plants], lags))
    for truth, _ in cases:
        truth["arms"] = [next(reports) for _ in range(4)]
        for index, result in enumerate(truth["arms"]):
            row, = [row for row in result["rows"] if row[:2] == truth["starts"]]
            assert row[2:4] == [9, 9]
            if index != 1:
                assert row[8:] == truth["mapping"]
            if index == 0:
                assert row[4:7] == [1, 9, 0]
            elif index == 1:
                assert row[4:6] == [0, 7]
            elif index == 2:
                assert row[4:7] == [0, 8, truth["near_edits"]]
            else:
                assert row[4:7] == ([0, 8, 3] if truth["near_edits"] == 1 else [0, 7, 2])
            assert row[7] >= 3
            assert result["counts"]["atlas"]["exact"] == (index == 0)
            assert result["counts"]["atlas"]["near"] == (index in (0, 2))
            assert not result["counts"]["absent"]["raw_near"]
    write_receipt("qualification.json", {
        "width": WIDTH, "track_order": ORDER, "case_count": len(cases),
        "arms": ["exact", "replace_two_rows_per_block", "near", "near_boundary_failure"],
        "cases": [truth for truth, _ in cases], "elapsed_seconds": perf_counter() - start,
    })


def histogram_shuffle(bodies, case):
    rng = Random(f"W230|histogram|{case}")
    packet, attempts = [], []
    for body in bodies:
        free = range(OPENING, len(body))
        shuffled, tries = draw_body(body, free, body[OPENING:], rng)
        assert shuffled[:OPENING] == list(body[:OPENING])
        assert Counter(shuffled) == Counter(body) and no_doubles(shuffled)
        packet.append(tuple(shuffled))
        attempts.append(tries)
    return tuple(packet), attempts


def geometry(bodies, catalogue, lags):
    starts = list(range(OPENING, min(map(len, bodies)) - WIDTH + 1))
    pairs = {arm: [] for arm in ARMS}
    for s, t in combinations(starts, 2):
        pairs["atlas" if t - s in lags else "absent"].append([s, t])
    atlas_pairs = [[row[0], *sorted((row[2], row[5]))] for row in catalogue]
    pairs_for_atlas = {tuple(pair) for pair in pairs["atlas"]}
    atlas_pairs_eligible = [row for row in atlas_pairs if tuple(row[1:]) in pairs_for_atlas]
    shared = {
        arm: {
            "starts_used": sorted({x for pair in entries for x in pair}),
            "overlapping_windows": sum(t - s < WIDTH for s, t in entries),
            "overlap_cell_counts_one_track": dict(sorted(Counter(
                max(0, WIDTH - (t - s)) for s, t in entries
            ).items())),
            "pairs_by_offset": dict(sorted(Counter(t - s for s, t in entries).items())),
        }
        for arm, entries in pairs.items()
    }
    return {"starts": starts, "pairs": pairs, "overlap": shared,
            "atlas_coordinate_pairs_all": atlas_pairs, "atlas_coordinate_pairs_eligible": atlas_pairs_eligible}


def upper_tail(observed, shuffled):
    numerator = 1 + sum(value >= observed for value in shuffled)
    denominator = 1 + len(shuffled)
    return {"numerator": numerator, "denominator": denominator, "p": numerator / denominator}


def eye(catalogue, lags):
    start = perf_counter()
    assert (OUTPUT / "qualification_replay.json").is_file()
    bodies = eye_bodies()
    randomized = [histogram_shuffle(bodies, case) for case in range(DRAWS)]
    packets = [(bodies, True, (-1, -1))]
    packets.extend((packet, False, (-1, -1)) for packet, _ in randomized)
    target, *shuffles = run_native(packets, lags)
    for result, (_, attempts) in zip(shuffles, randomized):
        result["attempts"] = attempts
    observed = target["counts"]["atlas"]["exact"]
    tail = upper_tail(observed, [result["counts"]["atlas"]["exact"] for result in shuffles])
    coords = geometry(bodies, catalogue, lags)
    for arm in ARMS:
        assert target["counts"][arm]["pairs"] == len(coords["pairs"][arm])
    write_receipt("primary.json", {
        "width": WIDTH, "track_order": ORDER, "body_lengths": LENGTHS, "atlas_lags": lags,
        "input_sha256": {str(path.relative_to(ROOT)): hashlib.sha256(path.read_bytes()).hexdigest()
                         for path in (CSV_PATH, MESSAGES, ATLAS)},
        "row_fields": ["s", "t", "left_distinct", "right_distinct", "sorted_equal",
                       "whole_rows", "edits", "moved"]
                      + [f"destination_for_source_{i}" for i in range(TRACKS)],
        "geometry": coords, "eye": target, "histogram_shuffles": shuffles, "tail": tail,
        "lead_before_replay": observed > 0 and tail["p"] <= .05,
        "elapsed_seconds": perf_counter() - start,
    })


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=("qualify", "eye"))
    args = parser.parse_args()
    catalogue = atlas_rows()
    lags = atlas_lags(catalogue)
    if args.phase == "qualify":
        qualify(lags)
    else:
        eye(catalogue, lags)


if __name__ == "__main__":
    main()
