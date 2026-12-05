#!/usr/bin/env python3
"""Recount how many petition cells the surviving shortened salutes predict."""

import itertools
import json
from collections import Counter

from replay import physical_eyes, relation_ok
from screen import BODY_NAMES, INPUT, ROOT, load_eyes


IN = ROOT / "results/work/W320/shorter.json"
OUT = ROOT / "results/work/W320/shorter_locks.json"


def scan_count(body, first, length, locks):
    return max((sum(body[left + j] == glyph for j, glyph in locks)
                for left in range(first, len(body) - length + 1)), default=0)


def shifted_count(body, first, length, locks):
    candidates = Counter()
    last = len(body) - length
    for j, glyph in locks:
        candidates.update(i - j for i, current in enumerate(body)
                          if current == glyph and first <= i - j <= last)
    return max(candidates.values(), default=0)


def main():
    source = json.loads(IN.read_text(encoding="utf-8"))
    raw = INPUT.read_bytes()
    bodies = tuple(load_eyes(raw).values())
    assert bodies == physical_eyes(raw)
    report = []
    checked = 0
    for model in source["eye_by_shape"]:
        heads, tails = model["forms"][:3], model["forms"][3:]
        for places in model["scan"]["trained"]:
            equations = {(token, bodies[b][start + i])
                         for tokens, (b, start) in zip(heads, places)
                         for i, token in enumerate(tokens)}
            assert relation_ok(equations)
            known = dict(equations)
            locks = [tuple((i, known[t]) for i, t in enumerate(tail) if t in known) for tail in tails]
            maxima = []
            for head, (b, start) in zip(heads, places):
                first = start + len(head)
                row = []
                for tail, predicted in zip(tails, locks):
                    count = scan_count(bodies[b], first, len(tail), predicted)
                    assert count == shifted_count(bodies[b], first, len(tail), predicted)
                    row.append(count)
                    checked += 1
                maxima.append(row)
            best_order = max(sum(maxima[r][k] for r, k in enumerate(order))
                             for order in itertools.permutations(range(3)))
            report.append({
                "rules": model["rules"],
                "head_places": [(BODY_NAMES[b], start) for b, start in places],
                "forecast_opportunities": list(map(len, locks)),
                "maxima_by_head_and_petition": maxima,
                "best_order_total_correct_cells": best_order,
            })
    result = {
        "head_charts": report,
        "max_lock_hits_by_formula": [max(row[k] for r in report for row in r["maxima_by_head_and_petition"])
                                     for k in range(3)],
        "comparisons_replayed": checked,
    }
    OUT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({key: value for key, value in result.items() if key != "head_charts"}))


if __name__ == "__main__":
    main()
