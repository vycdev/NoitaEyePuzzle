"""Replay the entire matched swap menu by literal mutation and counting."""

import itertools
from collections import Counter
from time import perf_counter

import common as c
from grade import W049


def repeated_slots(classes, phase):
    return [tuple(i for i, cls in enumerate(triple) if triple.count(cls) > 1)
            for p in range(phase, len(classes) - 2, 3) for triple in [classes[p:p + 3]]]


def count_swaps(bodies, chart, phase):
    histogram = Counter()
    looked_at = 0
    for body in bodies:
        classes = [chart[label] for label in body]
        original = repeated_slots(classes, phase)
        changed_body, changed_classes = body.copy(), classes.copy()
        for i, j in itertools.combinations(range(phase + 19, len(body)), 2):
            if classes[i] == classes[j]:
                continue
            looked_at += 1
            changed_body[i], changed_body[j] = body[j], body[i]
            changed_classes[i], changed_classes[j] = classes[j], classes[i]
            no_double = all(a != b for a, b in zip(changed_body, changed_body[1:]))
            if no_double and repeated_slots(changed_classes, phase) == original:
                score = W049.score_body(changed_classes, phase)
                assert not score["invalid"]
                broken = sum(a != b for _, _, a, b in score["links"])
                if broken:
                    histogram[broken] += 1
            changed_body[i], changed_body[j] = body[i], body[j]
            changed_classes[i], changed_classes[j] = classes[i], classes[j]
    return looked_at, dict(sorted(histogram.items()))


def main():
    started, wall = c.utc(), perf_counter()
    holdout = c.load(c.datafile("main", "holdout"))
    answers = c.load(c.datafile("main", "answers"))
    rows = {}
    for key, ans in answers.items():
        explored, menu = count_swaps(holdout[key]["plant"], ans["chart"], ans["phase"])
        assert menu == {int(key): value for key, value in ans["swap"]["eligible_by_links"].items()}
        assert min(menu) == ans["swap"]["broken_links"]
        rows[key] = {"transpositions": explored, "eligible_by_links": menu}
    c.save(c.receipt("census", "swap_replay"), {
        "started_utc": started, "ended_utc": c.utc(), "wall_seconds": perf_counter() - wall,
        "packets": rows,
    })
    print(f"Replayed {sum(row['transpositions'] for row in rows.values())} transpositions", flush=True)


if __name__ == "__main__":
    main()
