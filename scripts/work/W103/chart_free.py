"""Score every frozen declaration and separately replay the known-chart controls."""

import argparse
import hashlib
import json
import signal
from collections import Counter
from pathlib import Path
from time import perf_counter

import registration as reg
from registration_replay import replay_setting, reproduce_plant
from scripts.work.W103.replay import certify_added, replay_stages


START = 2026120311200
COUNT = 64
TITLE = "### Follow-up 11 — Score the fixed menu without filtering by the known chart\n"
LAYOUT = reg.ROOT / "results/work/W103/subwindows.json"
RECEIPT = reg.ROOT / "results/work/W103/chart_free.json"


def three_arms(tracts):
    a, b = map(tuple, tracts)
    return (tracts, (a, (*b[:2], 0)), ((*a[:2], 0), b))


def score(rows, menu):
    scored = []
    for i, pair in menu:
        for shift in (0, reg.MENU[i][1]):
            slots = [reg.inverse_slots(row, period) for row, period in zip(rows, reg.PERIODS)]
            edges = tuple(edge for n, span in enumerate(pair, 1)
                          for edge in reg.ties(slots, span, n, shift))
            scored.append({"menu_index": i, "shift": shift, "direct_pairs": reg.direct_pairs(edges),
                           "stages": reg.stages(rows, reg.PERIODS, pair, shift)})
    return scored


def screen(frozen):
    cases = []
    for seed in range(START, START + COUNT):
        arms = []
        for tracts in three_arms(frozen["tracts"]):
            _, _, rows = reg.make_plant(seed, tracts)
            arms.append({"ciphertext": rows, "score": score(rows, frozen["menu"])})
        cases.append({"seed": seed, "arms": arms})
    return cases


def verify(cases, frozen):
    witnesses = []
    counts = [Counter() for _ in range(3)]
    assert len(cases) == COUNT
    for seed, case in enumerate(cases, START):
        assert seed == case["seed"] and len(case["arms"]) == 3
        for arm_id, (arm, tracts) in enumerate(zip(case["arms"], three_arms(frozen["tracts"]))):
            rows = tuple(map(tuple, arm["ciphertext"]))
            source, chart = reproduce_plant(seed, tracts, rows)
            hits = set()
            tally = counts[arm_id]
            assert len(arm["score"]) == 2 * len(frozen["menu"])
            for index, record in enumerate(arm["score"]):
                i, pair = frozen["menu"][index // 2]
                shift = reg.MENU[i][1] if index % 2 else 0
                assert (i, shift) == (record["menu_index"], record["shift"])
                decoded, edges, diag = replay_setting(rows, chart, reg.PERIODS, pair, shift)
                assert decoded == source and diag["all_direct_pairs"] == record["direct_pairs"]
                first, union = replay_stages(edges, record["stages"])
                mismatches = diag["known_chart_mismatches"]
                actually_false = any(mismatches)
                tally[(shift != 0, "total")] += 1
                tally[(shift != 0, "known_chart_invalid")] += actually_false
                tally[(shift != 0, "training_rejected")] += first["rejected"]
                tally[(shift != 0, "union_rejected")] += union["rejected"]
                tally[(shift != 0, "direct")] += bool(record["direct_pairs"])
                assert not record["direct_pairs"] or union["rejected"]
                if shift == 0:
                    if arm_id == 0:
                        assert mismatches == [0, 0] and not union["rejected"]
                    else:
                        assert mismatches[arm_id - 1] == 0 and mismatches[2 - arm_id] > 0
                if union["rejected"] and not first["rejected"] and not record["direct_pairs"]:
                    tally[(shift != 0, "added_indirect")] += 1
                    if shift and arm_id == 0:
                        assert all(mismatches)
                    witnesses.append({"arm": arm_id, "declared_shift": shift,
                                      **certify_added(seed, i, edges, union["colliding_labels"])})
                    hits.add((shift != 0, "packets_with_added_indirect"))
                if union["rejected"]:
                    hits.add((shift != 0, "packets_with_union_rejection"))
            tally.update(hits)
    names = ("two_tract", "first_only", "second_only")
    all_counts = {name: {
        label: {k: v for (is_shift, k), v in sorted(tally.items()) if is_shift == shifted}
        for shifted, label in ((False, "unshifted"), (True, "shifted"))
    } for name, tally in zip(names, counts)}
    return {"drawn_per_arm": COUNT, "counts": all_counts, "path_certificates": witnesses,
            "transfer_demonstrated": counts[0][True, "packets_with_added_indirect"] >= 32}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--replay", action="store_true")
    args = parser.parse_args()
    signal.alarm(300)
    started = perf_counter()
    context = reg.NOTE.read_text().split(TITLE, 1)[1]
    context = context.split("\n## Results", 1)[0].split("\n### Follow-up", 1)[0].rstrip()
    layout_bytes = LAYOUT.read_bytes()
    frozen = json.loads(layout_bytes)["layout"]["selected"]
    pins = {"protocol_sha256": hashlib.sha256(context.encode()).hexdigest(),
            "source_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
            "input_sha256": hashlib.sha256(layout_bytes).hexdigest()}
    if args.replay:
        frozen_output = json.loads(RECEIPT.read_text())
        assert all(frozen_output[k] == v for k, v in pins.items())
        results = verify(frozen_output["cases"], frozen)
    else:
        results = {"cases": screen(frozen)}
    print(json.dumps({**pins, **results, "wall_seconds": perf_counter() - started},
                     separators=(",", ":"), allow_nan=False))


if __name__ == "__main__":
    main()
