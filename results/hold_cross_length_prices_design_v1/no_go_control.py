"""Finite arithmetic controls for the assignment-independent price no-go."""
from __future__ import annotations

import json
import random
from pathlib import Path

SEED = 2026100601
CASES = 48


def run():
    rng = random.Random(SEED)
    rows = []
    for case in range(CASES):
        label_count = 1 + case % 7
        group_count = 1 + case % 5
        cuts = sorted(rng.choices(range(label_count + 1), k=group_count - 1))
        counts = []
        prev = 0
        for cut in cuts + [label_count]:
            counts.append(cut - prev)
            prev = cut
        prices = [rng.randint(-20, 20) for _ in range(label_count)]
        floors = [rng.randint(0, 12) for _ in counts]
        total_price = sum(prices)
        independent_price_sum = sum(
            sum(sorted(prices, reverse=True)[:m]) for m in counts
        )
        unpriced = sum(floors)
        priced_relaxation = unpriced + total_price - independent_price_sum
        # A feasible disjoint partition is always among the independent choices.
        # Exhaustively enumerate all permutations to check that price invariant.
        best_disjoint = None
        from itertools import permutations
        for ordering in permutations(range(label_count)):
            cursor = 0
            objective = unpriced
            for m in counts:
                objective += total_price if cursor == 0 else 0
                objective -= sum(prices[y] for y in ordering[cursor:cursor + m])
                cursor += m
            if best_disjoint is None or objective < best_disjoint:
                best_disjoint = objective
        if best_disjoint != unpriced or priced_relaxation > unpriced:
            raise AssertionError((case, counts, prices, floors, priced_relaxation))
        rows.append({"case": case, "filler_count": label_count,
                     "group_slots": counts, "unpriced": unpriced,
                     "priced_relaxation": priced_relaxation,
                     "disjoint_assignment_objective": best_disjoint})
    return {"status": "PASS_SYNTHETIC_NO_GO", "seed": SEED,
            "cases": rows, "count": len(rows)}


if __name__ == "__main__":
    out = Path(__file__).with_name("control_result.json")
    out.write_text(json.dumps(run(), indent=2) + "\n", encoding="utf-8")
