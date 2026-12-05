"""Compare assignments on shared trained cells at each supplied verse boundary."""

import hashlib
import json
from time import perf_counter

from scripts.work.W325 import replay, screen


def compare(head, a, b, body, start, line_start):
    head_glyphs = body[start:start + len(head)]
    chart, _ = screen.bind(head, head_glyphs, start, 2)
    assert chart is not None
    predicted_a = predicted_b = forced = tested = 0
    for i, (letter, rival) in enumerate(zip(a, b), line_start):
        x, y = chart.get((i % 2, letter)), chart.get((i % 2, rival))
        if x is None or y is None:
            continue
        assert x == body[i] and (x != y) == (letter != rival)
        predicted_a += int(x == body[i])
        predicted_b += int(y == body[i])
        tested += 1
    for i, (letter, rival) in enumerate(zip(a, b), line_start):
        names_trained = set(head[(i - start) % 2::2])
        forced += int(letter != rival and {letter, rival} <= names_trained)
    assert predicted_a - predicted_b == forced
    return tested, forced


def main():
    begun = perf_counter()
    primary = json.loads((screen.OUT / "SCREEN.json").read_text(encoding="utf-8"))
    raw = replay.PLANTS.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == primary["plants_sha256"]
    head, tails, _ = replay.book_text(primary["source"])
    trials = json.loads(raw)
    rows = []
    for case in trials:
        for kind in ("positive", "crossed"):
            bodies = case[kind]
            third = tuple(case["order"])
            fourth = tuple(limb["fourth_line"] for limb in case["limbs"]) if kind == "crossed" else third
            assert (third == fourth) == (kind == "positive")
            for line, actual in enumerate((third, fourth)):
                contrasts = []
                for order in screen.ORDERS:
                    if order == actual:
                        continue
                    per_leg = []
                    for (panel, start), v3, v, w in zip(case["legs"], third, actual, order):
                        begin = start + len(head) + (len(tails[v3][0]) if line else 0)
                        per_leg.append(compare(head, tails[v][line], tails[w][line],
                                               bodies[panel], start, begin))
                    contrasts.append((order, sum(n for n, _ in per_leg), sum(d for _, d in per_leg)))
                rows.append(dict(case=case["case"], kind=kind, source_line=line + 3,
                                 order=actual, minimum_margin=min(x[2] for x in contrasts),
                                 ties=[x[0] for x in contrasts if x[2] == 0], margins=contrasts))
    summaries = []
    for kind in ("positive", "crossed"):
        for line in (3, 4):
            records = [row for row in rows if row["kind"] == kind and row["source_line"] == line]
            summaries.append((kind, line, sum(not row["ties"] for row in records),
                              min(row["minimum_margin"] for row in records)))
    result = dict(summaries=summaries, rows=rows, wall_seconds=perf_counter() - begun)
    screen.dump(screen.OUT / "LINE_CONTRAST.json", result)
    print(summaries, result["wall_seconds"])


if __name__ == "__main__":
    main()
