"""Select phase contrasts on training bodies without using label order."""

import argparse
import json
import time
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import combinations
from pathlib import Path

from model import BOOK, BULK, LABELS, RESULTS, Capped, source_runes
from distinct import local_score, make_distinct_case
from panel import seeded, sha256
from rotation import transfer_score
from score import encoded, phase_contrast
from transfer_run import NULL_GROUPS, dump, read, save

FIRST, STOP = 96, 224
LABEL_SEED = "W276|invariant|labels"
PARTITIONS = tuple(
    (0, *others, *(i for i in range(1, 6) if i not in others))
    for others in combinations(range(1, 6), 2)
)


def invariant_score(packet, half=17, budget=4):
    training = [phase_contrast([packet[i] for i in order], half=half, split=3)[1] for order in PARTITIONS]
    _, held = phase_contrast(packet, half=half, split=6)
    eligible = held.keys() & set.intersection(*(set(terms) for terms in training))
    if not eligible:
        return None, ()
    gains = [(sum(row[r] for row in training), r) for r in eligible]
    selected = tuple(r for _, r in sorted((-gain, r) for gain, r in gains if gain > 0)[:budget])
    return sum((held[r] for r in selected), Fraction()) / budget, selected


def input_hashes():
    here = Path(__file__).resolve().parent
    return {path.name: sha256(path) for path in (
        BOOK, BULK / "invariant_protocol.md", BULK / "transfer_cal.jsonl",
        RESULTS / "transfer_calibration.json", RESULTS / "distinct_calibration.json",
        *(here / name for name in ("invariant.py", "distinct.py", "model.py", "rotation.py", "score.py")),
    )}


def calibrate():
    begun = time.perf_counter()
    hashes = input_hashes()
    assert hashes["transfer_cal.jsonl"] == read(RESULTS / "transfer_calibration.json")["bulk_sha256"]
    banks = {group: [] for group in NULL_GROUPS}
    with (BULK / "transfer_cal.jsonl").open(encoding="utf-8") as handle:
        for line in handle:
            case = json.loads(line)
            for group, bank in banks.items():
                kind, arm = group.split("/")
                value, chosen = invariant_score(case["packets"][kind][arm])
                bank.append({"index": case["index"], "score": encoded(value), "chosen": chosen})
    assert all(len(bank) == 120 for bank in banks.values())
    cutoffs = {group: sorted(Fraction(*row["score"]) for row in bank)[116] for group, bank in banks.items()}
    cutoff = max(cutoffs.values())
    save(RESULTS / "invariant_calibration.json", {
        "banks": banks, "cutoff": encoded(cutoff), "group_cutoffs": {k: encoded(v) for k, v in cutoffs.items()},
        "inputs_sha256": hashes, "seconds": time.perf_counter() - begun,
    })
    print(f"Invariant cutoff {cutoff}", flush=True)


def holdout():
    begun = time.perf_counter()
    cal_path = RESULTS / "invariant_calibration.json"
    cal = read(cal_path)
    assert cal["inputs_sha256"] == input_hashes()
    threshold = Fraction(*cal["cutoff"])
    common_cutoff = Fraction(*read(RESULTS / "transfer_calibration.json")["cutoffs"]["rotation"])
    local_cutoff = Fraction(*read(RESULTS / "distinct_calibration.json")["cutoff"])
    runes = source_runes()
    caps = []
    stats = defaultdict(Counter)
    bulk = BULK / "invariant_hold.jsonl"
    rows_path = BULK / "invariant_cases.jsonl"
    with bulk.open("x", encoding="utf-8") as plants, rows_path.open("x", encoding="utf-8") as rows:
        for index in range(FIRST, STOP):
            try:
                case, _ = make_distinct_case(runes, index)
            except Capped as limit:
                caps.append({"index": index, "reason": str(limit)})
                continue
            names = seeded(LABEL_SEED, index).sample(range(LABELS), LABELS)
            dump(plants, {"case": case, "bijection": names})
            for kind, arms in case["packets"].items():
                for arm, packet in arms.items():
                    renamed = [[names[label] for label in body] for body in packet]
                    score, chosen = invariant_score(packet)
                    assert invariant_score(renamed) == (score, chosen)
                    original = (transfer_score(packet)[0], local_score(packet)[0])
                    shuffled = (transfer_score(renamed)[0], local_score(renamed)[0])
                    calls = {"invariant": score > threshold, "common_original": original[0] > common_cutoff,
                             "common_hidden": shuffled[0] > common_cutoff, "local_original": original[1] > local_cutoff,
                             "local_hidden": shuffled[1] > local_cutoff}
                    summary = stats[f"{kind}/{arm}"]
                    summary["n"] += 1
                    summary.update({name: int(call) for name, call in calls.items()})
                    dump(rows, {"index": index, "kind": kind, "arm": arm, "score": encoded(score), "chosen": chosen,
                                "calls": calls, "rotation_original": list(map(encoded, original)),
                                "rotation_hidden": list(map(encoded, shuffled))})

    qualifies = all(stats[group]["n"] == STOP - FIRST and stats[group]["invariant"] <= 10 for group in NULL_GROUPS)
    qualifies = qualifies and all(stats[f"{law}{dose}/{arm}"]["n"] == STOP - FIRST
                                  and stats[f"{law}{dose}/{arm}"]["invariant"] >= 96
                                  for law in ("dose", "distinct") for dose in (4, 8)
                                  for arm in ("independent", "cycle"))
    save(RESULTS / "invariant_holdout.json", {
        "caps": caps, "qualification": qualifies, "summary": stats,
        "bulk_sha256": sha256(bulk), "cases_sha256": sha256(rows_path), "calibration_sha256": sha256(cal_path),
        "seconds": time.perf_counter() - begun,
    })
    print(f"Invariant qualification: {qualifies}; {len(caps)} caps", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("calibration", "holdout"))
    {"calibration": calibrate, "holdout": holdout}[parser.parse_args().stage]()
