"""Matcher-independent ceiling for two-row pupil agreements at any horizontal displacement."""

import json
import time
from collections import defaultdict

import replay
import stereo


def ranges(lines, width):
    return [c for c in range(min(map(len, lines)) - width + 1)
            if all(pupil is not None for line in lines for pupil in line[c:c + width])]


def stored_rows():
    grids, _ = stereo.eye_grids()
    left, right = (grids[name] for name in stereo.TARGET)
    records = []
    for r in range(0, min(len(left), len(right)) - 1, 2):
        a = left[r:r + 2]
        b = right[r:r + 2]
        for w in range(6, min(max(map(len, a)), max(map(len, b))) + 1):
            for c in ranges(a, w):
                for d in ranges(b, w):
                    scores = [sum(x == y for x, y in zip(l[c:c + w], m[d:d + w])) for l, m in zip(a, b)]
                    records.append((r, w, c, d - c, *scores))
    return records


def from_lattice():
    lattices, metadata, _ = replay.build_lattices()
    a, b = lattices["E5"], lattices["E4"]
    by_row = defaultdict(list)
    for r, x in sorted(b):
        by_row[r].append(x)
    records = []
    limit = min(max(metadata[name]["row_lengths"]) for name in stereo.TARGET)
    for (r, x) in sorted(a):
        if r % 2:
            continue
        for width in range(6, limit + 1):
            sites = replay.locations(r, x // 2, width)
            if not sites <= a.keys():
                continue
            for destination in by_row[r]:
                shift = (destination - x) // 2
                if replay.move(sites, shift) <= b.keys():
                    votes = [sum(a[y, c] == b[y, c + 2 * shift] for y, c in sites if y == row)
                             for row in (r, r + 1)]
                    records.append((r, width, x // 2, shift, *votes))
    return records


def summary(records):
    menus = defaultdict(list)
    for r, w, col, d, first, second in records:
        menus[r, w, "within_6" if abs(d) <= 6 else "outside_6"].append((col, d, first, second))
    rows = []
    for (r, w, span), trials in sorted(menus.items()):
        smallest = -(-2 * w // 3)
        rows.append({"row": r, "width": w, "shift_range": span, "placements": len(trials),
                     "required_in_each_row": smallest,
                     "max_upper": max(trial[2] for trial in trials), "max_lower": max(trial[3] for trial in trials),
                     "max_smaller_count": max(min(trial[2:]) for trial in trials),
                     "meets_on_both_rows": sum(min(trial[2:]) >= smallest for trial in trials),
                     "meets_with_nonzero_on_both_rows": sum(min(trial[2:]) >= smallest and trial[1] != 0
                                                           for trial in trials)})
    return rows


if __name__ == "__main__":
    start, tick = stereo.now(), time.monotonic()
    first, replayed = stored_rows(), from_lattice()
    assert sorted(first) == sorted(replayed)
    result = {"start_utc": start, "end_utc": stereo.now(), "seconds": time.monotonic() - tick,
              "verified_placements": len(first), "row_width_menus": summary(first)}
    (stereo.RESULT / "oracle.json").write_text(json.dumps(result, indent=2) + "\n")
