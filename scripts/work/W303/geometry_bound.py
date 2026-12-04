#!/usr/bin/env python3
"""Check width and chart-direction feasibility without fitting direction names."""

import json
from collections import Counter
from itertools import product
from time import perf_counter

from screen import HOLD, OUT, TRAIN, Screen, digest, read_csv, read_rows, save, stamp

SPLITS = (
    ("original", TRAIN, HOLD),
    ("components", tuple(f"P{i:02}" for i in range(1, 6)), tuple(f"P{i:02}" for i in range(6, 19))),
)


def summarize(test, panels):
    obs = test.observe(panels)
    support = test.support(panels)
    sites = {
        row: {
            c: [entry for entry in batch if entry[-1] is not None and entry[-1][0] == c]
            for c in range(3)
        }
        for row, batch in obs.items()
    }
    options = []
    for c in range(3):
        training = [row for row in test.train if sites[row][c]]
        for a, b in test.pairs:
            if training and sites[a][c] and sites[b][c]:
                options.append((c, training[0], a, b))
    return support, options, sites


def run():
    start, tick = stamp(), perf_counter()
    panels, _ = read_csv()
    atlas = read_rows(None)
    buckets, records = [], []
    for split, training, holdout in SPLITS:
        for train_reverse, hold_reverse in product((False, True), repeat=2):
            rows = {}
            for row in training + holdout:
                reverse = train_reverse if row in training else hold_reverse
                rows[row] = atlas[row][::-1] if reverse else atlas[row]
            counts = Counter()
            witnesses = {}
            for t, h in product(range(1, 25), repeat=2):
                test = Screen.build(rows, panels, t, h, training, holdout)
                support, options, sites = summarize(test, panels)
                coords = sorted({option[0] for option in options})
                record = (split, train_reverse, hold_reverse, t, h, support["holdout_total"],
                          support["pass"], coords)
                records.append(record)
                counts["attempts"] += 1
                counts["supported"] += support["pass"]
                counts["geometric"] += bool(coords)
                counts["not_ruled_out"] += support["pass"] and bool(coords)
                if support["pass"]:
                    for c, p, a, b in options:
                        if c not in witnesses:
                            witnesses[c] = {
                                "training_width": t, "holdout_width": h,
                                "rows": (p, a, b),
                                "flanks": [sites[row][c][0] for row in (p, a, b)],
                            }
            buckets.append({"split": split, "train_reverse": train_reverse,
                            "hold_reverse": hold_reverse, "counts": counts, "witnesses": witnesses})
    result = {
        "started_utc": start, "finished_utc": stamp(), "wall_seconds": perf_counter() - tick,
        "scopes": len(records), "digest": digest(records), "buckets": buckets,
        "exact_zero_count": len(records) - sum(b["counts"]["not_ruled_out"] for b in buckets),
    }
    save(OUT / "bound.json", result)
    print(json.dumps({key: value for key, value in result.items() if key != "buckets"}))
    for bucket in buckets:
        print(bucket["split"], bucket["train_reverse"], bucket["hold_reverse"], dict(bucket["counts"]))
        if bucket["witnesses"]:
            print(bucket["witnesses"])


if __name__ == "__main__":
    run()
