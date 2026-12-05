#!/usr/bin/env python3
"""Verify replicated search against explicit single-witness enumeration."""

import itertools
import json
import random
import time

from free import free_scan, make_free_plant
from petitions import SHARED, STATES, TERMINAL
from replicated import PATER, eligible_forms, forms_for, screen
from screen import ORDERS, ROOT, SEED
from shorter import WORDS, opportunity


OUT = ROOT / "results/work/W320/pair_oracle.json"


def main():
    begun = time.process_time()
    varied = (PATER, SHARED, TERMINAL)
    modes = tuple(dict(zip(varied, row)) for row in itertools.product(STATES, repeat=len(varied)))
    source = tuple(tuple(form for form in forms
                         if all(word in varied or mode == "both" for word, mode in form.states))
                   for forms in forms_for(WORDS))
    joint = []
    for shared in modes:
        selected = tuple(next(form.tokens for form in forms
                              if all(shared.get(word, "both") == mode for word, mode in form.states))
                         for forms in source)
        joint.append(selected)
    plantable = [
        fields for fields in joint if opportunity(fields)[1]
        and all(a != b for f in fields for a, b in zip(f, f[1:]))
    ]
    rng = random.Random(SEED + 11)
    records = []
    for mode in ("shared", "split_shared_labels", "wrong_order"):
        for i in range(8):
            forms = rng.choice(plantable)
            order_id = 1 + i % (len(ORDERS) - 1) if mode == "wrong_order" else 0
            bodies, _, checked = make_free_plant(rng, mode, i + 2, ORDERS[order_id],
                                                forms[:3], forms[3:], min_gap=1)
            replayed = screen(bodies, eligible_forms(source))["orders"]
            cache = {}, {}
            direct = [0] * len(ORDERS)
            for h0, h1, h2, p0, p1, p2 in joint:
                # Enumerate ordinary individual witnesses and then pack them.
                rows = free_scan(bodies, (h0, h1, h2), (p0, p1, p2), cache)
                direct = [max(old, int(score >= 2)) for old, score in zip(direct, rows["scores"])]
            assert tuple(direct) == replayed
            records.append({"kind": mode, "injected_order_id": order_id, "scores": direct,
                            "injected_chart_cells_replayed": checked})
    result = {
        "seed": SEED + 11,
        "joint_mode_settings": len(joint),
        "plantable_settings": len(plantable),
        "packets": records,
        "order_decisions": len(records) * len(ORDERS),
        "cpu_seconds": time.process_time() - begun,
    }
    OUT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({key: value for key, value in result.items() if key != "packets"}))


if __name__ == "__main__":
    main()
