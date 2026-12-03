"""Compare original and column-covering disclosures with the full route menu."""

import argparse
from collections import Counter
import json
from pathlib import Path
from random import Random
import signal
from time import perf_counter

import competing_orders as competing
import rank_transfer as rank


NOTE_SECTION = "## Follow-up 2 as fixed before running"
PACKET = rank.BULK / "layout_packet.json"
PREDICTIONS = rank.BULK / "layout_predictions.json"
SEAL = rank.BULK / "layout_seal.json"
RESULT = rank.RESULT.with_name("anchor_layout.json")
ARM_NAMES = (*rank.ARMS, "near")
SEED = 20261203154300
STAGE_CAP = 180
SITES = {
    "original": rank.TRAINING_SITES,
    "coverage": tuple(tuple(sorted({1, *range(0, length, length // 8)}))
                      for length in rank.LENGTHS[:2]),
}


def frozen():
    text = rank.NOTE.read_text(encoding="utf-8").split(NOTE_SECTION + "\n", 1)[1]
    return {
        "protocol": rank.digest_json(text.split("\n## ", 1)[0].strip()),
        "script": rank.pin(Path(__file__)),
        "competing": rank.pin(Path(competing.__file__)),
        "primary": rank.protocol_pins(),
    }


def build_packets():
    packets = {layout: [] for layout in SITES}
    truth = []
    for case, width in enumerate((5,) * 8 + (6,) * 8 + (7,) * 8 + (8,) * 8, start=1):
        seed = SEED + 100 * case
        first = Random(seed + 1).sample(range(width), width)
        independent = Random(seed + 2).sample(range(width), width)
        neighbor = first.copy()
        slot = Random(seed + 3).randrange(width - 1)
        neighbor[slot], neighbor[slot + 1] = neighbor[slot + 1], neighbor[slot]
        for arm, orders in zip(ARM_NAMES, ((first, first), (first, independent), (first,), (first, neighbor))):
            tapes = [rank.literal_forward(length, orders) for length in rank.LENGTHS]
            for name, sites in SITES.items():
                assert all(len(row) == 10 for row in sites)
                anchors = [[tape[position] for position in positions]
                           for tape, positions in zip(tapes, sites)]
                packets[name].append({"case": case, "arm": arm, "anchors": anchors})
            truth.append({"orders": orders, "forward": tapes[-1]})
    return packets, truth


def generate():
    packets, truth = build_packets()
    rank.write(PACKET, {"frozen": frozen(), "packets": packets, "truth": rank.digest_json(truth)})


def fit():
    packet = rank.read(PACKET)
    assert packet["frozen"] == frozen()
    selections = {}
    for name, sites in SITES.items():
        started = perf_counter()
        selections[name] = competing.prefix_search(packet["packets"][name], rank.WIDTHS,
                                                   rank.LENGTHS[:2], sites)
        print(f"prefix search for {name}: {perf_counter() - started:.6f} seconds", flush=True)
    rank.write(PREDICTIONS, selections)
    rank.write(SEAL, {"packet": rank.pin(PACKET), "predictions": rank.pin(PREDICTIONS)})


def grade_case(record, models, expected):
    orders = expected["orders"]
    width = len(orders[0])
    target = expected["forward"]
    counts = dict.fromkeys(competing.KINDS, 0)
    exact_holds = 0
    reused = []
    for model in models:
        counts[competing.model_kind(model)] += 1
        tape = rank.literal_forward(rank.LENGTHS[-1], model)
        inverse = rank.literal_inverse(rank.LENGTHS[-1], model)
        assert [inverse[source] for source in tape] == list(range(rank.LENGTHS[-1]))
        assert rank.arithmetic_maps(rank.LENGTHS[-1], model) == (tape, inverse)
        exact_holds += tape == target
        if competing.model_kind(model) == "reused":
            reused.append({"order": model[0], "forward": tape})
    fit_class = competing.model_kind(orders)
    plant_survived = [list(order) for order in orders] in models
    assert plant_survived
    heldout = rank.grade_menu(reused, target, width, list(range(rank.LENGTHS[-1] - 1)))
    return {
        "case": record["case"],
        "arm": record["arm"],
        "width": width,
        "class_unique": counts[fit_class] == len(models),
        "key_unique": len(models) == 1,
        "counts": counts,
        "exact_maps": exact_holds,
        "reused_qualified": heldout["qualified"],
        "orders": orders,
        "matches": models,
    }


def grade():
    packet = rank.read(PACKET)
    seal = rank.read(SEAL)
    assert packet["frozen"] == frozen()
    assert seal == {"packet": rank.pin(PACKET), "predictions": rank.pin(PREDICTIONS)}
    selections = rank.read(PREDICTIONS)
    for name, sites in SITES.items():
        started = perf_counter()
        independently_found = competing.reverse_search(packet["packets"][name], rank.WIDTHS,
                                                        rank.LENGTHS[:2], sites)
        assert independently_found == [
            [tuple(map(tuple, key)) for key in key_set] for key_set in selections[name]
        ]
        print(f"reverse search for {name}: {perf_counter() - started:.6f} seconds", flush=True)
    packets, truth = build_packets()
    assert packets == packet["packets"] and rank.digest_json(truth) == packet["truth"]

    cases, totals = {}, {}
    for name in SITES:
        records = packets[name]
        fit = selections[name]
        assert len(records) == len(fit) == len(truth) == 128
        cases[name] = [grade_case(record, models, expected)
                       for record, models, expected in zip(records, fit, truth)]
        totals[name] = {}
        for arm in ARM_NAMES:
            rows = [row for row in cases[name] if row["arm"] == arm]
            totals[name][arm] = {
                "class_unique": sum(row["class_unique"] for row in rows),
                "key_unique": sum(row["key_unique"] for row in rows),
                "ambiguous_widths": dict(sorted(Counter(row["width"] for row in rows
                                                        if not row["class_unique"]).items())),
                "reused_qualified": sum(row["reused_qualified"] for row in rows),
            }
    improved = (
        totals["coverage"]["reused"]["class_unique"] > totals["original"]["reused"]["class_unique"]
        and all(row["class_unique"] >= 28 for row in totals["coverage"].values())
        and all(totals["coverage"][arm]["reused_qualified"] <= 2 for arm in ARM_NAMES[1:])
    )
    rank.write(RESULT, {
        "improved": improved,
        "anchor_sites": SITES,
        "counts": totals,
        "cases": cases,
        "prediction_seal": seal,
        "pins": packet["frozen"],
    })
    print(json.dumps({"improved": improved, "counts": totals}))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    stages = {"generate": generate, "fit": fit, "grade": grade}
    parser.add_argument("stage", choices=stages)
    args = parser.parse_args()
    signal.alarm(STAGE_CAP)
    started = perf_counter()
    stages[args.stage]()
    print(f"{args.stage}: {perf_counter() - started:.6f} seconds")
    signal.alarm(0)


if __name__ == "__main__":
    main()
