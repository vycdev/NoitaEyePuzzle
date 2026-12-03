"""Audit the fixed augmented stencil on fresh full-menu Hamming neighborhoods."""

from collections import Counter
import json
from pathlib import Path
from random import Random
import signal
from time import perf_counter

import competing_orders as competing
import prefix_and_grid as stencil
import rank_transfer as rank
import redundant_anchors as redundancy
import transposition_certificate as swaps


NOTE_SECTION = "## Follow-up 8 as fixed before running"
STAGE_CAP = 360
SEED = 20261203160500
BULK = rank.BULK / "full_menu_robustness.json"
RESULT = rank.RESULT.with_name("full_menu_robustness.json")


def frozen():
    text = rank.NOTE.read_text(encoding="utf-8").split(NOTE_SECTION + "\n", 1)[1]
    return {
        "protocol": rank.digest_json(text.split("\n## ", 1)[0].strip()),
        "script": rank.pin(Path(__file__)),
        "transposition_receipt": rank.pin(swaps.RESULT),
        "neighborhood": rank.pin(Path(redundancy.__file__)),
        "primary": rank.protocol_pins(),
    }


def relation(plant, rival):
    if len(plant[0]) != len(rival[0]):
        return "changed_width"
    if len(plant) != len(rival):
        return "changed_pass_count"
    if all(tuple(a) != tuple(b) for a, b in zip(plant, rival)):
        return "both_orders_changed"
    return "one_order_changed"


def run():
    pins = frozen()
    certificate = rank.read(swaps.RESULT)
    assert certificate["certified"] and len(certificate["added_sites"]) == 7
    extra = [tuple(site) for site in certificate["added_sites"]]
    plants = []
    for case, width in enumerate((5,) * 8 + (6,) * 8 + (7,) * 8 + (8,) * 8, start=1):
        seed = SEED + 100 * case
        first = Random(seed + 1).sample(range(width), width)
        independent = Random(seed + 2).sample(range(width), width)
        neighbor = first.copy()
        slot = Random(seed + 3).randrange(width - 1)
        neighbor[slot], neighbor[slot + 1] = neighbor[slot + 1], neighbor[slot]
        plants.extend(((first, first), (first, independent), (first,), (first, neighbor)))
    rows = redundancy.classify(plants, extra)
    counts = {arm: {"base": Counter(), "augmented": Counter()} for arm in stencil.ARMS}
    witnesses = []
    for index, row in enumerate(rows):
        case, arm_index = divmod(index, len(stencil.ARMS))
        arm = stencil.ARMS[arm_index]
        row["case"], row["arm"] = case + 1, arm
        for mode, scores in counts[arm].items():
            nearby = [rival for rival in row["rows"] if rival[mode] <= 2]
            assert nearby and all(rival["base"] >= 0 for rival in nearby)
            wrong_class = [rival for rival in nearby if rival["class"] != row["class"]]
            scores["key_robust"] += len(nearby) == 1
            scores["class_robust"] += not wrong_class
            scores["wrong_class_total"] += len(wrong_class)
            scores.update(relation(row["plant"], rival["model"]) for rival in wrong_class)
            if mode == "augmented":
                for rival in wrong_class:
                    witnesses.append({
                        "case": case + 1,
                        "arm": arm,
                        "plant": row["plant"],
                        "rival": rival["model"],
                        "support_on_stencil": sorted(set(map(tuple, rival["differences"]))
                                                     & (set(extra) | {(i, pos) for i, sites in
                                                                     enumerate(stencil.SITES)
                                                                     for pos in sites})),
                    })
    qualified = all(scores["augmented"]["class_robust"] >= 30 for scores in counts.values())
    assert pins == frozen()
    rank.write(BULK, {"pins": pins, "cases": rows})
    rank.write(RESULT, {"qualified": qualified, "counts": counts, "seals": {"cases": rank.pin(BULK)},
                        "witnesses": witnesses, "pins": pins})
    print(json.dumps({"qualified": qualified, "counts": counts, "witness_count": len(witnesses)}))


if __name__ == "__main__":
    signal.alarm(STAGE_CAP)
    started = perf_counter()
    run()
    print(f"full-menu robustness: {perf_counter() - started:.6f} seconds")
    signal.alarm(0)
